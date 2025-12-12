# 🚀 Guida al Deploy di Rasa GiAs su Nuovo Server

## 📋 Indice

1. [Preparazione sul Server Sorgente](#preparazione-sul-server-sorgente)
2. [Trasferimento Files](#trasferimento-files)
3. [Installazione sul Server Destinazione](#installazione-sul-server-destinazione)
4. [Configurazione Ambiente](#configurazione-ambiente)
5. [Verifica e Test](#verifica-e-test)
6. [Troubleshooting](#troubleshooting)

---

## 📦 Preparazione sul Server Sorgente

### Opzione 1: Backup Completo (Raccomandato)

```bash
cd /opt/GiAs

# Crea archivio completo includendo tutto tranne ambiente virtuale
tar -czf rasa-gias-full-$(date +%Y%m%d).tar.gz \
  --exclude='rasa-env' \
  --exclude='__pycache__' \
  --exclude='*.pyc' \
  --exclude='.git' \
  --exclude='logs/*.log' \
  --exclude='pids/*.pid' \
  .

# Verifica dimensione archivio
ls -lh rasa-gias-full-*.tar.gz
```

### Opzione 2: Backup Essenziale (Senza Modelli)

```bash
cd /opt/GiAs

# Crea archivio senza modelli pre-allenati (più leggero)
tar -czf rasa-gias-config-$(date +%Y%m%d).tar.gz \
  --exclude='rasa-env' \
  --exclude='models/*.tar.gz' \
  --exclude='__pycache__' \
  --exclude='*.pyc' \
  --exclude='.git' \
  --exclude='logs/*.log' \
  --exclude='pids/*.pid' \
  actions/ \
  data/ \
  dataset/ \
  config.yml \
  domain.yml \
  endpoints.yml \
  credentials.yml \
  requirements.txt \
  CLAUDE.md \
  rasa_deploy.md \
  requisiti-crossprj.md \
  start_rasa.sh \
  stop_rasa.sh \
  start_actions.sh \
  start_api.sh

# Verifica contenuto
tar -tzf rasa-gias-config-*.tar.gz | head -20
```

### Opzione 3: Backup Solo Configurazione

Se i dataset sono già disponibili sul server destinazione:

```bash
cd /opt/GiAs

tar -czf rasa-gias-minimal-$(date +%Y%m%d).tar.gz \
  --exclude='rasa-env' \
  --exclude='dataset' \
  --exclude='models' \
  --exclude='__pycache__' \
  --exclude='*.pyc' \
  --exclude='.git' \
  --exclude='logs' \
  --exclude='pids' \
  actions/ \
  data/ \
  config.yml \
  domain.yml \
  endpoints.yml \
  requirements.txt \
  *.sh
```

---

## 🌐 Trasferimento Files

### Metodo 1: SCP (Simple Copy)

```bash
# Trasferimento semplice
scp rasa-gias-full-$(date +%Y%m%d).tar.gz user@destination-server:/tmp/

# Con porta SSH custom
scp -P 2222 rasa-gias-full-*.tar.gz user@destination-server:/tmp/

# Con compressione aggiuntiva
scp -C rasa-gias-full-*.tar.gz user@destination-server:/tmp/
```

### Metodo 2: rsync (Raccomandato per trasferimenti grandi)

```bash
# Trasferimento con progress bar
rsync -avz --progress rasa-gias-full-*.tar.gz user@destination-server:/tmp/

# Con ripresa automatica in caso di interruzione
rsync -avz --partial --progress rasa-gias-full-*.tar.gz user@destination-server:/tmp/

# Trasferimento diretto della directory (senza archivio)
rsync -avz --progress \
  --exclude='rasa-env/' \
  --exclude='__pycache__/' \
  --exclude='*.pyc' \
  --exclude='.git/' \
  --exclude='logs/' \
  --exclude='pids/' \
  /opt/GiAs/ user@destination-server:/opt/GiAs-new/
```

### Metodo 3: Via Repository Git (Se usato)

```bash
# Sul server sorgente
cd /opt/GiAs
git add .
git commit -m "Deploy configuration"
git push origin main

# Sul server destinazione
git clone https://your-repo.git /opt/GiAs
cd /opt/GiAs
git checkout main
```

---

## 🛠️ Installazione sul Server Destinazione

### Step 1: Connessione e Preparazione

```bash
# Connetti al server destinazione
ssh user@destination-server

# Verifica prerequisiti
python3 --version  # Deve essere 3.8, 3.9 o 3.10
pip3 --version
which python3

# Verifica spazio disco disponibile (serve ~5GB)
df -h /opt
```

### Step 2: Estrazione Files

```bash
# Crea directory progetto
sudo mkdir -p /opt/GiAs
sudo chown -R $USER:$USER /opt/GiAs

# Sposta e estrai archivio
cd /opt/GiAs
tar -xzf /tmp/rasa-gias-full-*.tar.gz

# Oppure se hai trasferito in directory diversa
tar -xzf /tmp/rasa-gias-full-*.tar.gz -C /opt/GiAs

# Verifica struttura estratta
ls -la
```

### Step 3: Verifica Struttura Directory

La struttura dovrebbe essere:

```
/opt/GiAs/
├── actions/
│   └── actions.py
├── data/
│   ├── domain.yml
│   ├── nlu.yml
│   ├── rules.yml
│   └── stories.yml
├── dataset/
│   ├── piani_monitoraggio.csv
│   ├── Master list rev 11_filtered.csv
│   ├── vw_2025_eseguiti_filtered.csv
│   └── osa_mai_controllati_con_linea_852-3_filtered.csv
├── models/          (può essere vuoto)
├── logs/            (crea se non esiste)
├── pids/            (crea se non esiste)
├── config.yml
├── domain.yml
├── endpoints.yml
├── credentials.yml
├── requirements.txt
├── CLAUDE.md
├── start_rasa.sh
├── stop_rasa.sh
└── *.sh scripts
```

---

## ⚙️ Configurazione Ambiente

### Step 1: Crea Ambiente Virtuale Python

```bash
cd /opt/GiAs

# Crea ambiente virtuale
python3 -m venv rasa-env

# Se python3 -m venv non funziona, installa venv
# sudo apt-get install python3-venv  # Ubuntu/Debian
# sudo yum install python3-venv      # CentOS/RHEL

# Attiva ambiente
source rasa-env/bin/activate

# Verifica attivazione (dovresti vedere (rasa-env) nel prompt)
which python
```

### Step 2: Installa Dipendenze Python

```bash
# Assicurati che l'ambiente sia attivo
source rasa-env/bin/activate

# Aggiorna pip
pip install --upgrade pip setuptools wheel

# Installa dipendenze dal requirements.txt
pip install -r requirements.txt

# Tempo stimato: 5-10 minuti
# Se ci sono errori, vedi sezione Troubleshooting
```

### Step 3: Verifica Installazione Dipendenze

```bash
# Verifica versioni installate
pip list | grep rasa
pip list | grep pandas
pip list | grep scikit-learn

# Dovrebbe mostrare:
# rasa==3.6.21
# rasa-sdk==3.6.2
# pandas==2.3.3
# numpy==1.23.5
# scikit-learn==1.1.3
# ...
```

### Step 4: Crea Directory Necessarie

```bash
cd /opt/GiAs

# Crea directory se non esistono
mkdir -p logs
mkdir -p pids
mkdir -p models

# Imposta permessi corretti
chmod 755 logs pids models
```

### Step 5: Rendi Eseguibili gli Script

```bash
cd /opt/GiAs

# Rendi eseguibili gli script bash
chmod +x start_rasa.sh
chmod +x stop_rasa.sh
chmod +x start_actions.sh
chmod +x start_api.sh

# Verifica permessi
ls -la *.sh
```

### Step 6: Verifica Dataset

```bash
cd /opt/GiAs/dataset

# Controlla presenza e dimensione dataset
ls -lh

# Output atteso:
# piani_monitoraggio.csv                          (~200KB, 736 righe)
# Master list rev 11_filtered.csv                 (~100KB, 538 righe)
# vw_2025_eseguiti_filtered.csv                   (~15MB, 61,247 righe)
# osa_mai_controllati_con_linea_852-3_filtered.csv (~50MB, 154,406 righe)

# Verifica che i file non siano corrotti
wc -l *.csv
```

### Step 7: Training del Modello

Se non hai trasferito i modelli pre-allenati:

```bash
cd /opt/GiAs
source rasa-env/bin/activate

# Valida configurazione prima del training
rasa data validate

# Training completo (tempo: ~2-5 minuti)
rasa train

# Verifica che il modello sia stato creato
ls -lh models/

# Dovresti vedere un file .tar.gz con timestamp
# es: 20251204-150000-adjective-noun.tar.gz
```

Se hai trasferito i modelli, verifica:

```bash
cd /opt/GiAs/models
ls -lh *.tar.gz

# Usa il modello più recente o rinomina quello desiderato
# Il sistema userà automaticamente il più recente
```

---

## 🔍 Verifica e Test

### Step 1: Verifica Porte Disponibili

```bash
# Verifica che le porte 5005 e 5055 siano libere
sudo lsof -i :5005
sudo lsof -i :5055

# Se occupate, identifica il processo
sudo netstat -tulpn | grep -E '5005|5055'

# Kill processo se necessario
# sudo kill -9 <PID>
```

### Step 2: Avvio Servizi

```bash
cd /opt/GiAs

# Avvia tutti i servizi
./start_rasa.sh

# Lo script dovrebbe mostrare:
# ✅ action-server avviato con successo (PID: XXXXX)
# ✅ Action server risponde correttamente
# ✅ main-server avviato con successo (PID: XXXXX)
# ✅ Main server risponde correttamente

# IMPORTANTE: Attendi ~40 secondi per il caricamento completo del modello
```

### Step 3: Verifica Servizi Attivi

```bash
# Verifica processi in esecuzione
ps aux | grep rasa

# Dovrebbero esserci 2 processi:
# 1. rasa run actions --port 5055
# 2. rasa run --enable-api --port 5005

# Verifica log
tail -f logs/action-server.log
tail -f logs/main-server.log

# Nei log dovresti vedere:
# - "✅ Datasets caricati: piani_df=730, attivita_df=538, controlli_df=61247, osa_df=154406"
# - "Registered function for 'action_suggest_controls'"
# - "Action endpoint is up and running on http://0.0.0.0:5055"
# - "Rasa server is up and running"
```

### Step 4: Test API Endpoints

```bash
# Test 1: Health check action server
curl http://localhost:5055/health

# Output atteso: {"status": "ok"}

# Test 2: Health check main server
curl http://localhost:5005/

# Output atteso: "Hello from Rasa: 3.6.21"

# Test 3: Test intent base (senza metadata)
curl -X POST http://localhost:5005/webhooks/rest/webhook \
  -H "Content-Type: application/json" \
  -d '{"sender": "test", "message": "ciao"}'

# Output atteso: [{"recipient_id":"test","text":"Ciao! Come va?"}]

# Test 4: Test help system
curl -X POST http://localhost:5005/webhooks/rest/webhook \
  -H "Content-Type: application/json" \
  -d '{"sender": "test", "message": "che domande posso fare"}'

# Output atteso: messaggio help con lista funzionalità

# Test 5: Test suggerimenti controlli (senza ASL)
curl -X POST http://localhost:5005/webhooks/rest/webhook \
  -H "Content-Type: application/json" \
  -d '{"sender": "test", "message": "chi dovrei controllare?"}'

# Output atteso: lista 5 stabilimenti da tutti i dataset

# Test 6: Test suggerimenti controlli (con ASL - funzionalità principale)
curl -X POST http://localhost:5005/webhooks/rest/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "sender": "test_asl",
    "message": "chi dovrei controllare per primo?",
    "metadata": {
      "asl": "NAPOLI 1 CENTRO",
      "user_id": "123",
      "username": "test.user"
    }
  }'

# Output atteso: lista 5 stabilimenti filtrati per ASL NAPOLI 1 CENTRO

# Test 7: Test piano attività
curl -X POST http://localhost:5005/webhooks/rest/webhook \
  -H "Content-Type: application/json" \
  -d '{"sender": "test", "message": "attività del piano A1"}'

# Output atteso: lista attività del piano A1
```

### Step 5: Test con Pretty Print

```bash
# Per output formattato (richiede python3)
curl -s -X POST http://localhost:5005/webhooks/rest/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "sender": "test",
    "message": "suggeriscimi dei controlli",
    "metadata": {"asl": "CASERTA", "user_id": "456"}
  }' | python3 -m json.tool

# Output atteso: JSON formattato con suggerimenti per ASL CASERTA
```

### Step 6: Verifica Logs in Real-Time

```bash
# In un terminale separato, monitora i log
cd /opt/GiAs

# Log action server (mostra context utente)
tail -f logs/action-server.log | grep -E "Context|Filtering|ERROR"

# Log main server (mostra richieste)
tail -f logs/main-server.log | grep -E "INFO|ERROR|WARNING"

# Esegui test API in un altro terminale e osserva i log
```

---

## 🐛 Troubleshooting

### Problema 1: Errore durante `pip install -r requirements.txt`

**Sintomo**: Errori di compilazione o dipendenze mancanti

**Soluzioni**:

```bash
# Installa build dependencies (Ubuntu/Debian)
sudo apt-get update
sudo apt-get install -y \
  python3-dev \
  build-essential \
  libssl-dev \
  libffi-dev \
  python3-pip

# Per CentOS/RHEL
sudo yum groupinstall -y "Development Tools"
sudo yum install -y python3-devel openssl-devel

# Poi riprova installazione
source rasa-env/bin/activate
pip install -r requirements.txt
```

### Problema 2: Porta 5005 o 5055 già in uso

**Sintomo**: `Address already in use`

**Soluzione**:

```bash
# Identifica processo che usa la porta
sudo lsof -i :5005
sudo lsof -i :5055

# Kill processo specifico
sudo kill -9 <PID>

# Oppure usa lo script di stop
./stop_rasa.sh

# Poi riavvia
./start_rasa.sh
```

### Problema 3: Modello non trovato

**Sintomo**: `No model found in models/`

**Soluzione**:

```bash
cd /opt/GiAs
source rasa-env/bin/activate

# Riallena il modello
rasa train

# Verifica creazione
ls -la models/
```

### Problema 4: Dataset non caricato

**Sintomo**: `❌ Errore caricamento datasets` nei log

**Soluzione**:

```bash
# Verifica presenza dataset
cd /opt/GiAs/dataset
ls -lh

# Verifica permessi lettura
chmod 644 *.csv

# Verifica encoding e formato
file *.csv
head -5 piani_monitoraggio.csv

# Se mancano, ri-trasferisci
scp source-server:/opt/GiAs/dataset/*.csv /opt/GiAs/dataset/
```

### Problema 5: Action `action_suggest_controls` non trovata

**Sintomo**: `Action 'action_suggest_controls' not found`

**Soluzione**:

```bash
# Verifica che actions.py contenga la classe
grep -n "ActionSuggestControls" actions/actions.py

# Verifica che sia registrata in domain.yml
grep "action_suggest_controls" domain.yml
grep "action_suggest_controls" data/domain.yml

# Riavvia action server
./stop_rasa.sh
./start_rasa.sh

# Controlla log per conferma registrazione
grep "Registered function for 'action_suggest_controls'" logs/action-server.log
```

### Problema 6: Metadata ASL non ricevuti

**Sintomo**: Filtering ASL non funziona, mostra tutti gli stabilimenti

**Verifica**:

```bash
# Controlla che metadata siano passati correttamente
# Nel log action-server.log dovresti vedere:
tail logs/action-server.log | grep Context

# Output atteso:
# [ActionSuggestControls] Context: ASL=NAPOLI 1 CENTRO, user_id=123

# Se vedi ASL=None, il problema è nel frontend Go
# Verifica che rasa2web passi correttamente i metadata
```

### Problema 7: Performance lente (>5 secondi)

**Sintomo**: Response time troppo alto

**Soluzioni**:

```bash
# Verifica risorse sistema
free -h
top

# Verifica dimensione dataset
du -sh dataset/*.csv

# Ottimizza caricamento dataset in actions.py
# (già implementato: usa low_memory=False per dataset grandi)

# Aumenta memoria disponibile se necessario
# Configura swap se RAM limitata
```

### Problema 8: Servizi non partono dopo reboot

**Sintomo**: Servizi non si riavviano automaticamente

**Soluzione**: Crea systemd service

```bash
# Crea file service per action server
sudo nano /etc/systemd/system/rasa-actions.service
```

Contenuto:

```ini
[Unit]
Description=Rasa Action Server
After=network.target

[Service]
Type=simple
User=your-user
WorkingDirectory=/opt/GiAs
Environment="PATH=/opt/GiAs/rasa-env/bin"
ExecStart=/opt/GiAs/rasa-env/bin/rasa run actions --port 5055
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
# Abilita e avvia servizio
sudo systemctl daemon-reload
sudo systemctl enable rasa-actions
sudo systemctl start rasa-actions
sudo systemctl status rasa-actions
```

### Problema 9: Errore "DtypeWarning" sui dataset

**Sintomo**: Warning nei log: `Columns (4) have mixed types`

**Soluzione**: Questo è un warning normale per il dataset OSA. Non blocca il funzionamento.

Per eliminare il warning, modifica in `actions/actions.py`:

```python
# Da:
osa_mai_controllati_df = pd.read_csv("dataset/osa_mai_controllati_con_linea_852-3_filtered.csv")

# A:
osa_mai_controllati_df = pd.read_csv("dataset/osa_mai_controllati_con_linea_852-3_filtered.csv", low_memory=False)
```

### Problema 10: Encoding dataset errato

**Sintomo**: Caratteri strani nell'output (à, è, ò diventano simboli strani)

**Soluzione**:

```bash
# Verifica encoding file
file -i dataset/*.csv

# Se non è UTF-8, converti
iconv -f ISO-8859-1 -t UTF-8 dataset/file.csv > dataset/file_utf8.csv
mv dataset/file_utf8.csv dataset/file.csv

# Oppure specifica encoding in actions.py
# pd.read_csv("file.csv", encoding='latin1')
```

---

## 📊 Checklist Post-Deploy

Usa questa checklist per verificare che tutto funzioni:

### Ambiente
- [ ] Python 3.8+ installato (`python3 --version`)
- [ ] pip aggiornato (`pip --version`)
- [ ] Ambiente virtuale creato (`ls rasa-env/`)
- [ ] Dipendenze installate (`pip list | grep rasa`)

### Files e Directory
- [ ] Tutti i file estratti correttamente (`ls -la`)
- [ ] Directory logs/ creata (`ls logs/`)
- [ ] Directory pids/ creata (`ls pids/`)
- [ ] Directory models/ presente (`ls models/`)
- [ ] Dataset presenti (`ls dataset/ | wc -l` = 4 file)
- [ ] Script eseguibili (`ls -la *.sh`)

### Configurazione
- [ ] config.yml presente
- [ ] domain.yml sincronizzato con data/domain.yml
- [ ] endpoints.yml configurato correttamente
- [ ] requirements.txt completo

### Training e Modelli
- [ ] Modello allenato (`ls models/*.tar.gz`)
- [ ] Validazione dati OK (`rasa data validate`)
- [ ] Nessun errore critico in validazione

### Servizi
- [ ] Action server attivo (porta 5055)
- [ ] Main server attivo (porta 5005)
- [ ] Processi Rasa visibili (`ps aux | grep rasa`)
- [ ] Health check action server OK (`curl localhost:5055/health`)
- [ ] Health check main server OK (`curl localhost:5005/`)

### Dataset e Actions
- [ ] Dataset caricati nei log (`grep "Datasets caricati" logs/action-server.log`)
- [ ] action_suggest_controls registrata (`grep "action_suggest_controls" logs/action-server.log`)
- [ ] Tutti i 16 action registrate

### Test Funzionali
- [ ] Test saluto funziona (`curl ... "ciao"`)
- [ ] Test help funziona (`curl ... "che domande posso fare"`)
- [ ] Test piano attività funziona (`curl ... "attività piano A1"`)
- [ ] Test suggerimenti senza ASL funziona (mostra tutti)
- [ ] Test suggerimenti con ASL funziona (filtra correttamente)
- [ ] Metadata ASL ricevuti correttamente (check log: `Context: ASL=...`)
- [ ] Response time < 2 secondi
- [ ] Output formattato correttamente (indirizzo + comune)

### Performance
- [ ] Memory usage accettabile (`free -h`)
- [ ] CPU usage normale (`top`)
- [ ] Response time < 2s
- [ ] Log files non crescono troppo velocemente

---

## 🔐 Configurazioni Aggiuntive (Opzionali)

### Firewall Configuration

Se usi firewall, apri le porte necessarie:

```bash
# UFW (Ubuntu)
sudo ufw allow 5005/tcp
sudo ufw allow 5055/tcp
sudo ufw reload

# firewalld (CentOS/RHEL)
sudo firewall-cmd --permanent --add-port=5005/tcp
sudo firewall-cmd --permanent --add-port=5055/tcp
sudo firewall-cmd --reload

# iptables
sudo iptables -A INPUT -p tcp --dport 5005 -j ACCEPT
sudo iptables -A INPUT -p tcp --dport 5055 -j ACCEPT
sudo iptables-save
```

### Nginx Reverse Proxy (Produzione)

Per esporre Rasa dietro Nginx:

```bash
sudo nano /etc/nginx/sites-available/rasa-gias
```

Contenuto:

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location /rasa/ {
        proxy_pass http://localhost:5005/;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

```bash
# Abilita configurazione
sudo ln -s /etc/nginx/sites-available/rasa-gias /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### Log Rotation

Per evitare che i log crescano troppo:

```bash
sudo nano /etc/logrotate.d/rasa-gias
```

Contenuto:

```
/opt/GiAs/logs/*.log {
    daily
    rotate 7
    compress
    delaycompress
    notifempty
    missingok
    create 0644 your-user your-user
}
```

### Monitoring con systemd

Monitora stato servizi:

```bash
# Status
sudo systemctl status rasa-actions
sudo systemctl status rasa-main

# Logs
sudo journalctl -u rasa-actions -f
sudo journalctl -u rasa-main -f

# Restart automatico se crashano
sudo systemctl restart rasa-actions
```

---

## 📞 Supporto e Contatti

### Log Files da Controllare

- `/opt/GiAs/logs/action-server.log` - Log action server
- `/opt/GiAs/logs/main-server.log` - Log main server
- `/var/log/syslog` - Log sistema (Ubuntu/Debian)
- `/var/log/messages` - Log sistema (CentOS/RHEL)

### Comandi Utili Debug

```bash
# Verifica installazione Rasa
rasa --version

# Test specifico intent NLU
echo "chi dovrei controllare?" | rasa shell nlu

# Debug conversazione interattiva
rasa shell --debug

# Esporta configurazione
rasa export

# Valida training data
rasa data validate --max-history 5
```

### Info Sistema

```bash
# Sistema operativo
cat /etc/os-release

# Versione Python
python3 --version

# Spazio disco
df -h /opt/GiAs

# Memoria RAM
free -h

# CPU
lscpu

# Porte in ascolto
sudo netstat -tulpn | grep -E '5005|5055'
```

---

## 📚 Riferimenti

- **CLAUDE.md**: Documentazione completa del progetto Rasa
- **requisiti-crossprj.md**: Integrazione con frontend Go (rasa2web)
- **Rasa Documentation**: https://rasa.com/docs/rasa/
- **Rasa SDK Documentation**: https://rasa.com/docs/action-server/

---

**Versione**: 1.0
**Data**: 2024-12-04
**Compatibilità**: Rasa 3.6.21, Python 3.8-3.10
**Autore**: Sistema GiAs - Assistenza Veterinaria

---

## 🎯 Quick Start (TL;DR)

```bash
# Sul server sorgente
cd /opt/GiAs
tar -czf backup.tar.gz --exclude='rasa-env' --exclude='.git' .
scp backup.tar.gz user@new-server:/tmp/

# Sul server destinazione
mkdir -p /opt/GiAs && cd /opt/GiAs
tar -xzf /tmp/backup.tar.gz
python3 -m venv rasa-env
source rasa-env/bin/activate
pip install -r requirements.txt
rasa train
chmod +x *.sh
./start_rasa.sh

# Test
curl -X POST http://localhost:5005/webhooks/rest/webhook \
  -H "Content-Type: application/json" \
  -d '{"sender":"test","message":"ciao"}'
```

✅ **Deploy completato!**
