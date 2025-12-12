#!/bin/bash

# Colori
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

# Parametri utente (valori di default o da variabili ambiente)
ASL_ID="${ASL_ID:-202}"
USER_ID="${USER_ID:-6448}"
CODICE_FISCALE="${CODICE_FISCALE:-ZZIBRD65R11A783K}"
ASL_NAME="${ASL_NAME:-BENEVENTO}"

RASA_URL="${RASA_URL:-http://localhost:5005}"

echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${CYAN}           🧪 TEST RASA CON METADATA${NC}"
echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}\n"

echo -e "${CYAN}👤 Parametri utente:${NC}"
echo -e "   ASL ID: ${GREEN}$ASL_ID${NC}"
echo -e "   ASL Name: ${GREEN}$ASL_NAME${NC}"
echo -e "   User ID: ${GREEN}$USER_ID${NC}"
echo -e "   Codice Fiscale: ${GREEN}$CODICE_FISCALE${NC}\n"

# Verifica che Rasa sia attivo
echo -e "${YELLOW}🔍 Verifica che Rasa sia attivo...${NC}"
if ! curl -s -f "$RASA_URL" > /dev/null 2>&1; then
    echo -e "${RED}❌ ERRORE: Rasa non risponde su $RASA_URL${NC}"
    echo -e "${YELLOW}💡 Avvia Rasa con: ./start_rasa.sh${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Rasa attivo${NC}\n"

# Funzione per inviare messaggio
send_message() {
    local message="$1"
    local sender="${2:-test_user}"

    echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${YELLOW}👤 Tu:${NC} $message"
    echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}\n"

    # Costruisci payload JSON
    local payload=$(cat <<EOF
{
  "sender": "$sender",
  "message": "$message",
  "metadata": {
    "asl": "$ASL_NAME",
    "asl_id": "$ASL_ID",
    "user_id": "$USER_ID",
    "codice_fiscale": "$CODICE_FISCALE"
  }
}
EOF
)

    echo -e "${YELLOW}📤 Invio richiesta...${NC}\n"

    # Invia a Rasa
    response=$(curl -s -X POST "$RASA_URL/webhooks/rest/webhook" \
        -H "Content-Type: application/json" \
        -d "$payload")

    # Parse e mostra risposta
    if [ -n "$response" ] && [ "$response" != "[]" ]; then
        echo -e "${GREEN}🤖 Bot:${NC}"
        echo "$response" | python3 -c "
import sys
import json
try:
    data = json.load(sys.stdin)
    for item in data:
        if 'text' in item:
            print(item['text'])
            print()
except:
    print('Errore nel parsing della risposta')
"
    else
        echo -e "${YELLOW}⚠️  Nessuna risposta dal bot${NC}"
    fi

    echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}\n"
}

# Menu interattivo
while true; do
    echo -e "${YELLOW}Inserisci un messaggio (o 'quit' per uscire):${NC}"
    read -p "> " message

    if [ -z "$message" ]; then
        continue
    fi

    if [ "$message" = "quit" ] || [ "$message" = "exit" ] || [ "$message" = "q" ]; then
        echo -e "${GREEN}👋 Arrivederci!${NC}"
        exit 0
    fi

    send_message "$message"
done
