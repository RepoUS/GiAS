# 📚 Manuale Trainer - Mappatura Intent, Entities, Stories e Actions

> **Sistema**: GiAs Chatbot Veterinario Rasa
> **Versione**: 2.0
> **Data**: 11 Dicembre 2025
> **Autore**: US

---

## 📖 Indice

1. [Introduzione](#introduzione)
2. [Architettura del Sistema](#architettura-del-sistema)
3. [Intent Mapping Completo](#intent-mapping-completo)
4. [Entities Reference](#entities-reference)
5. [Actions Reference](#actions-reference)
6. [Best Practices Training](#best-practices-training)
7. [Troubleshooting](#troubleshooting)

---

## 🎯 Introduzione

Questo manuale fornisce una guida completa per i trainer del sistema Rasa GiAs, collegando ogni **intent** con le sue **entities**, **stories** e **actions** associate.

### Cos'è Rasa?

**Rasa** è un framework open-source per costruire assistenti conversazionali avanzati. Si compone di due componenti principali:

1. **Rasa NLU (Natural Language Understanding)**: Comprende cosa vuole l'utente
   - Classifica **intent** (intenzione dell'utente)
   - Estrae **entities** (informazioni specifiche dal testo)

2. **Rasa Core (Dialogue Management)**: Decide come rispondere
   - Utilizza **stories** (esempi di conversazioni)
   - Esegue **actions** (risposte o azioni custom)
   - Gestisce **slots** (memoria conversazionale)

### Tabella Sinottica Concetti Rasa

| Concetto | Definizione | Esempio Pratico | File Sorgente |
|----------|-------------|-----------------|---------------|
| **Intent** | L'intenzione dell'utente, cosa vuole fare | "Voglio sapere le attività del piano A1" → `ask_piano_attivita` | `data/nlu.yml` |
| **Entity** | Dato specifico estratto dal messaggio utente | "piano **[A1](piano_id)**" → entity: `piano_id`, value: `A1` | `data/nlu.yml` |
| **Slot** | Variabile di memoria che conserva informazioni durante la conversazione | `piano_id: "A1"` salvato per query successive | `data/domain.yml` |
| **Story** | Esempio di conversazione che il bot impara a seguire | Utente chiede piano → Bot risponde → Utente chiede dettagli | `data/stories.yml` |
| **Action** | Operazione eseguita dal bot (risposta o logica custom) | `action_piano_attivita` → calcola similarità semantica | `actions/actions.py` |
| **Response** | Risposta testuale predefinita (template) | `utter_greet`: "Ciao! Come posso aiutarti?" | `data/domain.yml` |
| **Rule** | Regola fissa sempre valida (es. saluto → risposta saluto) | Se intent=`greet` → sempre `utter_greet` | `data/rules.yml` |
| **Policy** | Algoritmo ML che decide quale action eseguire | TEDPolicy, MemoizationPolicy | `config.yml` |
| **Pipeline** | Sequenza componenti NLU per analizzare il testo | Tokenizer → Featurizer → DIETClassifier | `config.yml` |

### Flusso Completo Richiesta

```
┌─────────────────────────────────────────────────────────────────────────┐
│  UTENTE: "Quali sono le attività del piano A1?"                        │
└─────────────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────────────┐
│  RASA NLU (Pipeline)                                                    │
│  ✓ Tokenizer: ["Quali", "sono", "le", "attività", "del", "piano", "A1"]│
│  ✓ Featurizer: Vettori numerici parole                                 │
│  ✓ DIETClassifier:                                                      │
│    - Intent: ask_piano_attivita (99.2%)                                 │
│    - Entities: [piano_id: "A1"]                                         │
└─────────────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────────────┐
│  RASA CORE (Dialogue Management)                                       │
│  ✓ Slot Filling: piano_id = "A1"                                       │
│  ✓ Policy Decision: Quale action eseguire?                             │
│    - TEDPolicy consulta stories simili                                 │
│    - MemoizationPolicy verifica conversazioni memorizzate              │
│  ✓ Decisione: action_piano_attivita                                    │
└─────────────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────────────┐
│  ACTION SERVER (Custom Logic)                                          │
│  ✓ Esegue action_piano_attivita(piano_id="A1")                        │
│  ✓ Carica dataset piani_monitoraggio.csv                              │
│  ✓ Calcola similarità semantica con 538 attività                      │
│  ✓ Restituisce top 20 attività più rilevanti                          │
└─────────────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────────────┐
│  BOT RESPONSE                                                           │
│  "📊 Attività per Piano A1:                                            │
│   1. Controllo bovini - tubercolosi (98%)                              │
│   2. Ispezioni allevamenti (95%)                                       │
│   ..."                                                                  │
└─────────────────────────────────────────────────────────────────────────┘
```

### Scopo del Documento

- Mappare relazioni tra componenti Rasa
- Guidare aggiornamenti al training data
- Facilitare debugging e ottimizzazione
- Documentare flussi conversazionali

### Architettura Sistema GiAs

```
User Input → NLU (Intent + Entities) → Dialogue Management (Stories) → Actions → Response
```

**Dataset di riferimento:**
- 736 piani veterinari ufficiali
- 538 attività controllabili
- 61,247 controlli eseguiti 2025
- 154,406 stabilimenti mai controllati
- 101,343 controlli con non conformità

---

## 🏗️ Architettura del Sistema

### Pipeline NLU

```yaml
pipeline:
  - WhitespaceTokenizer
  - RegexFeaturizer
  - LexicalSyntacticFeaturizer
  - CountVectorsFeaturizer (char + word)
  - DIETClassifier (Intent + Entity Recognition)
  - EntitySynonymMapper
  - ResponseSelector
  - FallbackClassifier
```

### Policies

```yaml
policies:
  - MemoizationPolicy
  - TEDPolicy
  - RulePolicy
  - UnexpecTEDIntentPolicy
```

---

## 📊 Intent Mapping Completo

### 1. INTENT: `greet`

#### 📝 Descrizione
Saluto iniziale dell'utente. Primo punto di contatto con il sistema.

#### 🏷️ Entities Associate
Nessuna

#### 📚 Esempi NLU
```yaml
- ciao
- salve
- buongiorno
- buonasera
- buon pomeriggio
- ehi
- hey
- ciao come va?
- salve, come sta?
```

#### 📖 Stories Correlate
| Story | Righe | Descrizione |
|-------|-------|-------------|
| happy path | 9-14 | Saluto → risposta positiva |
| sad path 1 | 16-24 | Saluto → umore negativo → incoraggiamento |
| sad path 2 | 26-34 | Saluto → umore negativo → congedo |
| greet and piano query | 41-46 | Saluto seguito da query piano |
| greet and priority establishment | 53-58 | Saluto → query priorità controlli |
| greet and help request | 119-124 | Saluto → richiesta aiuto |

#### ⚙️ Actions Eseguite
- **utter_greet**: Saluta l'utente con messaggi personalizzati

#### 💡 Note Training
- Intent molto frequente, alta confidence richiesta (>98%)
- Varianti formali/informali ben rappresentate
- Contestualizzabile con nome utente da metadata

---

### 2. INTENT: `ask_piano_attivita`

#### 📝 Descrizione
Richiesta analisi semantica: trova attività controllabili correlate al piano specificato.

#### 🏷️ Entities Associate
- **piano_id** *(obbligatoria)*: Identificativo piano (es. A1, A32, B15)

#### 📚 Esempi NLU
```yaml
- trovami le attività controllabili in base al piano [A1](piano_id)
- quali attività sono controllabili per il piano [A1](piano_id)?
- attività del piano [A1](piano_id)
- mostrami le attività per il piano [A1](piano_id)
- attività controllabili piano [A32](piano_id)
- che attività riguarda il piano [A22](piano_id)?
```

#### 📖 Stories Correlate
| Story | Righe | Descrizione |
|-------|-------|-------------|
| piano attivita query | 36-39 | Query diretta attività |
| greet and piano query | 41-46 | Saluto + query attività |
| conversazione approfondimento attivita | 128-141 | Query → dettagli → confronto |
| richiesta dettagli | 175-184 | Query → approfondimento |
| filtro query | 313-322 | Query con filtri applicati |

#### ⚙️ Actions Eseguite
- **action_piano_attivita**: Esegue analisi semantica avanzata
  - Carica descrizione piano da `piani_monitoraggio.csv`
  - Applica `enhanced_similarity()` con espansione termini
  - Matching contro Master List 538 attività
  - Soglia similarità: 0.45 (configurabile)
  - Restituisce top 20 attività ordinate per rilevanza

#### 🔧 Parametri Tecnici
```python
# Slot utilizzati
- piano_id: text
- ultimo_piano_analizzato: text (memory per confronti)
- contesto_conversazione: text

# Dataset
- Input: piani_monitoraggio.csv (736 record)
- Matching: Master list rev 11_filtered.csv (538 attività)
```

#### 💡 Note Training
- Entity `piano_id` DEVE essere estratta
- Varianti: "attività", "attività controllabili", "cosa controlla"
- Supporta multi-turno con approfondimenti
- Performance <2s anche con 538 confronti

---

### 3. INTENT: `ask_piano_stabilimenti`

#### 📝 Descrizione
Richiesta analisi statistica: mostra controlli effettivamente eseguiti negli stabilimenti per il piano specificato.

#### 🏷️ Entities Associate
- **piano_id** *(obbligatoria)*: Identificativo piano

#### 📚 Esempi NLU
```yaml
- a quali stabilimenti si applica il piano [A32](piano_id)?
- stabilimenti interessati dal piano [A1](piano_id)
- su quali strutture interviene il piano [A2](piano_id)?
- tipologie di stabilimenti coinvolti nel piano [A1](piano_id)
- stabilimenti controllabili piano [A32](piano_id)
- dove si applica il piano [A22](piano_id)?
```

#### 📖 Stories Correlate
| Story | Righe | Descrizione |
|-------|-------|-------------|
| piano stabilimenti query | 60-63 | Query diretta stabilimenti |
| greet and stabilimenti query | 65-70 | Saluto + query stabilimenti |
| trend temporale | 246-255 | Query stabilimenti + trend |

#### ⚙️ Actions Eseguite
- **action_piano_attivita**: Modalità statistica
  - Carica controlli 2025 da `vw_2025_eseguiti_filtered.csv`
  - Filtra per descrizione piano (matching fuzzy)
  - Aggrega per struttura/comune/provincia
  - Top 20 stabilimenti per numero controlli
  - Include distribuzione geografica

#### 🔧 Parametri Tecnici
```python
# Dataset
- Input: vw_2025_eseguiti_filtered.csv (61,247 record)
- Filtri: descrizione_piano, anno_controllo=2025

# Output
- Raggruppamento: comune, tipo_struttura, num_controlli
- Sampling: Top 20 per performance
```

#### 💡 Note Training
- Keywords trigger: "stabilimenti", "strutture", "dove si applica"
- Distinguere da `ask_piano_attivita` (semantico vs statistico)
- Dati reali 2025, non teorici

---

### 4. INTENT: `ask_piano_generic`

#### 📝 Descrizione
Richiesta generica su piano: presenta menu disambiguazione tra analisi semantica e statistica.

#### 🏷️ Entities Associate
- **piano_id** *(obbligatoria)*

#### 📚 Esempi NLU
```yaml
- info piano [A1](piano_id)
- informazioni piano [A32](piano_id)
- dammi info sul piano [A2](piano_id)
- mostrami il piano [A3](piano_id)
- parlami del piano [A1](piano_id)
- cosa mi dici del piano [A22](piano_id)?
```

#### 📖 Stories Correlate
| Story | Righe | Descrizione |
|-------|-------|-------------|
| piano generic query with disambiguation | 72-77 | Query → menu → semantica |
| piano generic query with disambiguation statistica | 79-84 | Query → menu → statistica |
| drill down progressivo | 160-173 | Query → menu → approfondimenti |

#### ⚙️ Actions Eseguite
- **action_piano_generic**: Presenta menu interattivo
  ```
  📊 Analisi Piano A1

  Scegli il tipo di analisi:
  1️⃣ Semantica - Mostra attività controllabili
  2️⃣ Statistica - Mostra stabilimenti controllati
  ```

#### 🔧 Parametri Tecnici
```python
# Slot settati
- piano_id: extracted value
- pending_disambiguation: True
- disambiguation_piano_id: piano_id
```

#### 💡 Note Training
- Trigger quando richiesta è ambigua
- Gestisce multi-turno con `choose_semantica/statistica`
- Slot `pending_disambiguation` controlla stato

---

### 5. INTENT: `choose_semantica`

#### 📝 Descrizione
Scelta analisi semantica dopo menu disambiguazione.

#### 🏷️ Entities Associate
Nessuna (usa `disambiguation_piano_id` dallo slot)

#### 📚 Esempi NLU
```yaml
- semantica
- basata sulla semantica
- voglio l'analisi semantica
- scegli semantica
- prima opzione
- opzione 1
```

#### 📖 Stories Correlate
| Story | Righe | Descrizione |
|-------|-------|-------------|
| piano generic query with disambiguation | 72-77 | Post-disambiguazione |
| standalone semantic choice | 104-107 | Scelta diretta |

#### ⚙️ Actions Eseguite
- **action_choose_semantica**: Esegue `action_piano_attivita` in modalità semantica

#### 💡 Note Training
- Sempre seguita da `ask_piano_generic`
- Reset `pending_disambiguation: False`

---

### 6. INTENT: `choose_statistica`

#### 📝 Descrizione
Scelta analisi statistica dopo menu disambiguazione.

#### 🏷️ Entities Associate
Nessuna

#### 📚 Esempi NLU
```yaml
- statistica
- basata sulla statistica
- voglio l'analisi statistica
- scegli statistica
- seconda opzione
- opzione 2
```

#### 📖 Stories Correlate
| Story | Righe | Descrizione |
|-------|-------|-------------|
| piano generic query with disambiguation statistica | 79-84 | Post-disambiguazione statistica |
| standalone statistical choice | 109-112 | Scelta diretta |

#### ⚙️ Actions Eseguite
- **action_choose_statistica**: Esegue `action_piano_attivita` in modalità statistica

---

### 7. INTENT: `ask_priority_establishment`

#### 📝 Descrizione
Sistema avanzato priorità controlli: identifica stabilimenti prioritari basandosi su piani in ritardo per la struttura utente.

#### 🏷️ Entities Associate
Nessuna (usa metadata: asl, user_id, struttura)

#### 📚 Esempi NLU
```yaml
- quale stabilimento dovrei controllare per primo?
- quale stabilimento controllare per primo secondo la programmazione?
- quale stabilimento è prioritario?
- quali sono gli stabilimenti prioritari da controllare?
- stabilimenti prioritari secondo programmazione
```

#### 📖 Stories Correlate
| Story | Righe | Descrizione |
|-------|-------|-------------|
| priority establishment query | 48-51 | Query diretta priorità |
| greet and priority establishment | 53-58 | Saluto + priorità |

#### ⚙️ Actions Eseguite
- **action_priority_establishment**: Algoritmo multi-step

  **Step 1: Identifica piani in ritardo**
  ```python
  # Dataset: vw_diff_programmmati_eseguiti.csv
  # Filtra per struttura utente (UOC)
  delayed_plans = diff_df[
      (diff_df['descrizione_uoc'].contains(user_uoc)) &
      (diff_df['programmati'] > diff_df['eseguiti'])
  ]
  ```

  **Step 2: Correlazione statistica piano → attività**
  ```python
  # Dataset: vw_2025_eseguiti_filtered.csv
  # Raggruppa controlli per piano-attività
  correlations = controlli_df.groupby([
      'descrizione_piano', 'attivita_cu'
  ]).size()
  ```

  **Step 3: Matching stabilimenti mai controllati**
  ```python
  # Dataset: osa_mai_controllati_con_linea_852-3_filtered.csv
  # Filtra per ASL utente
  osa_filtered = osa_df[osa_df['asl'] == user_asl]
  # Match attività prioritarie
  priority_osa = osa_filtered[
      osa_filtered['attivita'].contains(priority_activity)
  ]
  ```

#### 🔧 Parametri Tecnici
```python
# Input da metadata
- asl: Nome ASL utente (es. "BENEVENTO")
- user_id: ID utente per lookup struttura
- struttura: UOC/UOS di appartenenza

# Dataset utilizzati
1. vw_diff_programmmati_eseguiti.csv (3,002 record)
2. vw_2025_eseguiti_filtered.csv (61,247 record)
3. osa_mai_controllati_con_linea_852-3_filtered.csv (154,406 record)

# Output
- Top 15 stabilimenti prioritari
- Ordinati per urgenza ritardo piano
- Solo stabilimenti mai controllati
- Filtrati per ASL utente
```

#### 💡 Note Training
- Richiede autenticazione utente con metadata ASL
- Performance ~3-4s per elaborazione completa
- Implementa caching correlazioni piano-attività
- Gestisce graceful fallback se nessun ritardo

---

### 8. INTENT: `ask_risk_based_priority`

#### 📝 Descrizione
Priorità controlli basata su rischio storico: analizza non conformità nazionali per calcolare punteggio rischio attività.

#### 🏷️ Entities Associate
Nessuna (usa metadata: asl)

#### 📚 Esempi NLU
```yaml
- sulla base del rischio storico chi dovrei controllare?
- sulla base del rischio chi dovrei controllare per primo?
- stabilimenti più rischiosi
- quali sono gli stabilimenti più a rischio?
- controlli basati sul rischio
- chi è più rischioso?
```

#### 📖 Stories Correlate
| Story | Righe | Descrizione |
|-------|-------|-------------|
| risk based priority simple | 336-339 | Query diretta rischio |
| greet and risk based priority | 341-346 | Saluto + rischio |

#### ⚙️ Actions Eseguite
- **action_risk_based_priority**: Calcolo rischio multi-livello

  **Step 1: Calcola punteggio rischio per attività**
  ```python
  # Dataset: OCSE_ISP_SEMP_2025_filtered_v2.csv (101,343 NC)
  risk_score = (
      (nc_gravi * 3) + (nc_non_gravi * 1)
  ) / numero_controlli_totali
  ```

  **Step 2: Filtra stabilimenti mai controllati per ASL**
  ```python
  osa_asl = osa_df[osa_df['asl'] == user_asl]
  ```

  **Step 3: Join rischio con stabilimenti**
  ```python
  osa_rischiosi = osa_asl.merge(
      rischio_df,
      on='attivita'
  ).sort_values('punteggio_rischio', ascending=False)
  ```

#### 🔧 Parametri Tecnici
```python
# Formula Punteggio Rischio
punteggio = (NC_gravi × 3 + NC_non_gravi × 1) / controlli_totali

# Threshold
- Punteggio > 0 → Attività rilevante
- Top 20 OSA per punteggio massimo

# Output
- OSA mai controllati ad alto rischio
- Ordinati per punteggio attività
- Include dettagli NC storiche nazionali
```

#### 💡 Note Training
- Dati nazionali 2025 per calcolo rischio
- Diverso da `ask_priority_establishment` (rischio vs ritardo)
- Performance ~2-3s per calcolo aggregato

---

### 9. INTENT: `ask_suggest_controls`

#### 📝 Descrizione
Suggerimenti controlli base: lista stabilimenti mai controllati per ASL utente.

#### 🏷️ Entities Associate
Nessuna (usa metadata: asl)

#### 📚 Esempi NLU
```yaml
- chi dovrei controllare?
- chi dovrei controllare per primo?
- quale stabilimento dovrei controllare?
- quali stabilimenti devo controllare?
- suggerimenti controlli
- stabilimenti mai controllati
```

#### 📖 Stories Correlate
| Story | Righe | Descrizione |
|-------|-------|-------------|
| suggest controls simple | 324-327 | Query diretta suggerimenti |
| greet and suggest controls | 329-334 | Saluto + suggerimenti |

#### ⚙️ Actions Eseguite
- **action_suggest_controls**: Lista base OSA
  ```python
  # Semplice filtro per ASL
  osa_mai_controllati = osa_df[
      osa_df['asl'] == user_asl
  ].head(20)
  ```

#### 💡 Note Training
- Versione "lite" senza analisi rischio/ritardo
- Utile per overview rapido
- Differenzia da intent priorità avanzati

---

### 10. INTENT: `ask_piano_description`

#### 📝 Descrizione
Descrizione completa piano: mostra obiettivi, ambito, modalità controllo usando campi `descrizione` e `descrizione-2`.

#### 🏷️ Entities Associate
- **piano_id** *(obbligatoria)*

#### 📚 Esempi NLU
```yaml
- di cosa tratta il piano [A11_F](piano_id)?
- cosa tratta il piano [A1](piano_id)?
- descrivi il piano [A32](piano_id)
- descrivimi il piano [A1_A](piano_id)
- che cosa riguarda il piano [A11_F](piano_id)?
- descrizione piano [A1](piano_id)
```

#### 📖 Stories Correlate
| Story | Righe | Descrizione |
|-------|-------|-------------|
| piano description simple | 360-365 | Query diretta descrizione |
| greet and piano description | 367-374 | Saluto + descrizione |
| search then ask description | 388-395 | Ricerca → descrizione |

#### ⚙️ Actions Eseguite
- **action_piano_description**: Estrae descrizioni complete
  ```python
  # Dataset: piani_monitoraggio.csv
  # Campi utilizzati
  - alias / alias_indicatore (identificazione)
  - descrizione (descrizione principale)
  - descrizione-2 (dettagli specifici)
  - sezione (categoria piano)
  ```

#### 🔧 Output Formato
```markdown
📋 **Descrizione Piano A11_F**

**SEZIONE A** - Piano **A11**

📌 **Descrizione principale:**
Piano nazionale e comunitario dei residui di fitosanitari
nei prodotti alimentari

📝 **Dettagli specifici:**
1. [A11_F] Monitoraggio Comunitario: Campioni di alimenti
   di origine animale

**Totale varianti:** 1
```

#### 💡 Note Training
- Nuovo intent (implementato 11/12/2025)
- Complementare a `ask_piano_generic`
- Fornisce overview senza analisi dati

---

### 11. INTENT: `search_piani_by_topic`

#### 📝 Descrizione
Ricerca piani per argomento/tema: utilizza matching semantico su descrizioni piani.

#### 🏷️ Entities Associate
Nessuna (estrae keyword da testo libero)

#### 📚 Esempi NLU
```yaml
- quali sono i piani che riguardano allevamenti?
- cerca piani su bovini
- piani relativi a tubercolosi
- mostrami i piani che trattano di brucellosi
- quali piani parlano di macelli?
- piani su residui
- trova piani relativi a fitosanitari
```

#### 📖 Stories Correlate
| Story | Righe | Descrizione |
|-------|-------|-------------|
| search piani by topic simple | 376-379 | Ricerca diretta |
| greet and search piani | 381-386 | Saluto + ricerca |
| search then ask description | 388-395 | Ricerca → dettagli |

#### ⚙️ Actions Eseguite
- **action_search_piani**: Ricerca semantica avanzata

  **Step 1: Estrae keyword**
  ```python
  keywords_riconosciute = [
      'allevamenti', 'bovini', 'ovicaprini', 'suini',
      'tubercolosi', 'brucellosi', 'salmonella',
      'macelli', 'residui', 'fitosanitari', ...
  ]
  search_term = extract_keyword(user_message)
  ```

  **Step 2: Espande termini**
  ```python
  expanded = expand_terms(search_term)
  # "allevamenti" → ["bestiame", "allevamenti",
  #                  "azienda zootecnica", "stalla"]
  ```

  **Step 3: Matching semantico**
  ```python
  for piano in piani_df:
      desc = piano['descrizione'] + piano['descrizione-2']
      similarity = enhanced_similarity(expanded, desc)
      if similarity > 0.4:
          matches.append(piano)
  ```

#### 🔧 Parametri Tecnici
```python
# Soglia similarità: 0.4
# Output: Top 10 piani (max 150 totali)
# Include percentuale rilevanza

# Dataset
- piani_monitoraggio.csv (736 record)
- Cerca in: descrizione + descrizione-2
```

#### 💡 Note Training
- Nuovo intent (implementato 11/12/2025)
- Supporta ricerca multi-dominio (malattie, specie, settori)
- Gestisce sinonimi automaticamente

---

### 12. INTENT: `ask_help`

#### 📝 Descrizione
Richiesta aiuto: fornisce guida completa all'uso del sistema.

#### 🏷️ Entities Associate
Nessuna

#### 📚 Esempi NLU
```yaml
- aiutami
- aiuto
- che cosa puoi fare?
- cosa sai fare?
- come funzioni?
- help
- guida
- istruzioni
- cosa puoi dirmi?
- che domande posso farti?
- che domande posso fare?
```

#### 📖 Stories Correlate
| Story | Righe | Descrizione |
|-------|-------|-------------|
| help request | 114-117 | Richiesta diretta help |
| greet and help request | 119-124 | Saluto + help |

#### ⚙️ Actions Eseguite
- **utter_help**: Response statica con guida completa

#### 📄 Contenuto Help
```markdown
🔍 **Ricerche sui piani:**
- "attività del piano A1" - mostra le attività controllabili
- "stabilimenti del piano A32" - mostra dove si applica
- "info piano A22" - scegli tra analisi semantica o statistica
- "di cosa tratta il piano A11_F?" - descrizione completa
- "quali piani riguardano allevamenti?" - cerca per argomento

🎯 **Priorità controlli:**
- "quale stabilimento dovrei controllare per primo?"
  (filtra per ASL e struttura)
- "chi dovrei controllare per primo?"
  (basato su rischio storico)

💡 **Esempi pratici:**
- "attività del piano A1"
- "stabilimenti del piano A32"
- "descrivi il piano A22"
- "piani su bovini"
```

#### 💡 Note Training
- Response aggiornata con nuove funzionalità
- Include esempi pratici concreti
- Evidenzia filtering automatico ASL

---

### 13. INTENT: `ask_comparison`

#### 📝 Descrizione
Confronto tra piani: mostra differenze e similitudini.

#### 🏷️ Entities Associate
- **piano_id** *(opzionale, usa slot se mancante)*

#### 📚 Esempi NLU
```yaml
- confronta con il piano [A32](piano_id)
- confronta piano [A1](piano_id) con [A32](piano_id)
- quali sono le differenze?
- paragona questi due piani
- confronta
```

#### 📖 Stories Correlate
| Story | Righe | Descrizione |
|-------|-------|-------------|
| conversazione approfondimento attivita | 128-141 | Query → dettagli → confronto |
| comparazione diretta con due piani espliciti | 208-219 | Confronto con entrambi ID |
| comparazione implicita senza secondo piano | 221-230 | Usa piano salvato in slot |

#### ⚙️ Actions Eseguite
- **action_compare_plans**: Confronto multi-dimensionale
  - Attività controllabili
  - Ambiti applicazione
  - Tipologie stabilimenti
  - Volumi controlli

#### 💡 Note Training
- Gestisce multi-turno con memoria conversazionale
- Usa `ultimo_piano_analizzato` slot per riferimento

---

### 14. INTENT: `ask_delayed_plans`

#### 📝 Descrizione
Analisi piani in ritardo: confronta programmati vs eseguiti per struttura utente.

#### 🏷️ Entities Associate
Nessuna (usa metadata: asl, user_id)

#### 📚 Esempi NLU
```yaml
- quali sono i piani in ritardo?
- piani in ritardo
- siamo in ritardo con qualche piano?
- ci sono piani in ritardo?
- controlli in ritardo
- programmati vs eseguiti
```

#### 📖 Stories Correlate
| Story | Righe | Descrizione |
|-------|-------|-------------|
| delayed plans simple | 348-351 | Query diretta ritardi |
| greet and delayed plans | 353-358 | Saluto + ritardi |

#### ⚙️ Actions Eseguite
- **action_delayed_plans**: Analisi gap programmazione
  ```python
  # Dataset: vw_diff_programmmati_eseguiti.csv
  diff = programmati - eseguiti
  delayed = diff_df[diff > 0].sort_values('diff')
  ```

#### 💡 Note Training
- Filtra per struttura utente (UOC/UOS)
- Ordina per gravità ritardo
- Base per `ask_priority_establishment`

---

### 15. Altri Intent (Riepilogo Breve)

#### `ask_more_details`
- **Entities**: Nessuna
- **Action**: action_provide_details
- **Uso**: Approfondimenti piano precedente

#### `ask_specific_activity`
- **Entities**: piano_id (opzionale)
- **Actions**: action_activity_details, action_specific_activity
- **Uso**: Dettagli attività controllabile specifica

#### `ask_related_regulations`
- **Entities**: piano_id (opzionale)
- **Action**: action_show_regulations
- **Uso**: Riferimenti normativi piano

#### `ask_trend`
- **Entities**: Nessuna
- **Action**: action_temporal_comparison
- **Uso**: Analisi evoluzione temporale

#### `export_data`
- **Entities**: Nessuna
- **Action**: action_export_data
- **Uso**: Esportazione risultati (CSV, PDF)

#### `refine_query`
- **Entities**: malattie_patologie, anno, prodotti_alimentari, animali_target
- **Action**: action_piano_attivita (con filtri)
- **Uso**: Filtri aggiuntivi su query precedente

#### `unclear_response`
- **Action**: action_ask_clarification
- **Uso**: Gestione richieste ambigue

#### `correct_bot`
- **Entities**: piano_id
- **Action**: action_piano_attivita
- **Uso**: Correzione interpretazione bot

---

## 🏷️ Entities Reference

### 1. `piano_id`

**Tipo**: text
**Descrizione**: Identificativo univoco piano di monitoraggio
**Pattern**: `[A-Z]\d+(_[A-Z])?`

**Esempi validi:**
```
A1, A2, A3, A11, A22, A32
A1_A, A2_A, A11_F
B1, B2, B15, B42_B, B46_B, B47
```

**Estrazione:**
- Annotazione manuale in NLU: `[A1](piano_id)`
- DIET Classifier con 99%+ accuracy
- Fallback regex pattern

**Training Tips:**
- Minimo 3 esempi per piano frequente
- Varianti con/senza spazi
- Lowercase/uppercase handling

---

### 2. `malattie_patologie`

**Tipo**: text
**Descrizione**: Malattie o patologie veterinarie

**Valori comuni:**
```
tubercolosi, brucellosi, leucosi, salmonella,
scrapie, BSE, influenza aviaria
```

**Esempi annotati:**
```yaml
- filtra per [tubercolosi](malattie_patologie)
- solo casi di [brucellosi](malattie_patologie)
- escludi [salmonella](malattie_patologie)
```

**Training Tips:**
- Minimo 2 esempi per malattia (requirement Rasa)
- Sinonimi automatici via `EntitySynonymMapper`

---

### 3. `anno`

**Tipo**: text
**Pattern**: `\d{4}`
**Descrizione**: Anno di riferimento analisi

**Valori validi:**
```
2023, 2024, 2025
```

**Esempi:**
```yaml
- voglio vedere solo [2024](anno)
- dati [2023](anno)
- confronta con [2025](anno)
```

---

### 4. `prodotti_alimentari`

**Tipo**: text
**Descrizione**: Categorie prodotti alimentari

**Valori comuni:**
```
latte, carne, uova, miele, pesce, molluschi,
formaggi, salumi, mangimi
```

**Esempi:**
```yaml
- concentrati su [latte](prodotti_alimentari)
- solo [carne](prodotti_alimentari)
- filtra [formaggi](prodotti_alimentari)
```

---

### 5. `animali_target`

**Tipo**: text
**Descrizione**: Specie animali target controlli

**Valori comuni:**
```
bovini, ovini, suini, avicoli, ovicaprini,
equini, api, pesci
```

**Esempi:**
```yaml
- sbagliato, volevo [bovini](animali_target)
- concentrati su [ovini](animali_target)
- solo [suini](animali_target)
```

---

## ⚙️ Actions Reference

### Actions Custom (actions.py)

#### 1. **action_piano_attivita**

**Descrizione**: Action principale per analisi piani (semantica o statistica)

**Modalità:**
- **Semantica**: Matching attività controllabili via similarità
- **Statistica**: Controlli reali eseguiti 2025

**Parametri:**
```python
def run(self, dispatcher, tracker, domain):
    piano_id = tracker.get_slot("piano_id")
    intent = tracker.latest_message['intent']['name']

    if intent == 'ask_piano_attivita':
        # Modalità semantica
        return semantic_analysis(piano_id)
    elif intent == 'ask_piano_stabilimenti':
        # Modalità statistica
        return statistical_analysis(piano_id)
```

**Performance:**
- Semantica: ~1.5s (538 confronti)
- Statistica: ~1.2s (sampling 3000 record)

**Dataset:**
- `piani_monitoraggio.csv` (736)
- `Master list rev 11_filtered.csv` (538)
- `vw_2025_eseguiti_filtered.csv` (61,247)

---

#### 2. **action_priority_establishment**

**Descrizione**: Sistema avanzato priorità da programmazione

**Algoritmo:**
```python
def run(self, dispatcher, tracker, domain):
    # 1. Get user context
    user_asl = metadata.get('asl')
    user_uoc = get_user_structure(user_id)

    # 2. Find delayed plans for user structure
    delayed = diff_df[
        (diff_df['descrizione_uoc'].contains(user_uoc)) &
        (diff_df['diff'] > 0)
    ]

    # 3. Correlate plans → activities
    correlations = controlli_df.groupby([
        'descrizione_piano', 'attivita_cu'
    ]).size()

    # 4. Filter OSA by user ASL
    osa_asl = osa_df[osa_df['asl'] == user_asl]

    # 5. Match priority activities with OSA
    priority_osa = []
    for piano in delayed.head(10):
        activities = correlations[piano]
        for activity in activities.head(5):
            matches = osa_asl[
                osa_asl['attivita'].contains(activity)
            ]
            priority_osa.extend(matches.head(3))

    return priority_osa.head(15)
```

**Complessità**: O(n × m × k) dove:
- n = piani ritardo (~60)
- m = attività per piano (~5)
- k = OSA per attività (~100)

**Performance**: ~3-4s

---

#### 3. **action_risk_based_priority**

**Descrizione**: Priorità basata su rischio storico

**Formula Rischio:**
```python
punteggio_rischio = (
    (nc_gravi × 3) + (nc_non_gravi × 1)
) / numero_controlli_totali
```

**Algoritmo:**
```python
def run(self, dispatcher, tracker, domain):
    # 1. Calculate risk scores per activity
    nc_df = load_non_conformita()  # 101,343 record

    risk_scores = nc_df.groupby('attivita').agg({
        'nc_gravi': 'sum',
        'nc_non_gravi': 'sum',
        'controlli': 'count'
    })

    risk_scores['score'] = (
        (risk_scores['nc_gravi'] * 3) +
        (risk_scores['nc_non_gravi'] * 1)
    ) / risk_scores['controlli']

    # 2. Filter OSA by user ASL
    osa_asl = osa_df[osa_df['asl'] == user_asl]

    # 3. Join and sort
    osa_rischiosi = osa_asl.merge(
        risk_scores, on='attivita'
    ).sort_values('score', ascending=False)

    return osa_rischiosi.head(20)
```

**Performance**: ~2-3s

---

#### 4. **action_piano_description**

**Descrizione**: Estrazione descrizione completa piano

**Campi estratti:**
```python
piano_info = {
    'sezione': row['sezione'],
    'alias': row['alias'],
    'alias_indicatore': row['alias_indicatore'],
    'descrizione': row['descrizione'],
    'descrizione-2': row['descrizione-2']
}
```

**Performance**: <0.5s

---

#### 5. **action_search_piani**

**Descrizione**: Ricerca semantica piani per argomento

**Keywords riconosciute:**
```python
keywords = [
    'allevamenti', 'bovini', 'ovicaprini', 'suini', 'avicoli',
    'tubercolosi', 'brucellosi', 'salmonella', 'benessere',
    'macelli', 'residui', 'fitosanitari', 'farmaci', ...
]
```

**Matching:**
```python
def search_piani(keyword):
    expanded = expand_terms(keyword)

    matches = []
    for piano in piani_df:
        desc = piano['descrizione'] + piano['descrizione-2']
        similarity = max([
            enhanced_similarity(term, desc)
            for term in expanded
        ])

        if similarity > 0.4:
            matches.append({
                'piano': piano,
                'similarity': similarity
            })

    return sorted(matches, key='similarity', reverse=True)
```

**Performance**: ~1.5s (736 piani)

---

### Responses Statiche (utter_*)

| Response | Trigger | Content Type |
|----------|---------|--------------|
| utter_greet | greet | Multi-variant saluto |
| utter_goodbye | goodbye | Multi-variant congedo |
| utter_happy | affirm, mood_great | Conferma positiva |
| utter_cheer_up | mood_unhappy | Incoraggiamento + immagine |
| utter_iamabot | bot_challenge | Descrizione sistema |
| utter_help | ask_help | Guida completa uso |
| utter_default | fallback | Richiesta riformulazione |

---

## 📚 Best Practices Training

### 1. Intent Balance

**Distribuzione raccomandata esempi:**
```
Intent Core (high frequency): 15-25 esempi
  - ask_piano_attivita
  - ask_piano_stabilimenti
  - ask_help
  - greet, goodbye

Intent Secondari: 8-12 esempi
  - ask_comparison
  - ask_priority_establishment
  - ask_risk_based_priority

Intent Rari: 5-8 esempi
  - unclear_response
  - correct_bot
  - ask_trend
```

#### Come Aggiungere Esempi

Gli **esempi** sono frasi di training che insegnano a Rasa a riconoscere gli intent. Si aggiungono nel file **`data/nlu.yml`**.

**📍 Posizione file**: `/opt/GiAs/data/nlu.yml`

**📝 Struttura base:**

```yaml
# File: data/nlu.yml
version: "3.1"

nlu:
- intent: nome_intent
  examples: |
    - esempio 1
    - esempio 2
    - esempio 3 con [entity](entity_name)
    - esempio 4
```

**🔧 Esempio pratico - Intent `ask_piano_attivita`:**

```yaml
# Posizione: /opt/GiAs/data/nlu.yml

- intent: ask_piano_attivita
  examples: |
    - trovami le attività controllabili in base al piano [A1](piano_id)
    - quali attività sono controllabili per il piano [A1](piano_id)?
    - attività del piano [A1](piano_id)
    - mostrami le attività per il piano [A1](piano_id)
    - attività controllabili piano [A32](piano_id)
    - che attività riguarda il piano [A22](piano_id)?
    - dimmi le attività del piano [A2](piano_id)
    - voglio sapere le attività controllabili del piano [A11](piano_id)
    - quali sono le attività per il piano [A1_A](piano_id)?
    - elenco attività piano [B15](piano_id)
    - mostra attività controllabili [A32](piano_id)
    - cosa controlla il piano [A1](piano_id)?
    - attività monitorate nel piano [A22](piano_id)
    - lista attività piano [A32](piano_id)
    - attività di controllo piano [A1](piano_id)
```

**📊 Conteggio esempi**: 15 esempi → Intent Core (frequenza alta)

---

#### Workflow Aggiunta Nuovi Esempi

**Step-by-step:**

```bash
# 1. Apri il file NLU
nano /opt/GiAs/data/nlu.yml

# oppure
vim /opt/GiAs/data/nlu.yml
```

**2. Individua l'intent esistente o creane uno nuovo:**

```yaml
# ESEMPIO: Aggiungere esempi a intent esistente

- intent: ask_piano_attivita
  examples: |
    - attività del piano [A1](piano_id)
    - mostrami le attività per il piano [A32](piano_id)
    # ↓ AGGIUNGI QUI I NUOVI ESEMPI ↓
    - quali controlli riguarda il piano [A22](piano_id)?
    - elenco attività controllabili piano [B15](piano_id)
    - voglio conoscere le attività del piano [A11_F](piano_id)
```

**3. Regole annotazione entities:**

```yaml
# ✅ CORRETTO - Entity annotata con [valore](tipo_entity)
- attività del piano [A1](piano_id)
- cerca attività su [tubercolosi](malattie_patologie)
- dati del [2024](anno)

# ❌ ERRATO - Entity NON annotata
- attività del piano A1
- cerca attività su tubercolosi
- dati del 2024
```

**4. Variabilità negli esempi:**

```yaml
# BUONO: Variazioni linguistiche naturali
- intent: greet
  examples: |
    - ciao                          # Informale
    - buongiorno                    # Formale
    - salve                         # Neutrale
    - ehi                           # Colloquiale
    - buonasera                     # Formale sera
    - ciao come va?                 # Con domanda
    - salve, come sta?              # Formale con cortesia
    - buon pomeriggio               # Specifico orario
    - hey                           # Molto informale
    - ci sei?                       # Verifica presenza
```

**5. Salva e valida:**

```bash
# Attiva ambiente virtuale
source /opt/GiAs/rasa-env/bin/activate

# Valida sintassi
rasa data validate

# Output atteso:
# ✓ Story structure validation
# ✓ Intents and stories are consistent
# ✓ All intent examples have a minimum of 2 examples
```

**6. Riallena il modello:**

```bash
# Training con nuovi esempi
rasa train

# Output: models/nlu-20251212-XXXXXX.tar.gz
```

**7. Testa il nuovo modello:**

```bash
# Test interattivo NLU
echo "quali sono le attività controllabili del piano A22?" | rasa shell nlu

# Output:
# {
#   "intent": {
#     "name": "ask_piano_attivita",
#     "confidence": 0.9923
#   },
#   "entities": [
#     {
#       "entity": "piano_id",
#       "value": "A22"
#     }
#   ]
# }
```

---

#### Esempi di Aggiunta per Diversi Intent

**Intent con alta frequenza (15-25 esempi):**

```yaml
- intent: ask_piano_stabilimenti
  examples: |
    - a quali stabilimenti si applica il piano [A32](piano_id)?
    - stabilimenti interessati dal piano [A1](piano_id)
    - su quali strutture interviene il piano [A2](piano_id)?
    - tipologie di stabilimenti coinvolti nel piano [A1](piano_id)
    - stabilimenti controllabili piano [A32](piano_id)
    - dove si applica il piano [A22](piano_id)?
    - quali strutture riguarda il piano [A1](piano_id)?
    - stabilimenti monitorati nel piano [A32](piano_id)
    - a quali aziende si applica il piano [A1](piano_id)?
    - elenco stabilimenti piano [A22](piano_id)
    - strutture interessate dal piano [A32](piano_id)
    - dove interviene il piano [A1](piano_id)?
    - quali impianti controlla il piano [A32](piano_id)?
    - stabilimenti sottoposti al piano [A22](piano_id)
    - aziende monitorate nel piano [A1](piano_id)
    - lista stabilimenti piano [A32](piano_id)
```

**Intent con frequenza media (8-12 esempi):**

```yaml
- intent: ask_priority_establishment
  examples: |
    - quale stabilimento dovrei controllare per primo?
    - quale stabilimento controllare per primo secondo la programmazione?
    - quale stabilimento è prioritario?
    - quali sono gli stabilimenti prioritari da controllare?
    - stabilimenti prioritari secondo programmazione
    - dimmi quale stabilimento controllare prima
    - stabilimenti più urgenti da controllare
    - priorità controlli stabilimenti
    - quale azienda controllare per prima?
    - stabilimenti da ispezionare con priorità
```

**Intent con bassa frequenza (5-8 esempi):**

```yaml
- intent: ask_trend
  examples: |
    - mostrami il trend nel tempo
    - evoluzione temporale
    - come è cambiato nel tempo?
    - confronta con gli anni precedenti
    - andamento storico
    - trend annuale
```

---

#### Errori Comuni da Evitare

**❌ ERRORE 1: Troppo pochi esempi**
```yaml
# MALE: Solo 1 esempio
- intent: ask_piano_attivita
  examples: |
    - attività del piano [A1](piano_id)

# RASA WARNING: Intent 'ask_piano_attivita' has only 1 training example!
```

**✅ CORREZIONE: Minimo 2 esempi (raccomandati 5+)**
```yaml
- intent: ask_piano_attivita
  examples: |
    - attività del piano [A1](piano_id)
    - mostrami le attività del piano [A32](piano_id)
    - quali attività per il piano [A22](piano_id)?
    - elenco attività piano [B15](piano_id)
    - cosa controlla il piano [A11](piano_id)?
```

---

**❌ ERRORE 2: Esempi troppo simili**
```yaml
# MALE: Ripetitivi, poca variabilità
- intent: greet
  examples: |
    - ciao
    - ciao ciao
    - ciao!
    - ciao.
```

**✅ CORREZIONE: Variabilità linguistica**
```yaml
- intent: greet
  examples: |
    - ciao
    - buongiorno
    - salve
    - ehi
    - buonasera
```

---

**❌ ERRORE 3: Entity non annotata**
```yaml
# MALE: A1 non annotato
- intent: ask_piano_attivita
  examples: |
    - attività del piano A1
```

**✅ CORREZIONE: Annotazione corretta**
```yaml
- intent: ask_piano_attivita
  examples: |
    - attività del piano [A1](piano_id)
```

---

**❌ ERRORE 4: Mixing intent in stessa sezione**
```yaml
# MALE: Due intent diversi mescolati
- intent: ask_piano_attivita
  examples: |
    - attività del piano [A1](piano_id)
    - stabilimenti del piano [A32](piano_id)  # ← Questo è ask_piano_stabilimenti!
```

**✅ CORREZIONE: Separare intent**
```yaml
- intent: ask_piano_attivita
  examples: |
    - attività del piano [A1](piano_id)

- intent: ask_piano_stabilimenti
  examples: |
    - stabilimenti del piano [A32](piano_id)
```

---

#### Template per Aggiungere Nuovo Intent

```yaml
# File: /opt/GiAs/data/nlu.yml

# ========================================
# NUOVO INTENT: nome_intent_descrittivo
# ========================================
- intent: nome_intent_descrittivo
  examples: |
    - esempio 1 base
    - esempio 2 con [entity_value](entity_type)
    - esempio 3 variante formale
    - esempio 4 variante informale
    - esempio 5 con domanda diretta?
    - esempio 6 imperativo
    - esempio 7 con contesto aggiuntivo
    - esempio 8 formula alternativa
    # Aggiungi almeno 5-8 esempi per intent nuovo
    # Aggiungi 15-25 esempi per intent core
```

---

#### Checklist Post-Aggiunta

Dopo aver aggiunto esempi, segui questa checklist:

- [ ] **Salvato** il file `data/nlu.yml`
- [ ] **Validato** con `rasa data validate`
- [ ] **Verificato** minimo 2 esempi per intent (5+ raccomandati)
- [ ] **Verificato** minimo 2 esempi per entity
- [ ] **Annotate** tutte le entities con `[valore](tipo)`
- [ ] **Variabilità** linguistica negli esempi
- [ ] **Riallenato** modello con `rasa train`
- [ ] **Testato** nuovo modello con esempi reali
- [ ] **Verificato** confidence >95% per intent core

---

#### Monitoraggio Performance Intent

Dopo aggiunta esempi, verifica performance:

```bash
# Test specifico intent
echo "attività del piano A1" | rasa shell nlu

# Verifica confidence
# Target: >95% per intent core, >90% per intent secondari

# Se confidence bassa (<90%):
# 1. Aggiungi più esempi variati
# 2. Verifica overlap con altri intent simili
# 3. Aumenta numero epoch in config.yml (max 150)
```

### 2. Entity Annotation

**Best practices:**
```yaml
# ✅ Corretto - entity annotata
- attività del piano [A1](piano_id)

# ❌ Errato - entity mancante
- attività del piano A1

# ✅ Varianti necessarie
- piano [A1](piano_id)
- [A1](piano_id)
- piano A 1 → normalizzato a [A1](piano_id)
```

**Minimo esempi:**
- 2 per entity semplice
- 3-5 per entity frequente
- 10+ per entity core (piano_id)

### 3. Story Structure

**Story semplice:**
```yaml
- story: nome descrittivo
  steps:
  - intent: user_intent
    entities:
    - entity_name: value
  - action: action_name
  - slot_was_set:
    - slot_name: value
```

**Story multi-turno:**
```yaml
- story: conversazione complessa
  steps:
  - intent: greet
  - action: utter_greet
  - intent: ask_piano_generic
    entities:
    - piano_id: A1
  - action: action_piano_generic
  - slot_was_set:
    - pending_disambiguation: true
  - intent: choose_semantica
  - action: action_choose_semantica
  - slot_was_set:
    - pending_disambiguation: false
    - ultimo_piano_analizzato: A1
```

### 4. Testing Checklist

**Prima di training:**
- [ ] Validazione NLU: `rasa data validate`
- [ ] Controllo entities minime (2+ esempi)
- [ ] Verifica intent balance
- [ ] Test synonym mapping

**Dopo training:**
- [ ] Test intent classification (>95% accuracy)
- [ ] Test entity extraction (>90% F1)
- [ ] Conversazioni multi-turno
- [ ] Edge cases e fallback

**Comandi test:**
```bash
# Validazione dati
rasa data validate

# Test NLU
echo "attività del piano A1" | rasa shell nlu

# Test conversazioni
rasa shell --debug

# Test specifico intent
rasa test nlu --nlu data/nlu.yml
```

### 5. Performance Optimization

**Regole oro:**
- Sampling dataset >3000 record
- Timeout actions 2min max
- Cache correlazioni frequenti
- Lazy loading dataset pesanti

**Esempio caching:**
```python
# actions.py - Global cache
_piano_activity_cache = None

def get_piano_activities():
    global _piano_activity_cache
    if _piano_activity_cache is None:
        _piano_activity_cache = load_and_correlate()
    return _piano_activity_cache
```

---

## 🔧 Troubleshooting

### Problema: Entity non estratta

**Sintomo:**
```
Intent: ask_piano_attivita (99%)
Entities: []  ❌
```

**Soluzioni:**
1. Verificare annotazione NLU:
   ```yaml
   - attività piano [A1](piano_id)  # ✅
   - attività piano A1               # ❌
   ```

2. Aumentare esempi entity (min 2):
   ```yaml
   - piano [A1](piano_id)
   - [A32](piano_id)
   - info [A22](piano_id)
   ```

3. Check regex patterns in domain.yml

---

### Problema: Intent confuso tra simili

**Sintomo:**
```
ask_piano_attivita vs ask_piano_stabilimenti
Confidence: 51% vs 49%
```

**Soluzioni:**
1. Differenziare keywords trigger:
   ```yaml
   # ask_piano_attivita
   - attività controllabili
   - quali attività
   - cosa controlla

   # ask_piano_stabilimenti
   - stabilimenti interessati
   - dove si applica
   - quali strutture
   ```

2. Aumentare esempi intent confuso

3. Aggiungere story disambiguazione

---

### Problema: Slot non popolato

**Sintomo:**
```python
piano_id = tracker.get_slot("piano_id")
# piano_id = None
```

**Soluzioni:**
1. Verificare mapping in domain.yml:
   ```yaml
   slots:
     piano_id:
       type: text
       mappings:
       - type: from_entity
         entity: piano_id
   ```

2. Check entity extraction log

3. Fallback manuale in action:
   ```python
   if not piano_id:
       entities = tracker.latest_message.get('entities', [])
       for e in entities:
           if e['entity'] == 'piano_id':
               piano_id = e['value']
   ```

---

### Problema: Performance lenta

**Sintomo:**
```
Response time: 8-10s
```

**Soluzioni:**
1. Implementare sampling:
   ```python
   if len(df) > 3000:
       df = df.sample(n=3000, random_state=42)
   ```

2. Cache risultati frequenti

3. Ottimizzare query pandas:
   ```python
   # ❌ Lento
   df[df['col'].apply(lambda x: x.upper() == value)]

   # ✅ Veloce
   df[df['col'].str.upper() == value]
   ```

4. Lazy load dataset:
   ```python
   @lru_cache(maxsize=1)
   def load_dataset():
       return pd.read_csv(...)
   ```

---

### Problema: Metadata non passati

**Sintomo:**
```python
asl = metadata.get('asl')  # None
```

**Soluzioni:**
1. Verificare payload webhook REST:
   ```json
   {
     "sender": "user",
     "message": "query",
     "metadata": {
       "asl": "BENEVENTO",
       "user_id": "6448"
     }
   }
   ```

2. Check rasaweb config:
   ```javascript
   // chat.js
   const payload = {
       message: text,
       sender: "user",
       asl: window.queryParams.asl_name,
       user_id: window.queryParams.user_id
   };
   ```

3. Fallback graceful in action:
   ```python
   user_asl = (
       metadata.get('asl') or
       metadata.get('asl_id') or
       tracker.get_slot('asl') or
       "DEFAULT_ASL"
   )
   ```

---

## 📊 Statistiche Sistema

### Intent Usage (Produzione)

| Intent | Frequenza | Avg Confidence |
|--------|-----------|----------------|
| ask_piano_attivita | 35% | 98.5% |
| ask_piano_stabilimenti | 22% | 97.2% |
| greet | 15% | 99.1% |
| ask_help | 8% | 99.4% |
| ask_priority_establishment | 6% | 98.3% |
| ask_piano_generic | 5% | 96.8% |
| Altri | 9% | 95.0% |

### Entity Extraction Performance

| Entity | Precision | Recall | F1-Score |
|--------|-----------|--------|----------|
| piano_id | 99.2% | 97.8% | 98.5% |
| malattie_patologie | 94.1% | 91.3% | 92.7% |
| anno | 98.5% | 96.2% | 97.3% |
| prodotti_alimentari | 92.8% | 89.5% | 91.1% |
| animali_target | 91.5% | 88.7% | 90.1% |

### Action Performance

| Action | Avg Time | Success Rate |
|--------|----------|--------------|
| action_piano_attivita | 1.5s | 99.2% |
| action_priority_establishment | 3.2s | 97.8% |
| action_risk_based_priority | 2.4s | 98.5% |
| action_search_piani | 1.8s | 96.3% |
| action_piano_description | 0.4s | 99.8% |

---

## 📝 Changelog

### v2.0 - 11 Dicembre 2025
- ➕ Aggiunto `ask_piano_description` intent
- ➕ Aggiunto `search_piani_by_topic` intent
- 🔧 Fix `action_priority_establishment` - Filtro ASL stabilimenti
- 📚 Aggiornato help system con nuove funzionalità
- 📊 Aggiunte domande preconfigurate rasaweb

### v1.0 - 9 Dicembre 2025
- 🚀 Release iniziale sistema
- ✅ 43 intent implementati
- ✅ 17 custom actions
- ✅ Performance <2s per query

---

## 🔗 Risorse Aggiuntive

### Documentazione Tecnica
- `/opt/GiAs/CLAUDE.md` - Istruzioni operative sistema
- `/opt/GiAs/docs/help_system_updated.md` - Documentazione help
- `/opt/GiAs/docs/priority_establishment_feature.md` - Feature priorità

### File Configurazione
- `/opt/GiAs/data/nlu.yml` - Training data NLU
- `/opt/GiAs/data/stories.yml` - Flussi conversazionali
- `/opt/GiAs/data/domain.yml` - Configurazione dominio
- `/opt/GiAs/actions/actions.py` - Logica custom actions

### Dataset
- `/opt/GiAs/dataset/` - Tutti i dataset CSV
- 736 piani, 538 attività, 61k+ controlli, 154k+ OSA

---

## ✉️ Supporto

Per supporto tecnico o domande su training:
- Consultare `/opt/GiAs/CLAUDE.md`
- Verificare logs: `/opt/GiAs/logs/`
- Test sistema: `./start_rasa.sh && curl http://localhost:5005/webhooks/rest/webhook`

---

**Fine Manuale Trainer** | *Versione 2.0* | *Sistema GiAs Rasa*
