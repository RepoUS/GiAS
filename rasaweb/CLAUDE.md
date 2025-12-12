# RasaWeb - Interfaccia Web per Rasa Chatbot

Programma Golang che fornisce un'interfaccia web per il chatbot Rasa (sistema GISA).

## Struttura del Progetto

- **app/**: Sorgenti Go dell'applicazione
  - `main.go`: Entry point, routing HTTP (Gin), gestione template e parametri query
  - `rasa_client.go`: Client HTTP per comunicazione con Rasa
  - `config.go`: Gestione configurazione JSON
  - `personale.go`: Caricamento dati CSV del personale

- **statics/**: Asset statici (CSS, JavaScript, immagini)
  - `css/`: Fogli di stile
  - `js/`: Script JavaScript lato client
  - `img/`: Immagini

- **template/**: Template HTML con supporto Go template engine
  - `index.html`: Interfaccia chatbot principale

- **config/**: File di configurazione
  - `config.json`: Configurazione server, Rasa, logging, UI

- **data/**: Dati CSV
  - `personale.csv`: Dati utenti (ASL, nome, cognome, codice fiscale, user_id)

- **log/**: Directory per file di log dell'applicazione

- **bin/**: Eseguibili compilati

- **Script .sh**: Non modificare - utilizzati per build, run, deploy, stop, restart, status

## Dipendenze Go

- **gin-gonic/gin v1.9.1**: Framework web HTTP
- Go 1.21+

## Interfaccia Go ↔ Rasa

### 1. Endpoint Rasa Utilizzato

**Webhook REST**: `POST {RASA_URL}/webhooks/rest/webhook`

L'endpoint è configurabile in `config/config.json`:
```json
{
  "rasa": {
    "url": "http://localhost:5005",
    "timeout": 30
  }
}
```

### 2. Strutture Dati per Comunicazione con Rasa

#### Request a Rasa (app/rasa_client.go:15-19)
```go
type RasaMessage struct {
    Sender   string                 `json:"sender"`
    Message  string                 `json:"message"`
    Metadata map[string]interface{} `json:"metadata,omitempty"`
}
```

- **sender**: Identificatore sessione utente (default: "user")
- **message**: Testo messaggio utente
- **metadata**: Contesto utente (ASL, user_id, codice_fiscale, username, asl_id)

#### Response da Rasa (app/rasa_client.go:21-23)
```go
type RasaResponse struct {
    Text string `json:"text"`
}
```

Rasa restituisce array di risposte: `[]RasaResponse`

### 3. Flusso di Comunicazione

#### A. Health Check (app/rasa_client.go:106-129)
```
CheckRasaHealth() → GET {RASA_URL}
```
- Verifica disponibilità Rasa prima di ogni richiesta
- Timeout configurabile (default: 30s)
- Log dettagliato: `RASA_HEALTH_CHECK`, `RASA_HEALTH_ERROR`, `RASA_HEALTH_OK`

#### B. Invio Messaggio (app/rasa_client.go:41-104)
```
SendToRasa(message, sender, rasaURL, timeout, context) → []RasaResponse
```

**Processo**:
1. Costruisce `RasaMessage` con messaggio, sender e metadata
2. Serializza JSON
3. POST a `{RASA_URL}/webhooks/rest/webhook`
4. Timeout HTTP configurabile
5. Parsing response JSON
6. Logging completo di ogni fase

**Logging** (prefissi):
- `RASA_REQUEST`: Parametri richiesta
- `RASA_CONTEXT`: Metadata contesto
- `RASA_SEND`: Payload JSON inviato
- `RASA_RESPONSE`: Status HTTP e durata
- `RASA_RAW_RESPONSE`: Corpo response
- `RASA_SUCCESS`: Conferma con conteggio risposte
- `RASA_RESPONSE_ITEM`: Dettaglio singola risposta
- `RASA_ERROR`: Errori in qualsiasi fase

### 4. Endpoint API Web

#### POST /chat (app/rasa_client.go:131-215)
Handler principale per messaggi chat.

**Request Body**:
```go
type ChatRequest struct {
    Message       string `json:"message"`
    Sender        string `json:"sender"`
    ASL           string `json:"asl,omitempty"`
    ASLID         string `json:"asl_id,omitempty"`
    UserID        string `json:"user_id,omitempty"`
    CodiceFiscale string `json:"codice_fiscale,omitempty"`
    Username      string `json:"username,omitempty"`
}
```

**Response**:
```go
type ChatResponse struct {
    Message string `json:"message"`
    Status  string `json:"status"`
    Error   string `json:"error,omitempty"`
}
```

**Flusso**:
1. Parse JSON request
2. Costruisce mappa `context` da parametri utente (ASL prioritaria su ASLID)
3. Health check Rasa
4. Invio a Rasa con contesto
5. Concatena multiple risposte in singolo testo
6. Restituisce JSON con stato e messaggio

**Gestione Errori**:
- 400 Bad Request: JSON malformato
- 503 Service Unavailable: Rasa non disponibile
- 500 Internal Server Error: Errore comunicazione Rasa
- 200 OK: Successo (anche se risposta vuota)

#### GET /api/predefined-questions (app/rasa_client.go:217-226)
Restituisce domande predefinite da `config.json`.

#### GET / (app/main.go:19-72)
Pagina principale con template HTML.

**Query Parameters**:
- `user_id`: Carica dati utente da CSV
- `asl_id`, `asl_name`: Identifica ASL
- `codice_fiscale`, `username`: Dati utente aggiuntivi

Dati passati a JavaScript via template per invio con richieste chat.

### 5. Gestione Contesto Utente

**Metadata inviata a Rasa** (app/rasa_client.go:156-170):
```go
context := map[string]interface{}{
    "asl":            req.ASL,           // Nome ASL (prioritario)
    "asl_id":         req.ASLID,         // ID ASL (fallback)
    "user_id":        req.UserID,
    "codice_fiscale": req.CodiceFiscale,
    "username":       req.Username,
}
```

Rasa utilizza questi metadati per:
- Personalizzazione risposte
- Slot filling automatico
- Routing conversazionale contestuale
- Accesso a dati specifici ASL/utente

### 6. Caricamento Dati Utente

**CSV Structure** (`data/personale.csv`):
```
ASL,DescrizioneAreaStrutturaComplessa,Descrizione,NameFirst,NameLast,CodiceFiscale,UserID
```

**Funzioni**:
- `LoadPersonaleData()`: Carica CSV in mappa `map[int]PersonaleRecord`
- `GetPersonaleByUserID(userID)`: Recupero dati utente per user_id

Dati caricati al rendering pagina se `user_id` presente in query string.

### 7. Configurazione

**config/config.json**:
```json
{
  "server": { "port": "8080", "host": "localhost" },
  "rasa": { "url": "http://localhost:5005", "timeout": 30 },
  "log": { "level": "info", "file": "log/app.log" },
  "predefined_questions": [
    {
      "id": "d1",
      "text": "Che domande posso fare",
      "question": "Cosa posso chiederti?",
      "category": "help"
    },
    {
      "id": "d2",
      "text": "Stabilimenti piano A22 - Approccio Statistico",
      "question": "stabilimenti del piano A22",
      "category": "piani"
    },
    {
      "id": "d3",
      "text": "Attività Piano A32 - Approccio Semantico",
      "question": "Quali attività sono semanticamente collegate al piano B2?",
      "category": "piani"
    },
    {
      "id": "d4",
      "text": "Quali controlli dovrei fare, basandomi sul rischio storico?",
      "question": "Sulla base del rischio storico chi dovrei controllare per primo?",
      "category": "priorita"
    },
    {
      "id": "d5",
      "text": "Quale stabilimento dovrei controllare per primo secondo la programmazione?",
      "question": "quale stabilimento dovrei controllare per primo secondo la programmazione?",
      "category": "priorita"
    },
    {
      "id": "d6",
      "text": "Di cosa tratta il piano A11_F?",
      "question": "di cosa tratta il piano A11_F?",
      "category": "piani"
    },
    {
      "id": "d7",
      "text": "Quali piani riguardano allevamenti?",
      "question": "quali sono i piani che riguardano allevamenti?",
      "category": "piani"
    }
  ],
  "ui": { "welcome_message": "..." }
}
```

Fallback a configurazione default se file mancante o malformato.

### 8. Logging

Logging strutturato con prefissi:
- **CHAT_**: Eventi handler chat HTTP
- **RASA_**: Comunicazione con Rasa
- **USER_**: Caricamento dati utente
- **INDEX_**: Richieste pagina principale
- **PREDEFINED_QUESTIONS_**: Richieste domande

Include: IP client, session ID, durata operazioni, parametri richiesta/response.

## Sequenza Completa delle Chiamate

Quando viene invocato `http://localhost:8080/gias/webchat/?asl_id=202&user_id=6448&codice_fiscale=ZZIBRD65R11A783K&asl_name=BENEVENTO`:

### 1. **Browser → Go Server** (GET `/gias/webchat/`)
Query string parsata in `app/main.go:19-72`:
```go
asl_id := c.Query("asl_id")           // "202"
user_id := c.Query("user_id")         // "6448"
codice_fiscale := c.Query("codice_fiscale")  // "ZZIBRD65R11A783K"
asl_name := c.Query("asl_name")       // "BENEVENTO"
```

### 2. **Go Server → Caricamento Dati Utente**
Se `user_id` presente, carica dati da `data/personale.csv`

### 3. **Go Server → Template Rendering**
Parametri iniettati in JavaScript (`template/index.html:72-84`):
```javascript
window.queryParams = {
    asl_id: "202",
    asl_name: "BENEVENTO",
    user_id: "6448",
    codice_fiscale: "ZZIBRD65R11A783K",
    username: null
};
```

### 4. **Browser → JavaScript Client**
Quando utente invia messaggio, costruisce payload (`statics/js/chat.js:125-161`):
```javascript
const payload = {
    message: "quale stabilimento controllare",
    sender: "user",
    asl: "BENEVENTO",           // da queryParams.asl_name (priorità)
    asl_id: "202",
    user_id: "6448",
    codice_fiscale: "ZZIBRD65R11A783K"
};
```

### 5. **JavaScript → Go Server** (POST `/gias/webchat/chat`)
Body JSON inviato all'handler `app/rasa_client.go:131-215`

### 6. **Go Server → Health Check Rasa**
`GET http://localhost:5005/` (`app/rasa_client.go:106-129`)

### 7. **Go Server → Costruzione Context Metadata**
```go
context := map[string]interface{}{
    "asl": "BENEVENTO",              // priorità a asl_name
    "asl_id": "202",
    "user_id": "6448",
    "codice_fiscale": "ZZIBRD65R11A783K",
    "username": ""
}
```

### 8. **Go Server → Rasa API**
`POST http://localhost:5005/webhooks/rest/webhook`:
```json
{
  "sender": "user",
  "message": "quale stabilimento controllare",
  "metadata": {
    "asl": "BENEVENTO",
    "asl_id": "202",
    "user_id": "6448",
    "codice_fiscale": "ZZIBRD65R11A783K"
  }
}
```

### 9. **Rasa → Action Server**
Rasa popola automaticamente slot con metadata:
```python
asl = tracker.get_slot("asl")           # "BENEVENTO"
asl_id = tracker.get_slot("asl_id")     # "202"
user_id = tracker.get_slot("user_id")   # "6448"
codice_fiscale = tracker.get_slot("codice_fiscale")
```

### 10-12. **Response Chain**
Rasa → Go Server → JavaScript → DOM Update

## Flusso Dati Query String → Metadata Rasa

```
Query String URL
    ↓
Go Server (main.go) - parsing query params
    ↓
Template HTML (index.html) - injection in window.queryParams
    ↓
JavaScript (chat.js) - read queryParams, add to POST body
    ↓
Go Handler /chat (rasa_client.go) - extract from JSON, build metadata map
    ↓
Rasa API webhook - receive metadata field
    ↓
Rasa Core - auto-populate slots from metadata
    ↓
Custom Actions (actions.py) - read slots via tracker.get_slot()
```

## Note Implementative

- Client HTTP con timeout configurabile per prevenire hang
- Health check preventivo prima di ogni messaggio
- Gestione errori dettagliata con logging completo
- Concatenazione automatica risposte multiple Rasa
- Supporto metadata opzionali per contesto conversazionale
- Fallback graceful per configurazione mancante
- Session ID via header `X-Session-ID` per tracking
- **IMPORTANTE**: Metadata passati via campo `metadata` dell'API webhook, NON come parte del messaggio testuale 
