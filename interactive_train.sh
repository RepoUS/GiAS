#!/bin/bash

# Colori
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

RASA_DIR="/opt/GiAs"
cd "$RASA_DIR" || exit 1

echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${CYAN}           🎓 RASA INTERACTIVE TRAINING${NC}"
echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}\n"

# Parametri utente (solo per riferimento - NON utilizzati da rasa interactive)
ASL_ID="${ASL_ID:-202}"
USER_ID="${USER_ID:-6448}"
CODICE_FISCALE="${CODICE_FISCALE:-ZZIBRD65R11A783K}"
ASL_NAME="${ASL_NAME:-BENEVENTO}"

echo -e "${YELLOW}⚠️  NOTA: rasa interactive NON supporta metadata via CLI${NC}"
echo -e "${YELLOW}   Gli slot asl_id, user_id, etc. rimarranno vuoti${NC}"
echo -e "${YELLOW}   Per testare CON metadata usa: ./test_with_metadata.sh${NC}\n"

echo -e "${CYAN}👤 Parametri di riferimento:${NC}"
echo -e "   ASL ID: ${GREEN}$ASL_ID${NC}"
echo -e "   ASL Name: ${GREEN}$ASL_NAME${NC}"
echo -e "   User ID: ${GREEN}$USER_ID${NC}"
echo -e "   Codice Fiscale: ${GREEN}$CODICE_FISCALE${NC}\n"

echo -e "${YELLOW}⚠️  MODALITÀ INTERACTIVE TRAINING${NC}"
echo -e "   Questa modalità ti permette di:"
echo -e "   • Testare il chatbot conversando"
echo -e "   • Correggere predizioni sbagliate in tempo reale"
echo -e "   • Salvare conversazioni validate come training data"
echo -e "   • Migliorare il modello interattivamente\n"

# Verifica servizi attivi
echo -e "${YELLOW}🔍 Verifica stato servizi...${NC}"

SERVICES_RUNNING=false

if lsof -Pi :5005 -sTCP:LISTEN -t >/dev/null 2>&1; then
    SERVICES_RUNNING=true
    echo -e "${GREEN}✅ Main server già attivo (porta 5005)${NC}"
fi

if lsof -Pi :5055 -sTCP:LISTEN -t >/dev/null 2>&1; then
    SERVICES_RUNNING=true
    echo -e "${GREEN}✅ Action server già attivo (porta 5055)${NC}"
fi

if [ "$SERVICES_RUNNING" = true ]; then
    echo -e "\n${YELLOW}💡 Servizi già attivi. Modalità interactive userà i servizi esistenti.${NC}"
    echo -e "${YELLOW}   Se vuoi riavviarli, esegui: ./stop_rasa.sh${NC}\n"
    read -p "Continuare con i servizi attivi? (Y/n): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Nn]$ ]]; then
        echo -e "${RED}Operazione annullata${NC}"
        exit 1
    fi
    SKIP_START=true
else
    echo -e "${GREEN}✅ Nessun servizio attivo${NC}\n"
    SKIP_START=false
fi

# Attiva ambiente virtuale
echo -e "${YELLOW}🐍 Attivazione ambiente virtuale...${NC}"
if [ ! -d "rasa-env" ]; then
    echo -e "${RED}❌ ERRORE: Directory rasa-env non trovata${NC}"
    exit 1
fi

source rasa-env/bin/activate || {
    echo -e "${RED}❌ Errore nell'attivazione dell'ambiente virtuale${NC}"
    exit 1
}

echo -e "${GREEN}✅ Ambiente virtuale attivo${NC}\n"

# Trova modello più recente
echo -e "${YELLOW}📦 Ricerca ultimo modello...${NC}"

if [ ! -d "models" ]; then
    echo -e "${RED}❌ ERRORE: Directory models/ non trovata${NC}"
    exit 1
fi

LATEST_MODEL=$(ls -t "$RASA_DIR/models/"*.tar.gz 2>/dev/null | head -1)

if [ -z "$LATEST_MODEL" ]; then
    echo -e "${RED}❌ ERRORE: Nessun modello trovato${NC}"
    echo -e "${YELLOW}💡 Allena un modello prima: source rasa-env/bin/activate && rasa train${NC}"
    exit 1
