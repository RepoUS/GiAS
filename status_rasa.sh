#!/bin/bash

# Colori
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

RASA_DIR="/opt/GiAs"
PIDS_DIR="$RASA_DIR/pids"

echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${CYAN}           📊 STATO SISTEMA RASA GIAS${NC}"
echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}\n"

# 1. SERVIZI
echo -e "${BLUE}🔧 SERVIZI${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

check_service() {
    local port=$1
    local name=$2
    local pid_file="$3"

    if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1; then
        local pid=$(lsof -ti :$port)
        local cpu=$(ps -p $pid -o %cpu= 2>/dev/null | xargs)
        local mem=$(ps -p $pid -o %mem= 2>/dev/null | xargs)
        local rss=$(ps -p $pid -o rss= 2>/dev/null | awk '{printf "%.1f MB", $1/1024}')
        local uptime=$(ps -p $pid -o etime= 2>/dev/null | xargs)

        echo -e "${GREEN}✅ $name${NC}"
        echo -e "   └─ Porta: $port | PID: $pid | CPU: ${cpu}% | RAM: ${mem}% ($rss) | Uptime: $uptime"

        if [ -f "$pid_file" ]; then
            local saved_pid=$(cat "$pid_file")
            if [ "$pid" != "$saved_pid" ]; then
                echo -e "   ${YELLOW}⚠️  PID salvato ($saved_pid) differisce dal PID reale ($pid)${NC}"
            fi
        fi
        return 0
    else
        echo -e "${RED}❌ $name${NC}"
        echo -e "   └─ Porta: $port | Stato: OFFLINE"
        return 1
    fi
}

check_service 5055 "Action Server  " "$PIDS_DIR/action-server.pid"
action_status=$?
check_service 5005 "Main Server    " "$PIDS_DIR/main-server.pid"
main_status=$?

# 2. ENDPOINTS HEALTH
echo -e "\n${BLUE}🏥 HEALTH CHECK${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

if [ $action_status -eq 0 ]; then
    if timeout 2 curl -s -f http://localhost:5055/health >/dev/null 2>&1; then
        echo -e "${GREEN}✅ Action Server Health${NC} → http://localhost:5055/health"
    else
        echo -e "${YELLOW}⚠️  Action Server Health${NC} → Nessuna risposta"
    fi
fi

