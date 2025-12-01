# Guida allo Sviluppo - Chatbot Italiano

## 🎯 Obiettivo

Questa guida fornisce indicazioni dettagliate per sviluppatori che desiderano estendere, modificare o evolvere il Chatbot Italiano per sistemi di monitoraggio veterinario.

## 📋 Prerequisiti

### Ambiente di Sviluppo

```bash
# Requisiti sistema
- Python 3.10+
- pip 23.0+
- Virtual environment support
- Git 2.30+

# Dipendenze principali
- rasa==3.6.20
- pandas>=2.0.0
- scikit-learn>=1.3.0
```

### Setup Iniziale

```bash
# Clone del repository
git clone <repository-url> chatbot-italiano
cd chatbot-italiano

# Attivazione ambiente virtuale
source rasa-env/bin/activate

# Installazione dipendenze
pip install -r requirements.txt

# Test installazione
python -c "import rasa; print(f'Rasa {rasa.__version__}')"
```

## 🏗️ Architettura Dettagliata

### Component Overview

```mermaid
graph TB
    A[User Input] --> B[Rasa NLU]
    B --> C[Intent Classification]
    C --> D[Entity Extraction]
    D --> E[Dialogue Management]
    E --> F{Action Type?}
    F -->|Custom| G[Action Server]
    F -->|Standard| H[Rasa Responses]
    G --> I[Dataset Processing]
    I --> J[Similarity Analysis]
    J --> K[Response Generation]
    K --> L[User Output]
    H --> L
```

### Moduli Principali

#### 1. NLU Pipeline (`data/config.yml`)

```yaml
pipeline:
  - name: WhitespaceTokenizer        # Tokenizzazione italiana
  - name: RegexFeaturizer           # Pattern matching
  - name: LexicalSyntacticFeaturizer # Features linguistiche
  - name: CountVectorsFeaturizer     # N-gram features
  - name: DIETClassifier             # Intent + Entity recognition
  - name: EntitySynonymMapper       # Normalizzazione entità
  - name: ResponseSelector          # Selezione risposte
  - name: FallbackClassifier        # Gestione fallback
```

#### 2. Core Policies (`data/config.yml`)

```yaml
policies:
  - name: MemoizationPolicy         # Memorizza conversazioni
  - name: RulePolicy                # Regole rigide
  - name: UnexpecTEDIntentPolicy     # Gestione intent inaspettati
  - name: TEDPolicy                 # Transformer dialogue
```

#### 3. Custom Actions (`actions/actions.py`)

```python
# Struttura principale
class ActionPianoAttivita(Action):
    """
    Azione principale per query sui piani veterinari
    """

    def name(self) -> Text:
        return "action_piano_attivita"

    def run(self, dispatcher, tracker, domain):
        # Logica principale
        pass

    def _handle_semantica(self):
        # Analisi semantica
        pass

    def _handle_statistica(self):
        # Analisi statistica
        pass
```

## 🔧 Estensione del Sistema

### Aggiunta Nuovo Intent

#### 1. Definizione Intent (`data/nlu.yml`)

```yaml
- intent: ask_piano_scadenze
  examples: |
    - quando scade il piano A1?
    - scadenze piano A32
    - termine controlli A15
    - validità piano B4
```

#### 2. Configurazione Dominio (`data/domain.yml`)

```yaml
intents:
  - ask_piano_scadenze    # Aggiungi alla lista

entities:
  - data_scadenza         # Se necessario

slots:
  data_scadenza:          # Se necessario
    type: text
    influence_conversation: true

actions:
  - action_piano_scadenze # Nuova action
```

#### 3. Implementazione Action

```python
class ActionPianoScadenze(Action):
    """Gestisce query sulle scadenze dei piani"""

    def name(self) -> Text:
        return "action_piano_scadenze"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        piano_id = tracker.get_slot("piano_id")
        if not piano_id:
            dispatcher.utter_message(text="Specifica l'ID del piano.")
            return []

        # Logica per calcolare scadenze
        scadenza = self._calcola_scadenza(piano_id)

        response = f"📅 **Scadenza Piano {piano_id}:** {scadenza}"
        dispatcher.utter_message(text=response)
        return []

    def _calcola_scadenza(self, piano_id):
        """Calcola la scadenza del piano"""
        # Implementa logica di calcolo
        return "31/12/2025"
```

