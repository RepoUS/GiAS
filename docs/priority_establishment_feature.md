# Feature: Sistema Priorità Controlli basato su Programmazione

**Data implementazione**: 9 Dicembre 2025
**Versione Rasa**: 3.1
**Modello**: 20251209-180119-stern-synth.tar.gz

## 📋 Overview

Sistema intelligente per identificare stabilimenti prioritari da controllare basandosi sui piani in ritardo rispetto alla programmazione della struttura utente.

## 🎯 Obiettivo

Fornire agli utenti una lista prioritaria di stabilimenti mai controllati, correlati ai piani di monitoraggio in ritardo per la loro specifica struttura organizzativa (UOC), utilizzando correlazioni statistiche tra piani e attività.

## 🔄 Flusso Logico

```
1. Identifica struttura utente (UOC) da user_id o ASL
   ↓
2. Filtra piani programmati vs eseguiti per quella struttura
   ↓
3. Calcola ritardi: piani dove (programmati > eseguiti)
   ↓
4. Correlazione statistica: piano → attività controllabili
   (da dataset vw_2025_eseguiti_filtered.csv)
   ↓
5. Matching: attività → stabilimenti mai controllati
   (da dataset osa_mai_controllati_con_linea_852-3_filtered.csv)
   ↓
6. Ordina per urgenza (ritardo maggiore = priorità maggiore)
   ↓
7. Restituisce top 15 stabilimenti prioritari
```

## 📊 Dataset Utilizzati

### 1. vw_diff_programmmati_eseguiti.csv
- **Righe**: 3,002
- **Colonne chiave**:
  - `piano`: Identificativo piano (es: A9_B, AO27)
  - `descrizione_indicatore`: Descrizione completa piano
  - `descrizione_uoc`: Unità Operativa Complessa
  - `programmati`: Numero controlli programmati
  - `eseguiti`: Numero controlli effettivamente eseguiti
- **Utilizzo**: Identificare piani in ritardo per struttura

### 2. vw_2025_eseguiti_filtered.csv
- **Righe**: 61,247
- **Colonne chiave**:
  - `descrizione_piano`: Descrizione piano
  - `attivita_cu`: Attività controllabile
- **Utilizzo**: Correlazione statistica piano → attività (groupby e count)

### 3. osa_mai_controllati_con_linea_852-3_filtered.csv
- **Righe**: 154,406
- **Colonne chiave**:
  - `attivita`: Tipologia attività stabilimento
  - `comune`, `indirizzo`: Localizzazione
  - `num_riconoscimento`, `n_reg`: Identificativi
  - `macroarea`, `aggregazione`: Categorizzazione
- **Utilizzo**: Matching attività → stabilimenti mai controllati

### 4. personale.csv (rasaweb/data/)
- **Righe**: ~5,000
- **Colonne chiave**:
  - `user_id`: ID utente
  - `asl`: ASL di appartenenza
  - `descrizione`: Struttura gerarchica (formato: "Dip → UOC → UOS")
  - `descrizione_area_struttura_complessa`: UOC
- **Utilizzo**: Identificare struttura organizzativa utente

## 🔧 Implementazione Tecnica

### Intent NLU: ask_priority_establishment

**File**: `/opt/GiAs/data/nlu.yml` (righe 205-221)

**Esempi training** (15):
```yaml
- intent: ask_priority_establishment
  examples: |
    - quale stabilimento dovrei controllare per primo?
    - quale stabilimento controllare per primo secondo la programmazione?
    - quale stabilimento è prioritario?
    - quali sono gli stabilimenti prioritari da controllare?
    - stabilimenti prioritari secondo programmazione
    - priorità controlli stabilimenti
    - quale stabilimento controllare con urgenza?
    - stabilimenti da controllare per primi
    - quali stabilimenti sono in ritardo nella programmazione?
    - suggerisci stabilimenti da controllare prioritari
    - dammi la lista prioritaria degli stabilimenti
    - quali stabilimenti hanno più urgenza di controllo?
    - stabilimenti prioritari per la mia struttura
    - quale osa controllare per primo?
    - osa prioritari da controllare
```