if [ $main_status -eq 0 ]; then
    if timeout 2 curl -s -f http://localhost:5005/ >/dev/null 2>&1; then
        response=$(curl -s http://localhost:5005/status 2>/dev/null)
        if [ -n "$response" ]; then
            echo -e "${GREEN}✅ Main Server Status${NC} → http://localhost:5005/status"
            echo "$response" | python3 -m json.tool 2>/dev/null | sed 's/^/   /'
        else
            echo -e "${GREEN}✅ Main Server Reachable${NC} → http://localhost:5005/"
        fi
    else
        echo -e "${YELLOW}⚠️  Main Server${NC} → Nessuna risposta"
    fi
fi

# 3. MODELLI
echo -e "\n${BLUE}📦 MODELLI${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

if [ -d "$RASA_DIR/models" ]; then
    model_count=$(ls -1 "$RASA_DIR/models/"*.tar.gz 2>/dev/null | wc -l)
    echo -e "Totale modelli: ${CYAN}$model_count${NC}"

    if [ $model_count -gt 0 ]; then
        latest_model=$(ls -t "$RASA_DIR/models/"*.tar.gz 2>/dev/null | head -1)
        model_name=$(basename "$latest_model")
        model_size=$(du -h "$latest_model" | cut -f1)
        model_date=$(stat -c %y "$latest_model" 2>/dev/null | cut -d'.' -f1)

        echo -e "\n${GREEN}📌 Modello attivo:${NC}"
        echo -e "   Nome: $model_name"
        echo -e "   Dimensione: $model_size"
        echo -e "   Data: $model_date"

        if [ $model_count -gt 1 ]; then
            echo -e "\n${YELLOW}📋 Modelli precedenti:${NC}"
            ls -lt "$RASA_DIR/models/"*.tar.gz 2>/dev/null | tail -n +2 | head -3 | while read -r line; do
                size=$(echo "$line" | awk '{print $5}' | numfmt --to=iec)
                name=$(basename "$(echo "$line" | awk '{print $NF}')")
                date=$(echo "$line" | awk '{print $6, $7, $8}')
                echo -e "   • $name ($size) - $date"
            done
        fi
    fi
else
    echo -e "${RED}❌ Directory models/ non trovata${NC}"
fi

# 4. DATABASE TRACKER
echo -e "\n${BLUE}💾 TRACKER STORE${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

if [ -f "$RASA_DIR/rasa.db" ]; then
    db_size=$(du -h "$RASA_DIR/rasa.db" | cut -f1)
    echo -e "${GREEN}✅ SQLite Database${NC}"
    echo -e "   Percorso: $RASA_DIR/rasa.db"
    echo -e "   Dimensione: $db_size"

    if command -v sqlite3 >/dev/null 2>&1; then
        conversations=$(sqlite3 "$RASA_DIR/rasa.db" "SELECT COUNT(DISTINCT sender_id) FROM events;" 2>/dev/null)
        events=$(sqlite3 "$RASA_DIR/rasa.db" "SELECT COUNT(*) FROM events;" 2>/dev/null)
        if [ -n "$conversations" ]; then
            echo -e "   Conversazioni: $conversations"
            echo -e "   Eventi totali: $events"
        fi
    fi
else
    echo -e "${YELLOW}⚠️  Database non trovato${NC} (tracking in memoria)"
fi

# 5. LOGS
echo -e "\n${BLUE}📝 LOGS${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

check_log() {
    local log_file=$1
    local name=$2

    if [ -f "$log_file" ]; then
        size=$(du -h "$log_file" | cut -f1)
        lines=$(wc -l < "$log_file")
        errors=$(grep -c "ERROR" "$log_file" 2>/dev/null || echo 0)
        warnings=$(grep -c "WARNING" "$log_file" 2>/dev/null || echo 0)

        echo -e "${GREEN}✅ $name${NC}"
        echo -e "   Dimensione: $size | Righe: $lines | Errori: $errors | Warning: $warnings"

        if [ $errors -gt 0 ]; then
            echo -e "   ${RED}Ultimi errori:${NC}"
            grep "ERROR" "$log_file" | tail -2 | sed 's/^/   │ /'
        fi
    else
        echo -e "${YELLOW}⚠️  $name${NC} → File non trovato"
    fi
}

check_log "$RASA_DIR/logs/action-server.log" "Action Server Log"
check_log "$RASA_DIR/logs/main-server.log" "Main Server Log  "

# 6. CONFIGURAZIONE
echo -e "\n${BLUE}⚙️  CONFIGURAZIONE${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

if [ -f "$RASA_DIR/data/endpoints.yml" ]; then
    echo -e "${GREEN}✅ endpoints.yml${NC}"
    if grep -q "type: sql" "$RASA_DIR/data/endpoints.yml" 2>/dev/null; then
        echo -e "   Tracker: ${GREEN}SQL/SQLite${NC}"
    elif grep -q "type: redis" "$RASA_DIR/data/endpoints.yml" 2>/dev/null; then
        echo -e "   Tracker: ${CYAN}Redis${NC}"
    else
        echo -e "   Tracker: ${YELLOW}In-Memory${NC}"
    fi
fi

if [ -f "$RASA_DIR/config.yml" ]; then
    echo -e "${GREEN}✅ config.yml${NC}"
    language=$(grep "^language:" "$RASA_DIR/config.yml" | awk '{print $2}')
    echo -e "   Lingua: $language"
fi

# 7. DATASET
echo -e "\n${BLUE}📊 DATASET${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

if [ -d "$RASA_DIR/dataset" ]; then
    dataset_count=$(ls -1 "$RASA_DIR/dataset/"*.csv 2>/dev/null | wc -l)
    total_size=$(du -sh "$RASA_DIR/dataset" 2>/dev/null | cut -f1)

    echo -e "File CSV: ${CYAN}$dataset_count${NC}"
    echo -e "Dimensione totale: $total_size"

    echo -e "\n${CYAN}File principali:${NC}"
    for csv in "$RASA_DIR/dataset/"*.csv; do
        if [ -f "$csv" ]; then
            name=$(basename "$csv")
            size=$(du -h "$csv" | cut -f1)
            lines=$(($(wc -l < "$csv") - 1))
            echo -e "   • $name: $size ($lines record)"
        fi
    done | head -5
fi

# 8. AMBIENTE VIRTUALE
echo -e "\n${BLUE}🐍 AMBIENTE PYTHON${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

if [ -d "$RASA_DIR/rasa-env" ]; then
    echo -e "${GREEN}✅ Virtual Environment${NC}"
    if [ -f "$RASA_DIR/rasa-env/bin/python" ]; then
        python_version=$("$RASA_DIR/rasa-env/bin/python" --version 2>&1)
        rasa_version=$("$RASA_DIR/rasa-env/bin/rasa" --version 2>&1 | head -1)
        echo -e "   Python: $python_version"
        echo -e "   Rasa: $rasa_version"
    fi
else
    echo -e "${RED}❌ Virtual Environment non trovato${NC}"
fi

# 9. RIEPILOGO STATO
echo -e "\n${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${CYAN}           📊 RIEPILOGO${NC}"
echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}\n"

if [ $action_status -eq 0 ] && [ $main_status -eq 0 ]; then
    echo -e "${GREEN}✅ Sistema OPERATIVO${NC}"
    echo -e "\n${CYAN}Endpoint test:${NC}"
    echo -e 'curl -X POST http://localhost:5005/webhooks/rest/webhook -H "Content-Type: application/json" -d '"'"'{"sender": "test", "message": "ciao"}'"'"
elif [ $action_status -eq 0 ] || [ $main_status -eq 0 ]; then
    echo -e "${YELLOW}⚠️  Sistema PARZIALMENTE OPERATIVO${NC}"
    echo -e "   Alcuni servizi non sono attivi"
else
    echo -e "${RED}❌ Sistema NON OPERATIVO${NC}"
    echo -e "   Avvia con: ${CYAN}./start_rasa.sh${NC}"
fi

echo ""
