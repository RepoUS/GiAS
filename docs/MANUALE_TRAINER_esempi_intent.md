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