### Action: ActionPriorityEstablishment

**File**: `/opt/GiAs/actions/actions.py` (righe 1771-1930)

**Pseudocodice**:
```python
def run():
    # 1. Estrazione contesto utente
    metadata = tracker.latest_message.get('metadata')
    user_id = metadata.get('user_id')
    user_asl = metadata.get('asl')

    # 2. Caricamento dati utente da CSV
    personale_df = pd.read_csv("rasaweb/data/personale.csv")
    user_record = personale_df[personale_df['user_id'] == user_id]

    # 3. Estrazione UOC da struttura gerarchica
    user_structure = user_record['descrizione']  # "Dip → UOC → UOS"
    structure_parts = user_structure.split('->')
    uoc_name = structure_parts[1].strip()  # Es: "UNITA' OPERATIVA COMPLESSA SERVIZIO..."

    # 4. Filtro piani per UOC
    diff_filtered = diff_prog_eseg_df[
        diff_prog_eseg_df['descrizione_uoc'].str.contains(uoc_name, case=False)
    ]

    # 5. Calcolo ritardi
    diff_filtered['diff'] = diff_filtered['programmati'] - diff_filtered['eseguiti']
    delayed_piani = diff_filtered[diff_filtered['diff'] > 0]
    delayed_piani = delayed_piani.sort_values('diff', ascending=False)

    # 6. Correlazione piano → attività
    piano_attivita_corr = controlli_df.groupby(
        ['descrizione_piano', 'attivita_cu']
    ).size().reset_index(name='count')

    # 7. Per ogni piano in ritardo, trova attività correlate
    for delayed_row in delayed_piani.head(10):
        piano_id = delayed_row['piano']

        related_activities = piano_attivita_corr[
            piano_attivita_corr['descrizione_piano'].str.contains(piano_id)
        ].head(5)

        # 8. Per ogni attività, trova stabilimenti mai controllati
        for act_row in related_activities:
            attivita = act_row['attivita_cu']

            osa_match = osa_mai_controllati_df[
                osa_mai_controllati_df['attivita'].str.contains(attivita, case=False)
            ]

            # Aggiungi a lista prioritaria
            for osa_row in osa_match.head(3):
                priority_osa.append({
                    'piano': delayed_row['piano'],
                    'diff': delayed_row['diff'],
                    'attivita': attivita,
                    'comune': osa_row['comune'],
                    'indirizzo': osa_row['indirizzo'],
                    'num_riconoscimento': osa_row['num_riconoscimento'],
                    'macroarea': osa_row['macroarea']
                })

    # 9. Deduplica e limita a top 15
    priority_df = pd.DataFrame(priority_osa).drop_duplicates(subset=['num_riconoscimento'])
    priority_df = priority_df.head(15)

    # 10. Formatta risposta
    response = format_priority_response(priority_df, user_asl, uoc_name, len(delayed_piani))

    return response
```

**Gestione Errori**:
- ASL non trovata: messaggio errore con richiesta credenziali
- Struttura non identificata: messaggio errore per ASL specifica
- Nessun ritardo: messaggio positivo "✅ Non ci sono ritardi"
- Nessuno stabilimento trovato: messaggio informativo
- Exception generale: traceback completo in log, messaggio generico utente

### Configurazione Domain

**File**: `/opt/GiAs/data/domain.yml`

**Intent** (riga 40):
```yaml
intents:
  # ... altri intent ...
  - ask_priority_establishment
```

**Action** (riga 175):
```yaml
actions:
  # ... altre actions ...
  - action_priority_establishment
```

### Stories e Rules

**File**: `/opt/GiAs/data/stories.yml` (righe 48-58)
```yaml
- story: priority establishment query
  steps:
  - intent: ask_priority_establishment
  - action: action_priority_establishment

- story: greet and priority establishment
  steps:
  - intent: greet
  - action: utter_greet
  - intent: ask_priority_establishment
  - action: action_priority_establishment
```

