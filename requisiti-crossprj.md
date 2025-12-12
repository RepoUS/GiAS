# Requisiti Cross-Project: Integrazione RasaWeb ↔ Rasa Chatbot

## 📋 Contesto del Progetto

### Struttura Progetti
- **Progetto Rasa**: `/opt/GiAs` - Chatbot Rasa per analisi piani monitoraggio veterinario
- **Progetto Go**: `/opt/go_projects/rasa2web` - Interfaccia web per il chatbot
- **Documentazione**: Entrambi i progetti hanno file `CLAUDE.md` che descrivono architettura e funzionamento

### Obiettivo dell'Integrazione
Permettere alle custom actions di Rasa di filtrare i risultati in base al contesto utente (ASL, user_id) già passato dal frontend Go tramite metadata nelle chiamate REST API.

**Esempio caso d'uso**: 
- Utente della ASL "NA1" chiede: "Quale stabilimento dovrei controllare oggi?"
- Sistema deve filtrare i risultati mostrando solo gli stabilimenti di competenza della ASL NA1

---

## 🔍 Analisi Situazione Attuale

### ✅ Lato Go (COMPLETO - Nessuna Modifica Necessaria)

Il progetto `rasa2web` **già implementa tutto** il necessario:

#### Struttura Dati Request a Rasa
```go
type RasaMessage struct {
    Sender   string                 `json:"sender"`
    Message  string                 `json:"message"`
    Metadata map[string]interface{} `json:"metadata,omitempty"`
}
```

#### Metadata Passati Automaticamente
```go
context := map[string]interface{}{
    "asl":            req.ASL,           // Nome ASL (es. "NA1") - PRIORITARIO
    "asl_id":         req.ASLID,         // ID ASL (fallback)
    "user_id":        req.UserID,
    "codice_fiscale": req.CodiceFiscale,
    "username":       req.Username,
}
```

#### Endpoint REST Utilizzato
```
POST http://localhost:5005/webhooks/rest/webhook
```

**Payload esempio inviato dal Go**:
```json
{
  "sender": "user_123",
  "message": "attività del piano A1",
  "metadata": {
    "asl": "NA1",
    "asl_id": "1",
    "user_id": "123",
    "codice_fiscale": "RSSMRA80A01F205X",
    "username": "mario.rossi"
  }
}
```

### ⚠️ Lato Rasa (DA IMPLEMENTARE)

Il progetto Rasa **NON utilizza ancora** i metadata ricevuti nelle custom actions.

**File da modificare**:
- `/opt/GiAs/actions/actions.py` - Logica custom actions
- `/opt/GiAs/data/domain.yml` - Definizione slots per contesto utente

---

## 🎯 Requisiti Implementazione

### Requisito 1: Analisi Dataset ASL

**PREREQUISITO CRITICO**: Prima di implementare qualsiasi logica di filtering, verificare se i dataset CSV contengono informazioni ASL.

