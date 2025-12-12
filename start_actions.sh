#!/bin/bash
#cd /opt/chatbot-italiano
source rasa-env/bin/activate
echo "Avviando action server..."
rasa run actions