#### 4. Definizione Story (`data/stories.yml`)

```yaml
- story: piano scadenze story
  steps:
  - intent: ask_piano_scadenze
    entities:
    - piano_id: "A1"
  - action: action_piano_scadenze
```

#### 5. Training e Test

```bash
# Rigenera modello
rasa train

# Test nuovo intent
echo "quando scade il piano A1?" | rasa shell
```

### Aggiunta Nuovo Dataset

#### 1. Preparazione Dati

```python
# Nuovo dataset: scadenze_piani.csv
# Colonne: piano_id, data_inizio, durata_mesi, data_scadenza

import pandas as pd

# Caricamento in actions.py
try:
    scadenze_df = pd.read_csv("dataset/scadenze_piani.csv")
    print(f"✅ Scadenze dataset: {len(scadenze_df)} record")
except Exception as e:
    print(f"❌ Errore caricamento scadenze: {e}")
    scadenze_df = pd.DataFrame()
```

#### 2. Integrazione Logica

```python
def _calcola_scadenza(self, piano_id):
    """Calcola scadenza da dataset"""
    try:
        # Cerca piano nel dataset
        piano_row = scadenze_df[scadenze_df['piano_id'] == piano_id]

        if piano_row.empty:
            return "Scadenza non disponibile"

        scadenza = piano_row['data_scadenza'].iloc[0]
        return pd.to_datetime(scadenza).strftime("%d/%m/%Y")

    except Exception as e:
        return f"Errore calcolo: {e}"
```

### Ottimizzazione Performance

#### 1. Caching Risultati

```python
from functools import lru_cache
import hashlib

class ActionPianoAttivita(Action):

    @lru_cache(maxsize=100)
    def _cached_similarity(self, text1_hash, text2_hash, text1, text2):
        """Cache per calcoli similarità costosi"""
        return enhanced_similarity(text1, text2)

    def _get_text_hash(self, text):
        """Genera hash per cache key"""
        return hashlib.md5(text.encode()).hexdigest()[:8]
```

#### 2. Parallel Processing

```python
from concurrent.futures import ThreadPoolExecutor
import multiprocessing

def _parallel_similarity_search(self, descrizioni_piano, attivita_sample):
    """Ricerca similarità in parallelo"""

    def process_chunk(chunk):
        results = []
        for _, row in chunk.iterrows():
            # Calcola similarità per chunk
            max_sim = self._calculate_max_similarity(row, descrizioni_piano)
            if max_sim > 0.45:
                results.append((row, max_sim))
        return results

    # Divide dataset in chunk
    chunk_size = len(attivita_sample) // multiprocessing.cpu_count()
    chunks = [attivita_sample[i:i+chunk_size]
              for i in range(0, len(attivita_sample), chunk_size)]

    # Elaborazione parallela
    with ThreadPoolExecutor(max_workers=4) as executor:
        futures = [executor.submit(process_chunk, chunk) for chunk in chunks]

    # Raccolta risultati
    all_results = []
    for future in futures:
        all_results.extend(future.result())

    return all_results
```

## 🧪 Testing e Debugging

### Unit Testing

```python
# test_actions.py
import pytest
from actions.actions import ActionPianoAttivita, enhanced_similarity

class TestActionPianoAttivita:

    def setup_method(self):
        self.action = ActionPianoAttivita()

    def test_enhanced_similarity_perfect_match(self):
        """Test similarità perfetta"""
        result = enhanced_similarity("bovini", "bovini")
        assert result == 1.0

    def test_enhanced_similarity_semantic_match(self):
        """Test match semantico"""
        result = enhanced_similarity("bovini", "vacche")
        assert result > 0.7  # Dovrebbe essere alta via mappature

    def test_piano_not_found(self):
        """Test piano inesistente"""
        # Mock tracker con piano inesistente
        # Verifica gestione errore
        pass

# Esecuzione test
# pytest test_actions.py -v
```

### Integration Testing