#### Task 1.1: Ispezione Colonne Dataset
```bash
cd /opt/GiAs
source rasa-env/bin/activate

# Script Python per analizzare i dataset
python3 << 'ANALYZE_SCRIPT'
import pandas as pd
import sys

datasets = {
    'Piani Monitoraggio': 'dataset/piani_monitoraggio.csv',
    'Attività Controllabili': 'dataset/Master list rev 11_filtered.csv',
    'Controlli Eseguiti 2025': 'dataset/vw_2025_eseguiti_filtered.csv'
}

print("="*80)
print("ANALISI DATASET PER COLONNE ASL")
print("="*80)

for name, path in datasets.items():
    try:
        df = pd.read_csv(path)
        print(f"\n📊 Dataset: {name}")
        print(f"   File: {path}")
        print(f"   Righe: {len(df):,}")
        print(f"   Colonne totali: {len(df.columns)}")
        
        # Cerca colonne che potrebbero contenere info ASL
        asl_related = [col for col in df.columns if 'asl' in col.lower()]
        
        if asl_related:
            print(f"\n   ✅ COLONNE ASL TROVATE:")
            for col in asl_related:
                unique_count = df[col].nunique()
                print(f"      - '{col}':")
                print(f"        • Valori unici: {unique_count}")
                print(f"        • Tipo dato: {df[col].dtype}")
                
                # Mostra esempi di valori
                sample_values = df[col].dropna().unique()[:10]
                print(f"        • Esempi valori: {sample_values.tolist()}")
                
                # Verifica se ci sono valori null
                null_count = df[col].isnull().sum()
                if null_count > 0:
                    print(f"        ⚠️  Valori nulli: {null_count} ({null_count/len(df)*100:.1f}%)")
        else:
            print(f"\n   ❌ NESSUNA COLONNA ASL TROVATA")
            print(f"   📋 Colonne disponibili: {list(df.columns)[:10]}...")
            
    except FileNotFoundError:
        print(f"\n   ❌ File non trovato: {path}")
    except Exception as e:
        print(f"\n   ❌ Errore lettura file: {str(e)}")

print("\n" + "="*80)
print("FINE ANALISI")
print("="*80)
ANALYZE_SCRIPT
```

**OUTPUT ATTESO**: 
- Nome esatto colonna/e ASL per ogni dataset
- Tipo di valori contenuti (es. "NA1", "NAPOLI 1", codice numerico, etc.)
- Presenza di valori null o inconsistenze

**IMPORTANTE**: Il nome della colonna ASL e il formato dei valori determineranno la logica di filtering da implementare.

---

### Requisito 2: Implementazione Helper Function

**File**: `/opt/GiAs/actions/actions.py`

**Posizione**: Dopo gli import, prima delle classi Action

#### Task 2.1: Funzione Estrazione Contesto Utente
```python
def get_user_context(tracker):
    """
    Estrae il contesto utente dai metadata della richiesta REST.
    
    Il frontend Go passa automaticamente questi metadata in ogni richiesta:
    - asl: Nome/codice ASL (prioritario per filtering)
    - asl_id: ID numerico ASL (fallback)
    - user_id: Identificativo utente
    - codice_fiscale: Codice fiscale utente
    - username: Username utente
    
    Args:
        tracker: Rasa tracker object contenente la conversazione
        
    Returns:
        dict: Contesto utente con chiavi:
            - 'asl': str | None
            - 'asl_id': str | None  
            - 'user_id': str | None
            - 'codice_fiscale': str | None
            - 'username': str | None
            
    Example:
        >>> context = get_user_context(tracker)
        >>> print(context)
        {'asl': 'NA1', 'asl_id': '1', 'user_id': '123', ...}
    """
    metadata = tracker.latest_message.get('metadata', {})
    
    context = {
        'asl': metadata.get('asl'),
        'asl_id': metadata.get('asl_id'),
        'user_id': metadata.get('user_id'),
        'codice_fiscale': metadata.get('codice_fiscale'),
        'username': metadata.get('username')
    }
    
    return context
```

#### Task 2.2: Funzione Helper per Filtering ASL
```python
def filter_by_asl(df, asl_value, asl_column_name='asl'):
    """
    Filtra un DataFrame per ASL.
    
    Gestisce case-insensitive matching e verifica esistenza colonna.
    
    Args:
        df: pandas DataFrame da filtrare
        asl_value: Valore ASL da cercare (es. "NA1")
        asl_column_name: Nome colonna ASL nel DataFrame (default: 'asl')
        
    Returns:
        pandas DataFrame: DataFrame filtrato
        
    Raises:
        ValueError: Se colonna ASL non esiste nel DataFrame
        
    Example:
        >>> filtered = filter_by_asl(df, "NA1", "cod_asl")
        >>> print(len(filtered))
        45
    """
    if not asl_value:
        return df
        
    if asl_column_name not in df.columns:
        available_cols = ', '.join(df.columns)
        raise ValueError(
            f"Colonna '{asl_column_name}' non trovata nel DataFrame. "
            f"Colonne disponibili: {available_cols}"
        )
    
    # Filtering case-insensitive
    mask = df[asl_column_name].astype(str).str.upper() == str(asl_value).upper()
    filtered_df = df[mask].copy()
    
    return filtered_df
```

