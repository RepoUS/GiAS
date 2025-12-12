# CLAUDE.md - Istruzioni per Claude Code

## 🎯 Contesto del Progetto

Questo è un **chatbot Rasa specializzato in piani di monitoraggio veterinario italiano**. Il sistema fornisce assistenza conversazionale per analisi di piani di controllo veterinari, gestendo dataset di grandi dimensioni con performance ottimizzate.

### 📊 Dataset Principali
- **dataset/piani_monitoraggio.csv**: 736 piani veterinari ufficiali
- **dataset/Master list rev 11_filtered.csv**: 538 attività controllabili
- **dataset/vw_2025_eseguiti_filtered.csv**: 61,247 controlli eseguiti nel 2025
- **dataset/vw_diff_programmmati_eseguiti.csv**: 3,002 record programmati vs eseguiti per struttura
- **dataset/osa_mai_controllati_con_linea_852-3_filtered.csv**: 154,406 stabilimenti mai controllati
- **dataset/OCSE_ISP_SEMP_2025_filtered_v2.csv**: 101,343 controlli con non conformità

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

# Verifica stato sistema
./status_rasa.sh

# Training nuovo modello
source rasa-env/bin/activate && rasa train
```

### Testing e Debug
```bash
# Test con metadata (RACCOMANDATO per test completi)
./test_with_metadata.sh
# oppure con parametri custom:
ASL_ID=203 ASL_NAME="CASERTA" ./test_with_metadata.sh

# Shell interattiva (senza metadata)
./shell_rasa.sh

# Interactive training (senza metadata)
./interactive_train.sh

# Test API REST diretto
curl -X POST http://localhost:5005/webhooks/rest/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "sender": "test",
    "message": "chi dovrei controllare per primo?",
    "metadata": {
      "asl": "BENEVENTO",
      "asl_id": "202",
      "user_id": "6448",
      "codice_fiscale": "ZZIBRD65R11A783K"
    }
  }'
```

**⚠️ IMPORTANTE - Metadata e Modalità Shell:**
- `rasa shell` e `rasa interactive` **NON supportano metadata** via CLI
- Gli slot `asl_id`, `user_id`, etc. rimarranno vuoti in queste modalità
- Per testare funzionalità che richiedono metadata, usa **`./test_with_metadata.sh`** o l'API REST diretta
- Le variabili di ambiente negli script shell sono solo per riferimento visivo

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

### 4. Priorità Controlli - Piani in Ritardo (NUOVO)
- **Comando**: "quale stabilimento dovrei controllare per primo?"
- **Funzione**: Identifica stabilimenti prioritari basandosi su:
  - Piani in ritardo per la struttura utente (programmati > eseguiti)
  - Correlazione statistica piano → attività (da controlli 2025)
  - Stabilimenti mai controllati per quelle attività
- **Action**: `action_priority_establishment`
- **Dataset**: `vw_diff_programmmati_eseguiti.csv`, `vw_2025_eseguiti_filtered.csv`, `osa_mai_controllati_con_linea_852-3_filtered.csv`

### 5. Priorità Controlli - Rischio Storico
- **Comando**: "chi dovrei controllare per primo?"
- **Funzione**: Suggerisce controlli prioritari basandosi su:
  - Stabilimenti mai controllati nella ASL utente
  - Punteggio rischio attività (da non conformità storiche nazionali)
- **Action**: `action_risk_based_priority`
- **Dataset**: `osa_mai_controllati_con_linea_852-3_filtered.csv`, `OCSE_ISP_SEMP_2025_filtered_v2.csv`

### 6. Suggerimenti Controlli Base
- **Comando**: "chi dovrei controllare?"
- **Funzione**: Lista base stabilimenti mai controllati per ASL
- **Action**: `action_suggest_controls`

### 7. Descrizione Piano
- **Comando**: "di cosa tratta il piano A11_F?"
- **Funzione**: Mostra descrizione completa di un piano specifico
- **Action**: `action_piano_description`
- **Dataset**: `piani_monitoraggio.csv` (campi: descrizione, descrizione-2, alias, alias_indicatore)

### 8. Ricerca Piani per Argomento
- **Comando**: "quali piani riguardano allevamenti?"
- **Funzione**: Ricerca semantica piani per keyword/topic
- **Action**: `action_search_piani`
- **Dataset**: `piani_monitoraggio.csv` (ricerca su descrizione e descrizione-2)

### 9. Sistema Help
- **Comando**: "che domande posso fare", "aiuto"
- **Funzione**: Guida completa all'uso del sistema
- **Action**: `action_help` (utter_help)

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

Prima di fare qualsiasi alterazione:

- [ ] Ambiente virtuale attivato (`source rasa-env/bin/activate`)
- [ ] Backup dataset critici se modifiche importanti
- [ ] Servizi attivi e funzionanti
- [ ] Test endpoint base funzionante
- [ ] Log files accessibili per debugging
- [ ] Attendere ~40s dopo avvio per caricamento completo modello

## 🎯 Intent Principali Supportati

### Intent Base
- **greet**: Saluti ("ciao", "buongiorno")
- **goodbye**: Commiati ("arrivederci", "ciao")
- **ask_help**: Richieste aiuto ("che domande posso fare", "aiuto")
- **bot_challenge**: Domande sul bot ("sei un robot?")

### Intent Piani di Monitoraggio
- **ask_piano_attivita**: Richieste attività ("attività piano A1")
- **ask_piano_stabilimenti**: Richieste stabilimenti ("stabilimenti piano A32")
- **ask_piano_generic**: Richieste generiche ("info piano A1")
- **ask_piano_description**: Descrizione piano ("di cosa tratta il piano A11_F?")
- **search_piani_by_topic**: Ricerca piani per argomento ("quali piani riguardano allevamenti?")
- **choose_semantica/statistica**: Scelta tipo analisi

### Intent Priorità Controlli (NUOVO)
- **ask_priority_establishment**: Stabilimenti prioritari da programmazione ("quale stabilimento dovrei controllare per primo?")
- **ask_risk_based_priority**: Stabilimenti prioritari da rischio ("chi dovrei controllare per primo?")
- **ask_suggest_controls**: Suggerimenti controlli base ("chi dovrei controllare?")

## 🔄 Stato Attuale Sistema

### ✅ Operativo
- Tutti i servizi funzionanti (main-server:5005, action-server:5055)
- Modello aggiornato: `nlu-20251208-141249-quiet-ride.tar.gz`
- Help system completamente funzionale e aggiornato
- Performance ottimizzate <2s risposta media
- Sistema priorità controlli integrato e funzionante
- Librerie ML installate: pandas 2.3.3, numpy 1.23.5, scikit-learn 1.1.3, scipy 1.10.1, matplotlib 3.5.3, joblib 1.5.2

### 📊 Metriche
- **Dataset**: 736 piani, 538 attività, 61k+ controlli, 154k+ stabilimenti mai controllati, 3k+ record programmazione
- **Response Time**: <2 secondi (ottimizzato da 30s+)
- **Success Rate**: 95.2%
- **Memory**: ~2.1GB stabile
- **Startup Time**: ~40s per caricamento completo modello
- **Actions Implementate**: 19 (incluse funzionalità descrizione e ricerca piani)
- **Documentazione**: Manuale trainer disponibile in `docs/MANUALE_TRAINER_INTENT_MAPPING.md`

---

**Note**: Questo è un sistema di produzione ottimizzato per il dominio veterinario italiano. Mantenere sempre backup e testare modifiche in ambiente controllato.