fi

MODEL_NAME=$(basename "$LATEST_MODEL")
echo -e "${GREEN}✅ Modello: $MODEL_NAME${NC}\n"

# Backup training data prima di iniziare
BACKUP_DIR="$RASA_DIR/data/backups"
mkdir -p "$BACKUP_DIR"

TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="$BACKUP_DIR/stories_backup_$TIMESTAMP.yml"

if [ -f "$RASA_DIR/data/stories.yml" ]; then
    cp "$RASA_DIR/data/stories.yml" "$BACKUP_FILE"
    echo -e "${GREEN}✅ Backup stories salvato: $BACKUP_FILE${NC}\n"
fi

# Avvia action server se necessario
if [ "$SKIP_START" = false ]; then
    if grep -q "action_" "$RASA_DIR/data/domain.yml" 2>/dev/null || \
       grep -q "action_" "$RASA_DIR/domain.yml" 2>/dev/null; then
        echo -e "${YELLOW}🔧 Avvio action server...${NC}"

        nohup rasa run actions --port 5055 > "$RASA_DIR/logs/action-server-interactive.log" 2>&1 &
        ACTION_PID=$!
        echo $ACTION_PID > /tmp/rasa-interactive-action.pid

        echo -e "${GREEN}✅ Action server avviato (PID: $ACTION_PID)${NC}"
        sleep 5
    fi
fi

# Cleanup function
cleanup() {
    echo -e "\n\n${YELLOW}🧹 Pulizia in corso...${NC}"

    if [ -f /tmp/rasa-interactive-action.pid ]; then
        ACTION_PID=$(cat /tmp/rasa-interactive-action.pid)
        if ps -p $ACTION_PID > /dev/null 2>&1; then
            echo -e "${YELLOW}Arresto action server (PID: $ACTION_PID)...${NC}"
            kill -9 $ACTION_PID 2>/dev/null
        fi
        rm -f /tmp/rasa-interactive-action.pid
    fi

    echo -e "${GREEN}✅ Cleanup completato${NC}"
    echo -e "\n${CYAN}💾 Le conversazioni validate sono state salvate in data/stories.yml${NC}"
    echo -e "${YELLOW}💡 Backup precedente disponibile in: $BACKUP_FILE${NC}\n"

    exit 0
}

trap cleanup EXIT INT TERM

# Avvio interactive training
echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}🚀 Avvio Interactive Training...${NC}"
echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}\n"
echo -e "${YELLOW}💡 Durante la sessione:${NC}"
echo -e "   • Scrivi messaggi per testare il bot"
echo -e "   • Rasa ti mostrerà le predizioni (intent, action, ecc.)"
echo -e "   • Puoi correggere predizioni errate"
echo -e "   • Alla fine, scegli se salvare la conversazione"
echo -e "   • Ctrl+C per uscire\n"
echo -e "${YELLOW}⚠️  IMPORTANTE:${NC}"
echo -e "   • Valida sempre le conversazioni prima di salvarle"
echo -e "   • Non salvare conversazioni con errori o slot malformati"
echo -e "   • Usa Ctrl+C per uscire senza salvare se qualcosa va storto\n"
echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}\n"

# Esegui interactive con validazione
rasa interactive --model "$LATEST_MODEL" --endpoints data/endpoints.yml --skip-visualization

# Al termine, valida il file stories.yml
echo -e "\n${YELLOW}🔍 Validazione training data...${NC}"
if rasa data validate --domain data/domain.yml 2>&1 | grep -q "ERROR"; then
    echo -e "${RED}❌ ERRORE: Dati di training non validi!${NC}"
    echo -e "${YELLOW}💡 Ripristino backup precedente...${NC}"
    cp "$BACKUP_FILE" "$RASA_DIR/data/stories.yml"
    echo -e "${GREEN}✅ Backup ripristinato${NC}"
else
    echo -e "${GREEN}✅ Training data validi${NC}"
    echo -e "${CYAN}💡 Riallena il modello per applicare i miglioramenti:${NC}"
    echo -e "   source rasa-env/bin/activate && rasa train"
fi