---

### Requisito 3: Modifica Custom Actions

**File**: `/opt/GiAs/actions/actions.py`

Le seguenti action devono essere modificate per utilizzare il contesto utente e filtrare per ASL.

#### Task 3.1: Modifica `ActionPianoAttivita`

**Action esistente**: Restituisce attività controllabili per un piano specifico

**Modifiche necessarie**:
1. Estrarre contesto utente all'inizio del metodo `run()`
2. Aggiungere logging del contesto per debugging
3. Applicare filtering per ASL ai risultati (DOPO il filtering per piano)
4. Gestire caso di nessun risultato per ASL specifica

**Pseudocodice**:
```python
def run(self, dispatcher, tracker, domain):
    # 1. Estrai contesto utente
    user_context = get_user_context(tracker)
    asl = user_context['asl'] or user_context['asl_id']
    
    # 2. Log per debugging
    logger.info(f"[ActionPianoAttivita] Context: ASL={asl}, user_id={user_context['user_id']}")
    
    # 3. Estrai codice piano (logica esistente)
    codice_piano = next(tracker.get_latest_entity_values("codice_piano"), None)
    if not codice_piano:
        dispatcher.utter_message(text="Non ho capito quale piano ti interessa.")
        return []
    
    # 4. Logica esistente per trovare attività del piano
    # ... [MANTIENI CODICE ESISTENTE] ...
    
    # 5. NUOVO: Filtra per ASL se presente e se colonna esiste
    if asl:
        try:
            original_count = len(filtered_df)
            filtered_df = filter_by_asl(
                filtered_df, 
                asl, 
                asl_column_name='NOME_COLONNA_DA_REQUISITO_1'  # ⚠️ DA DETERMINARE
            )
            
            logger.info(f"Filtering ASL: {original_count} -> {len(filtered_df)} risultati")
            
            if filtered_df.empty:
                dispatcher.utter_message(
                    text=f"Non ho trovato attività del piano {codice_piano} "
                         f"per la tua ASL ({asl})."
                )
                return []
                
        except ValueError as e:
            # Colonna ASL non esiste - continua senza filtering
            logger.warning(f"ASL filtering non disponibile: {str(e)}")
    
    # 6. Continua con logica esistente per formattare risposta
    # ... [MANTIENI CODICE ESISTENTE] ...
```

**NOTA CRITICA**: Il nome della colonna ASL (`asl_column_name`) deve essere determinato dal Requisito 1.

#### Task 3.2: Modifica `ActionPianoStabilimenti`

**Action esistente**: Mostra controlli eseguiti (statistiche) per un piano

**Modifiche**: Stessa logica di Task 3.1, adattata al dataset `vw_2025_eseguiti_filtered.csv`

#### Task 3.3: Modifica Altre Action (Se Applicabile)

Valutare se altre action necessitano filtering per ASL:
- `ActionPianoGeneric`: Se mostra dati aggregati per piano
- `ActionChooseSematica`: Probabilmente NO (è solo un menu di scelta)
- `ActionChooseStatistica`: Probabilmente NO (è solo un menu di scelta)
- `ActionHelp`: NO (è informativa generale)

---

### Requisito 4: Configurazione Domain

**File**: `/opt/GiAs/data/domain.yml`

#### Task 4.1: Aggiunta Slots per Contesto Utente

Aggiungere nella sezione `slots:`:

