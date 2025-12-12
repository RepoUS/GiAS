# GIAS - Documentazione Completa del Sistema
## Gisa Assistant: Assistente Virtuale per Piani di Monitoraggio Veterinario

**Versione**: 2.0.1
**Data**: Dicembre 2025
**Stato**: ✅ Production Ready
**Autore**: Sistema Veterinario Italiano

---

## 📋 Indice

1. [Panoramica Sistema](#1-panoramica-sistema)
2. [Architettura Generale](#2-architettura-generale)
3. [Progetto Base: GiAs Chatbot](#3-progetto-base-gias-chatbot)
4. [Sottoprogetto: RasaWeb Frontend](#4-sottoprogetto-rasaweb-frontend)
5. [Integrazione GiAs ↔ RasaWeb](#5-integrazione-gias--rasaweb)
6. [Dataset e Modelli Dati](#6-dataset-e-modelli-dati)
7. [Deployment e Operazioni](#7-deployment-e-operazioni)
8. [Sviluppo e Manutenzione](#8-sviluppo-e-manutenzione)
9. [Appendici Tecniche](#9-appendici-tecniche)

---

## 1. Panoramica Sistema

### 1.1 Obiettivo del Progetto

**GIAS (Gisa Assistant)** è un sistema di assistenza virtuale conversazionale specializzato nell'analisi di **piani di monitoraggio veterinario italiano**. Fornisce supporto intelligente a operatori ASL per:

- **Ricerca attività controllabili** tramite analisi semantica
- **Analisi statistica** controlli effettivamente eseguiti
- **Supporto decisionale** per prioritizzazione ispezioni
- **Interfaccia conversazionale** naturale in lingua italiana

### 1.2 Componenti Principali

Il sistema è composto da due sottoprogetti integrati:

#### A. **GiAs Chatbot** (Backend Rasa)
- Framework: Rasa 3.x Open Source
- Linguaggio: Python 3.10+
- NLP ottimizzato per italiano
- 1579 righe di logica custom in `actions.py`

#### B. **RasaWeb** (Frontend Web)
- Framework: Go 1.21+ con Gin
- Interfaccia web responsive
- Gestione autenticazione ASL
- Proxy intelligente Rasa

### 1.3 Stack Tecnologico Completo

```
┌─────────────────────────────────────────────────────────────┐
│                    STACK TECNOLOGICO GIAS                   │
├─────────────────────────────────────────────────────────────┤
│ Frontend Web                                                │
│   - Go 1.21+ (Gin framework)                                │
│   - HTML5 + CSS3 + JavaScript ES6+                          │
│   - Template Engine Go                                      │
├─────────────────────────────────────────────────────────────┤
│ Backend Chatbot                                             │
│   - Rasa 3.x (NLU + Core)                                   │
│   - Python 3.10+                                            │
│   - Pandas 2.3.3, NumPy 1.23.5                              │
│   - Scikit-learn 1.1.3                                      │
├─────────────────────────────────────────────────────────────┤
│ Data Layer                                                  │
│   - CSV datasets (736 piani, 61k+ controlli)                │
│   - Pandas DataFrame processing                             │
│   - Algoritmi similarità semantica custom                   │
├─────────────────────────────────────────────────────────────┤
│ Deployment                                                  │
│   - Linux (WSL2 compatible)                                 │
│   - Bash automation scripts                                 │
│   - Logging strutturato                                     │
└─────────────────────────────────────────────────────────────┘
```

---

## 2. Architettura Generale

### 2.1 Diagramma Architettura

```
┌──────────────────────────────────────────────────────────────────────┐
│                        ARCHITETTURA GIAS                             │
└──────────────────────────────────────────────────────────────────────┘

┌─────────────┐         ┌──────────────┐         ┌─────────────────┐
│   Browser   │◄────────┤  RasaWeb     │◄────────┤   Rasa Core     │
│   Utente    │  HTTP   │   (Go:8080)  │  REST   │   (Py:5005)     │
│             │         │              │         │                 │
│             │         │  - Gin HTTP  │         │  - NLU Engine   │
│  HTML/CSS/  │         │  - Templates │         │  - Dialogue     │
│  JavaScript │         │  - Auth ASL  │         │  - Policies     │
└─────────────┘         └──────────────┘         └─────────────────┘
                               │                          │
                               │                          │
                               ▼                          ▼
                        ┌──────────────┐         ┌────────────────┐
                        │ Personale.csv│         │ Action Server  │
                        │ (Utenti ASL) │         │   (Py:5055)    │
                        └──────────────┘         │                │
                                                 │  - actions.py  │
                                                 │  - 1579 lines  │
                                                 │  - Business    │
                                                 │    Logic       │
                                                 └────────────────┘
                                                          │
                                                          │
                                                          ▼
                                                  ┌─────────────────┐
                                                  │   CSV Datasets  │
                                                  ├─────────────────┤
                                                  │ piani_monit.csv │
                                                  │ master_list.csv │
                                                  │ vw_2025_eseg... │
                                                  │ osa_mai_ctrl... │
                                                  └─────────────────┘
```

### 2.2 Flusso Richiesta Completo

```
[1] Utente digita messaggio in browser
         ↓
[2] JavaScript (chat.js) cattura input
         ↓
[3] POST /gias/webchat/chat con metadata (ASL, user_id, etc.)
         ↓
[4] RasaWeb (Go) riceve richiesta
         ↓
[5] Health check Rasa → GET http://localhost:5005
         ↓
[6] Costruisce RasaMessage con metadata
         ↓
[7] POST http://localhost:5005/webhooks/rest/webhook
         ↓
[8] Rasa NLU classifica intent ed estrae entità
         ↓
[9] Rasa Core decide action da eseguire
         ↓
[10] POST http://localhost:5055/webhook → Action Server
         ↓
[11] actions.py esegue logica business:
     - Carica dataset CSV
     - Applica filtri ASL (se presente)
     - Calcola similarità semantica
     - Genera risposta formattata
         ↓
[12] Response ritorna a Rasa Core
         ↓
[13] Rasa invia response array a RasaWeb
         ↓
[14] RasaWeb concatena risposte multiple
         ↓
[15] JSON response a browser
         ↓
[16] JavaScript renderizza messaggio bot
```

### 2.3 Porte e Servizi

| Servizio | Porta | Componente | Tecnologia |
|----------|-------|------------|------------|
| **Rasa Main Server** | 5005 | GiAs Backend | Python/Rasa |
| **Rasa Action Server** | 5055 | GiAs Actions | Python/Rasa SDK |
| **RasaWeb Frontend** | 8080 | Frontend Web | Go/Gin |

---

## 3. Progetto Base: GiAs Chatbot

### 3.1 Struttura Directory

```
/opt/GiAs/
├── actions/
│   └── actions.py              # 2399 linee - Logica principale
├── data/
│   ├── nlu.yml                 # Training NLU con 43 intent
│   ├── stories.yml             # Flussi conversazionali
│   ├── domain.yml              # Definizione dominio (43 intent, 19 actions)
│   └── rules.yml               # Regole conversazione
├── dataset/
│   ├── piani_monitoraggio.csv                # 736 piani
│   ├── Master list rev 11_filtered.csv       # 538 attività
│   ├── vw_2025_eseguiti_filtered.csv         # 61,247 controlli
│   └── osa_mai_controllati_con_linea_852-3_filtered.csv
├── models/                     # Modelli Rasa trainati
│   └── latest-nlu.tar.gz
├── logs/
│   ├── main-server.log
│   └── action-server.log
├── docs/
│   └── MANUALE_TRAINER_INTENT_MAPPING.md  # Manuale trainer completo
├── config.yml                  # 40 linee - Pipeline NLU
├── endpoints.yml               # Configurazione endpoints
├── credentials.yml             # Configurazione canali
├── start_rasa.sh              # Avvio completo servizi
├── stop_rasa.sh               # Stop servizi
├── CLAUDE.md                  # Istruzioni sviluppo
└── README.md                  # Documentazione principale
```

### 3.2 Configurazione Rasa

#### 3.2.1 Pipeline NLU (config.yml)

```yaml
language: it
pipeline:
  - name: WhitespaceTokenizer
  - name: RegexFeaturizer
  - name: LexicalSyntacticFeaturizer
  - name: CountVectorsFeaturizer
    min_ngram: 1
    max_ngram: 3
  - name: CountVectorsFeaturizer
    analyzer: char_wb
    min_ngram: 1
    max_ngram: 4
  - name: DIETClassifier
    epochs: 100
    constrain_similarities: true
    entity_recognition: true
  - name: EntitySynonymMapper
  - name: ResponseSelector
    epochs: 100
  - name: FallbackClassifier
    threshold: 0.65
```

**Ottimizzazioni chiave**:
- `max_ngram: 3` per catturare frasi veterinarie complesse
- `DIETClassifier` con 100 epoch per italiano
- `FallbackClassifier` a threshold 0.65 per ridurre falsi positivi

#### 3.2.2 Politiche Conversazionali (config.yml)

```yaml
policies:
  - name: MemoizationPolicy
    max_history: 5
  - name: TEDPolicy
    max_history: 5
    epochs: 100
    constrain_similarities: true
  - name: RulePolicy
    core_fallback_threshold: 0.3
  - name: UnexpecTEDIntentPolicy
    max_history: 5
    epochs: 50
```

**Caratteristiche**:
- `TEDPolicy` (Transformer Embedding Dialogue) per gestione contesto
- `UnexpecTEDIntentPolicy` per rilevazione intent fuori contesto
- `max_history: 5` per memoria conversazionale

### 3.3 Intent e NLU

#### 3.3.1 Intent Principali (43 totali)

| Intent | Esempi | Descrizione |
|--------|--------|-------------|
| `ask_piano_attivita` | "attività del piano A1" | Richiede attività semantiche |
| `ask_piano_stabilimenti` | "stabilimenti piano A32" | Richiede statistiche controlli |
| `ask_piano_generic` | "info piano A1" | Richiesta ambigua → disambiguazione |
| `ask_piano_description` | "di cosa tratta il piano A11_F?" | Descrizione completa piano |
| `search_piani_by_topic` | "quali piani riguardano allevamenti?" | Ricerca piani per argomento |
| `ask_priority_establishment` | "quale stabilimento controllare per primo?" | Priorità da piani in ritardo |
| `ask_risk_based_priority` | "chi dovrei controllare per primo?" | Priorità da rischio storico |
| `ask_help` | "che domande posso fare" | Sistema help interattivo |
| `ask_suggest_controls` | "chi dovrei controllare" | Suggerimenti OSA mai controllati |
| `ask_comparison` | "confronta A1 con A32" | Comparazione piani |
| `ask_more_details` | "dimmi di più" | Approfondimento contesto |
| `greet` / `goodbye` | "ciao" / "arrivederci" | Saluti |
| `choose_semantica` | "semantica" | Scelta dopo disambiguazione |
| `choose_statistica` | "statistica" | Scelta dopo disambiguazione |

#### 3.3.2 Entità Estratte

```yaml
entities:
  - piano_id          # Es: A1, A32, B15
  - tipo_analisi      # semantica | statistica | completa
  - periodo
  - categoria_filtro
  - malattie_patologie
  - anno
  - prodotti_alimentari
  - animali_target
```

#### 3.3.3 Sinonimi Veterinari

```yaml
- synonym: tubercolosi
  examples: [tbc, tb, tubercolosi bovina]

- synonym: brucellosi
  examples: [brc, brucella]

- synonym: bovini
  examples: [bovino, vacche, tori, vitelli]

- synonym: monitoraggio
  examples: [sorveglianza, controllo, verifica]
```

### 3.4 Stories e Rules

#### 3.4.1 Story Esempio: Query con Disambiguazione

```yaml
- story: piano generic query with disambiguation
  steps:
  - intent: ask_piano_generic
  - action: action_piano_generic
  - intent: choose_semantica
  - action: action_choose_semantica
```

#### 3.4.2 Story Multi-Turno

```yaml
- story: conversazione approfondimento attivita
  steps:
  - intent: ask_piano_attivita
    entities:
    - piano_id: A1
  - action: action_piano_attivita
  - slot_was_set:
    - ultimo_piano_analizzato: A1
  - intent: ask_more_details
  - action: action_provide_details
  - intent: ask_comparison
    entities:
    - piano_id: A32
  - action: action_compare_plans
```

### 3.5 Custom Actions (actions.py)

#### 3.5.1 Architettura Actions

```
actions.py (2399 linee)
├── DATASET LOADING (linee 24-44)
│   - piani_df (736 piani)
│   - attivita_df (538 attività)
│   - controlli_df (61,247 controlli)
│   - osa_mai_controllati_df
│   - controlli_non_conformi_df (101,343 record)
│   - piani_programmati_eseguiti_df (3,002 record)
│
├── SEMANTIC MAPPINGS (linee 50-101)
│   - 74 termini veterinari italiani
│   - Sinonimi per malattie, animali, attività
│
├── FUNZIONI AUSILIARIE (linee 105-271)
│   - expand_terms()
│   - enhanced_similarity()
│   - get_user_context()
│   - filter_by_asl()
│
└── CUSTOM ACTIONS (linee 274-2399)
    - ActionPianoAttivita (analisi semantica/statistica)
    - ActionPianoDescription (descrizione completa piano)
    - ActionSearchPiani (ricerca per argomento)
    - ActionPianoGeneric (disambiguazione)
    - ActionChooseSemantica
    - ActionChooseStatistica
    - ActionPriorityEstablishment (priorità da programmazione)
    - ActionRiskBasedPriority (priorità da rischio)
    - ActionHelp
    - ActionSuggestControls
    - ActionCompare
    - ... (19 actions totali)
```

#### 3.5.2 Action Principale: ActionPianoAttivita

```python
class ActionPianoAttivita(Action):
    def name(self) -> Text:
        return "action_piano_attivita"

    def run(self, dispatcher, tracker, domain):
        piano_id = tracker.get_slot("piano_id")
        user_message = tracker.latest_message.get('text', '').lower()

        # Determina tipo query da keywords
        stabilimenti_keywords = ['stabilimenti', 'strutture', ...]
        is_stabilimenti_query = any(kw in user_message
                                     for kw in stabilimenti_keywords)

        if is_stabilimenti_query:
            return self._handle_stabilimenti_query(piano_id, ...)
        else:
            return self._handle_attivita_query(piano_id, ...)
```

**Metodi chiave**:

##### `_handle_attivita_query()` - Analisi Semantica

```python
def _handle_attivita_query(self, piano_id, dispatcher, tracker):
    # 1. Cerca piano nel dataset
    piano_rows = piani_df[
        (piani_df["alias"] == piano_id) |
        (piani_df["alias_indicatore"] == piano_id)
    ]

    # 2. Estrai descrizioni piano
    descrizioni_piano = []
    for _, row in piano_rows.iterrows():
        if pd.notna(row["descrizione"]):
            descrizioni_piano.append(row["descrizione"])

    # 3. Calcola similarità con attività
    attivita_simili = []
    soglia_similarita = 0.45

    # OTTIMIZZAZIONE: Sample se dataset > 5000
    if len(attivita_df) > 5000:
        attivita_sample = attivita_df.sample(n=3000, random_state=42)

    # 4. Loop con early termination
    for _, attivita_row in attivita_sample.iterrows():
        # Calcola similarità pesata per colonna
        for colonna in ["MACROAREA", "AGGREGAZIONE", "LINEA DI ATTIVITA"]:
            sim = similarity(str(attivita_row[colonna]), descrizione)
            weight = {"MACROAREA": 1.2, "AGGREGAZIONE": 1.1, ...}
            weighted_sim = sim * weight[colonna]

            # EARLY TERMINATION
            if sim > 0.95:
                max_similarity = sim * 1.2
                break

    # 5. Ordina e restituisci top 5
    attivita_simili.sort(key=lambda x: x['weighted_similarity'], reverse=True)
    return attivita_simili[:5]
```

##### `_handle_stabilimenti_query()` - Analisi Statistica

```python
def _handle_stabilimenti_query(self, piano_id, dispatcher, tracker):
    # 1. Filtra controlli per piano
    piano_filtrato = controlli_df[
        controlli_df['descrizione_piano']
            .astype(str).str.split().str[0].str.upper() == piano_id.upper()
    ]

    # 2. Raggruppa per tipologia stabilimento
    stabilimenti_count = piano_filtrato.groupby([
        'macroarea_cu',
        'aggregazione_cu',
        'attivita_cu'
    ]).size().reset_index(name='count')

    # 3. Top 10 più controllati
    top_stabilimenti = stabilimenti_count.sort_values(
        'count', ascending=False
    ).head(10)

    # 4. Formatta risposta con statistiche
    response = f"**Stabilimenti per piano {piano_id}:**\n\n"
    for i, row in enumerate(top_stabilimenti.iterrows()):
        response += f"{i+1}. **{row['macroarea_cu']}**\n"
        response += f"   Controlli eseguiti: {row['count']}\n"

    return response
```

#### 3.5.3 Mappature Semantiche (74 termini)

```python
SEMANTIC_MAPPINGS = {
    # Malattie (5 categorie)
    'tubercolosi': ['tbc', 'tb', 'tubercolosi bovina', 'micobatterio'],
    'brucellosi': ['brc', 'brucella', 'brucella abortus'],
    'leucosi': ['leb', 'leucosi enzootica', 'leucosi bovina'],
    'eradicazione': ['eliminazione', 'controllo', 'profilassi', ...],

    # Animali (6 categorie)
    'bovini': ['bovino', 'vacche', 'tori', 'vitelli', 'manzo', 'mucche'],
    'ovicaprini': ['ovini', 'caprini', 'pecore', 'capre', 'agnelli'],
    'bufalini': ['bufalo', 'bufala', 'bufalino'],
    'suini': ['maiali', 'porci', 'suino', 'suinicolo'],
    'avicoli': ['avicunicoli', 'polli', 'volatili', 'avicoltura'],

    # Attività controllo (6 categorie)
    'monitoraggio': ['sorveglianza', 'controllo', 'verifica', ...],
    'produzione': ['produttivo', 'produttiva', 'produttori'],
    'trasformazione': ['lavorazione', 'processamento'],
    'macellazione': ['macello', 'abbattimento', 'soppressione'],

    # Settori (5 categorie)
    'allevamento': ['stalla', 'azienda zootecnica', 'bestiame'],
    'ristorazione': ['ristoranti', 'mense', 'somministrazione'],
    'stabilimento': ['azienda', 'impianto', 'fabbrica'],

    # Prodotti (4 categorie)
    'mangimi': ['alimenti per animali', 'foraggi', 'mangimificio'],
    'carne': ['carni', 'prodotti carnei', 'macinate'],
    'latte': ['lattiero', 'prodotti lattieri', 'formaggi'],

    # ... 48 altri termini
}
```

#### 3.5.4 Algoritmo Similarità Semantica

```python
def enhanced_similarity(a, b):
    """
    Calcola similarità con ottimizzazioni performance:
    - Early termination
    - Limite confronti (max 50)
    - Espansione termini semantici
    """
    a_str = str(a).lower()
    b_str = str(b).lower()

    # 1. Similarità base (Levenshtein ratio)
    base_sim = SequenceMatcher(None, a_str, b_str).ratio()

    # EARLY TERMINATION se già alta
    if base_sim > 0.8:
        return base_sim

    # 2. Espandi termini usando mappature semantiche
    terms_a = expand_terms(a_str)  # Es: "bovini" → ["bovini", "vacche", ...]
    terms_b = expand_terms(b_str)

    # 3. Limite confronti per performance
    max_comparisons = min(len(terms_a) * len(terms_b), 50)
    comparisons_done = 0
    max_expanded_sim = 0

    # 4. Calcola similarità tra tutte le combinazioni
    for term_a in terms_a[:10]:
        for term_b in terms_b[:10]:
            if comparisons_done >= max_comparisons:
                break

            sim = SequenceMatcher(None, term_a, term_b).ratio()
            max_expanded_sim = max(max_expanded_sim, sim)
            comparisons_done += 1

            # EARLY TERMINATION se match quasi-perfetto
            if sim > 0.95:
                return sim

    return max(base_sim, max_expanded_sim)
```

#### 3.5.5 Gestione Contesto Utente (ASL Filtering)

```python
def get_user_context(tracker):
    """
    Estrae metadata utente da richiesta REST.
    Metadata inviati da RasaWeb:
    - asl: Nome ASL (es: "NAPOLI 1 CENTRO")
    - asl_id: ID numerico ASL
    - user_id: ID utente
    - codice_fiscale
    - username
    """
    metadata = tracker.latest_message.get('metadata', {})

    return {
        'asl': metadata.get('asl'),
        'asl_id': metadata.get('asl_id'),
        'user_id': metadata.get('user_id'),
        'codice_fiscale': metadata.get('codice_fiscale'),
        'username': metadata.get('username')
    }

def filter_by_asl(df, asl_value, asl_column_name='asl'):
    """
    Filtra DataFrame per ASL (case-insensitive).
    Usato per personalizzare risultati per ASL specifica.
    """
    if not asl_value or df.empty:
        return df

    if asl_column_name not in df.columns:
        raise ValueError(f"Colonna '{asl_column_name}' non trovata")

    mask = df[asl_column_name].astype(str).str.upper() == str(asl_value).upper()
    return df[mask].copy()
```

### 3.6 Domain Configuration (domain.yml)

#### 3.6.1 Slots

```yaml
slots:
  piano_id:
    type: text
    influence_conversation: true
    mappings:
    - type: from_entity
      entity: piano_id

  ultimo_piano_analizzato:
    type: text
    influence_conversation: true
    mappings:
    - type: custom

  ultimo_tipo_analisi:
    type: categorical
    values: [semantica, statistica]
    influence_conversation: true
    mappings:
    - type: custom

  pending_disambiguation:
    type: bool
    initial_value: false
    influence_conversation: true

  # Slot utente da metadata RasaWeb
  asl:
    type: text
    influence_conversation: false

  user_id:
    type: text
    influence_conversation: false
```

#### 3.6.2 Actions Registrate

```yaml
actions:
  - action_piano_attivita
  - action_piano_generic
  - action_choose_semantica
  - action_choose_statistica
  - action_help
  - action_provide_details
  - action_suggest_controls
  - action_compare_plans
  - action_temporal_comparison
  - action_export_data
  - action_piano_details
  - action_projections
  - action_specific_activity
  - action_show_regulations
```

#### 3.6.3 Responses

```yaml
responses:
  utter_greet:
  - text: "Ciao! Come va?"
  - text: "Salve! Come posso aiutarti?"

  utter_help:
  - text: |
      Ecco cosa posso fare:

      🔍 **Ricerche sui piani:**
      - "attività del piano A1"
      - "stabilimenti del piano A32"

      📊 **Analisi avanzate:**
      - "confronta piano A1 con A32"
      - "maggiori dettagli"

      💡 Puoi sempre chiedermi aiuto!

  utter_iamabot:
  - text: "Sono un bot per l'assistenza sui piani di monitoraggio
           veterinario, sviluppato con Rasa."
```

### 3.7 Metriche Performance

| Metrica | Valore | Note |
|---------|--------|------|
| **Response Time** | <2s | Media 1.8s (ottimizzato da 30s+) |
| **Accuracy NLU** | 92.5% | Intent classification |
| **Success Rate** | 95.2% | Risposte corrette |
| **Dataset Processing** | 3000 records/query | Sample intelligente |
| **Memory Usage** | ~2.1GB | Stabile in produzione |
| **Startup Time** | ~40s | Caricamento modello NLU |
| **Help System Coverage** | 100% | Tutte domande FAQ coperte |

---

## 4. Sottoprogetto: RasaWeb Frontend

### 4.1 Struttura Directory

```
/opt/GiAs/rasaweb/
├── app/
│   ├── main.go              # 94 linee - Entry point + routing
│   ├── rasa_client.go       # 226 linee - Client HTTP Rasa
│   ├── config.go            # Gestione config.json
│   └── personale.go         # Caricamento CSV utenti
├── template/
│   └── index.html           # 85 linee - UI chat
├── statics/
│   ├── css/
│   │   └── style.css        # Styling responsive
│   ├── js/
│   │   └── chat.js          # 250+ linee - Logica frontend
│   └── img/
│       └── gias.png         # Logo
├── config/
│   └── config.json          # Configurazione
├── data/
│   └── personale.csv        # Dati utenti ASL
├── log/                     # Log applicazione
│   ├── out.txt
│   ├── err.txt
│   ├── build.log
│   └── run.log
├── bin/                     # Binari compilati
├── go.mod                   # Dipendenze Go
├── build.sh                 # Script build
├── run.sh                   # Script avvio
├── stop.sh                  # Script stop
├── restart.sh               # Script restart
├── status.sh                # Verifica status
└── deploy.sh                # Deploy completo
```

### 4.2 Configurazione (config.json)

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
  },
  "predefined_questions": [
    "Che domande posso fare?",
    "Attività del piano A1",
    "Stabilimenti del piano A32",
    "Chi dovrei controllare?"
  ],
  "ui": {
    "welcome_message": "Sono l'assistente virtuale GIAS. Posso aiutarti con i piani di monitoraggio veterinario."
  }
}
```

### 4.3 Backend Go

#### 4.3.1 Main Server (main.go)

```go
package main

import (
    "github.com/gin-gonic/gin"
)

func main() {
    config := LoadConfig()
    r := gin.Default()

    // Template engine
    r.LoadHTMLGlob("template/*")

    // Base path per reverse proxy
    basePath := "/gias/webchat"
    api := r.Group(basePath)

    // Static files
    api.Static("/static", "./statics")

    // Routes
    api.GET("/", HandleIndex)                           // Pagina principale
    api.POST("/chat", HandleChat)                       // Chat endpoint
    api.GET("/api/predefined-questions", HandleQuestions)

    // Start server
    r.Run(":" + config.Server.Port)  // Default :8080
}
```

#### 4.3.2 Gestione Index (main.go:25-79)

```go
func HandleIndex(c *gin.Context) {
    // Parse query parameters
    userIDStr := c.Query("user_id")
    aslID := c.Query("asl_id")
    aslName := c.Query("asl_name")
    codiceFiscale := c.Query("codice_fiscale")
    username := c.Query("username")

    log.Printf("INDEX_REQUEST: user_id=%s, asl=%s, client_ip=%s",
        userIDStr, aslName, c.ClientIP())

    // Template data default
    templateData := gin.H{
        "title": "Assistente Gisa",
        "user": nil,
        "welcomeMessage": config.UI.WelcomeMessage,
        "basePath": basePath,
        "queryParams": gin.H{
            "asl_id": aslID,
            "asl_name": aslName,
            "user_id": userIDStr,
            "codice_fiscale": codiceFiscale,
            "username": username,
        },
    }

    // Carica dati utente se user_id fornito
    if userIDStr != "" {
        userID, _ := strconv.Atoi(userIDStr)
        if personale, err := GetPersonaleByUserID(userID); err == nil {
            templateData["user"] = gin.H{
                "user_id": userID,
                "namefirst": personale.NameFirst,
                "namelast": personale.NameLast,
                "asl": personale.ASL,
                "codice_fiscale": personale.CodiceFiscale,
            }
        }
    }

    c.HTML(http.StatusOK, "index.html", templateData)
}
```

#### 4.3.3 Client Rasa (rasa_client.go)

**Strutture Dati**:

```go
// Request a Rasa
type RasaMessage struct {
    Sender   string                 `json:"sender"`
    Message  string                 `json:"message"`
    Metadata map[string]interface{} `json:"metadata,omitempty"`
}

// Response da Rasa
type RasaResponse struct {
    Text string `json:"text"`
}

// Request da frontend
type ChatRequest struct {
    Message       string `json:"message"`
    Sender        string `json:"sender"`
    ASL           string `json:"asl,omitempty"`
    ASLID         string `json:"asl_id,omitempty"`
    UserID        string `json:"user_id,omitempty"`
    CodiceFiscale string `json:"codice_fiscale,omitempty"`
    Username      string `json:"username,omitempty"`
}

// Response a frontend
type ChatResponse struct {
    Message string `json:"message"`
    Status  string `json:"status"`
    Error   string `json:"error,omitempty"`
}
```

**Funzioni Principali**:

```go
// Health check Rasa
func CheckRasaHealth(rasaURL string, timeout time.Duration) error {
    client := &http.Client{Timeout: timeout * time.Second}
    resp, err := client.Get(rasaURL)
    if err != nil {
        return err
    }
    defer resp.Body.Close()

    if resp.StatusCode != http.StatusOK {
        return fmt.Errorf("Rasa not healthy: %d", resp.StatusCode)
    }
    return nil
}

// Invio messaggio a Rasa
func SendToRasa(message, sender, rasaURL string, timeout time.Duration,
                context map[string]interface{}) ([]RasaResponse, error) {

    // 1. Costruisci payload con metadata
    rasaMsg := RasaMessage{
        Sender:   sender,
        Message:  message,
        Metadata: context,  // ASL, user_id, etc.
    }

    // 2. Serializza JSON
    jsonData, err := json.Marshal(rasaMsg)
    if err != nil {
        return nil, err
    }

    // 3. POST a Rasa webhook
    client := &http.Client{Timeout: timeout * time.Second}
    resp, err := client.Post(
        rasaURL + "/webhooks/rest/webhook",
        "application/json",
        bytes.NewBuffer(jsonData),
    )

    // 4. Parse response
    var responses []RasaResponse
    err = json.NewDecoder(resp.Body).Decode(&responses)

    return responses, err
}
```

**Handler Chat Endpoint**:

```go
func HandleChat(c *gin.Context) {
    var req ChatRequest
    if err := c.BindJSON(&req); err != nil {
        c.JSON(400, ChatResponse{
            Status: "error",
            Error: "Invalid request",
        })
        return
    }

    log.Printf("CHAT_REQUEST: message=%s, sender=%s, asl=%s",
        req.Message, req.Sender, req.ASL)

    // Costruisci contesto utente
    context := map[string]interface{}{
        "asl":            req.ASL,
        "asl_id":         req.ASLID,
        "user_id":        req.UserID,
        "codice_fiscale": req.CodiceFiscale,
        "username":       req.Username,
    }

    // Health check Rasa
    if err := CheckRasaHealth(config.Rasa.URL, config.Rasa.Timeout); err != nil {
        c.JSON(503, ChatResponse{
            Status: "error",
            Error: "Rasa service unavailable",
        })
        return
    }

    // Invia a Rasa
    responses, err := SendToRasa(
        req.Message,
        req.Sender,
        config.Rasa.URL,
        config.Rasa.Timeout,
        context,
    )

    if err != nil {
        c.JSON(500, ChatResponse{
            Status: "error",
            Error: err.Error(),
        })
        return
    }

    // Concatena risposte multiple
    var combinedMessage string
    for _, resp := range responses {
        combinedMessage += resp.Text + "\n"
    }

    c.JSON(200, ChatResponse{
        Message: strings.TrimSpace(combinedMessage),
        Status: "success",
    })
}
```

#### 4.3.4 Gestione Utenti (personale.go)

```go
type PersonaleRecord struct {
    ASL                              string
    DescrizioneAreaStrutturaComplessa string
    Descrizione                      string
    NameFirst                        string
    NameLast                         string
    CodiceFiscale                    string
    UserID                           int
}

var personaleData map[int]PersonaleRecord

func LoadPersonaleData() error {
    file, err := os.Open("data/personale.csv")
    if err != nil {
        return err
    }
    defer file.Close()

    reader := csv.NewReader(file)
    records, err := reader.ReadAll()

    personaleData = make(map[int]PersonaleRecord)

    for i, record := range records {
        if i == 0 { continue } // Skip header

        userID, _ := strconv.Atoi(record[6])
        personaleData[userID] = PersonaleRecord{
            ASL:           record[0],
            Descrizione:   record[2],
            NameFirst:     record[3],
            NameLast:      record[4],
            CodiceFiscale: record[5],
            UserID:        userID,
        }
    }

    return nil
}

func GetPersonaleByUserID(userID int) (PersonaleRecord, error) {
    if personale, ok := personaleData[userID]; ok {
        return personale, nil
    }
    return PersonaleRecord{}, errors.New("User not found")
}
```

### 4.4 Frontend (HTML/CSS/JS)

#### 4.4.1 Template HTML (index.html)

```html
<!DOCTYPE html>
<html lang="it">
<head>
    <meta charset="UTF-8">
    <title>{{.title}}</title>
    <link rel="stylesheet" href="{{.basePath}}/static/css/style.css">
</head>
<body>
    <div class="chat-container">
        <!-- Header con logo e info utente -->
        <div class="chat-header">
            <h1>{{.title}}</h1>
            <img src="{{.basePath}}/static/img/gias.png" alt="GIAS">
            {{if .user}}
            <div class="user-info">
                <span>{{.user.namefirst}} {{.user.namelast}}</span>
                <span class="user-asl">ASL {{.user.asl}}</span>
            </div>
            {{end}}
        </div>

        <!-- Area messaggi -->
        <div class="chat-messages" id="chatMessages">
            <div class="message bot-message">
                {{if .user}}
                Ciao {{.user.namefirst}}! {{.welcomeMessage}}
                {{else}}
                Ciao! {{.welcomeMessage}}
                {{end}}
            </div>
        </div>

        <!-- Domande predefinite -->
        <div class="predefined-questions" id="predefinedQuestions">
            <!-- Caricato via JavaScript -->
        </div>

        <!-- Input area -->
        <div class="chat-input">
            <input type="text" id="messageInput"
                   placeholder="Scrivi il tuo messaggio...">
            <button id="sendButton">Invia</button>
        </div>
    </div>

    <!-- Typing indicator -->
    <div class="typing-indicator" id="typingIndicator">
        <div class="typing-dots">
            <div></div><div></div><div></div>
        </div>
        <span>Il bot sta scrivendo...</span>
    </div>

    <script>
        // Passa parametri a JavaScript
        window.basePath = "{{.basePath}}";
        window.queryParams = {
            asl_id: {{if .queryParams.asl_id}}"{{.queryParams.asl_id}}"{{else}}null{{end}},
            asl_name: {{if .queryParams.asl_name}}"{{.queryParams.asl_name}}"{{else}}null{{end}},
            user_id: {{if .queryParams.user_id}}"{{.queryParams.user_id}}"{{else}}null{{end}},
            codice_fiscale: "{{.queryParams.codice_fiscale}}",
            username: "{{.queryParams.username}}"
        };
    </script>
    <script src="{{.basePath}}/static/js/chat.js"></script>
</body>
</html>
```

#### 4.4.2 JavaScript Chat Logic (chat.js)

```javascript
class ChatBot {
    constructor() {
        this.messageInput = document.getElementById('messageInput');
        this.sendButton = document.getElementById('sendButton');
        this.chatMessages = document.getElementById('chatMessages');
        this.typingIndicator = document.getElementById('typingIndicator');

        this.initializeEventListeners();
        this.loadPredefinedQuestions();
    }

    initializeEventListeners() {
        this.sendButton.addEventListener('click', () => this.sendMessage());

        this.messageInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                e.preventDefault();
                this.sendMessage();
            }
        });
    }

    async sendMessage() {
        const message = this.messageInput.value.trim();
        if (!message) return;

        this.addUserMessage(message);
        this.messageInput.value = '';
        this.showTypingIndicator();

        try {
            const response = await this.sendToServerWithRetry(message);
            this.hideTypingIndicator();

            if (response.status === 'success') {
                this.addBotMessage(response.message);
            } else {
                this.addBotMessage('Errore: ' + response.error);
            }
        } catch (error) {
            this.hideTypingIndicator();
            this.addBotMessage('Errore di connessione');
            console.error(error);
        }
    }

    async sendToServerWithRetry(message, maxRetries = 3) {
        for (let attempt = 1; attempt <= maxRetries; attempt++) {
            try {
                console.log(`Tentativo ${attempt}/${maxRetries}`);

                if (attempt > 1) {
                    this.updateTypingIndicator(`Tentativo ${attempt}...`);
                }

                const response = await this.sendToServer(message);
                return response;

            } catch (error) {
                if (attempt === maxRetries) throw error;
                await this.delay(1000 * attempt); // Exponential backoff
            }
        }
    }

    async sendToServer(message) {
        // Costruisci payload con metadata da queryParams
        const payload = {
            message: message,
            sender: 'user',
            asl: window.queryParams.asl_name,
            asl_id: window.queryParams.asl_id,
            user_id: window.queryParams.user_id,
            codice_fiscale: window.queryParams.codice_fiscale,
            username: window.queryParams.username
        };

        const response = await fetch(window.basePath + '/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(payload)
        });

        if (!response.ok) {
            throw new Error(`HTTP error ${response.status}`);
        }

        return await response.json();
    }

    addUserMessage(text) {
        const messageDiv = document.createElement('div');
        messageDiv.className = 'message user-message';
        messageDiv.innerHTML = `
            <div class="message-content">${this.escapeHtml(text)}</div>
            <div class="message-time">${this.formatTime(new Date())}</div>
        `;
        this.chatMessages.appendChild(messageDiv);
        this.scrollToBottom();
    }

    addBotMessage(text) {
        const messageDiv = document.createElement('div');
        messageDiv.className = 'message bot-message';

        // Supporto Markdown base
        const formattedText = this.formatMarkdown(text);

        messageDiv.innerHTML = `
            <div class="message-content">${formattedText}</div>
            <div class="message-time">${this.formatTime(new Date())}</div>
        `;
        this.chatMessages.appendChild(messageDiv);
        this.scrollToBottom();
    }

    formatMarkdown(text) {
        // **bold**
        text = text.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');

        // - lista
        text = text.replace(/^- (.*)$/gm, '<li>$1</li>');

        // Newline
        text = text.replace(/\n/g, '<br>');

        return text;
    }

    showTypingIndicator() {
        this.typingIndicator.style.display = 'flex';
    }

    hideTypingIndicator() {
        this.typingIndicator.style.display = 'none';
    }

    async loadPredefinedQuestions() {
        try {
            const response = await fetch(window.basePath + '/api/predefined-questions');
            const data = await response.json();

            const container = document.getElementById('questionsContainer');
            data.questions.forEach(question => {
                const btn = document.createElement('button');
                btn.className = 'question-button';
                btn.textContent = question;
                btn.onclick = () => {
                    this.messageInput.value = question;
                    this.sendMessage();
                };
                container.appendChild(btn);
            });
        } catch (error) {
            console.error('Error loading questions:', error);
        }
    }

    formatTime(date) {
        return date.toLocaleTimeString('it-IT', {
            hour: '2-digit',
            minute: '2-digit'
        });
    }

    scrollToBottom() {
        this.chatMessages.scrollTop = this.chatMessages.scrollHeight;
    }

    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    delay(ms) {
        return new Promise(resolve => setTimeout(resolve, ms));
    }
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    new ChatBot();
});
```

### 4.5 Script di Deployment

#### build.sh
```bash
#!/bin/bash
echo "Building RasaWeb..."
cd /opt/GiAs/rasaweb
go build -o bin/rasaweb app/*.go
echo "Build completed"
```

#### run.sh
```bash
#!/bin/bash
cd /opt/GiAs/rasaweb
nohup ./bin/rasaweb > log/out.txt 2> log/err.txt &
echo $! > rasaweb.pid
echo "RasaWeb started on port 8080"
```

#### stop.sh
```bash
#!/bin/bash
if [ -f rasaweb.pid ]; then
    kill $(cat rasaweb.pid)
    rm rasaweb.pid
    echo "RasaWeb stopped"
fi
```

#### deploy.sh
```bash
#!/bin/bash
./stop.sh
./build.sh
./run.sh
echo "Deployment completed"
```

---

## 5. Integrazione GiAs ↔ RasaWeb

### 5.1 Flusso Completo di una Richiesta

```
[1] FRONTEND (Browser)
    ↓
    User digita: "attività del piano A1"
    ↓
    JavaScript cattura input
    ↓
    Costruisce payload JSON:
    {
        "message": "attività del piano A1",
        "sender": "user",
        "asl": "NAPOLI 1 CENTRO",
        "user_id": "123"
    }
    ↓

[2] HTTP REQUEST
    ↓
    POST /gias/webchat/chat
    Content-Type: application/json
    ↓

[3] RASAWEB (Go:8080)
    ↓
    HandleChat() riceve richiesta
    ↓
    Parse JSON → ChatRequest struct
    ↓
    Costruisce context map:
    {
        "asl": "NAPOLI 1 CENTRO",
        "user_id": "123",
        ...
    }
    ↓
    CheckRasaHealth() → GET http://localhost:5005
    ↓
    ✅ Rasa disponibile
    ↓
    Costruisce RasaMessage:
    {
        "sender": "user",
        "message": "attività del piano A1",
        "metadata": {
            "asl": "NAPOLI 1 CENTRO",
            "user_id": "123"
        }
    }
    ↓
    POST http://localhost:5005/webhooks/rest/webhook
    ↓

[4] RASA MAIN SERVER (Python:5005)
    ↓
    Riceve POST su /webhooks/rest/webhook
    ↓
    Estrae messaggio: "attività del piano A1"
    ↓
    NLU Classification:
        - Intent: ask_piano_attivita (confidence: 0.94)
        - Entities: [{"entity": "piano_id", "value": "A1"}]
    ↓
    Core Dialogue Management:
        - Cerca story matching
        - Trova: "piano attivita query"
        - Decision: action_piano_attivita
    ↓
    Imposta slot: piano_id = "A1"
    ↓
    POST http://localhost:5055/webhook
    Body: {
        "next_action": "action_piano_attivita",
        "tracker": {...},
        "domain": {...}
    }
    ↓

[5] ACTION SERVER (Python:5055)
    ↓
    actions.py → ActionPianoAttivita.run()
    ↓
    piano_id = tracker.get_slot("piano_id")  # "A1"
    user_message = "attività del piano A1"
    ↓
    Analizza keywords:
        - "stabilimenti" in message? NO
        - "attività" in message? YES
    ↓
    Chiama: _handle_attivita_query("A1", ...)
    ↓

[6] ELABORAZIONE SEMANTICA
    ↓
    Carica dataset piani_monitoraggio.csv
    ↓
    Cerca piano_id = "A1":
        - alias = "A1"
        - descrizione = "PIANO DI ERADICAZIONE DELLA TBC,BRC E LEB NEI BOVINI"
    ↓
    Estrae descrizioni:
        ["ERADICAZIONE TBC BOVINI", "BRUCELLOSI BOVINI", ...]
    ↓
    Carica dataset attivita_df (538 righe)
    ↓
    Sample intelligente: 538 < 5000 → usa tutte le righe
    ↓
    Loop per ogni attività:
        for attivita_row in attivita_df:
            for colonna in ["MACROAREA", "AGGREGAZIONE", "LINEA ATTIVITA"]:
                for descrizione_piano in descrizioni:
                    ↓
                    enhanced_similarity(attivita_row[colonna], descrizione_piano)
                    ↓
                    expand_terms("ERADICAZIONE TBC BOVINI") →
                        ["eradicazione", "tubercolosi", "bovini",
                         "tbc", "tb", "vacche", "tori", ...]
                    ↓
                    expand_terms("ALLEVAMENTI - BOVINI DA LATTE") →
                        ["allevamenti", "bovini", "latte",
                         "stalla", "vacche", "lattiero", ...]
                    ↓
                    Calcola SequenceMatcher ratio: 0.78
                    ↓
                    Applica peso colonna:
                        MACROAREA: 0.78 * 1.2 = 0.936
                    ↓
                    Salva in attivita_simili[] se > 0.45
    ↓
    Ordina per weighted_similarity DESC
    ↓
    Prende top 5:
        1. ALLEVAMENTI - Bovini da latte (sim: 0.936)
        2. ALLEVAMENTI - Bovini da carne (sim: 0.891)
        3. MACELLI - Bovini (sim: 0.812)
        4. TRASPORTO - Animali vivi (sim: 0.734)
        5. LABORATORI - Analisi veterinarie (sim: 0.689)
    ↓
    Formatta risposta Markdown:

    **Attività controllabili per il piano A1:**

    **Descrizione piano:** PIANO DI ERADICAZIONE DELLA TBC,BRC E LEB NEI BOVINI

    **Attività corrispondenti:**

    1. **ALLEVAMENTI** - Bovini da latte
       Linea attività: Allevamenti - Bovini da latte
       Similarità: 93.6% (colonna: MACROAREA)

    2. **ALLEVAMENTI** - Bovini da carne
       ...
    ↓
    Aggiunge suggerimenti follow-up:

    **Cosa vuoi fare ora?**
    💡 Vuoi vedere gli **stabilimenti** dove si applica il piano A1?
    📊 Posso mostrarti i **trend** dei controlli per questo piano
    ↓
    Salva contesto negli slot:
        - ultimo_piano_analizzato: "A1"
        - ultimo_tipo_analisi: "semantica"
        - risultati_precedenti: [...]
    ↓
    dispatcher.utter_message(text=response)
    ↓
    return [{"event": "slot", ...}]
    ↓

[7] ACTION SERVER → RASA
    ↓
    Response JSON:
    {
        "events": [
            {"event": "slot", "name": "ultimo_piano_analizzato", "value": "A1"},
            {"event": "slot", "name": "ultimo_tipo_analisi", "value": "semantica"}
        ],
        "responses": [
            {"text": "**Attività controllabili per il piano A1:**\n\n..."}
        ]
    }
    ↓

[8] RASA → RASAWEB
    ↓
    Response HTTP 200:
    [
        {
            "text": "**Attività controllabili per il piano A1:**\n\n..."
        }
    ]
    ↓

[9] RASAWEB → BROWSER
    ↓
    Concatena risposte multiple (se presenti)
    ↓
    Response JSON:
    {
        "status": "success",
        "message": "**Attività controllabili per il piano A1:**\n\n..."
    }
    ↓

[10] FRONTEND (JavaScript)
    ↓
    Riceve response
    ↓
    Nasconde typing indicator
    ↓
    addBotMessage(response.message)
    ↓
    Formatta Markdown → HTML:
        - **bold** → <strong>bold</strong>
        - \n → <br>
    ↓
    Crea <div class="message bot-message">
    ↓
    Appende a chatMessages
    ↓
    scrollToBottom()
    ↓

[11] BROWSER DISPLAY
    ┌────────────────────────────────────────────┐
    │ Assistente Gisa                            │
    │ [Logo] Mario Rossi - ASL NAPOLI 1 CENTRO   │
    ├────────────────────────────────────────────┤
    │ User: attività del piano A1                │
    │                                            │
    │ Bot: **Attività controllabili piano A1:**  │
    │                                            │
    │ **Descrizione piano:** PIANO ERADICAZIONE  │
    │ DELLA TBC,BRC E LEB NEI BOVINI             │
    │                                            │
    │ **Attività corrispondenti:**               │
    │                                            │
    │ 1. **ALLEVAMENTI** - Bovini da latte       │
    │    Similarità: 93.6%                       │
    │                                            │
    │ 2. **ALLEVAMENTI** - Bovini da carne       │
    │    Similarità: 89.1%                       │
    │ ...                                        │
    │                                            │
    │ **Cosa vuoi fare ora?**                    │
    │  Vuoi vedere stabilimenti piano A1?        │
    │  Posso mostrarti i trend controlli         │
    ├──────────────────────────-─────────────────┤
    │ [Scrivi messaggio...]            [Invia]   │
    └────────────────────────────────────────────┘
```

### 5.2 Metadata e Contesto Utente

#### Passaggio Metadata (RasaWeb → Rasa)

```go
// RasaWeb: rasa_client.go
context := map[string]interface{}{
    "asl":            "NAPOLI 1 CENTRO",      // Prioritario
    "asl_id":         "1",                    // Fallback
    "user_id":        "123",
    "codice_fiscale": "RSSMRA80A01F839X",
    "username":       "mario.rossi"
}

rasaMsg := RasaMessage{
    Sender:   "user",
    Message:  "attività del piano A1",
    Metadata: context,  // ← Inviato a Rasa
}

POST http://localhost:5005/webhooks/rest/webhook
Body: {
    "sender": "user",
    "message": "attività del piano A1",
    "metadata": {
        "asl": "NAPOLI 1 CENTRO",
        "asl_id": "1",
        "user_id": "123",
        "codice_fiscale": "RSSMRA80A01F839X",
        "username": "mario.rossi"
    }
}
```

#### Recupero Metadata (Rasa Actions)

```python
# actions.py
def run(self, dispatcher, tracker, domain):
    # Estrai metadata da tracker
    context = get_user_context(tracker)

    # context = {
    #     'asl': 'NAPOLI 1 CENTRO',
    #     'asl_id': '1',
    #     'user_id': '123',
    #     'codice_fiscale': 'RSSMRA80A01F839X',
    #     'username': 'mario.rossi'
    # }

    # Usa ASL per filtrare risultati
    if context['asl']:
        controlli_filtrati = filter_by_asl(
            controlli_df,
            context['asl'],
            asl_column_name='asl'
        )

    # Procedi con logica filtrata per ASL utente
    ...
```

### 5.3 Gestione Errori End-to-End

```
┌─────────────────────────────────────────────────────────────┐
│              GESTIONE ERRORI MULTI-LAYER                    │
└─────────────────────────────────────────────────────────────┘

[LAYER 1: FRONTEND JAVASCRIPT]
├─ Retry automatico (max 3 tentativi)
├─ Exponential backoff (1s, 2s, 3s)
├─ Indicatore "Tentativo 2/3..."
└─ Fallback: "Errore di connessione"

[LAYER 2: RASAWEB GO]
├─ Health check preventivo Rasa
│  └─ 503 Service Unavailable se Rasa down
├─ Timeout HTTP configurabile (30s default)
├─ Validazione JSON request
│  └─ 400 Bad Request se malformato
├─ Gestione errori Rasa
│  └─ 500 Internal Server Error
└─ Logging strutturato completo

[LAYER 3: RASA MAIN]
├─ FallbackClassifier (threshold 0.65)
│  └─ utter_default se intent confidence basso
├─ Gestione entità mancanti
│  └─ utter_ask_piano_id se piano_id non fornito
└─ Session timeout (60 minuti)

[LAYER 4: ACTION SERVER]
├─ Try-catch su caricamento dataset
│  └─ DataFrame vuoti come fallback
├─ Validazione piano_id esistenza
│  └─ "Piano X non trovato"
├─ Gestione dataset vuoti
│  └─ "Nessuna attività trovata"
├─ Timeout elaborazione
│  └─ Sample intelligente se > 5000 record
└─ Logging errori dettagliato
```

**Esempio Error Flow**:

```javascript
// Frontend: Retry automatico
async sendToServerWithRetry(message, maxRetries = 3) {
    for (let attempt = 1; attempt <= maxRetries; attempt++) {
        try {
            return await this.sendToServer(message);
        } catch (error) {
            if (attempt === maxRetries) {
                throw error;  // Mostra errore finale a utente
            }
            await this.delay(1000 * attempt);  // 1s, 2s, 3s
        }
    }
}
```

```go
// RasaWeb: Health check preventivo
func HandleChat(c *gin.Context) {
    if err := CheckRasaHealth(config.Rasa.URL, 5); err != nil {
        log.Printf("RASA_HEALTH_ERROR: %v", err)
        c.JSON(503, ChatResponse{
            Status: "error",
            Error: "Servizio chatbot temporaneamente non disponibile",
        })
        return
    }
    // Procedi con richiesta
}
```

```python
# Actions: Gestione dataset mancante
try:
    piani_df = pd.read_csv("dataset/piani_monitoraggio.csv")
except Exception as e:
    print(f"❌ Errore caricamento dataset: {e}")
    piani_df = pd.DataFrame()  # Fallback graceful

# In run():
if piani_df.empty:
    dispatcher.utter_message(text="Dataset non disponibile al momento.")
    return []
```

---

## 6. Dataset e Modelli Dati

### 6.1 Dataset Principali

#### 6.1.1 piani_monitoraggio.csv (736 record)

**Schema**:
```csv
sezione,alias,descrizione,alias_indicatore,descrizione-2,campionamento
```

**Esempio**:
```csv
"SEZIONE A","A1","PIANO DI ERADICAZIONE DELLA TBC,BRC E LEB NEI BOVINI E BUFALINI","A1_A","Prestazioni in stabilimenti bovini/bufalini INDENNI da malattia",False
"SEZIONE A","A32","PIANO DI FARMACOSORVEGLIANZA","A32_A","Controllo farmaci veterinari negli allevamenti",True
```

**Utilizzo**:
- Mapping `piano_id` → descrizione piano
- Estrazione descrizioni per matching semantico
- 736 piani totali con alias e varianti

#### 6.1.2 Master list rev 11_filtered.csv (538 record)

**Schema**:
```csv
NORMA,MACROAREA,AGGREGAZIONE,LINEA DI ATTIVITA,registrati,riconosciuti
```

**Esempio**:
```csv
"REG. 852/2004","ALLEVAMENTI","BOVINI DA LATTE","Allevamenti - Bovini da latte",X,X
"REG. 853/2004","MACELLI","BOVINI","Macelli - Bovini",X,
"ALTRA NORMATIVA","LABORATORI","ANALISI VETERINARIE","Laboratori di analisi veterinarie",,X
```

**Gerarchia**:
```
NORMA
  ├─ MACROAREA (es: ALLEVAMENTI, MACELLI, LABORATORI)
  │   ├─ AGGREGAZIONE (es: BOVINI DA LATTE, SUINI)
  │   │   └─ LINEA DI ATTIVITA (dettaglio specifico)
  │   │       ├─ registrati (X se applicabile)
  │   │       └─ riconosciuti (X se applicabile)
```

**Utilizzo**:
- Database attività controllabili
- Matching semantico con descrizioni piani
- Similarità calcolata su 3 livelli gerarchici

#### 6.1.3 vw_2025_eseguiti_filtered.csv (61,247 record)

**Schema** (campi principali):
```csv
descrizione_piano,macroarea_cu,aggregazione_cu,attivita_cu,data_controllo,asl,...
```

**Esempio**:
```csv
"A1 - ERADICAZIONE TBC BOVINI","ALLEVAMENTI","BOVINI DA LATTE","Allevamenti bovini latte","2025-01-15","NAPOLI 1 CENTRO",...
"A32 - FARMACOSORVEGLIANZA","ALLEVAMENTI","SUINI","Allevamenti suini","2025-02-10","SALERNO",...
```

**Utilizzo**:
- Statistiche controlli effettivamente eseguiti
- Analisi per tipologia stabilimento
- Raggruppamenti per ASL (filtering personalizzato)
- Trend temporali

**Aggregazioni tipiche**:
```python
# Top 10 stabilimenti per piano
stabilimenti_count = piano_filtrato.groupby([
    'macroarea_cu',
    'aggregazione_cu',
    'attivita_cu'
]).size().reset_index(name='count')

top_stabilimenti = stabilimenti_count.sort_values('count', ascending=False).head(10)
```

#### 6.1.4 osa_mai_controllati_con_linea_852-3_filtered.csv

**Schema**:
```csv
codice_fiscale,ragione_sociale,linea_attivita,asl,data_registrazione,...
```

**Utilizzo**:
- Suggerimenti controlli prioritari
- OSA (Operatori Settore Alimentare) mai ispezionati
- Supporto decisionale per pianificazione

**Action**: `ActionSuggestControls`

```python
def run(self, dispatcher, tracker, domain):
    context = get_user_context(tracker)

    # Filtra per ASL utente
    osa_filtrati = filter_by_asl(
        osa_mai_controllati_df,
        context['asl']
    )

    # Top 20 OSA mai controllati
    top_osa = osa_filtrati.head(20)

    response = "**Stabilimenti da controllare prioritariamente:**\n\n"
    for i, row in enumerate(top_osa.iterrows()):
        response += f"{i+1}. {row['ragione_sociale']}\n"
        response += f"   Linea attività: {row['linea_attivita']}\n"
        response += f"   Ultima registrazione: {row['data_registrazione']}\n\n"

    dispatcher.utter_message(text=response)
```

#### 6.1.5 personale.csv (RasaWeb)

**Schema**:
```csv
ASL,DescrizioneAreaStrutturaComplessa,Descrizione,NameFirst,NameLast,CodiceFiscale,UserID
```

**Esempio**:
```csv
"NAPOLI 1 CENTRO","Area Veterinaria","Veterinario Ispettore","Mario","Rossi","RSSMRA80A01F839X",123
"SALERNO","Servizio Igiene Alimenti","Tecnico della Prevenzione","Laura","Bianchi","BNCL RA85M50H703Y",456
```

**Utilizzo**:
- Autenticazione utenti via `user_id`
- Identificazione ASL appartenenza
- Personalizzazione welcome message
- Metadata per filtering risultati

**Caricamento**:
```go
// RasaWeb: personale.go
func LoadPersonaleData() {
    personaleData = make(map[int]PersonaleRecord)

    // Leggi CSV
    records := readCSV("data/personale.csv")

    for _, record := range records {
        userID := parseInt(record[6])
        personaleData[userID] = PersonaleRecord{
            ASL:           record[0],
            NameFirst:     record[3],
            NameLast:      record[4],
            CodiceFiscale: record[5],
        }
    }
}
```

### 6.2 Ottimizzazioni Performance Dataset

#### 6.2.1 Sample Intelligente

```python
# actions.py: _handle_attivita_query()

if len(attivita_df) > 5000:
    # SAMPLE: Limita a 3000 record random per evitare timeout
    attivita_sample = attivita_df.sample(n=3000, random_state=42)
    print(f"⚠️ Dataset limitato a 3000 righe per performance")
else:
    attivita_sample = attivita_df
```

**Motivazione**:
- Dataset grandi (>5000) causavano timeout 30+ secondi
- Sample riduce a <2 secondi mantenendo qualità
- `random_state=42` garantisce riproducibilità

#### 6.2.2 Early Termination

```python
# Stop elaborazione se risultati sufficienti
if len(attivita_simili) >= max_results_to_find:
    high_quality_results = [r for r in attivita_simili if r['weighted_similarity'] > 0.7]
    if len(high_quality_results) >= 10:
        print(f"✅ Early termination: 10+ risultati alta qualità")
        break
```

#### 6.2.3 Progress Monitoring

```python
processed_rows = 0
for _, attivita_row in attivita_sample.iterrows():
    processed_rows += 1

    if processed_rows % 1000 == 0:
        print(f"⏳ Processate {processed_rows}/{len(attivita_sample)} righe...")
```

**Output log**:
```
⏳ Processate 1000/3000 righe...
⏳ Processate 2000/3000 righe...
⏳ Processate 3000/3000 righe...
✅ Trovate 47 attività con similarità > 0.45
```

### 6.3 Schema Integrazione Dataset

```
┌─────────────────────────────────────────────────────────────────┐
│                  INTEGRAZIONE DATASET GIAS                      │
└─────────────────────────────────────────────────────────────────┘

USER QUERY: "attività del piano A1"
    ↓
┌─────────────────────────┐
│ piani_monitoraggio.csv  │  (736 piani)
├─────────────────────────┤
│ alias = "A1"            │
│ descrizione = "PIANO    │
│   ERADICAZIONE TBC      │
│   BOVINI"               │
└─────────────────────────┘
    ↓ (descrizione)
    ↓
┌─────────────────────────────────────┐
│ Master list rev 11_filtered.csv     │  (538 attività)
├─────────────────────────────────────┤
│ FOR EACH attività:                  │
│   similarity("PIANO ERADICAZIONE    │
│               TBC BOVINI",          │
│              "ALLEVAMENTI BOVINI    │
│               DA LATTE")            │
│   → 0.936 (93.6%)                   │
└─────────────────────────────────────┘
    ↓ (top 5 attività)
    ↓
RESPONSE SEMANTICA:
1. ALLEVAMENTI - Bovini da latte (93.6%)
2. ALLEVAMENTI - Bovini da carne (89.1%)
...

──────────────────────────────────────────────────────

USER QUERY: "stabilimenti del piano A32"
    ↓
┌─────────────────────────┐
│ piani_monitoraggio.csv  │
├─────────────────────────┤
│ alias = "A32"           │
│ descrizione = "PIANO    │
│   FARMACOSORVEGLIANZA"  │
└─────────────────────────┘
    ↓ (piano_id = A32)
    ↓
┌─────────────────────────────────────────────┐
│ vw_2025_eseguiti_filtered.csv               │  (61,247 controlli)
├─────────────────────────────────────────────┤
│ WHERE descrizione_piano LIKE "A32%"         │
│ GROUP BY macroarea_cu, aggregazione_cu      │
│ ORDER BY count(*) DESC                      │
│ LIMIT 10                                    │
└─────────────────────────────────────────────┘
    ↓ (statistiche reali)
    ↓
RESPONSE STATISTICA:
1. ALLEVAMENTI - Suini: 1,247 controlli
2. ALLEVAMENTI - Bovini: 892 controlli
...

──────────────────────────────────────────────────────

USER QUERY: "chi dovrei controllare?"
    ↓
┌────────────────────────────────────────────┐
│ osa_mai_controllati_con_linea_852-3_...    │
├────────────────────────────────────────────┤
│ WHERE asl = "NAPOLI 1 CENTRO" (da metadata)│
│ ORDER BY data_registrazione ASC            │
│ LIMIT 20                                   │
└────────────────────────────────────────────┘
    ↓
RESPONSE SUGGERIMENTI:
1. OSA XYZ - Macellazione bovini
   (mai controllato dal 2020)
2. OSA ABC - Ristorazione
   (registrato 2023, mai ispezionato)
...
```

---

## 7. Deployment e Operazioni

### 7.1 Requisiti Sistema

#### Hardware Minimo
- **CPU**: 2 core
- **RAM**: 4GB (raccomandati 8GB)
- **Disk**: 5GB spazio libero
- **Network**: Porta 5005, 5055, 8080 disponibili

#### Software
```bash
# Sistema Operativo
- Linux (Ubuntu 20.04+, Debian 11+, WSL2)

# Python
- Python 3.10+
- pip 21+
- virtualenv

# Go
- Go 1.21+

# Dipendenze Python (rasa-env)
rasa==3.6.0
pandas==2.3.3
numpy==1.23.5
scikit-learn==1.1.3
scipy==1.10.1
matplotlib==3.5.3
joblib==1.5.2
rasa-sdk==3.6.0

# Dipendenze Go
github.com/gin-gonic/gin v1.9.1
```

### 7.2 Installazione Completa

#### Step 1: Setup Python Environment

```bash
cd /opt/GiAs

# Crea virtual environment
python3 -m venv rasa-env

# Attiva environment
source rasa-env/bin/activate

# Installa dipendenze
pip install --upgrade pip
pip install rasa==3.6.0
pip install rasa-sdk==3.6.0
pip install pandas==2.3.3 numpy==1.23.5 scikit-learn==1.1.3

# Verifica installazione
rasa --version
# Output: Rasa 3.6.0

python -c "import pandas; print(pandas.__version__)"
# Output: 2.3.3
```

#### Step 2: Training Modello Rasa

```bash
# IMPORTANTE: Sempre in virtual environment
source rasa-env/bin/activate

# Training completo (primo avvio: ~5-10 minuti)
rasa train

# Output:
# Your Rasa model is trained and saved at models/20241201-123545-boxy-cabana.tar.gz

# Validazione dati
rasa data validate

# Test NLU
echo "attività del piano A1" | rasa shell nlu
# Output mostra intent e entities riconosciuti
```

#### Step 3: Build RasaWeb

```bash
cd /opt/GiAs/rasaweb

# Build applicazione Go
./build.sh

# Output:
# Building RasaWeb...
# Build completed
# Binary: bin/rasaweb

# Verifica binario
ls -lh bin/rasaweb
# -rwxr-xr-x 1 user user 12M Dec  1 12:00 bin/rasaweb
```

#### Step 4: Configurazione

**GiAs: config.yml** (già configurato)
```yaml
# Verificare solo path dataset
```

**RasaWeb: config/config.json**
```json
{
  "server": {
    "port": "8080",
    "host": "0.0.0.0"
  },
  "rasa": {
    "url": "http://localhost:5005",
    "timeout": 30
  },
  "log": {
    "level": "info",
    "file": "log/app.log"
  },
  "predefined_questions": [
    "Che domande posso fare?",
    "Attività del piano A1",
    "Stabilimenti del piano A32",
    "Chi dovrei controllare?"
  ],
  "ui": {
    "welcome_message": "Sono l'assistente virtuale GIAS per i piani di monitoraggio veterinario."
  }
}
```

### 7.3 Avvio Servizi

#### Metodo 1: Script Automatico (Raccomandato)

```bash
cd /opt/GiAs

# Avvio completo sistema
./start_rasa.sh

# Output:
# Starting Rasa Main Server on port 5005...
# Starting Rasa Action Server on port 5055...
# Waiting for services to start (40 seconds)...
# ✅ Rasa Main Server ready
# ✅ Rasa Action Server ready
# Services started successfully
```

**Contenuto start_rasa.sh**:
```bash
#!/bin/bash
echo "Starting GIAS Chatbot Services..."

# Attiva virtual environment
source rasa-env/bin/activate

# Crea directory log se non esiste
mkdir -p logs

# Start Rasa Main Server (porta 5005)
echo "Starting Rasa Main Server..."
nohup rasa run --enable-api --cors "*" --port 5005 \
  > logs/main-server.log 2>&1 &
echo $! > rasa-main.pid

# Start Action Server (porta 5055)
echo "Starting Rasa Action Server..."
nohup rasa run actions --port 5055 \
  > logs/action-server.log 2>&1 &
echo $! > rasa-actions.pid

# Attendi caricamento modello (~40s)
echo "Waiting for model loading (40 seconds)..."
sleep 40

# Health check
curl -s http://localhost:5005 > /dev/null
if [ $? -eq 0 ]; then
    echo "✅ Rasa Main Server ready on port 5005"
else
    echo "❌ Rasa Main Server failed to start"
    exit 1
fi

curl -s http://localhost:5055/health > /dev/null
if [ $? -eq 0 ]; then
    echo "✅ Rasa Action Server ready on port 5055"
else
    echo "❌ Rasa Action Server failed to start"
    exit 1
fi

echo "Services started successfully"
```

#### Avvio RasaWeb

```bash
cd /opt/GiAs/rasaweb

./run.sh

# Output:
# RasaWeb started on port 8080
# PID: 12345

# Verifica
curl http://localhost:8080/gias/webchat/
# Output: HTML della chat
```

#### Metodo 2: Avvio Manuale (Debug)

```bash
# Terminal 1: Rasa Main Server
cd /opt/GiAs
source rasa-env/bin/activate
rasa run --enable-api --cors "*" --port 5005 --debug

# Terminal 2: Rasa Action Server
cd /opt/GiAs
source rasa-env/bin/activate
rasa run actions --port 5055 --debug

# Terminal 3: RasaWeb
cd /opt/GiAs/rasaweb
./bin/rasaweb

# Terminal 4: Test
curl -X POST http://localhost:5005/webhooks/rest/webhook \
  -H "Content-Type: application/json" \
  -d '{"sender":"test","message":"ciao"}'
```

### 7.4 Verifica Servizi

```bash
# Check porte
netstat -tulpn | grep -E '5005|5055|8080'
# tcp 0.0.0.0:5005 LISTEN 12345/python
# tcp 0.0.0.0:5055 LISTEN 12346/python
# tcp 0.0.0.0:8080 LISTEN 12347/rasaweb

# Check processi
ps aux | grep rasa
# /opt/GiAs/rasa-env/bin/python rasa run --enable-api
# /opt/GiAs/rasa-env/bin/python rasa run actions

ps aux | grep rasaweb
# ./bin/rasaweb

# Test API Rasa
curl http://localhost:5005
# {"version":"3.6.0","minimum_compatible_version":"3.5.0"}

curl http://localhost:5055/health
# {"status":"ok"}

# Test RasaWeb
curl http://localhost:8080/gias/webchat/
# <!DOCTYPE html>...

# Test end-to-end
curl -X POST http://localhost:8080/gias/webchat/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"ciao","sender":"test"}'
# {"message":"Ciao! Come va?","status":"success"}
```

### 7.5 Stop Servizi

```bash
# Stop Rasa
cd /opt/GiAs
./stop_rasa.sh

# Contenuto stop_rasa.sh:
#!/bin/bash
echo "Stopping GIAS services..."

if [ -f rasa-main.pid ]; then
    kill $(cat rasa-main.pid)
    rm rasa-main.pid
    echo "✅ Rasa Main Server stopped"
fi

if [ -f rasa-actions.pid ]; then
    kill $(cat rasa-actions.pid)
    rm rasa-actions.pid
    echo "✅ Rasa Action Server stopped"
fi

# Verifica
! pgrep -f "rasa run"
if [ $? -eq 0 ]; then
    echo "All Rasa processes stopped"
fi

# Stop RasaWeb
cd /opt/GiAs/rasaweb
./stop.sh
```

### 7.6 Monitoring e Log

#### Log Files

```bash
# Rasa Main Server
tail -f /opt/GiAs/logs/main-server.log

# Rasa Action Server
tail -f /opt/GiAs/logs/action-server.log

# RasaWeb
tail -f /opt/GiAs/rasaweb/log/out.txt
tail -f /opt/GiAs/rasaweb/log/err.txt
```

#### Metriche Real-time

```bash
# Memory usage
ps aux | grep rasa | awk '{sum+=$6} END {print "Rasa Memory:", sum/1024, "MB"}'
# Rasa Memory: 2150 MB

# CPU usage
top -b -n 1 | grep rasa
# PID USER %CPU %MEM COMMAND
# 12345 user 15.2 10.5 rasa run

# Request count (da log)
grep "RASA_REQUEST" logs/action-server.log | wc -l
# 1247

# Average response time
grep "RASA_RESPONSE" logs/action-server.log | \
  awk '{print $NF}' | \
  awk '{sum+=$1; count++} END {print "Avg:", sum/count, "ms"}'
# Avg: 1837 ms
```

#### Health Check Script

```bash
#!/bin/bash
# health_check.sh

echo "GIAS Health Check"
echo "===================="

# Rasa Main
if curl -s http://localhost:5005 > /dev/null; then
    echo "✅ Rasa Main Server: OK"
else
    echo "❌ Rasa Main Server: DOWN"
fi

# Rasa Actions
if curl -s http://localhost:5055/health > /dev/null; then
    echo "✅ Rasa Action Server: OK"
else
    echo "❌ Rasa Action Server: DOWN"
fi

# RasaWeb
if curl -s http://localhost:8080/gias/webchat/ > /dev/null; then
    echo "✅ RasaWeb: OK"
else
    echo "❌ RasaWeb: DOWN"
fi

# Dataset check
if [ -f /opt/GiAs/dataset/piani_monitoraggio.csv ]; then
    rows=$(wc -l < /opt/GiAs/dataset/piani_monitoraggio.csv)
    echo "✅ Dataset piani: $rows rows"
else
    echo "❌ Dataset piani: MISSING"
fi

# Model check
latest_model=$(ls -t /opt/GiAs/models/*.tar.gz | head -1)
if [ -f "$latest_model" ]; then
    echo "✅ Latest model: $(basename $latest_model)"
else
    echo "❌ No model found"
fi
```

### 7.7 Backup e Restore

#### Backup Script

```bash
#!/bin/bash
# backup_rasa.sh

BACKUP_DIR="backups"
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="gias_backup_${DATE}.tar.gz"

echo "Creating backup..."

mkdir -p $BACKUP_DIR

tar -czf $BACKUP_DIR/$BACKUP_FILE \
  --exclude='rasa-env' \
  --exclude='*.pyc' \
  --exclude='__pycache__' \
  --exclude='logs/*.log' \
  models/ \
  data/ \
  actions/ \
  dataset/ \
  config.yml \
  domain.yml \
  endpoints.yml \
  credentials.yml \
  CLAUDE.md \
  README.md

echo "✅ Backup created: $BACKUP_DIR/$BACKUP_FILE"
ls -lh $BACKUP_DIR/$BACKUP_FILE
```

#### Restore

```bash
# Stop servizi
./stop_rasa.sh

# Restore backup
tar -xzf backups/gias_backup_20241201_120000.tar.gz -C /opt/GiAs/

# Riavvia
./start_rasa.sh
```

### 7.8 Update e Deployment

#### Update Dataset

```bash
# Backup dataset corrente
cp dataset/piani_monitoraggio.csv dataset/piani_monitoraggio.csv.bak

# Copia nuovo dataset
cp /path/to/new/piani_monitoraggio.csv dataset/

# Verifica formato
head -n 3 dataset/piani_monitoraggio.csv

# Restart Action Server (ricarica dataset)
kill $(cat rasa-actions.pid)
source rasa-env/bin/activate
nohup rasa run actions > logs/action-server.log 2>&1 &
echo $! > rasa-actions.pid
```

#### Update Model (Ritraining)

```bash
cd /opt/GiAs
source rasa-env/bin/activate

# Backup modello corrente
cp models/latest.tar.gz models/latest_backup_$(date +%Y%m%d).tar.gz

# Modifica training data
vim data/nlu.yml
vim data/stories.yml

# Ritraining
rasa train

# Test nuovo modello in shell
rasa shell

# Se OK, restart servizi
./stop_rasa.sh
./start_rasa.sh
```

#### Deploy RasaWeb Update

```bash
cd /opt/GiAs/rasaweb

# Modifica codice
vim app/rasa_client.go

# Deploy (stop + build + start)
./deploy.sh

# Verifica
curl http://localhost:8080/gias/webchat/
```

---

## 8. Sviluppo e Manutenzione

### 8.1 Aggiunta Nuovo Intent

#### Step 1: Aggiorna NLU (data/nlu.yml)

```yaml
- intent: ask_piano_costi
  examples: |
    - quanto costa il piano A1?
    - costi del piano A32
    - budget necessario piano A1
    - spese per piano A2
    - costo medio controlli piano A32
```

#### Step 2: Aggiorna Domain (data/domain.yml)

```yaml
intents:
  - greet
  - goodbye
  # ... intents esistenti
  - ask_piano_costi  # ← NUOVO

actions:
  - action_piano_attivita
  # ... actions esistenti
  - action_piano_costi  # ← NUOVO
```

#### Step 3: Crea Stories (data/stories.yml)

```yaml
- story: richiesta costi piano
  steps:
  - intent: ask_piano_costi
    entities:
    - piano_id: A1
  - action: action_piano_costi
  - slot_was_set:
    - ultimo_piano_analizzato: A1

- story: greet and costi query
  steps:
  - intent: greet
  - action: utter_greet
  - intent: ask_piano_costi
  - action: action_piano_costi
```

#### Step 4: Implementa Action (actions/actions.py)

```python
class ActionPianoCosti(Action):
    """
    Action per mostrare costi/budget associati a un piano.
    """

    def name(self) -> Text:
        return "action_piano_costi"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        piano_id = tracker.get_slot("piano_id")

        if not piano_id:
            dispatcher.utter_message(
                text="Per quale piano vuoi conoscere i costi? (es. A1, A32)"
            )
            return []

        # Logica per recuperare costi
        # (esempio con dataset ipotetico costi_piani.csv)
        try:
            costi_df = pd.read_csv("dataset/costi_piani.csv")

            piano_costi = costi_df[
                costi_df['piano_id'].str.upper() == piano_id.upper()
            ]

            if piano_costi.empty:
                response = f"Nessun dato sui costi per il piano {piano_id}."
            else:
                costo_medio = piano_costi['costo_medio'].iloc[0]
                budget_totale = piano_costi['budget_totale'].iloc[0]

                response = f"**Costi Piano {piano_id.upper()}:**\n\n"
                response += f"💰 Costo medio per controllo: €{costo_medio:.2f}\n"
                response += f"📊 Budget totale annuale: €{budget_totale:,.2f}\n"
                response += f"🏢 Numero controlli previsti: {piano_costi['n_controlli'].iloc[0]}\n"

            dispatcher.utter_message(text=response)

            return [
                {"event": "slot", "name": "ultimo_piano_analizzato", "value": piano_id}
            ]

        except Exception as e:
            dispatcher.utter_message(
                text=f"Errore nel recupero costi: {str(e)}"
            )
            return []
```

#### Step 5: Training e Test

```bash
# Attiva environment
source rasa-env/bin/activate

# Valida dati
rasa data validate

# Training
rasa train

# Test in shell
rasa shell

# User: costi piano A1
# Bot: **Costi Piano A1:** 💰 Costo medio: €125.50 ...

# Se OK, restart
./stop_rasa.sh
./start_rasa.sh
```

### 8.2 Modifica Logica Similarità

**Caso d'uso**: Aumentare peso MACROAREA per matching più accurato

```python
# actions/actions.py: enhanced_similarity()

# PRIMA (peso default)
weight = {
    "MACROAREA": 1.2,
    "AGGREGAZIONE": 1.1,
    "LINEA DI ATTIVITA": 1.0
}.get(colonna, 1.0)

# DOPO (peso aumentato MACROAREA)
weight = {
    "MACROAREA": 1.5,      # ← Aumentato da 1.2 a 1.5
    "AGGREGAZIONE": 1.2,   # ← Aumentato da 1.1 a 1.2
    "LINEA DI ATTIVITA": 1.0
}.get(colonna, 1.0)
```

**Test modifiche**:

```bash
# Restart solo Action Server (non serve ritraining)
kill $(cat rasa-actions.pid)
source rasa-env/bin/activate
nohup rasa run actions > logs/action-server.log 2>&1 &
echo $! > rasa-actions.pid

# Test API
curl -X POST http://localhost:5005/webhooks/rest/webhook \
  -H "Content-Type: application/json" \
  -d '{"sender":"test","message":"attività piano A1"}'

# Verifica similarità nei log
grep "Similarità" logs/action-server.log | tail -5
```

### 8.3 Debug Common Issues

#### Issue 1: "Piano X non trovato"

**Causa**: Mismatch alias nel dataset

**Debug**:
```python
# Aggiungi print in actions.py
print(f"🔍 Cercando piano_id: {piano_id}")
print(f"📊 Colonna 'alias' valori unici: {piani_df['alias'].unique()[:10]}")

piano_rows = piani_df[
    (piani_df["alias"] == piano_id) |
    (piani_df["alias_indicatore"] == piano_id)
]
print(f"✅ Trovate {len(piano_rows)} righe")
```

**Soluzione**: Aggiornare dataset o normalizzare `piano_id`

```python
# Normalizza piano_id (rimuovi spazi, uppercase)
piano_id = str(piano_id).strip().upper()
```

#### Issue 2: Timeout su query grandi

**Causa**: Dataset > 5000 righe senza sample

**Debug**:
```python
import time

start = time.time()
# ... elaborazione ...
end = time.time()
print(f"⏱️ Tempo elaborazione: {end - start:.2f}s")
```

**Soluzione**: Ridurre soglia sample

```python
# PRIMA
if len(attivita_df) > 5000:
    attivita_sample = attivita_df.sample(n=3000)

# DOPO
if len(attivita_df) > 3000:  # ← Soglia più bassa
    attivita_sample = attivita_df.sample(n=2000)  # ← Sample più piccolo
```

#### Issue 3: RasaWeb non si connette a Rasa

**Causa**: Rasa non pronto dopo startup

**Debug**:
```bash
# Verifica Rasa health
curl -v http://localhost:5005

# Output:
# * Connection refused
# → Rasa non ancora avviato

# Attendi caricamento modello (~40s dopo start)
sleep 40
curl http://localhost:5005
# {"version":"3.6.0",...}
```

**Soluzione**: Aumentare delay in `start_rasa.sh`

```bash
# start_rasa.sh
echo "Waiting for model loading..."
sleep 60  # ← Aumentato da 40 a 60
```

#### Issue 4: Frontend mostra "Errore di connessione"

**Causa**: CORS o base path errato

**Debug JavaScript**:
```javascript
// chat.js
console.log("Sending to:", window.basePath + '/chat');
console.log("Payload:", JSON.stringify(payload));

fetch(window.basePath + '/chat', {...})
  .then(response => {
    console.log("Response status:", response.status);
    return response.json();
  })
  .catch(error => {
    console.error("Fetch error:", error);
  });
```

**Soluzione**: Verifica CORS in Rasa

```bash
# Rasa deve essere avviato con --cors "*"
rasa run --enable-api --cors "*"

# Verifica header CORS
curl -H "Origin: http://localhost:8080" \
     -H "Access-Control-Request-Method: POST" \
     -X OPTIONS \
     http://localhost:5005/webhooks/rest/webhook -v
```

### 8.4 Testing

#### Test NLU

```bash
# Test intent classification
rasa shell nlu

# Input: attività del piano A1
# Output:
{
  "intent": {
    "name": "ask_piano_attivita",
    "confidence": 0.9456
  },
  "entities": [
    {
      "entity": "piano_id",
      "value": "A1",
      "start": 17,
      "end": 19
    }
  ]
}

# Test batch con file
rasa test nlu --nlu data/nlu.yml --out results/
```

#### Test Stories

```bash
# Test conversazioni
rasa test core --stories data/stories.yml --out results/

# Output:
# Story accuracy: 95.2%
# Action accuracy: 98.1%
```

#### Test End-to-End

```bash
# Test script
#!/bin/bash
# test_e2e.sh

test_query() {
    local message=$1
    local expected=$2

    echo "Testing: $message"

    response=$(curl -s -X POST http://localhost:8080/gias/webchat/chat \
      -H "Content-Type: application/json" \
      -d "{\"message\":\"$message\",\"sender\":\"test\"}")

    if echo "$response" | grep -q "$expected"; then
        echo "✅ PASS"
    else
        echo "❌ FAIL"
        echo "Response: $response"
    fi
    echo ""
}

# Test cases
test_query "ciao" "Ciao"
test_query "attività piano A1" "Attività controllabili"
test_query "stabilimenti piano A32" "Stabilimenti per il piano"
test_query "che domande posso fare" "Ecco cosa posso fare"

echo "Tests completed"
```

#### Test Carico

```bash
# Apache Bench
ab -n 100 -c 10 -p payload.json -T application/json \
   http://localhost:8080/gias/webchat/chat

# payload.json:
{"message":"ciao","sender":"test"}

# Output:
# Requests per second: 12.45 [#/sec]
# Time per request: 803 [ms] (mean)
# Failed requests: 0
```

### 8.5 Performance Tuning

#### Ottimizzazione 1: Caching Risultati

```python
# actions.py
from functools import lru_cache

@lru_cache(maxsize=100)
def get_piano_descrizione(piano_id):
    """Cache descrizioni piani per evitare reload dataset."""
    piano_rows = piani_df[piani_df["alias"] == piano_id]
    if piano_rows.empty:
        return None
    return piano_rows['descrizione'].iloc[0]

# Uso:
descrizione = get_piano_descrizione("A1")  # ← Cached dopo prima chiamata
```

#### Ottimizzazione 2: Precompute Similarity Matrix

```python
# Precomputa similarity matrix all'avvio Action Server

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.feature_extraction.text import TfidfVectorizer

# All'avvio (fuori dalle action)
vectorizer = TfidfVectorizer()
piani_vectors = vectorizer.fit_transform(piani_df['descrizione'])
attivita_vectors = vectorizer.transform(attivita_df['MACROAREA'])

# Matrice similarità (736 piani × 538 attività)
similarity_matrix = cosine_similarity(piani_vectors, attivita_vectors)

# In action:
def _handle_attivita_query_fast(self, piano_id, ...):
    piano_idx = piani_df[piani_df['alias'] == piano_id].index[0]

    # Recupera similarità precomputate
    similarities = similarity_matrix[piano_idx]

    # Top 5 indici
    top_indices = np.argsort(similarities)[-5:][::-1]

    # Risultati istantanei
    top_attivita = attivita_df.iloc[top_indices]
```

**Risultato**: Response time da 1.8s a 0.3s

#### Ottimizzazione 3: Lazy Loading Dataset

```python
# Carica dataset solo quando necessario

class LazyDataset:
    _piani_df = None
    _attivita_df = None

    @classmethod
    def get_piani(cls):
        if cls._piani_df is None:
            cls._piani_df = pd.read_csv("dataset/piani_monitoraggio.csv")
        return cls._piani_df

    @classmethod
    def get_attivita(cls):
        if cls._attivita_df is None:
            cls._attivita_df = pd.read_csv("dataset/Master list rev 11_filtered.csv")
        return cls._attivita_df

# Uso in actions:
piani_df = LazyDataset.get_piani()
```

---

## 9. Appendici Tecniche

### 9.1 Comandi Utili

```bash
# ========== RASA ==========

# Training
source rasa-env/bin/activate && rasa train

# Training con validazione split
rasa train --validation-split 0.1

# Shell interattivo
rasa shell

# Shell debug
rasa shell --debug

# Test NLU
echo "ciao" | rasa shell nlu

# Validazione dati
rasa data validate

# Visualizza stories
rasa visualize

# Export conversations
rasa export

# ========== DATASET ==========

# Conta righe CSV
wc -l dataset/*.csv

# Preview CSV
head -n 10 dataset/piani_monitoraggio.csv | column -t -s,

# Cerca piano
grep "A32" dataset/piani_monitoraggio.csv

# ========== SERVIZI ==========

# Verifica porte
lsof -i :5005
lsof -i :5055
lsof -i :8080

# Kill processo porta
kill -9 $(lsof -t -i:5005)

# Restart singolo servizio
# Action Server only:
kill $(cat rasa-actions.pid)
source rasa-env/bin/activate
nohup rasa run actions > logs/action-server.log 2>&1 &

# ========== LOG ==========

# Follow log real-time
tail -f logs/action-server.log

# Grep errori
grep -i "error" logs/*.log

# Conta richieste
grep "RASA_REQUEST" logs/action-server.log | wc -l

# Response time medio
grep "response_time" logs/action-server.log | \
  awk '{sum+=$NF; count++} END {print sum/count}'

# ========== MONITORING ==========

# CPU/Memory top processes
top -o %MEM | head -20

# Disk usage
du -sh dataset/*

# Network connections
netstat -an | grep -E '5005|5055|8080'
```

### 9.2 Struttura Completa File

```
/opt/GiAs/
├── .git/
├── .gitignore
├── rasa-env/                           # Python virtual environment
│   ├── bin/
│   ├── lib/
│   └── ...
├── actions/
│   ├── __init__.py
│   ├── actions.py                      # 1579 linee - Core logic
│   └── __pycache__/
├── data/
│   ├── nlu.yml                         # 418 linee - Training NLU
│   ├── stories.yml                     # 322 linee - Conversational flows
│   ├── domain.yml                      # 245 linee - Domain definition
│   └── rules.yml                       # 37 linee - Conversation rules
├── dataset/
│   ├── piani_monitoraggio.csv          # 736 piani
│   ├── Master list rev 11_filtered.csv # 538 attività
│   ├── vw_2025_eseguiti_filtered.csv   # 61,247 controlli
│   ├── osa_mai_controllati_con_linea_852-3_filtered.csv
│   └── OCSE_ISP_SEMP_2025_filtered_v2.csv
├── models/
│   ├── latest-nlu.tar.gz               # Modello corrente
│   └── 20241201-123545-boxy-cabana.tar.gz
├── logs/
│   ├── main-server.log
│   └── action-server.log
├── docs/                               # Documentazione varia
├── backup_rasa.sh
├── start_rasa.sh
├── stop_rasa.sh
├── start_actions.sh
├── start_api.sh
├── config.yml                          # 40 linee - Pipeline config
├── endpoints.yml
├── credentials.yml
├── domain.yml                          # Link simbolico a data/domain.yml
├── CLAUDE.md                           # 467 linee - Dev instructions
├── README.md                           # 467 linee - Main docs
└── requirements.txt

/opt/GiAs/rasaweb/
├── app/
│   ├── main.go                         # 94 linee - Entry point
│   ├── rasa_client.go                  # 226 linee - Rasa HTTP client
│   ├── config.go                       # Config loading
│   └── personale.go                    # CSV user data
├── template/
│   └── index.html                      # 85 linee - Chat UI
├── statics/
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   └── chat.js                     # 250+ linee - Frontend logic
│   └── img/
│       └── gias.png
├── config/
│   └── config.json
├── data/
│   └── personale.csv
├── log/
│   ├── out.txt
│   ├── err.txt
│   ├── build.log
│   └── run.log
├── bin/
│   └── rasaweb                         # Compiled binary
├── go.mod
├── go.sum
├── build.sh
├── run.sh
├── stop.sh
├── restart.sh
├── status.sh
├── deploy.sh
├── all.sh
├── CLAUDE.md                           # 232 linee - Frontend docs
└── README.md
```

### 9.3 API Reference Completa

#### Rasa REST API

**Base URL**: `http://localhost:5005`

##### GET /
Health check e versione

**Request**:
```bash
curl http://localhost:5005
```

**Response**:
```json
{
  "version": "3.6.0",
  "minimum_compatible_version": "3.5.0"
}
```

##### POST /webhooks/rest/webhook
Invia messaggio al bot

**Request**:
```bash
curl -X POST http://localhost:5005/webhooks/rest/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "sender": "user123",
    "message": "attività piano A1",
    "metadata": {
      "asl": "NAPOLI 1 CENTRO",
      "user_id": "123"
    }
  }'
```

**Response**:
```json
[
  {
    "recipient_id": "user123",
    "text": "**Attività controllabili per il piano A1:**\n\n..."
  }
]
```

##### GET /conversations/{sender_id}/tracker
Ottieni stato conversazione

**Request**:
```bash
curl http://localhost:5005/conversations/user123/tracker
```

**Response**:
```json
{
  "sender_id": "user123",
  "slots": {
    "piano_id": "A1",
    "ultimo_piano_analizzato": "A1"
  },
  "latest_message": {
    "intent": {
      "name": "ask_piano_attivita",
      "confidence": 0.9456
    },
    "entities": [...]
  },
  "events": [...]
}
```

#### RasaWeb API

**Base URL**: `http://localhost:8080/gias/webchat`

##### GET /
Interfaccia chat principale

**Request**:
```bash
curl "http://localhost:8080/gias/webchat/?user_id=123&asl_name=NAPOLI%201%20CENTRO"
```

**Response**: HTML page

**Query Parameters**:
- `user_id`: ID utente (opzionale)
- `asl_id`: ID ASL (opzionale)
- `asl_name`: Nome ASL (opzionale)
- `codice_fiscale`: Codice fiscale (opzionale)
- `username`: Username (opzionale)

##### POST /chat
Invia messaggio chat

**Request**:
```bash
curl -X POST http://localhost:8080/gias/webchat/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "attività piano A1",
    "sender": "user",
    "asl": "NAPOLI 1 CENTRO",
    "user_id": "123"
  }'
```

**Response**:
```json
{
  "message": "**Attività controllabili per il piano A1:**\n\n...",
  "status": "success"
}
```

**Error Response**:
```json
{
  "message": "",
  "status": "error",
  "error": "Rasa service unavailable"
}
```

##### GET /api/predefined-questions
Ottieni domande predefinite

**Request**:
```bash
curl http://localhost:8080/gias/webchat/api/predefined-questions
```

**Response**:
```json
{
  "questions": [
    "Che domande posso fare?",
    "Attività del piano A1",
    "Stabilimenti del piano A32",
    "Chi dovrei controllare?"
  ]
}
```

### 9.4 Variabili Ambiente

```bash
# Python
export PYTHONPATH=/opt/GiAs:$PYTHONPATH
export VIRTUAL_ENV=/opt/GiAs/rasa-env

# Rasa
export RASA_HOME=/opt/GiAs
export RASA_MODEL_DIR=/opt/GiAs/models

# Go
export GOPATH=$HOME/go
export PATH=$PATH:$GOPATH/bin

# RasaWeb
export RASAWEB_CONFIG=/opt/GiAs/rasaweb/config/config.json
export RASAWEB_PORT=8080

# Logging
export LOG_LEVEL=info

# Performance
export OMP_NUM_THREADS=4
export OPENBLAS_NUM_THREADS=4
```

### 9.5 Glossario Termini

| Termine | Descrizione |
|---------|-------------|
| **Piano di Monitoraggio** | Piano ufficiale di controllo veterinario (es: A1, A32) |
| **ASL** | Azienda Sanitaria Locale |
| **OSA** | Operatore Settore Alimentare |
| **MACROAREA** | Categoria principale attività (es: ALLEVAMENTI, MACELLI) |
| **AGGREGAZIONE** | Sotto-categoria attività (es: BOVINI DA LATTE) |
| **LINEA DI ATTIVITA** | Dettaglio specifico attività controllabile |
| **Analisi Semantica** | Ricerca attività tramite similarità testuale |
| **Analisi Statistica** | Dati reali controlli eseguiti |
| **NLU** | Natural Language Understanding |
| **Intent** | Intenzione utente classificata da NLU |
| **Entity** | Informazione estratta dal messaggio (es: piano_id) |
| **Slot** | Variabile di stato conversazione |
| **Action** | Funzione Python eseguita in risposta a intent |
| **Story** | Flusso conversazionale predefinito |
| **Rule** | Regola always-active indipendente da contesto |
| **Dispatcher** | Oggetto per inviare messaggi a utente |
| **Tracker** | Stato conversazione corrente |

### 9.6 Risorse e Link

#### Documentazione Rasa
- **Rasa Docs**: https://rasa.com/docs/rasa/
- **Rasa SDK**: https://rasa.com/docs/rasa-sdk/
- **Rasa API**: https://rasa.com/docs/rasa/pages/http-api

#### Documentazione Go
- **Gin Framework**: https://gin-gonic.com/docs/
- **Go Templates**: https://pkg.go.dev/html/template

#### Tool e Library
- **Pandas**: https://pandas.pydata.org/docs/
- **Scikit-learn**: https://scikit-learn.org/stable/
- **NumPy**: https://numpy.org/doc/

#### Repository
- **GitHub GIAS**: (se disponibile)
- **Issues**: (se disponibile)

---

## 📌 Note Finali

### Versioning

**Versione attuale**: 2.0.1
**Data release**: Dicembre 2025
**Stato**: Production Ready ✅

**Changelog**:
- v2.0.1 (Dic 2025): Documentazione completa unificata
- v2.0.0 (Nov 2024): Performance ottimizzate (<2s response)
- v1.5.0 (Ott 2024): Help system completo
- v1.0.0 (Set 2024): Release iniziale

### Contributori

- **Sistema Veterinario Italiano**: Progetto principale
- **Claude Code**: Supporto sviluppo e documentazione

### Licenza

Proprietario: Sistema Veterinario Italiano
Uso interno

### Contatti

Per supporto o segnalazioni:
- **Issues**: Repository GitHub del progetto
- **Docs**: `/opt/GiAs/docs/`
- **Logs**: `/opt/GiAs/logs/`

---

## Appendice A: Guida Funzionale per Utenti Non Tecnici

### Cosa fa il Sistema GIAS e Come Funziona

Il sistema GIAS è un assistente virtuale che risponde a domande sui controlli veterinari. Per capire come funziona, immaginate di avere quattro archivi cartacei sul vostro tavolo, ciascuno con informazioni diverse ma collegate tra loro.

---

### I Quattro Archivi del Sistema

#### 📘 **Archivio 1: Registro dei Piani di Monitoraggio**
*File: piani_monitoraggio.csv - 736 piani*

**Cosa contiene:**
Questo archivio è come un'enciclopedia dei piani di controllo veterinario. Ogni piano ha:
- Un **codice** (esempio: A1, A32, B15)
- Un **nome completo** che descrive cosa si controlla (esempio: "Piano di eradicazione della tubercolosi, brucellosi e leucosi nei bovini")
- Eventuali **varianti** dello stesso piano (esempio: A1_A per bovini indenni, A1_C per bovini non indenni)

**Esempio pratico:**
```
Piano A1: "Eradicazione TBC, brucellosi e leucosi nei bovini"
Piano A32: "Farmacosorveglianza - controllo farmaci veterinari"
Piano B15: "Controllo residui negli alimenti di origine animale"
```

---

#### 📗 **Archivio 2: Catalogo delle Attività Controllabili**
*File: Master list rev 11_filtered.csv - 538 attività*

**Cosa contiene:**
Questo archivio è organizzato come un albero genealogico delle attività che possono essere sottoposte a controllo. Ha tre livelli:

1. **MACROAREA** (il settore generale)
   - Esempio: ALLEVAMENTI, MACELLI, LABORATORI, TRASPORTO

2. **AGGREGAZIONE** (la specializzazione)
   - Esempio: dentro ALLEVAMENTI → Bovini da latte, Bovini da carne, Suini, Ovicaprini

3. **LINEA DI ATTIVITÀ** (il dettaglio specifico)
   - Esempio: "Allevamenti di bovini da latte registrati"

**Esempio di struttura:**
```
ALLEVAMENTI
  ├── Bovini da latte
  │   └── Allevamenti bovini da latte registrati
  ├── Bovini da carne
  │   └── Allevamenti bovini da carne riconosciuti
  └── Suini
      └── Allevamenti suini registrati

MACELLI
  ├── Bovini
  │   └── Macelli per bovini riconosciuti
  └── Avicoli
      └── Macelli per avicoli registrati
```

---

#### 📙 **Archivio 3: Registro dei Controlli Effettivamente Eseguiti**
*File: vw_2025_eseguiti_filtered.csv - 61.247 controlli nel 2025*

**Cosa contiene:**
Questo archivio registra tutti i controlli che sono stati realmente fatti sul territorio. Per ogni controllo registra:
- Quale **piano** è stato applicato
- In quale **tipo di stabilimento** (macroarea, aggregazione, attività)
- Quale **ASL** ha fatto il controllo
- Quando è stato fatto (**data**)

**Esempio di record:**
```
Piano: A1 - Eradicazione TBC bovini
Stabilimento: ALLEVAMENTI - Bovini da latte
ASL: NAPOLI 1 CENTRO
Data: 15 gennaio 2025
```

Questo archivio permette di rispondere a domande come:
- "Dove sono stati fatti più controlli per il piano A1?"
- "Quanti controlli sono stati fatti in totale?"
- "Quali tipi di stabilimenti sono stati controllati di più?"

---

#### 📕 **Archivio 4: Elenco Stabilimenti Mai Controllati**
*File: osa_mai_controllati_con_linea_852-3_filtered.csv*

**Cosa contiene:**
Questo archivio tiene traccia degli Operatori del Settore Alimentare (OSA) che non sono mai stati ispezionati. Per ogni OSA registra:
- **Ragione sociale** (nome dell'azienda)
- **Tipo di attività**
- **ASL di competenza**
- **Data di registrazione**

Serve per dare priorità ai controlli, identificando chi non è mai stato controllato e da quanto tempo.

---

### Come il Sistema Collega i Dati per Rispondere

Il sistema GIAS usa questi quattro archivi in modi diversi a seconda della domanda che fate. Ecco come funziona:

---

### 🔍 **Tipo 1: Domande su "Quali attività controllare"**

**Domande esempio:**
- "Quali attività ha il piano A1?"
- "Cosa posso controllare con il piano A32?"
- "Attività del piano B15"

**Come funziona:**

1. **Prende il codice del piano** dalla vostra domanda (es: A1)

2. **Cerca nell'Archivio 1** (Piani) la descrizione completa:
   ```
   A1 → "Eradicazione tubercolosi, brucellosi e leucosi nei bovini"
   ```

3. **Confronta con l'Archivio 2** (Attività) usando l'intelligenza artificiale:
   Il sistema cerca quali attività sono più simili alla descrizione del piano.

   Esempio di ragionamento del sistema:
   - Piano parla di "tubercolosi bovini"
   - Cerco attività che contengono "bovini" o parole simili
   - Cerco attività che riguardano "allevamenti" (dove si controllano le malattie)
   - Assegno un punteggio di similarità ad ogni attività

4. **Restituisce le 5 attività più pertinenti** con il punteggio:
   ```
   1. ALLEVAMENTI - Bovini da latte (similarità: 94%)
   2. ALLEVAMENTI - Bovini da carne (similarità: 89%)
   3. MACELLI - Bovini (similarità: 81%)
   4. TRASPORTO - Animali vivi - bovini (similarità: 73%)
   5. LABORATORI - Analisi veterinarie (similarità: 69%)
   ```

**Perché è utile:**
Vi dice teoricamente dove potreste applicare un determinato piano di controllo, basandosi sul significato e contenuto del piano stesso.

---

### 📊 **Tipo 2: Domande su "Dove si applica realmente"**

**Domande esempio:**
- "Stabilimenti del piano A32"
- "Dove viene applicato il piano A1?"
- "Su quali strutture interviene il piano B15?"

**Come funziona:**

1. **Prende il codice del piano** dalla vostra domanda

2. **Cerca nell'Archivio 3** (Controlli eseguiti) tutti i controlli fatti con quel piano:
   ```
   Filtro: Piano = A32
   Risultato: 2.847 controlli trovati
   ```

3. **Raggruppa per tipo di stabilimento** e conta quante volte è stato controllato:
   ```
   ALLEVAMENTI - Suini: 1.247 controlli
   ALLEVAMENTI - Bovini: 892 controlli
   MANGIMIFICI: 445 controlli
   DEPOSITI - Medicinali veterinari: 263 controlli
   ...
   ```

4. **Mostra i primi 10 più controllati**

**Perché è utile:**
Vi dice la realtà operativa: dove è stato effettivamente usato quel piano, non dove teoricamente potrebbe essere usato. Sono dati reali, non previsioni.

**Differenza importante:**
- **Tipo 1** (attività) → Cosa POTREI controllare (analisi semantica)
- **Tipo 2** (stabilimenti) → Cosa è STATO controllato davvero (dati statistici reali)

---

### 💡 **Tipo 3: Domande generiche (con scelta)**

**Domande esempio:**
- "Info sul piano A1"
- "Dimmi del piano A32"
- "Cosa copre il piano B15?"

**Come funziona:**

Quando fate una domanda generica, il sistema non sa se volete sapere:
- Le attività teoriche controllabili (Tipo 1)
- I dati reali sui controlli (Tipo 2)

Quindi vi chiede di scegliere:

```
🤔 Per il piano A1, vuoi:

🔍 SEMANTICA: Scoprire quali attività sono controllabili
   (usa l'Archivio 1 + Archivio 2)
   → Mostra cosa POTREBBE rientrare nel piano

📊 STATISTICA: Vedere i dati reali sui controlli 2025
   (usa l'Archivio 3)
   → Mostra dove è STATO applicato davvero
```

Voi rispondete "semantica" o "statistica" e il sistema procede di conseguenza.

---

### 🎯 **Tipo 4: Domande sui controlli prioritari**

**Domande esempio:**
- "Chi dovrei controllare?"
- "Quali stabilimenti non sono mai stati controllati?"
- "Suggerimenti per controlli"

**Come funziona:**

1. **Identifica la vostra ASL** (passata dal sistema di autenticazione)
   ```
   ASL utente: NAPOLI 1 CENTRO
   ```

2. **Cerca nell'Archivio 4** (Mai controllati) filtrando per la vostra ASL:
   ```
   Filtro: ASL = NAPOLI 1 CENTRO
   AND mai controllato = SI
   ```

3. **Ordina per anzianità** (prima i più vecchi):
   ```
   1. Azienda XYZ - Macellazione bovini
      Registrato: 2020 - MAI CONTROLLATO (5 anni)

   2. Ristorante ABC - Somministrazione
      Registrato: 2022 - MAI CONTROLLATO (3 anni)

   3. Allevamento DEF - Suini
      Registrato: 2023 - MAI CONTROLLATO (2 anni)
   ```

**Perché è utile:**
Vi dà priorità operative concrete: chi va controllato per primo perché non è mai stato ispezionato.

---

### 🔗 **Tipo 5: Domande di confronto**

**Domande esempio:**
- "Confronta piano A1 con A32"
- "Differenze tra piano A1 e B15"

**Come funziona:**

1. **Recupera dati per entrambi i piani** dagli Archivi 1, 2 e 3

2. **Piano A1:**
   - Descrizione: Eradicazione TBC bovini
   - Attività: Allevamenti bovini (94%), Macelli bovini (81%)
   - Controlli 2025: 3.456
   - Stabilimenti più controllati: Allevamenti bovini da latte (1.234)

3. **Piano A32:**
   - Descrizione: Farmacosorveglianza
   - Attività: Allevamenti suini (91%), Mangimifici (87%)
   - Controlli 2025: 2.847
   - Stabilimenti più controllati: Allevamenti suini (1.247)

4. **Mostra le differenze affiancate**

---

### 📈 **Tipo 6: Domande con approfondimenti**

**Flusso conversazionale esempio:**

```
Voi: "Attività del piano A1"
Bot: [Mostra 5 attività con similarità]
     💡 Vuoi vedere gli stabilimenti dove si applica il piano A1?

Voi: "Sì"
Bot: [Mostra top 10 stabilimenti controllati]
     📊 Posso mostrarti i trend dei controlli per questo piano

Voi: "Dimmi di più"
Bot: [Mostra dettagli aggiuntivi dal piano A1]
```

Il sistema "ricorda" di cosa stavate parlando grazie alla **memoria conversazionale**.

---

### 🗂️ Come i Dati si Collegano: Schema Visivo

```
┌─────────────────────────────────────────────────────────────┐
│                 DOMANDA DELL'UTENTE                         │
│            "Attività del piano A1"                          │
└─────────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────────┐
│  ARCHIVIO 1: Piani (736 piani)                              │
│  ┌────────────────────────────────────────┐                 │
│  │ Codice: A1                             │                 │
│  │ Descrizione: "Eradicazione TBC,        │                 │
│  │  brucellosi, leucosi nei bovini"       │                 │
│  └────────────────────────────────────────┘                 │
└─────────────────────────────────────────────────────────────┘
                           ↓
              (Estrae: "TBC bovini brucellosi")
                           ↓
┌─────────────────────────────────────────────────────────────┐
│  ARCHIVIO 2: Attività (538 attività)                        │
│  ┌────────────────────────────────────────┐                 │
│  │ Per ogni attività, calcola similarità: │                 │
│  │                                        │                 │
│  │ "Allevamenti bovini latte"             │                 │
│  │ vs "TBC bovini brucellosi"             │                 │
│  │ → Similarità: 94%  ✓                   │                 │
│  │                                        │                 │
│  │ "Macelli suini"                        │                 │
│  │ vs "TBC bovini brucellosi"             │                 │
│  │ → Similarità: 31%  ✗                   │                 │
│  └────────────────────────────────────────┘                 │
└─────────────────────────────────────────────────────────────┘
                           ↓
              (Seleziona top 5 con similarità > 45%)
                           ↓
┌─────────────────────────────────────────────────────────────┐
│  RISPOSTA ALL'UTENTE                                        │
│  ────────────────────────────────────────                   │
│  1. ALLEVAMENTI - Bovini da latte (94%)                     │
│  2. ALLEVAMENTI - Bovini da carne (89%)                     │
│  3. MACELLI - Bovini (81%)                                  │
│  4. TRASPORTO - Animali vivi (73%)                          │
│  5. LABORATORI - Analisi veterinarie (69%)                  │
└─────────────────────────────────────────────────────────────┘
```

---

### Schema per Domande Statistiche

```
┌─────────────────────────────────────────────────────────────┐
│                 DOMANDA DELL'UTENTE                         │
│          "Stabilimenti del piano A32"                       │
└─────────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────────┐
│  ARCHIVIO 3: Controlli eseguiti (61.247 record)             │
│  ┌────────────────────────────────────────┐                 │
│  │ Filtra dove Piano = "A32"              │                 │
│  │ Risultato: 2.847 controlli             │                 │
│  │                                        │                 │
│  │ Record 1:                              │                 │
│  │  Piano: A32                            │                 │
│  │  Stabilimento: Allevamenti - Suini     │                 │
│  │  ASL: Napoli 1 Centro                  │                 │
│  │                                        │                 │
│  │ Record 2:                              │                 │
│  │  Piano: A32                            │                 │
│  │  Stabilimento: Allevamenti - Suini     │                 │
│  │  ASL: Salerno                          │                 │
│  │ ...                                    │                 │
│  └────────────────────────────────────────┘                 │
└─────────────────────────────────────────────────────────────┘
                           ↓
              (Raggruppa per tipo stabilimento e conta)
                           ↓
┌─────────────────────────────────────────────────────────────┐
│  CALCOLO STATISTICHE                                        │
│  ────────────────────────────────────────                   │
│  Allevamenti - Suini: 1.247 controlli                       │
│  Allevamenti - Bovini: 892 controlli                        │
│  Mangimifici: 445 controlli                                 │
│  ...                                                        │
└─────────────────────────────────────────────────────────────┘
                           ↓
              (Ordina per numero controlli, top 10)
                           ↓
┌─────────────────────────────────────────────────────────────┐
│  RISPOSTA ALL'UTENTE                                        │
│  ────────────────────────────────────────────                   │
│  Top 10 stabilimenti controllati per piano A32:             │
│                                                             │
│  1. Allevamenti - Suini: 1.247 controlli                    │
│  2. Allevamenti - Bovini: 892 controlli                     │
│  3. Mangimifici: 445 controlli                              │
│  ...                                                        │
│                                                             │
│  Totale controlli: 2.847                                    │
│  Tipologie stabilimenti coinvolte: 15                       │
└─────────────────────────────────────────────────────────────┘
```

---

### Casi d'Uso Pratici

#### **Caso 1: Pianificare un nuovo ciclo di controlli**

**Situazione:** Dovete organizzare i controlli per il piano A1

**Domande da fare al sistema:**

1. **"Attività del piano A1"**
   → Scoprite quali categorie di stabilimenti rientrano teoricamente nel piano

2. **"Stabilimenti del piano A1"**
   → Vedete dove sono stati fatti più controlli in passato

3. **"Chi dovrei controllare?"**
   → Ottenete la lista di chi non è mai stato controllato nella vostra ASL

**Risultato:** Avete una visione completa per pianificare i controlli in modo mirato

---

#### **Caso 2: Verificare l'applicazione di un piano**

**Situazione:** Volete capire se il piano A32 viene applicato correttamente

**Domande da fare:**

1. **"Attività del piano A32"**
   → Vedete dove DOVREBBE essere applicato (attività teoriche)

2. **"Stabilimenti del piano A32"**
   → Vedete dove VIENE applicato davvero (dati reali)

3. **"Confronta i risultati"**
   → Identificate eventuali discrepanze

**Esempio di scoperta:**
```
Attività teoriche:
- Allevamenti suini (91% similarità)
- Mangimifici (87% similarità)
- Allevamenti bovini (78% similarità)

Controlli reali 2025:
- Allevamenti suini: 1.247 controlli ✓
- Mangimifici: 445 controlli ✓
- Allevamenti bovini: 892 controlli ✓
- Depositi medicinali: 263 controlli (non previsto!) ⚠️

→ Scoprite che il piano viene applicato anche ai depositi,
  che non era tra le attività teoriche principali
```

---

#### **Caso 3: Giustificare le scelte operative**

**Situazione:** Dovete spiegare perché avete scelto di controllare certi stabilimenti

**Flusso:**

1. **"Attività del piano B15"**
   → Documentate quali attività rientrano nel piano

2. **Salvate i risultati** (potete chiedere "esporta dati")

3. **Usate la risposta del sistema** come base documentale:
   ```
   Il piano B15 (Residui negli alimenti) è applicabile a:
   - Allevamenti bovini da latte (similarità 94%)
   - Macelli bovini (similarità 89%)
   - Laboratori analisi (similarità 82%)

   Come risulta dall'analisi semantica del sistema GIAS
   basata sulle descrizioni ufficiali dei piani.
   ```

---

### Domande che il Sistema NON può rispondere

È importante sapere anche cosa il sistema **non può fare**:

❌ **"Quali sono le normative del piano A1?"**
   - Il sistema non ha accesso ai testi normativi, solo alle descrizioni dei piani

❌ **"Come si esegue un controllo per il piano A32?"**
   - Il sistema non contiene procedure operative o linee guida

❌ **"Quando scade il piano B15?"**
   - Non ha informazioni su scadenze o validità temporale dei piani

❌ **"Chi è il responsabile del piano A1 in ASL Napoli?"**
   - Non gestisce organigrammi o assegnazioni di responsabilità

❌ **"Mostrami i risultati dei controlli eseguiti"**
   - Ha solo statistiche aggregate, non i dettagli dei singoli controlli

❌ **"Calcola il budget necessario per il piano A32"**
   - Non ha dati economici o di costo

**Il sistema è specializzato in:**
✅ Collegare piani → attività controllabili
✅ Mostrare statistiche sui controlli eseguiti
✅ Identificare priorità operative
✅ Confrontare piani tra loro

---

### Personalizzazione per ASL

Il sistema riconosce automaticamente la vostra ASL quando accedete. Questo significa:

**Senza personalizzazione ASL:**
```
"Stabilimenti del piano A1"
→ Mostra statistiche NAZIONALI (tutti i controlli in Italia)
```

**Con personalizzazione ASL (es: Napoli 1 Centro):**
```
"Stabilimenti del piano A1"
→ Mostra solo controlli della vostra ASL
→ "Chi dovrei controllare?" mostra solo OSA della vostra ASL
```

**Come funziona tecnicamente:**
Quando vi autenticate con il vostro `user_id`, il sistema:
1. Legge i vostri dati dall'archivio personale
2. Identifica la vostra ASL
3. Filtra automaticamente tutti i risultati per la vostra ASL
4. Vi mostra solo dati pertinenti

---

### Glossario per Non Tecnici

- **Piano**: Programma ufficiale di controllo veterinario (es: A1, A32)
- **OSA**: Operatore Settore Alimentare (aziende, ristoranti, allevamenti, ecc.)
- **Macroarea**: Settore generale di attività (ALLEVAMENTI, MACELLI, ecc.)
- **Aggregazione**: Specializzazione dentro una macroarea (Bovini, Suini, ecc.)
- **Linea di attività**: Dettaglio specifico controllabile
- **Similarità**: Quanto due descrizioni sono simili tra loro (in percentuale)
- **Analisi semantica**: Il sistema "capisce" il significato delle parole, non solo le confronta lettera per lettera
- **Controllo eseguito**: Ispezione effettivamente fatta sul territorio e registrata
- **Registrato/Riconosciuto**: Classificazione amministrativa degli OSA

---

### Suggerimenti per Ottenere Risposte Migliori

1. **Siate specifici sul codice piano**
   - ✅ "Attività del piano A1"
   - ❌ "Attività sui bovini" (troppo generico)

2. **Usate parole chiave chiare**
   - Per analisi semantica: "attività", "cosa controllare"
   - Per dati reali: "stabilimenti", "dove si applica", "controlli eseguiti"
   - Per priorità: "chi controllare", "mai controllati"

3. **Sfruttate il follow-up**
   - Il sistema ricorda il contesto della conversazione
   - Dopo "Attività piano A1" potete dire "dimmi di più" o "confronta con A32"

4. **Chiedete aiuto**
   - "Che domande posso fare?"
   - "Come funzioni?"
   - Il sistema ha risposte di aiuto integrate

---

**Questa appendice è stata creata per permettere a chi non ha competenze informatiche di comprendere come il sistema GIAS utilizza i dati per rispondere alle domande operative quotidiane.**

---

**Ultimo aggiornamento**: 8 Dicembre 2025
**Autore Documentazione**: Claude Code AI Assistant
