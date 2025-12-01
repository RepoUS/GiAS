# CLAUDE.md - Istruzioni per Claude Code

## 🎯 Contesto del Progetto

Questo è un **chatbot Rasa specializzato in piani di monitoraggio veterinario italiano**. Il sistema fornisce assistenza conversazionale per analisi di piani di controllo veterinari, gestendo dataset di grandi dimensioni con performance ottimizzate.

### 📊 Dataset Principali
- **piani_monitoraggio.csv**: 736 piani veterinari ufficiali
- **Master list rev 11_filtered.csv**: 538 attività controllabili
- **vw_2025_eseguiti_filtered.csv**: 61,247 controlli eseguiti nel 2025

### 🏗️ Architettura Sistema
- **Rasa Core**: Gestione dialogo e conversazione
- **Rasa NLU**: Comprensione linguaggio naturale italiano
- **Action Server**: Logica business customizzata (porta 5055)
- **Main Server**: API REST endpoints (porta 5005)

## 🔧 Comandi Essenziali

### Python Virtual Environment
- **Prima di eseguire qualsiasi comando Python/Rasa, attiva sempre l'ambiente virtuale:**
```bash
source rasa-env/bin/activate
```

### Gestione Servizi
```bash
# Avvio completo sistema
./start_rasa.sh

# Stop tutti i servizi
./stop_rasa.sh

# Training nuovo modello
source rasa-env/bin/activate && rasa train

# Verifica stato servizi
curl http://localhost:5005/webhooks/rest/webhook
curl http://localhost:5055/health
```

### File di Log
```bash
# Main server logs
tail -f logs/main-server.log

# Action server logs
tail -f logs/action-server.log
```

## 📁 Struttura Progetto

### Directory Principali
- **`/actions/`**: Logica custom del chatbot (actions.py)
- **`/data/`**: Configurazione Rasa (nlu.yml, stories.yml, rules.yml, domain.yml)
- **`/dataset/`**: Dataset veterinari CSV
- **`/models/`**: Modelli Rasa allenati
- **`/logs/`**: File di log sistema
- **`/docs/`**: Documentazione avanzata

### File Chiave
- **`actions/actions.py`**: Logica principale del chatbot
- **`data/nlu.yml`**: Training data per riconoscimento intenti
- **`data/domain.yml`**: Definizione dominio (intenti, entità, risposte)
- **`data/stories.yml`**: Flussi conversazionali
- **`data/rules.yml`**: Regole conversazione
- **`config.yml`**: Configurazione pipeline NLU

## 🎯 Funzionalità Principali

### 1. Analisi Semantica
- **Comando**: "attività del piano A1"
- **Funzione**: Trova attività controllabili tramite matching semantico
- **Action**: `action_piano_attivita`

### 2. Analisi Statistica
- **Comando**: "stabilimenti del piano A32"
- **Funzione**: Mostra controlli effettivamente eseguiti nel 2025
- **Action**: `action_piano_attivita`

### 3. Disambiguazione Intelligente
- **Comando**: "info piano A1"
- **Funzione**: Menu scelta tra analisi semantica/statistica
- **Actions**: `action_piano_generic` → `action_choose_semantica/statistica`

### 4. Sistema Help
- **Comando**: "che domande posso fare", "aiuto"
- **Funzione**: Guida completa all'uso del sistema
- **Action**: `action_help`

## 🔄 Workflow Sviluppo

### Modifica Configurazione
1. Modifica file in `/data/` (fonte principale)
2. Sincronizza con root se necessario: `cp data/domain.yml .`
3. Riallena modello: `source rasa-env/bin/activate && rasa train`
4. Riavvia servizi: `./stop_rasa.sh && ./start_rasa.sh`

### Debugging
```bash
# Test specifico intent
echo "test message" | source rasa-env/bin/activate && rasa shell nlu

# Debug conversazione
source rasa-env/bin/activate && rasa shell --debug

# Validazione dati
source rasa-env/bin/activate && rasa data validate
```

### Test API
```bash
# Test help system
curl -X POST http://localhost:5005/webhooks/rest/webhook \
  -H "Content-Type: application/json" \
  -d '{"sender": "test", "message": "che domande posso fare"}'

# Test analisi semantica
curl -X POST http://localhost:5005/webhooks/rest/webhook \
  -H "Content-Type: application/json" \
  -d '{"sender": "test", "message": "attività del piano A1"}'
```

## ⚠️ Regole Importanti

### Performance
- Il sistema gestisce dataset grandi: evitare modifiche che possano impattare performance
- Timeout configurati per 2 minuti massimo per training
- Sampling intelligente per dataset >3000 record

### Configurazione
- **NON** modificare mai direttamente file nella root - usa sempre `/data/`
- **SEMPRE** attivare `rasa-env` prima di comandi Python/Rasa
- **SEMPRE** verificare che i servizi siano attivi prima di testare

### Modifiche Sicure
1. ✅ Aggiungere nuovi intent in `data/nlu.yml`
2. ✅ Aggiungere storie in `data/stories.yml`
3. ✅ Modificare risposte in `data/domain.yml`
4. ✅ Aggiungere actions in `actions/actions.py`
5. ❌ NON modificare logica core dataset senza backup

## 🚨 Troubleshooting

### Server Non Risponde
```bash
./stop_rasa.sh && ./start_rasa.sh
```

### Modello Non Aggiornato
```bash
# Verifica modello più recente
ls -la models/ | tail -1

# Riallena se necessario
source rasa-env/bin/activate && rasa train
```

### Errori Memory
```bash
# Limita memoria per training
export CUDA_VISIBLE_DEVICES=""
ulimit -m 4194304
```

### Port già in uso
```bash
# Verifica processi
lsof -i :5005
lsof -i :5055

# Kill specifico processo
kill -9 [PID]
```

## 📋 Checklist Pre-Modifica

Antes de fazer qualquer alteração:

- [ ] Ambiente virtuale attivato (`source rasa-env/bin/activate`)
- [ ] Backup dataset critici se modifiche importanti
- [ ] Servizi attivi e funzionanti
- [ ] Test endpoint base funzionante
- [ ] Log files accessibili per debugging

## 🎯 Intent Principali Supportati

- **greet**: Saluti ("ciao", "buongiorno")
- **goodbye**: Commiati ("arrivederci", "ciao")
- **ask_help**: Richieste aiuto ("che domande posso fare", "aiuto")
- **ask_piano_attivita**: Richieste attività ("attività piano A1")
- **ask_piano_stabilimenti**: Richieste stabilimenti ("stabilimenti piano A32")
- **ask_piano_generic**: Richieste generiche ("info piano A1")
- **choose_semantica/statistica**: Scelta tipo analisi
- **bot_challenge**: Domande sul bot ("sei un robot?")

## 🔄 Stato Attuale Sistema

### ✅ Operativo
- Tutti i servizi funzionanti (main-server:5005, action-server:5055)
- Modello aggiornato: `20251201-123545-boxy-cabana.tar.gz`
- Help system completamente funzionale
- Performance ottimizzate <2s risposta media

### 📊 Metriche
- **Dataset**: 736 piani, 538 attività, 61k+ controlli
- **Response Time**: <2 secondi (ottimizzato da 30s+)
- **Success Rate**: 95.2%
- **Memory**: ~2.1GB stabile

---

**Note**: Questo è un sistema di produzione ottimizzato per il dominio veterinario italiano. Mantenere sempre backup e testare modifiche in ambiente controllato.