```yaml
slots:
  # ... [SLOTS ESISTENTI] ...
  
  # Slots per contesto utente (da metadata frontend)
  asl:
    type: text
    influence_conversation: false
    mappings:
    - type: from_text
      conditions:
      - active_loop: null
  
  asl_id:
    type: text
    influence_conversation: false
    mappings:
    - type: from_text
      conditions:
      - active_loop: null
  
  user_id:
    type: text
    influence_conversation: false
    mappings:
    - type: from_text
      conditions:
      - active_loop: null
  
  codice_fiscale:
    type: text
    influence_conversation: false
    mappings:
    - type: from_text
      conditions:
      - active_loop: null
  
  username:
    type: text
    influence_conversation: false
    mappings:
    - type: from_text
      conditions:
      - active_loop: null
```

**IMPORTANTE**: 
- `influence_conversation: false` è **critico** - questi slots NON devono influenzare il dialogo
- Servono solo per passare contesto alle action, non per policy decisions

---

## 🧪 Piano di Testing

### Test Phase 1: Analisi Dataset
```bash
cd /opt/GiAs
source rasa-env/bin/activate

# Esegui script analisi (Task 1.1)
python3 [script_analisi_dataset.py]

# CHECKPOINT: Documentare nome colonne ASL e formato valori
```

**Deliverable**: Documento con mapping colonne ASL per ogni dataset

---

### Test Phase 2: Unit Test Actions (Isolato)

#### Setup Test Environment
```bash
cd /opt/GiAs
source rasa-env/bin/activate

# Backup modello corrente
cp -r models models_backup_$(date +%Y%m%d_%H%M%S)

# Implementa modifiche in actions/actions.py e domain.yml
# [IMPLEMENTAZIONE]

# Riallena modello
rasa train

# ATTENDI caricamento completo (~40 secondi)
```

#### Test 2.1: Verifica Estrazione Contesto
```bash
# Test con metadata
curl -X POST http://localhost:5005/webhooks/rest/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "sender": "test_context",
    "message": "attività del piano A1",
    "metadata": {
      "asl": "NA1",
      "user_id": "123",
      "username": "test.user"
    }
  }'

# Verifica nei log
tail -f logs/action-server.log | grep "Context:"
```

**Verifica**: Log devono mostrare `Context: ASL=NA1, user_id=123`

#### Test 2.2: Test Filtering ASL
```bash
# Test con ASL che ha risultati
curl -X POST http://localhost:5005/webhooks/rest/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "sender": "test_asl_valid",
    "message": "attività del piano A1",
    "metadata": {"asl": "NA1"}
  }'

# Test con ASL che NON ha risultati
curl -X POST http://localhost:5005/webhooks/rest/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "sender": "test_asl_empty",
    "message": "attività del piano A1",
    "metadata": {"asl": "FAKE999"}
  }'

# Test senza metadata (comportamento default)
curl -X POST http://localhost:5005/webhooks/rest/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "sender": "test_no_metadata",
    "message": "attività del piano A1"
  }'
```

**Verifiche**:
- Con ASL valida: Risultati filtrati per quell'ASL
- Con ASL invalida: Messaggio chiaro "non trovato per la tua ASL"
- Senza metadata: Risultati non filtrati (comportamento originale)

#### Test 2.3: Verifica Performance
```bash
# Test tempo risposta con filtering
time curl -X POST http://localhost:5005/webhooks/rest/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "sender": "test_perf",
    "message": "stabilimenti del piano A32",
    "metadata": {"asl": "NA1"}
  }'
```

**Requisito Performance**: Response time deve rimanere < 2 secondi (come da CLAUDE.md)

---

### Test Phase 3: Integrazione End-to-End

#### Test 3.1: Via Frontend Go
```bash
# Assicurati che entrambi i servizi siano attivi
# Rasa: ./start_rasa.sh (in /opt/GiAs)
# Go: ./run.sh (in /opt/go_projects/rasa2web)

# Test tramite endpoint Go
curl -X POST http://localhost:8080/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "attività del piano A1",
    "sender": "test_integration",
    "asl": "NA1",
    "user_id": "123",
    "username": "mario.rossi"
  }'
```

