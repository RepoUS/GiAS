# Web2Rasa - Interfaccia Web per Chatbot Rasa

Semplice interfaccia web sviluppata in Go per comunicare con un chatbot Rasa.

## Struttura del Progetto

```
web2rasa/
├── app/                    # Codice sorgente Go
│   ├── main.go            # Server web principale
│   ├── config.go          # Gestione configurazione
│   └── rasa_client.go     # Client API per Rasa
├── bin/                   # Eseguibili compilati
├── config/                # File di configurazione
│   └── config.json        # Configurazione principale
├── log/                   # File di log
├── statics/               # File statici
│   ├── css/              # Fogli di stile
│   ├── js/               # JavaScript
│   └── img/              # Immagini
├── template/              # Template HTML
│   └── index.html        # Interfaccia chat
├── build.sh              # Script di compilazione
├── run.sh                # Script di avvio
├── stop.sh               # Script di arresto
├── status.sh             # Script di status
├── deploy.sh             # Script di deployment completo
└── go.mod                # Dipendenze Go
```

## Funzionalità

- **Interfaccia Web Moderna**: UI responsive con design moderno
- **Chat in Tempo Reale**: Comunicazione fluida con il chatbot
- **Configurazione Flessibile**: Configurazione JSON per server e Rasa
- **Logging Completo**: Log strutturati per debugging
- **Script di Gestione**: Script per build, avvio, stop e deployment

## Requisiti

- Go 1.21 o superiore
- Server Rasa in esecuzione (default: http://localhost:5005)

## Installazione e Avvio

### 1. Build dell'applicazione
```bash
./build.sh
```

### 2. Configurazione
Modifica `config/config.json` se necessario:
```json
{
  "server": {
    "port": "8080",
    "host": "localhost"
  },
  "rasa": {
    "url": "http://localhost:5005",
    "timeout": 30
  },
  "log": {
    "level": "info",
    "file": "log/app.log"
  }
}
```

### 3. Avvio del server
```bash
./run.sh
```

L'applicazione sarà disponibile su: http://localhost:8080

### 4. Deploy completo (build + restart)
```bash
./deploy.sh
```

## Script Disponibili

- `build.sh` - Compila l'applicazione
- `run.sh` - Avvia il server
- `stop.sh` - Ferma il server
- `status.sh` - Verifica lo status
- `deploy.sh` - Deploy completo (build + restart)

## API Endpoints

### GET /
Interfaccia web principale

### POST /chat
Endpoint per la comunicazione con il chatbot

**Request:**
```json
{
  "message": "Ciao!",
  "sender": "user"
}
```

**Response:**
```json
{
  "message": "Ciao! Come posso aiutarti?",
  "status": "success"
}
```

## Integrazione con Rasa

L'applicazione comunica con Rasa attraverso l'endpoint REST webhook:
`POST /webhooks/rest/webhook`

Assicurati che il tuo server Rasa sia configurato per accettare richieste REST.

## Log

I log sono salvati in:
- `log/out.txt` - Output standard
- `log/err.txt` - Errori
- `log/build.log` - Log di build
- `log/run.log` - Log di avvio

## Troubleshooting

1. **Server non si avvia**: Controlla i log in `log/err.txt`
2. **Errori di comunicazione con Rasa**: Verifica che Rasa sia in esecuzione e l'URL sia corretto
3. **Errori di build**: Assicurati che Go sia installato e `go mod tidy` sia eseguito

## Personalizzazione

- **Stili**: Modifica `statics/css/style.css`
- **JavaScript**: Modifica `statics/js/chat.js`
- **Template**: Modifica `template/index.html`
- **Configurazione**: Modifica `config/config.json`