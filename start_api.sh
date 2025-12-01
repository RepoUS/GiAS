#!/bin/bash
cd /opt/chatbot-italiano
source rasa-env/bin/activate

echo "Avviando Rasa API server..."
rasa run --enable-api --cors "*" --port 5005 --host 0.0.0.0