**Verifica**: 
- Response contiene risultati filtrati per ASL NA1
- Log Go mostrano `RASA_SUCCESS`
- Log Rasa mostrano contesto estratto correttamente

#### Test 3.2: Test con User ID Reale
```bash
# Test con user_id che carica dati da CSV
curl -X GET "http://localhost:8080/?user_id=123&asl_name=NA1"

# Poi invia messaggio chat tramite UI web
# Verifica che ASL sia passata automaticamente
```

#### Test 3.3: Scenari Utente Reali

**Scenario 1**: Utente ASL NA1 cerca attività
```
User: "Quali sono le attività del piano A1?"
Expected: Lista attività filtrate per ASL NA1
```

**Scenario 2**: Utente ASL NA2 cerca stabilimenti
```
User: "Stabilimenti del piano A32"
Expected: Lista stabilimenti di competenza ASL NA2
```

**Scenario 3**: Utente senza ASL (caso edge)
```
User: (nessun asl_id in query string)
Expected: Risultati non filtrati (comportamento default)
```

---

## 📊 Deliverables

### Deliverable 1: Report Analisi Dataset
**File**: `/opt/GiAs/docs/dataset_asl_analysis.md`

Contenuto:
- Nome colonna ASL per ogni dataset
- Formato valori ASL (es. "NA1", "NAPOLI1", codice numerico)
- Statistiche: numero valori unici, presenza null
- Esempio valori reali

### Deliverable 2: Codice Modificato
**File modificati**:
- `/opt/GiAs/actions/actions.py` (con helper functions + action modificate)
- `/opt/GiAs/data/domain.yml` (con nuovi slots)

**Requisiti codice**:
- ✅ Helper functions ben documentate
- ✅ Logging dettagliato per debugging
- ✅ Gestione errori robusta (colonna mancante, ASL null, etc.)
- ✅ Backward compatibility (funziona anche senza metadata)

### Deliverable 3: Test Results
**File**: `/opt/GiAs/docs/integration_test_results.md`

Contenuto:
- Risultati test isolati (Phase 2)
- Risultati test integrazione (Phase 3)
- Performance metrics (response time prima/dopo)
- Screenshot/log di test scenari reali

### Deliverable 4: Documentazione Integrazione
**File**: `/opt/cross-project-docs/INTEGRATION.md`

Contenuto:
- Diagramma flusso richiesta (Go → Rasa → Response)
- Mapping metadata Go ↔ Slots Rasa
- Logica filtering implementata
- Esempi API calls con/senza metadata
- Troubleshooting comuni

---

## ⚠️ Note Importanti e Vincoli

### Performance
- Il sistema gestisce dataset grandi (61k+ record)
- Filtering per ASL deve essere efficiente (pandas vectorized operations)
- Target: < 2 secondi response time anche con filtering

### Backward Compatibility
- Sistema deve funzionare anche SENZA metadata (chiamate dirette a Rasa)
- Se metadata.asl non presente → comportamento originale (no filtering)
- Mai crashare se metadata mancanti

### Logging
- Ogni action deve loggare contesto utente all'inizio
- Log devono indicare chiaramente se filtering ASL è applicato
- Utilizzare logger esistente in actions.py

### Sicurezza
- Non loggare dati sensibili (codice_fiscale) in produzione
- Validare che asl_value sia safe per query (prevenire injection)

### Gestione Errori
```python
# Pattern da seguire per tutte le action:
try:
    # Logica filtering ASL
    filtered_df = filter_by_asl(df, asl, 'colonna_asl')
except ValueError as e:
    # Colonna non esiste - continua senza filtering
    logger.warning(f"ASL filtering skipped: {str(e)}")
    filtered_df = df
except Exception as e:
    # Errore inaspettato - log e continua senza filtering
    logger.error(f"ASL filtering error: {str(e)}", exc_info=True)
    filtered_df = df
```

