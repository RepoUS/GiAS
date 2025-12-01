# API Reference - Chatbot Italiano

## 📡 Panoramica API

Il Chatbot Italiano espone API REST per l'integrazione con sistemi esterni e la gestione conversazionale. Il sistema utilizza i protocolli standard Rasa per garantire compatibilità e facilità di integrazione.

## 🔗 Endpoint Principali

### Base URL
```
http://localhost:5005
```

### Endpoint Conversazionali

#### POST /webhooks/rest/webhook
**Descrizione**: Endpoint principale per inviare messaggi al chatbot

**Headers**:
```http
Content-Type: application/json
```

**Request Body**:
```json
{
    "sender": "user_unique_id",
    "message": "testo del messaggio"
}
```

**Response**:
```json
[
    {
        "recipient_id": "user_unique_id",
        "text": "Risposta del chatbot..."
    }
]
```

**Esempi**:

```bash
# Query semantica - Attività
curl -X POST http://localhost:5005/webhooks/rest/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "sender": "vet_001",
    "message": "Quali attività ha il piano A1?"
  }'
```

```bash
# Query statistica - Stabilimenti
curl -X POST http://localhost:5005/webhooks/rest/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "sender": "vet_001",
    "message": "Dove si applica il piano A32?"
  }'
```

```bash
# Query disambiguazione
curl -X POST http://localhost:5005/webhooks/rest/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "sender": "vet_001",
    "message": "Info piano A1"
  }'
```

### Endpoint di Sistema

#### GET /
**Descrizione**: Health check base del server Rasa

**Response**:
```
Hello from Rasa: 3.6.20
```

#### GET /status
**Descrizione**: Stato dettagliato del server

**Response**:
```json
{
  "model_file": "models/20251126-123320-buoyant-parody.tar.gz",
  "model_id": "20251126-123320-buoyant-parody",
  "num_active_training_jobs": 0
}
```

#### GET /version
**Descrizione**: Versione Rasa in uso

**Response**:
```json
{
  "version": "3.6.20",
  "minimum_compatible_version": "3.0.0"
}
```

## 🎛️ Action Server API

Il server delle azioni personalizzate opera su porta separata per maggiore modularità.

### Base URL Action Server
```
http://localhost:5055
```

### Endpoint Action Server

#### GET /health
**Descrizione**: Verifica stato action server

**Response**:
```json
{
  "status": "ok"
}
```

#### POST /webhook
**Descrizione**: Endpoint per esecuzione azioni (uso interno Rasa)

**Note**: Questo endpoint è utilizzato automaticamente da Rasa Core e non dovrebbe essere chiamato direttamente dai client esterni.

## 🔄 Flussi di Conversazione

### Flusso Analisi Semantica

```mermaid
sequenceDiagram
    participant User
    participant Rasa
    participant ActionServer
    participant Dataset

    User->>Rasa: "Attività piano A1?"
    Rasa->>ActionServer: action_piano_attivita
    ActionServer->>Dataset: Carica piani_monitoraggio.csv
    ActionServer->>Dataset: Carica Master_list.csv
    ActionServer->>ActionServer: Analisi similarità semantica
    ActionServer->>Rasa: Risultati + formatting
    Rasa->>User: Lista attività correlate
```

### Flusso Analisi Statistica

```mermaid
sequenceDiagram
    participant User
    participant Rasa
    participant ActionServer
    participant Dataset

    User->>Rasa: "Stabilimenti piano A32?"
    Rasa->>ActionServer: action_piano_attivita
    ActionServer->>Dataset: Carica controlli_eseguiti.csv
    ActionServer->>ActionServer: Aggregazione statistica
    ActionServer->>Rasa: Top 10 stabilimenti
    Rasa->>User: Statistiche controlli 2025
```

### Flusso Disambiguazione

```mermaid
sequenceDiagram
    participant User
    participant Rasa
    participant ActionServer

    User->>Rasa: "Piano A1"
    Rasa->>ActionServer: action_piano_generic
    ActionServer->>ActionServer: Set slot disambiguazione
    ActionServer->>Rasa: Menu scelta semantica/statistica
    Rasa->>User: Menu opzioni
    User->>Rasa: "semantica"
    Rasa->>ActionServer: action_choose_semantica
    ActionServer->>Rasa: Risultati analisi semantica
    Rasa->>User: Lista attività
```

## 🎯 Entità e Slot

### Entità Riconosciute

#### piano_id
**Descrizione**: Identificativo del piano di monitoraggio
**Esempi**: A1, A32, B15, C4
**Pattern**: `[A-Z]\d+`

### Slot di Sistema

#### piano_id
- **Tipo**: text
- **Influence conversation**: true
- **Mapping**: from_entity

#### pending_disambiguation
- **Tipo**: bool
- **Default**: false
- **Uso**: Traccia stato disambiguazione attiva

#### disambiguation_piano_id
- **Tipo**: text
- **Default**: null
- **Uso**: Memorizza piano durante disambiguazione

## 🔍 Intent Riconosciuti

### Intent Conversazionali

| Intent | Esempi | Descrizione |
|--------|---------|-------------|
| `greet` | "ciao", "salve", "buongiorno" | Saluti |
| `goodbye` | "arrivederci", "ciao", "buona giornata" | Congedi |
| `bot_challenge` | "sei un bot?", "chi sei?" | Identificazione |

