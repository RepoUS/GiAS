# Changelog - Chatbot Italiano

Tutte le modifiche notevoli a questo progetto verranno documentate in questo file.

Il formato è basato su [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
e questo progetto aderisce al [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [2.0.0] - 2025-11-26

### 🚀 Aggiunto
- **Documentazione completa**: README, API Reference, Development Guide
- **Commenti dettagliati** nel codice actions.py per migliorare manutenibilità
- **Struttura modulare** con sezioni ben definite e documentate
- **Emoji e formattazione** per migliorare leggibilità delle risposte
- **Header strutturali** nel codice per navigazione rapida
- **Guida sviluppo** con esempi pratici e best practices

### 🔧 Modificato
- **Ottimizzazione commenti** in actions.py con docstring dettagliate
- **Strutturazione codice** con sezioni logiche e separatori visivi
- **Miglioramento leggibilità** responses con icone e formattazione markdown
- **Documentazione inline** per tutte le funzioni e classi principali

### 📚 Documentazione
- **docs/README.md**: Panoramica completa del sistema
- **docs/API_REFERENCE.md**: Documentazione API REST dettagliata
- **docs/DEVELOPMENT_GUIDE.md**: Guida per sviluppatori con esempi
- **docs/CHANGELOG.md**: Tracciamento modifiche versioni

## [1.5.0] - 2025-11-26

### 🚀 Aggiunto
- **Reorganizzazione file** di configurazione sotto directory `./data/`
- **Sincronizzazione automatica** tra ./data/ e root directory
- **README.md in data/** con istruzioni workflow
- **Script aggiornato** start_rasa.sh per nuovo modello
- **Documentazione struttura** file e best practices

### 🔧 Modificato
- **File struttura**: config.yml e domain.yml spostati in ./data/
- **Workflow sviluppo**: modifica sempre in ./data/, sincronizza in root
- **Organizzazione progetto**: file master in ./data/, copie operative in root

### 🔥 Risolto
- **Ambiguità configurazione** con separazione chiara sorgenti/copie
- **Conflitti modifica** evitati con workflow documentato
- **Consistency** tra sviluppo e produzione

## [1.4.0] - 2025-11-26

### ⚡ Prestazioni
- **Ottimizzazione drastica performance**: da 30+ secondi a ~2 secondi
- **Early termination** nell'algoritmo di similarità
- **Dataset sampling** per gestire volumi grandi (max 3000 record)
- **Limitazione confronti** a max 50 per query
- **Progress monitoring** ogni 1000 elaborazioni

### 🔧 Modificato
- **enhanced_similarity()**: versione ottimizzata con early stop
- **Soglie dinamiche**: 0.45 base, 0.7 alta qualità
- **Campionamento intelligente**: 3000 record per dataset >5000
- **Gestione memoria**: limitazioni per evitare overflow

### 🐛 Risolto
- **Timeout queries** per piani complessi (es. "Quali attività ha il piano A1?")
- **Memory usage** eccessivo su dataset grandi
- **Response time** inaccettabili per uso produzione

## [1.3.0] - 2025-11-25

### 🌍 Localizzazione
- **Conversione completa in italiano** di tutti i training data
- **Traduzione responses** da inglese a italiano
- **Esempi NLU italiani** per tutti gli intent
- **Ottimizzazione pipeline** per lingua italiana

### 🔧 Modificato
- **data/nlu.yml**: tutti esempi tradotti in italiano
- **data/domain.yml**: responses localizzate
- **data/config.yml**: pipeline ottimizzata per italiano (language: it)
- **Training examples**: da "hello" → "ciao", "goodbye" → "arrivederci"

### 🔥 Risolto
- **Linguaggio misto**: sistema ora completamente in italiano
- **Recognition problems**: migliorato riconoscimento intent italiani
- **User experience**: chatbot risponde in italiano nativo

### ✅ Testato
- Saluti: "ciao" → "Ciao! Come va?"
- Bot challenge: "sei un bot?" → "Sono un bot per l'assistenza..."
- Query piani: riconoscimento migliorato

## [1.2.0] - 2025-11-24

### 🚀 Aggiunto
- **Sistema disambiguazione intelligente** per query ambigue
- **ActionPianoGeneric**: menu scelta semantica/statistica
- **ActionChooseSemantica**: analisi attività correlate
- **ActionChooseStatistica**: dati controlli reali
- **Slot management** per tracciare disambiguazione

### 🔧 Modificato
- **ActionPianoAttivita**: rileva automaticamente tipo query
- **Response formatting**: markdown migliorato con emoji
- **Error handling**: messaggi più user-friendly
- **Slot tracking**: gestione stato conversazione

### 🎯 Migliorato
- **User experience**: scelta chiara tra approcci
- **Flessibilità**: stesso piano, analisi diverse
- **Chiarezza**: menu disambiguazione esplicativo

## [1.1.0] - 2025-11-24

### 🚀 Aggiunto
- **Analisi duale**: semantica (attività) + statistica (stabilimenti)
- **Rilevamento automatico** tipo query da keywords
- **Dataset controlli 2025** per analisi statistica
- **Mappature semantiche** estese (74 termini veterinari)
- **Gestione errori** robusta con fallback

### 🔧 Modificato
- **ActionPianoAttivita**: logica split _handle_attivita_query / _handle_stabilimenti_query
- **Similarity algorithm**: mappature semantiche miglioriate
- **Response format**: strutturato con statistiche e dettagli
- **Error messages**: informativi e contextual

### 🎯 Migliorato
- **Precision**: soglie ottimizzate (base 0.45, alta 0.7)
- **Recall**: espansione termini con sinonimi
- **Performance**: algoritmo similarity ottimizzato
- **Coverage**: dataset controlli reali 61K+ record

## [1.0.0] - 2025-11-24

### 🚀 Release Iniziale
- **Framework Rasa 3.6.20** configurato per italiano
- **ActionPianoAttivita**: azione principale per query piani
- **Dataset integration**: piani_monitoraggio + Master list attività
- **Similarity matching**: algoritmo base con SequenceMatcher
- **REST API**: endpoint /webhooks/rest/webhook

### 📊 Dataset
- **piani_monitoraggio.csv**: 736 piani definiti
- **Master list rev 11_filtered.csv**: 538 attività controllabili
- **Mappature**: alias → descrizioni per matching

### 🔧 Funzionalità Base
- **Intent recognition**: ask_piano_attivita, greet, goodbye, bot_challenge
- **Entity extraction**: piano_id con pattern [A-Z]\d+
- **Custom actions**: ricerca similarità attività/piani
- **Response generation**: formato strutturato con dettagli

### ⚙️ Configurazione
- **Pipeline NLU**: WhitespaceTokenizer, RegexFeaturizer, DIETClassifier
- **Core policies**: TEDPolicy, RulePolicy, MemoizationPolicy
- **Language**: italiano (it) con ottimizzazioni specifiche
- **Deployment**: script start_rasa.sh/stop_rasa.sh

## [Pre-release] - 2025-11-23

### 🛠️ Setup Iniziale
- **Repository structure** creato
- **Rasa installation** in ambiente virtuale
- **Basic configuration** files
- **Dataset preparation** e validazione
- **Development environment** setup

---

## 🔗 Link di Riferimento

- **Repository**: [Chatbot Italiano](https://github.com/...)
- **Issues**: [Bug Reports & Feature Requests](https://github.com/.../issues)
- **Documentation**: [docs/](./docs/)
- **API Docs**: [docs/API_REFERENCE.md](./API_REFERENCE.md)

## 📋 Template Versioni Future

```markdown
## [X.Y.Z] - YYYY-MM-DD

### 🚀 Aggiunto
- Nuove funzionalità

### 🔧 Modificato
- Modifiche esistenti

### 🔥 Risolto
- Bug fixes

### ⚡ Performance
- Miglioramenti prestazioni

### 🌍 Localizzazione
- Traduzioni e adattamenti

### 📚 Documentazione
- Aggiornamenti docs

### 💥 Breaking Changes
- Modifiche incompatibili

### 🛡️ Sicurezza
- Fix sicurezza
```

---

> **Convenzioni**:
> - 🚀 Nuove funzionalità
> - 🔧 Modifiche esistenti
> - 🔥 Bug risolti
> - ⚡ Miglioramenti performance
> - 🌍 Localizzazione
> - 📚 Documentazione
> - 💥 Breaking changes
> - 🛡️ Sicurezza