```python
# test_integration.py
import requests
import time

class TestChatbotIntegration:

    @classmethod
    def setup_class(cls):
        cls.base_url = "http://localhost:5005"
        # Aspetta che il server sia pronto
        time.sleep(5)

    def test_semantic_query(self):
        """Test query semantica"""
        payload = {
            "sender": "test_user",
            "message": "attività piano A1"
        }

        response = requests.post(
            f"{self.base_url}/webhooks/rest/webhook",
            json=payload
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data) > 0
        assert "Attività" in data[0]["text"]

    def test_statistical_query(self):
        """Test query statistica"""
        payload = {
            "sender": "test_user",
            "message": "stabilimenti piano A32"
        }

        response = requests.post(
            f"{self.base_url}/webhooks/rest/webhook",
            json=payload
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data) > 0
        assert "Stabilimenti" in data[0]["text"]

# Esecuzione
# pytest test_integration.py -v
```

### Debugging Avanzato

```python
import logging
import time
from functools import wraps

# Setup logging dettagliato
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

def debug_timing(func):
    """Decorator per timing delle funzioni"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        duration = time.time() - start
        logging.debug(f"{func.__name__} executed in {duration:.3f}s")
        return result
    return wrapper

class ActionPianoAttivita(Action):

    @debug_timing
    def _handle_attivita_query(self, piano_id, dispatcher):
        logging.debug(f"Processing semantic query for piano: {piano_id}")
        # Resto della logica...
```

## 🔄 Workflow di Sviluppo

### Git Workflow

```bash
# 1. Feature branch
git checkout -b feature/nuova-funzionalita

# 2. Sviluppo iterativo
# - Implementa modifiche
# - Test locali
# - Commit incrementali

git add .
git commit -m "feat: aggiungi gestione scadenze piani"

# 3. Push e review
git push origin feature/nuova-funzionalita

# 4. Merge su main dopo review
git checkout main
git merge feature/nuova-funzionalita
```

### Deployment Pipeline

```bash
#!/bin/bash
# deploy.sh

set -e

echo "🚀 Avvio deployment..."

# 1. Backup modello corrente
cp models/current.tar.gz models/backup_$(date +%Y%m%d_%H%M%S).tar.gz

# 2. Training nuovo modello
echo "🧠 Training modello..."
rasa train

# 3. Validazione
echo "🧪 Validazione..."
rasa test nlu --cross-validation

# 4. Stop servizi
echo "🛑 Stop servizi..."
./stop_rasa.sh

# 5. Restart con nuovo modello
echo "🚀 Restart servizi..."
./start_rasa.sh

# 6. Health check
echo "🔍 Health check..."
sleep 10
curl -f http://localhost:5005/ || (echo "❌ Health check failed" && exit 1)

echo "✅ Deployment completato!"
```

## 📊 Monitoring e Metriche

### Custom Metrics

```python
import time
from collections import defaultdict, Counter

class MetricsCollector:
    def __init__(self):
        self.query_times = defaultdict(list)
        self.intent_counts = Counter()
        self.error_counts = Counter()

    def log_query_time(self, intent, duration):
        self.query_times[intent].append(duration)

    def log_intent(self, intent):
        self.intent_counts[intent] += 1

    def log_error(self, error_type):
        self.error_counts[error_type] += 1

    def get_avg_query_time(self, intent):
        times = self.query_times[intent]
        return sum(times) / len(times) if times else 0

    def get_report(self):
        return {
            "avg_query_times": {
                intent: self.get_avg_query_time(intent)
                for intent in self.query_times.keys()
            },
            "intent_distribution": dict(self.intent_counts),
            "error_summary": dict(self.error_counts)
        }

# Utilizzo globale
metrics = MetricsCollector()
```

### Logging Strutturato

```python
import json
import logging
from datetime import datetime

class StructuredLogger:
    def __init__(self, name):
        self.logger = logging.getLogger(name)
        handler = logging.StreamHandler()
        formatter = logging.Formatter('%(message)s')
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)
        self.logger.setLevel(logging.INFO)

    def log_event(self, event_type, **kwargs):
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "event_type": event_type,
            **kwargs
        }
        self.logger.info(json.dumps(log_entry))

# Utilizzo
logger = StructuredLogger("chatbot.actions")

# In action run method
logger.log_event(
    "query_processed",
    piano_id=piano_id,
    query_type="semantic",
    results_count=len(results),
    processing_time=duration
)
```

