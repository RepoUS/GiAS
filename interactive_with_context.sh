#!/bin/bash

# Colori
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

RASA_DIR="/opt/GiAs"
cd "$RASA_DIR" || exit 1

# Parametri utente
ASL_ID="${ASL_ID:-202}"
USER_ID="${USER_ID:-6448}"
CODICE_FISCALE="${CODICE_FISCALE:-ZZIBRD65R11A783K}"
ASL_NAME="${ASL_NAME:-BENEVENTO}"

echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${CYAN}           🎓 RASA INTERACTIVE CON CONTESTO${NC}"
echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}\n"

echo -e "${CYAN}👤 Parametri utente che verranno settati:${NC}"
echo -e "   ASL ID: ${GREEN}$ASL_ID${NC}"
echo -e "   ASL Name: ${GREEN}$ASL_NAME${NC}"
echo -e "   User ID: ${GREEN}$USER_ID${NC}"
echo -e "   Codice Fiscale: ${GREEN}$CODICE_FISCALE${NC}\n"

# Attiva ambiente virtuale
echo -e "${YELLOW}🐍 Attivazione ambiente virtuale...${NC}"
source rasa-env/bin/activate || {
    echo -e "${RED}❌ Errore nell'attivazione dell'ambiente virtuale${NC}"
    exit 1
}

# Trova modello più recente
LATEST_MODEL=$(ls -t "$RASA_DIR/models/"*.tar.gz 2>/dev/null | head -1)

if [ -z "$LATEST_MODEL" ]; then
    echo -e "${RED}❌ ERRORE: Nessun modello trovato${NC}"
    exit 1
fi

MODEL_NAME=$(basename "$LATEST_MODEL")
echo -e "${GREEN}✅ Modello: $MODEL_NAME${NC}\n"

echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}🚀 Istruzioni:${NC}"
echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}\n"
echo -e "${YELLOW}All'avvio di rasa interactive, COPIA E INCOLLA questi comandi:${NC}\n"
echo -e "${GREEN}/set_slot{\"asl\":\"$ASL_NAME\"}${NC}"
echo -e "${GREEN}/set_slot{\"asl_id\":\"$ASL_ID\"}${NC}"
echo -e "${GREEN}/set_slot{\"user_id\":\"$USER_ID\"}${NC}"
echo -e "${GREEN}/set_slot{\"codice_fiscale\":\"$CODICE_FISCALE\"}${NC}\n"
echo -e "${CYAN}Dopo aver settato gli slot, puoi fare le tue domande.${NC}"
echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}\n"

read -p "Premi INVIO per avviare rasa interactive..."

# Avvia interactive
rasa interactive --model "$LATEST_MODEL" --endpoints data/endpoints.yml --skip-visualization