**File**: `/opt/GiAs/data/rules.yml` (righe 37-40)
```yaml
- rule: Gestisci richieste stabilimenti prioritari
  steps:
  - intent: ask_priority_establishment
  - action: action_priority_establishment
```

## 📱 Integrazione RasaWeb

### Domanda Predefinita

**File**: `/opt/GiAs/rasaweb/config/config.json` (righe 47-54)
```json
{
  "id": "d5",
  "text": "Quale stabilimento dovrei controllare per primo secondo la programmazione?",
  "title": "Stabilimenti mai controllati collegati ai piani in ritardo per la tua struttura (basato su correlazione statistica piano-attività)",
  "question": "quale stabilimento dovrei controllare per primo secondo la programmazione?",
  "category": "priorita",
  "order": 5
}
```

## 📈 Performance

- **Response Time**: ~2-4 secondi
- **Elaborazione**:
  - Filtro UOC: ~636 righe
  - Piani in ritardo: ~178 piani
  - Correlazioni piano-attività: ~2,124 record
  - Stabilimenti candidati: variabile (10-50)
- **Memoria**: Incremento trascurabile (~50MB per dataframe temporanei)

## 🧪 Test

### Test Manuale
```bash
curl -X POST http://localhost:5005/webhooks/rest/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "sender": "test_user",
    "message": "quale stabilimento dovrei controllare per primo?",
    "metadata": {
      "user_id": "42145",
      "asl": "AVELLINO"
    }
  }'
```

**Output atteso**:
```json
[
  {"recipient_id": "test_user", "text": "**📋 Stabilimenti Prioritari da Controllare**"},
  {"recipient_id": "test_user", "text": "**ASL:** AVELLINO\n**Struttura:** UNITA' OPERATIVA COMPLESSA SERVIZIO IGIENE DEGLI ALIMENTI E DELLA NUTRIZIONE\n**Piani in ritardo:** 178"},
  {"recipient_id": "test_user", "text": "**🎯 Top 15 Stabilimenti Prioritari (mai controllati):**"},
  {"recipient_id": "test_user", "text": "*(Ordinati per urgenza programmazione e correlazione statistica)*"},
  ...
]
```

### Casi Edge Testati

1. ✅ **Utente senza ASL**: Messaggio errore appropriato
2. ✅ **UOC senza ritardi**: Messaggio positivo
3. ✅ **Nessuno stabilimento correlato**: Messaggio informativo
4. ✅ **Piani multipli in ritardo**: Prioritizzazione corretta
5. ✅ **Deduplica stabilimenti**: Nessun duplicato in output

## 🔍 Logging e Debug

**Log keys da cercare**:
```
[ActionPriorityEstablishment] user_id=X, user_asl=Y
[ActionPriorityEstablishment] user_structure=...
[ActionPriorityEstablishment] diff_filtered rows: N
[ActionPriorityEstablishment] delayed_piani: N
[ActionPriorityEstablishment] piano_attivita correlations: N
[ActionPriorityEstablishment] priority_osa candidates: N
```

**Errori comuni**:
- `KeyError: 'piano'`: Colonna mancante in dataset (verificare nome colonna)
- `'list' object has no attribute 'empty'`: Errore tipo (usare DataFrame non list)
- `UserWarning: This pattern is interpreted as a regular expression`: Normale per str.contains()

## 📚 Riferimenti

- **Dataset source**: Sistema GISA regionale
- **Algoritmo correlazione**: Statistical frequency-based matching
- **Prioritization logic**: Linear scoring basato su ritardo numerico

## 🚀 Future Improvements

1. **Machine Learning**: Modello predittivo per probabilità rischio
2. **Temporal Analysis**: Trend ritardi nel tempo
3. **Geographic Clustering**: Ottimizzazione route controlli
4. **Integration**: Export pianificazione verso sistemi esterni
5. **Feedback Loop**: Aggiornamento priorità post-controllo