## 🛡️ Best Practices

### Sicurezza

```python
# Input validation
def validate_piano_id(piano_id):
    """Valida formato piano_id"""
    import re
    pattern = r'^[A-Z]\d{1,3}$'
    if not re.match(pattern, piano_id):
        raise ValueError(f"Formato piano_id non valido: {piano_id}")
    return piano_id

# SQL injection prevention (se usi SQL)
def safe_query(query_template, **params):
    """Esegui query parametrizzata sicura"""
    # Usa sempre query parametrizzate
    cursor.execute(query_template, params)
```

### Performance

```python
# Lazy loading
class LazyDatasetLoader:
    def __init__(self):
        self._piani_df = None
        self._attivita_df = None

    @property
    def piani_df(self):
        if self._piani_df is None:
            self._piani_df = pd.read_csv("dataset/piani_monitoraggio.csv")
        return self._piani_df

# Memory optimization
def optimize_dataframe(df):
    """Ottimizza memory usage del DataFrame"""
    for col in df.columns:
        if df[col].dtype == 'object':
            df[col] = df[col].astype('category')
    return df
```

### Code Quality

```python
# Type hints
from typing import List, Dict, Optional, Tuple

def process_similarity_results(
    results: List[Dict[str, Any]],
    threshold: float = 0.45
) -> Optional[List[Tuple[str, float]]]:
    """
    Processa risultati similarità con type hints
    """
    if not results:
        return None

    filtered = [
        (item['text'], item['score'])
        for item in results
        if item['score'] > threshold
    ]

    return sorted(filtered, key=lambda x: x[1], reverse=True)

# Docstring standard
def enhanced_similarity(a: str, b: str) -> float:
    """
    Calcola similarità migliorata tra due stringhe.

    Args:
        a: Prima stringa da confrontare
        b: Seconda stringa da confrontare

    Returns:
        Valore di similarità tra 0.0 e 1.0

    Raises:
        ValueError: Se input non validi

    Examples:
        >>> enhanced_similarity("bovini", "vacche")
        0.85
    """
```

## 🔮 Roadmap Tecnica

### Versione 2.1 - Database Integration

```python
# SQLAlchemy models
from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class Piano(Base):
    __tablename__ = 'piani'

    id = Column(Integer, primary_key=True)
    alias = Column(String(10), unique=True, index=True)
    descrizione = Column(Text)
    data_creazione = Column(DateTime)
    stato = Column(String(20))

class Controllo(Base):
    __tablename__ = 'controlli'

    id = Column(Integer, primary_key=True)
    piano_id = Column(String(10), index=True)
    stabilimento = Column(String(100))
    data_controllo = Column(DateTime)
    esito = Column(String(20))
```

### Versione 2.2 - API GraphQL

```python
# GraphQL schema
import graphene

class PianoType(graphene.ObjectType):
    alias = graphene.String()
    descrizione = graphene.String()
    attivita = graphene.List(AttivitaType)

class Query(graphene.ObjectType):
    piano = graphene.Field(PianoType, alias=graphene.String())

    def resolve_piano(self, info, alias):
        # Query logic
        pass

schema = graphene.Schema(query=Query)
```

### Versione 2.3 - Machine Learning

```python
# ML per migliorare similarità
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class MLSimilarityCalculator:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            max_features=1000,
            ngram_range=(1, 3),
            stop_words='italian'
        )
        self.vectors = None
        self.corpus = None

    def fit(self, corpus):
        self.corpus = corpus
        self.vectors = self.vectorizer.fit_transform(corpus)

    def calculate_similarity(self, query):
        query_vector = self.vectorizer.transform([query])
        similarities = cosine_similarity(query_vector, self.vectors)
        return similarities[0]
```

---

> **Nota**: Questa guida è in continua evoluzione. Contributi e miglioramenti sono benvenuti!
> **Ultima revisione**: Novembre 2025