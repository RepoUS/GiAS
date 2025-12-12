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
echo -e "${CYAN}           🤖 RASA INTERACTIVE SHELL${NC}"
echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}\n"

# Parametri utente (solo per riferimento - NON utilizzati da rasa shell)
ASL_ID="${ASL_ID:-202}"
USER_ID="${USER_ID:-6448}"
CODICE_FISCALE="${CODICE_FISCALE:-ZZIBRD65R11A783K}"
ASL_NAME="${ASL_NAME:-BENEVENTO}"

echo -e "${YELLOW}⚠️  NOTA: rasa shell NON supporta metadata${NC}"
echo -e "${YELLOW}   Gli slot asl_id, user_id, etc. rimarranno vuoti${NC}"
echo -e "${YELLOW}   Per testare CON metadata usa: ./test_with_metadata.sh${NC}\n"

echo -e "${CYAN}👤 Parametri di riferimento:${NC}"
echo -e "   ASL ID: ${GREEN}$ASL_ID${NC}"
echo -e "   ASL Name: ${GREEN}$ASL_NAME${NC}"
echo -e "   User ID: ${GREEN}$USER_ID${NC}"
echo -e "   Codice Fiscale: ${GREEN}$CODICE_FISCALE${NC}\n"

# Verifica se i servizi sono già attivi
echo -e "${YELLOW}🔍 Verifica stato servizi...${NC}"

if lsof -Pi :5005 -sTCP:LISTEN -t >/dev/null 2>&1; then
    echo -e "${RED}❌ ERRORE: Main server già attivo sulla porta 5005${NC}"
    echo -e "${YELLOW}💡 Ferma i servizi prima di usare la shell interattiva:${NC}"
    echo -e "   ./stop_rasa.sh"
    echo -e "\n${YELLOW}oppure usa direttamente l'API REST con metadata:${NC}"
    echo -e '   curl -X POST http://localhost:5005/webhooks/rest/webhook -H "Content-Type: application/json" -d '"'"'{"sender": "test", "message": "ciao", "metadata": {"asl_id": "'"$ASL_ID"'", "user_id": "'"$USER_ID"'", "codice_fiscale": "'"$CODICE_FISCALE"'", "asl_name": "'"$ASL_NAME"'"}}'"'"
    exit 1
fi

if lsof -Pi :5055 -sTCP:LISTEN -t >/dev/null 2>&1; then
    echo -e "${YELLOW}⚠️  Action server attivo sulla porta 5055${NC}"
    echo -e "${YELLOW}💡 Consiglio: fermalo per evitare conflitti${NC}"
    echo -e "   ./stop_rasa.sh\n"
    read -p "Continuare comunque? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo -e "${RED}Operazione annullata${NC}"
        exit 1
    fi
fi

echo -e "${GREEN}✅ Nessun servizio attivo, procedo...${NC}\n"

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
    echo -e "${YELLOW}💡 Allena un modello prima:${NC}"
    echo -e "   source rasa-env/bin/activate && rasa train"
    exit 1
fi

LATEST_MODEL=$(ls -t "$RASA_DIR/models/"*.tar.gz 2>/dev/null | head -1)

if [ -z "$LATEST_MODEL" ]; then
    echo -e "${RED}❌ ERRORE: Nessun modello trovato in models/${NC}"
    echo -e "${YELLOW}💡 Allena un modello prima:${NC}"
    echo -e "   source rasa-env/bin/activate && rasa train"
    exit 1
fi

MODEL_NAME=$(basename "$LATEST_MODEL")
MODEL_SIZE=$(du -h "$LATEST_MODEL" | cut -f1)
MODEL_DATE=$(stat -c %y "$LATEST_MODEL" 2>/dev/null | cut -d'.' -f1)

echo -e "${GREEN}✅ Modello trovato:${NC}"
echo -e "   Nome: ${CYAN}$MODEL_NAME${NC}"
echo -e "   Dimensione: $MODEL_SIZE"
echo -e "   Data: $MODEL_DATE\n"

# Verifica action server
echo -e "${YELLOW}🔧 Verifica action server...${NC}"

ACTION_SERVER_NEEDED=false

if grep -q "action_" "$RASA_DIR/data/domain.yml" 2>/dev/null || \
   grep -q "action_" "$RASA_DIR/domain.yml" 2>/dev/null; then
    ACTION_SERVER_NEEDED=true
    echo -e "${YELLOW}⚠️  Questo chatbot richiede custom actions${NC}"

    if ! lsof -Pi :5055 -sTCP:LISTEN -t >/dev/null 2>&1; then
        echo -e "${YELLOW}💡 Avvio action server in background...${NC}"

        nohup rasa run actions --port 5055 > "$RASA_DIR/logs/action-server-shell.log" 2>&1 &
        ACTION_PID=$!
        echo $ACTION_PID > /tmp/rasa-shell-action.pid

        echo -e "${GREEN}✅ Action server avviato (PID: $ACTION_PID)${NC}"
        echo -e "${YELLOW}   Attesa caricamento (5 secondi)...${NC}"
        sleep 5

        if ! ps -p $ACTION_PID > /dev/null 2>&1; then
            echo -e "${RED}❌ Action server terminato prematuramente${NC}"
            echo -e "${YELLOW}Log:${NC}"
            tail -10 "$RASA_DIR/logs/action-server-shell.log"
            exit 1
        fi

        echo -e "${GREEN}✅ Action server pronto${NC}\n"
    else
        echo -e "${GREEN}✅ Action server già attivo${NC}\n"
    fi
fi

# Crea file temporaneo con metadata iniziali
METADATA_FILE="/tmp/rasa-shell-metadata-$$.json"
cat > "$METADATA_FILE" << EOF
{
  "asl_id": "$ASL_ID",
  "user_id": "$USER_ID",
  "codice_fiscale": "$CODICE_FISCALE",
  "asl_name": "$ASL_NAME"
}
EOF

echo -e "${GREEN}✅ Metadata salvati in $METADATA_FILE${NC}\n"

# Cleanup function
cleanup() {
    echo -e "\n\n${YELLOW}🧹 Pulizia in corso...${NC}"

    if [ -f /tmp/rasa-shell-action.pid ]; then
        ACTION_PID=$(cat /tmp/rasa-shell-action.pid)
        if ps -p $ACTION_PID > /dev/null 2>&1; then
            echo -e "${YELLOW}Arresto action server (PID: $ACTION_PID)...${NC}"
            kill -9 $ACTION_PID 2>/dev/null
        fi
        rm -f /tmp/rasa-shell-action.pid
    fi

    rm -f "$METADATA_FILE"

    echo -e "${GREEN}✅ Cleanup completato${NC}"
    exit 0
}

trap cleanup EXIT INT TERM

# Avvio shell interattiva
echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}🚀 Avvio shell interattiva...${NC}"
echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}\n"
echo -e "${YELLOW}💡 Comandi utili:${NC}"
echo -e "   /stop          - Esci dalla shell"
echo -e "   /restart       - Riavvia conversazione"
echo -e "   Ctrl+C         - Esci (con cleanup automatico)\n"
echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}\n"

rasa shell --model "$LATEST_MODEL" --endpoints data/endpoints.yml --skip-visualization
