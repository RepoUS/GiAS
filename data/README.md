# Directory Configurazione Rasa

Questa directory contiene **TUTTI** i file di configurazione Rasa del chatbot italiano.

## 📁 Struttura File

### File di Training
- `nlu.yml` - Training data per NLU (esempi intenti in italiano)
- `stories.yml` - Storie conversazionali e flussi di dialogo
- `rules.yml` - Regole conversazionali e fallback
- `lookup_tables.yml` - Tabelle lookup per terminologia veterinaria italiana

### File di Configurazione Core
- `config.yml` - Configurazione pipeline NLU e politiche Core (ottimizzata per italiano)
- `domain.yml` - Definizione dominio: intenti, entità, slot, azioni e risposte

### File di Configurazione Sistema
- `endpoints.yml` - Configurazione endpoint action server e tracker store
- `credentials.yml` - Configurazione canali di comunicazione (REST, Slack, Facebook, etc.)

## 🔄 Sincronizzazione

I file di configurazione sono **sincronizzati** con la root directory per compatibilità con Rasa.

### Workflow di Modifica
1. ✅ **Modifica i file in questa directory** (`./data/`)
2. ✅ **Sincronizza con la root** usando:
   ```bash
   cp data/config.yml . && cp data/domain.yml .
   cp data/endpoints.yml . && cp data/credentials.yml .
   ```
3. ✅ **Riesegui training** usando: `rasa train`

## 📋 File Master
- **FONTE PRINCIPALE**: `./data/` (questa directory)
- **COPIA OPERATIVA**: `./` (root directory per Rasa)

### File Sincronizzati
- `config.yml` - Pipeline e politiche
- `domain.yml` - Definizione dominio
- `endpoints.yml` - Configurazione endpoints
- `credentials.yml` - Configurazione canali

## ⚠️ Importante
- Modifica sempre i file in `./data/` per evitare perdita di dati
- La root contiene copie sincronizzate per il funzionamento di Rasa
- Dopo ogni modifica, sincronizza e riallena il modello