---

## 🚀 Workflow Implementazione Suggerito

### Step 1: Preparazione
```bash
# Crea branch Git (se usato)
cd /opt/GiAs
git checkout -b feature/asl-filtering

# Backup modello corrente
cp -r models models_backup

# Attiva ambiente
source rasa-env/bin/activate
```

### Step 2: Analisi (Requisito 1)
```bash
# Esegui analisi dataset
python3 [script_Task_1.1]

# Documenta risultati
vim docs/dataset_asl_analysis.md
```

### Step 3: Implementazione (Requisiti 2, 3, 4)
```bash
# Modifica actions.py
vim actions/actions.py
# - Aggiungi helper functions
# - Modifica action esistenti

# Modifica domain.yml  
vim data/domain.yml
# - Aggiungi slots

# Sincronizza domain nella root (se necessario)
cp data/domain.yml ./domain.yml
```

### Step 4: Training e Deploy
```bash
# Riallena modello
rasa train

# Stop servizi
./stop_rasa.sh

# Start servizi
./start_rasa.sh

# Attendi 40s per caricamento completo
sleep 40
```

### Step 5: Testing (Test Phase 2)
```bash
# Esegui test isolati
[seguire Test Phase 2 completa]

# Documenta risultati
vim docs/integration_test_results.md
```

### Step 6: Integrazione (Test Phase 3)
```bash
# Avvia frontend Go
cd /opt/go_projects/rasa2web
./run.sh

# Esegui test end-to-end
[seguire Test Phase 3 completa]
```

### Step 7: Validazione Finale
```bash
# Verifica checklist
- [ ] Tutti i test passano
- [ ] Performance < 2s
- [ ] Backward compatibility verificata
- [ ] Logging funziona correttamente
- [ ] Documentazione completa

# Se OK: merge/deploy
# Se KO: rollback e debug
```

---

## 📞 Punti di Contatto e Decisioni Necessarie

### Decisioni da Prendere Prima di Implementare

#### Decisione 1: Nome Colonna ASL
**Domanda**: Qual è il nome esatto della colonna ASL in ogni dataset?
**Metodo**: Eseguire Task 1.1 (script analisi)
**Impatto**: Determina il parametro `asl_column_name` nelle chiamate a `filter_by_asl()`

#### Decisione 2: Action da Modificare
**Domanda**: Quali action oltre a `ActionPianoAttivita` e `ActionPianoStabilimenti` necessitano filtering?
**Metodo**: Review logica business con stakeholder
**Impatto**: Scope del lavoro

#### Decisione 3: Comportamento Default
**Domanda**: Se metadata.asl è null, sistema deve:
- A) Restituire tutti i risultati (no filtering)
- B) Chiedere all'utente di specificare ASL
- C) Restituire errore
**Raccomandazione**: Opzione A (backward compatibility)

#### Decisione 4: Gestione ASL Non Trovata
**Domanda**: Se filtering per ASL restituisce 0 risultati, sistema deve:
- A) Messaggio "nessun risultato per la tua ASL"
- B) Restituire comunque tutti i risultati
- C) Suggerire ASL alternative
**Raccomandazione**: Opzione A (più chiaro per utente)

---

## 📚 Riferimenti

### Documentazione Progetti
- `/opt/GiAs/CLAUDE.md` - Documentazione progetto Rasa
- `/opt/go_projects/rasa2web/CLAUDE.md` - Documentazione progetto Go
- Rasa Documentation: https://rasa.com/docs/rasa/
- Gin Framework: https://gin-gonic.com/docs/

### File Chiave
- `/opt/GiAs/actions/actions.py` - Custom actions da modificare
- `/opt/GiAs/data/domain.yml` - Configurazione dominio
- `/opt/go_projects/rasa2web/app/rasa_client.go` - Client HTTP Go
- `/opt/go_projects/rasa2web/data/personale.csv` - Dati utenti

