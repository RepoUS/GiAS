#!/bin/bash
# Script per avviare tutti i servizi Rasa necessari

echo "🚀 Avvio dei servizi Rasa..."

# Colori per output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Directory di lavoro
RASA_DIR="/opt/GiAs"
cd "$RASA_DIR" || exit 1

# File per salvare i PID
PIDS_DIR="$RASA_DIR/pids"
mkdir -p "$PIDS_DIR"

# Attiva l'ambiente virtuale
echo -e "${YELLOW}Attivazione ambiente virtuale...${NC}"
source rasa-env/bin/activate || {
    echo -e "${RED}❌ Errore nell'attivazione dell'ambiente virtuale${NC}"
    exit 1
}

killport()  { 
	lsof -ti tcp:$1 | xargs kill -9
}

# Funzione per verificare se un processo è in esecuzione
check_process() {
    local port=$1
    local name=$2
    if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null; then
        echo -e "${YELLOW}⚠️  Porta $port già in uso da $name${NC}" killing process 
	killport $port
        #return 1
    fi
    return 0
}

# Funzione per avviare un servizio
start_service() {
    local cmd="$1"
    local name="$2"
    local port="$3"
    local pid_file="$4"

    echo -e "${YELLOW}Avvio di $name sulla porta $port...${NC}"

    # Verifica se la porta è già in uso
    if ! check_process $port "$name"; then
        echo -e "${RED}❌ Impossibile avviare $name: porta $port già occupata${NC}"
        return 1
    fi

    # Avvia il servizio in background
    nohup bash -c "$cmd" > "$RASA_DIR/logs/${name}.log" 2>&1 &
    local pid=$!

    # Salva il PID
    echo $pid > "$pid_file"

    # Attendi qualche secondo per verificare che il servizio si sia avviato
    sleep 3

    if ps -p $pid > /dev/null 2>&1; then
        echo -e "${GREEN}✅ $name avviato con successo (PID: $pid)${NC}"

        # Verifica aggiuntiva: controlla gli ultimi log per errori critici
        sleep 2
        ERROR_COUNT=$(grep -iE "ModuleNotFoundError|ImportError|^[^D].*ERROR.*rasa|CRITICAL" "$RASA_DIR/logs/${name}.log" 2>/dev/null | grep -v "Warning" | wc -l)
        if [ "$ERROR_COUNT" -gt 0 ]; then
            echo -e "${RED}❌ Rilevato errore critico in $name (vedi log)${NC}"
            tail -10 "$RASA_DIR/logs/${name}.log" | grep -iE "ERROR|CRITICAL" || true
            kill -9 $pid 2>/dev/null || true
            rm -f "$pid_file"
            return 1
        fi

        return 0
    else
        echo -e "${RED}❌ Errore nell'avvio di $name (processo terminato)${NC}"
        echo -e "${YELLOW}📋 Ultimi 15 righe del log:${NC}"
        tail -15 "$RASA_DIR/logs/${name}.log" 2>/dev/null || echo "Nessun log disponibile"
        rm -f "$pid_file"
        return 1
    fi
}

# Crea directory per i log
mkdir -p "$RASA_DIR/logs"

# 1. Avvia Action Server (porta 5055)
echo -e "\n📦 Avvio Action Server..."
if ! start_service "rasa run actions --port 5055 --debug" "action-server" 5055 "$PIDS_DIR/action-server.pid"; then
    echo -e "${RED}❌ ERRORE FATALE: Impossibile avviare Action Server${NC}"
    exit 1
fi

# Attendi che l'action server sia completamente avviato
echo -e "${YELLOW}Attesa che l'action server sia completamente caricato...${NC}"
sleep 5

# Verifica che l'action server risponda
echo -e "${YELLOW}Verifica dell'action server...${NC}"
if curl -s -f http://localhost:5055/health > /dev/null; then
    echo -e "${GREEN}✅ Action server risponde correttamente${NC}"
else
    echo -e "${YELLOW}⚠️  Action server ancora in caricamento...${NC}"
fi

# 2. Avvia Main Rasa Server (porta 5005)
echo -e "\n🤖 Avvio Main Rasa Server..."

# Trova il modello più recente
LATEST_MODEL=$(ls -t "$RASA_DIR/models/"*.tar.gz 2>/dev/null | head -1)

if [ -z "$LATEST_MODEL" ]; then
    echo -e "${RED}❌ Nessun modello trovato in models/${NC}"
    echo -e "${YELLOW}💡 Esegui: source rasa-env/bin/activate && rasa train${NC}"
    exit 1
fi

echo -e "${GREEN}📦 Utilizzo modello: $(basename "$LATEST_MODEL")${NC}"

if ! start_service "rasa run --enable-api --cors '*' --model '$LATEST_MODEL' --endpoints data/endpoints.yml --port 5005 --debug" "main-server" 5005 "$PIDS_DIR/main-server.pid"; then
    echo -e "${RED}❌ ERRORE FATALE: Impossibile avviare Main Server${NC}"
    echo -e "${YELLOW}🛑 Arresto Action Server...${NC}"
    ./stop_rasa.sh
    exit 1
fi

# Attendi che il main server sia completamente avviato
echo -e "${YELLOW}Attesa che il main server carichi il modello...${NC}"
sleep 10

# Verifica che il main server risponda
echo -e "${YELLOW}Verifica del main server...${NC}"
if curl -s -f http://localhost:5005/webhooks/rest > /dev/null; then
    echo -e "${GREEN}✅ Main server risponde correttamente${NC}"
else
    echo -e "${YELLOW}⚠️  Main server ancora in caricamento...${NC}"
fi

# Riepilogo finale
echo -e "\n📊 Stato dei servizi:"
echo -e "${GREEN}🚀 Tutti i servizi Rasa sono stati avviati!${NC}"
echo ""
echo -e "📍 ${YELLOW}Action Server:${NC} http://localhost:5055"
echo -e "📍 ${YELLOW}Main Server:${NC} http://localhost:5005"
echo -e "📍 ${YELLOW}API Endpoint:${NC} http://localhost:5005/webhooks/rest/webhook"
echo ""
echo -e "📝 ${YELLOW}Log files:${NC}"
echo -e "   • Action Server: $RASA_DIR/logs/action-server.log"
echo -e "   • Main Server: $RASA_DIR/logs/main-server.log"
echo ""
echo -e "📁 ${YELLOW}PID files:${NC} $PIDS_DIR/"
echo ""
echo -e "🛑 ${YELLOW}Per fermare i servizi:${NC} ./stop_rasa.sh"
echo ""
echo -e "🧪 ${YELLOW}Test rapido:${NC}"
echo -e "curl -X POST http://localhost:5005/webhooks/rest/webhook -d '{\"sender\": \"test\", \"message\": \"a chi si applica il piano A32?\"}' -H \"Content-Type: application/json\""
