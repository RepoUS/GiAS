#!/bin/bash
# Script per fermare tutti i servizi Rasa

echo "🛑 Arresto dei servizi Rasa..."

# Colori per output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Directory di lavoro
RASA_DIR="/opt/chatbot-italiano"
cd "$RASA_DIR" || exit 1

# Directory dei PID
PIDS_DIR="$RASA_DIR/pids"

# Funzione per fermare un servizio usando il PID file
stop_service() {
    local name="$1"
    local port="$2"
    local pid_file="$PIDS_DIR/${name}.pid"

    echo -e "${YELLOW}Arresto di $name (porta $port)...${NC}"

    # Verifica se il file PID esiste
    if [[ ! -f "$pid_file" ]]; then
        echo -e "${YELLOW}⚠️  File PID non trovato per $name${NC}"
        # Prova a trovare il processo dalla porta
        local pid=$(lsof -ti :$port)
        if [[ -n "$pid" ]]; then
            echo -e "${YELLOW}Trovato processo sulla porta $port (PID: $pid)${NC}"
            kill -TERM $pid 2>/dev/null
            sleep 2
            if ps -p $pid > /dev/null 2>&1; then
                echo -e "${YELLOW}Invio SIGKILL a $name...${NC}"
                kill -KILL $pid 2>/dev/null
            fi
            echo -e "${GREEN}✅ $name terminato${NC}"
        else
            echo -e "${GREEN}✅ $name non era in esecuzione${NC}"
        fi
        return 0
    fi

    # Leggi il PID dal file
    local pid=$(cat "$pid_file")

    # Verifica se il processo esiste
    if ! ps -p $pid > /dev/null 2>&1; then
        echo -e "${GREEN}✅ $name non era in esecuzione${NC}"
        rm -f "$pid_file"
        return 0
    fi

    # Termina il processo gentilmente
    echo -e "${YELLOW}Invio SIGTERM a $name (PID: $pid)...${NC}"
    kill -TERM $pid 2>/dev/null

    # Attendi fino a 10 secondi per la terminazione gentile
    local count=0
    while ps -p $pid > /dev/null 2>&1 && [[ $count -lt 10 ]]; do
        sleep 1
        ((count++))
    done

    # Se il processo è ancora in esecuzione, forza la terminazione
    if ps -p $pid > /dev/null 2>&1; then
        echo -e "${YELLOW}Invio SIGKILL a $name...${NC}"
        kill -KILL $pid 2>/dev/null
        sleep 1
    fi

    # Verifica che sia terminato
    if ps -p $pid > /dev/null 2>&1; then
        echo -e "${RED}❌ Errore nell'arresto di $name${NC}"
        return 1
    else
        echo -e "${GREEN}✅ $name terminato con successo${NC}"
        rm -f "$pid_file"
        return 0
    fi
}

# Funzione per terminare tutti i processi Rasa rimasti
cleanup_remaining() {
    echo -e "\n🧹 Pulizia processi Rasa rimasti..."

    # Trova e termina tutti i processi rasa run
    local pids=$(pgrep -f "rasa run")
    if [[ -n "$pids" ]]; then
        echo -e "${YELLOW}Terminazione processi Rasa rimasti: $pids${NC}"
        echo "$pids" | xargs kill -TERM 2>/dev/null
        sleep 3

        # Verifica se ci sono ancora processi e forza la terminazione
        pids=$(pgrep -f "rasa run")
        if [[ -n "$pids" ]]; then
            echo -e "${YELLOW}Forzatura terminazione processi Rasa: $pids${NC}"
            echo "$pids" | xargs kill -KILL 2>/dev/null
        fi
    fi

    # Verifica le porte specifiche
    for port in 5005 5055; do
        local pid=$(lsof -ti :$port 2>/dev/null)
        if [[ -n "$pid" ]]; then
            echo -e "${YELLOW}Terminazione processo sulla porta $port (PID: $pid)${NC}"
            kill -KILL $pid 2>/dev/null
        fi
    done

    echo -e "${GREEN}✅ Pulizia completata${NC}"
}

# Ferma i servizi in ordine inverso (prima il main server, poi l'action server)
echo -e "\n🤖 Arresto Main Rasa Server..."
stop_service "main-server" 5005

echo -e "\n📦 Arresto Action Server..."
stop_service "action-server" 5055

# Pulizia finale
cleanup_remaining

# Rimuovi directory PID se vuota
if [[ -d "$PIDS_DIR" ]] && [[ -z "$(ls -A "$PIDS_DIR")" ]]; then
    rmdir "$PIDS_DIR"
fi

# Verifica finale dello stato delle porte
echo -e "\n📊 Verifica finale dello stato delle porte:"
for port in 5005 5055; do
    if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1; then
        echo -e "${RED}❌ Porta $port ancora occupata${NC}"
    else
        echo -e "${GREEN}✅ Porta $port libera${NC}"
    fi
done

echo -e "\n${GREEN}🏁 Tutti i servizi Rasa sono stati terminati!${NC}"
echo -e "📁 ${YELLOW}Log files conservati in:${NC} $RASA_DIR/logs/"
echo -e "🚀 ${YELLOW}Per riavviare i servizi:${NC} ./start_rasa.sh"