### Intent Specializzati

| Intent | Esempi | Trigger |
|--------|---------|---------|
| `ask_piano_attivita` | "attività piano A1", "cosa controlla A32" | ActionPianoAttivita |
| `ask_piano_stabilimenti` | "stabilimenti A1", "dove applica A32" | ActionPianoAttivita |
| `ask_piano_generic` | "piano A1", "info A32" | ActionPianoGeneric |
| `choose_semantica` | "semantica", "analisi testuale" | ActionChooseSemantica |
| `choose_statistica` | "statistica", "dati reali" | ActionChooseStatistica |

## 📊 Formato Risposte

### Risposta Analisi Semantica

```json
{
  "recipient_id": "user_id",
  "text": "🔍 **Attività controllabili - Piano A1:**\n\n📋 **Descrizione piano:** Eradicazione tubercolosi bovina...\n\n🎯 **Top 5 attività corrispondenti:**\n\n1. 🏢 **Allevamenti** - Bovini\n   • Linea attività: Controllo tubercolosi\n   • Similarità: **85%** (match: MACROAREA)"
}
```

### Risposta Analisi Statistica

```json
{
  "recipient_id": "user_id",
  "text": "🏭 **Stabilimenti controllati - Piano A32:**\n\n📋 **Descrizione Piano:** Controllo residui...\n\n📈 **Top 10 tipologie controllate nel 2025:**\n\n1. 🏢 **Allevamenti**\n   • Aggregazione: Bovini\n   • Controlli eseguiti: **1,247**"
}
```

### Risposta Disambiguazione

```json
{
  "recipient_id": "user_id",
  "text": "🤔 **Scelta tipo di analisi per piano A1:**\n\n🔍 **Semantica**: Trova attività controllabili\n📊 **Statistica**: Dati reali controlli 2025\n\n💬 **Rispondi con:** 'semantica' o 'statistica'"
}
```

## ❌ Gestione Errori

### Codici di Errore

| Scenario | Response |
|----------|----------|
| Piano non trovato | "Piano {piano_id} non trovato." |
| Dataset non disponibile | "Dataset attività non disponibili." |
| Errore elaborazione | "❌ Errore durante la ricerca: {dettaglio}" |
| Piano non specificato | "Perfavore specifica l'ID del piano (es. A1, A2)." |

### Error Response Format

Tutti gli errori vengono restituiti come messaggi di testo normali nell'array di risposta:

```json
[
  {
    "recipient_id": "user_id",
    "text": "❌ Errore durante la ricerca: Dataset non disponibile"
  }
]
```

## 🔧 Configurazione Avanzata

### Timeout e Performance

- **Request timeout**: 120s (configurabile)
- **Database query timeout**: 30s
- **Similarity calculation limit**: 50 confronti max
- **Early termination**: 95% similarità

### Rate Limiting

Il sistema non implementa rate limiting nativo. Per produzione si consiglia:

```nginx
# Nginx rate limiting
location /webhooks/rest/webhook {
    limit_req zone=api burst=10 nodelay;
    proxy_pass http://localhost:5005;
}
```

### Headers Consigliati

```http
# Request headers
Content-Type: application/json
Accept: application/json
X-Request-ID: unique_request_id

# CORS (se necessario)
Access-Control-Allow-Origin: *
Access-Control-Allow-Methods: POST, GET, OPTIONS
```

## 🧪 Testing API

### Script Test Automatici

```bash
#!/bin/bash
# test_api.sh

BASE_URL="http://localhost:5005"

echo "🧪 Testing Chatbot API..."

# Test 1: Health check
echo "1. Health check..."
curl -s "$BASE_URL/" || echo "❌ Server non disponibile"

# Test 2: Semantica
echo "2. Test semantica..."
curl -X POST "$BASE_URL/webhooks/rest/webhook" \
  -H "Content-Type: application/json" \
  -d '{"sender": "test", "message": "attività piano A1"}' \
  | jq '.[]| .text'

# Test 3: Statistica
echo "3. Test statistica..."
curl -X POST "$BASE_URL/webhooks/rest/webhook" \
  -H "Content-Type: application/json" \
  -d '{"sender": "test", "message": "stabilimenti piano A32"}' \
  | jq '.[]| .text'

echo "✅ Test completati"
```

### Postman Collection

Disponibile collection Postman con esempi di tutte le chiamate API nella directory `/docs/postman/`.

## 📝 Note per Sviluppatori

### Best Practices

1. **Sender ID**: Utilizzare ID utente univoci per tracking sessioni
2. **Error Handling**: Implementare retry logic per timeout
3. **Logging**: Loggare request/response per debugging
4. **Caching**: Considerare cache per query frequenti

### Integrazione Sistemi Esterni

```python
# Esempio integrazione Python
import requests

class ChatbotClient:
    def __init__(self, base_url="http://localhost:5005"):
        self.base_url = base_url

    def send_message(self, user_id, message):
        response = requests.post(
            f"{self.base_url}/webhooks/rest/webhook",
            json={"sender": user_id, "message": message}
        )
        return response.json()

# Uso
client = ChatbotClient()
result = client.send_message("vet_001", "attività piano A1")
print(result[0]["text"])
```

---

> **Documentazione aggiornata al**: Novembre 2025
> **Versione API**: 2.0
> **Rasa Version**: 3.6.20