### Log Files
- `/opt/GiAs/logs/action-server.log` - Log action server Rasa
- `/opt/GiAs/logs/main-server.log` - Log main server Rasa
- `/opt/go_projects/rasa2web/log/app.log` - Log applicazione Go

---

## ✅ Checklist Finale

Prima di considerare l'implementazione completa:

### Funzionalità
- [ ] Helper function `get_user_context()` implementata e testata
- [ ] Helper function `filter_by_asl()` implementata e testata
- [ ] `ActionPianoAttivita` modificata e testata
- [ ] `ActionPianoStabilimenti` modificata e testata
- [ ] Altre action necessarie modificate
- [ ] Slots aggiunti a `domain.yml`
- [ ] Modello Rasa riallenato

### Testing
- [ ] Test isolati Rasa con metadata passano
- [ ] Test isolati Rasa senza metadata passano (backward compatibility)
- [ ] Test con ASL valida restituisce risultati corretti
- [ ] Test con ASL invalida restituisce messaggio appropriato
- [ ] Test integrazione end-to-end Go→Rasa funziona
- [ ] Performance < 2s verificata
- [ ] Test con user_id reale da CSV funziona

### Documentazione
- [ ] Report analisi dataset completato
- [ ] Integration guide aggiornata
- [ ] Test results documentati
- [ ] CLAUDE.md aggiornato (se necessario)

### Deploy
- [ ] Backup modello originale creato
- [ ] Servizi Rasa riavviati con successo
- [ ] Servizio Go riavviato con successo
- [ ] Health check entrambi servizi OK
- [ ] Log non mostrano errori

---

## 🆘 Troubleshooting

### Problema: Metadata non arrivano a Rasa
**Sintomo**: Log action non mostrano contesto utente
**Check**: 
```bash
# Verifica log Go
tail -f /opt/go_projects/rasa2web/log/app.log | grep "RASA_SEND"
```
**Soluzione**: Verificare che frontend Go passi metadata correttamente

### Problema: Colonna ASL non trovata
**Sintomo**: `ValueError: Colonna 'asl' non trovata`
**Check**: Eseguire Task 1.1 per verificare nome colonna
**Soluzione**: Aggiornare `asl_column_name` nel codice

### Problema: Performance degradate
**Sintomo**: Response time > 2s
**Check**: 
```bash
# Profiling
python3 -m cProfile -s cumtime -m rasa shell
```
**Soluzione**: Ottimizzare filtering con pandas vectorized ops

### Problema: Backward compatibility rotta
**Sintomo**: Errori quando metadata non presenti
**Check**: Test con curl senza metadata
**Soluzione**: Verificare gestione `if asl:` prima di filtering

---

## 📝 Note per Claude Code

### Quando Lavori su /opt/GiAs:
- **SEMPRE** attiva environment prima: `source rasa-env/bin/activate`
- **SEMPRE** leggi `/opt/GiAs/CLAUDE.md` per contesto
- **MAI** modificare file direttamente in root, usa sempre `/data/`
- Dopo modifiche: train + restart (seguire checklist in CLAUDE.md)

### Quando Lavori su /opt/go_projects/rasa2web:
- **SEMPRE** leggi `/opt/go_projects/rasa2web/CLAUDE.md`
- **NON** modificare script .sh
- Test con curl prima di modifiche al frontend

### Cross-Project:
- Puoi creare symlink in workspace comune per visibilità
- Documenta sempre modifiche in `/opt/cross-project-docs/`
- Mantieni sincronizzati i CLAUDE.md se necessario

---

**Versione Documento**: 1.0  
**Data**: 2024-12-04  
**Autore**: Dante (con assistenza Claude)  
**Status**: READY FOR IMPLEMENTATION
