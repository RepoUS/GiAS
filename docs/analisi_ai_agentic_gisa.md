# Analisi AI Agentic per Sistema GISA-AI
## Integrazione Strumenti Open Source e Pipeline DevOps Automatizzata

**Progetto:** GISA-AI Chatbot - Regione Campania  
**Data Analisi:** Dicembre 2025  
**Focus:** Integrazione strumenti AI agentic open-source e automazione pipeline MLOps

---

## Executive Summary

Questa analisi identifica opportunità strategiche per l'integrazione di strumenti AI agentic nel sistema GISA-AI esistente, con particolare focus su:

1. **Orchestrazione multi-agente** per coordinare workflow complessi
2. **Pipeline DevOps automatizzata** (dataset update → re-train → deploy)
3. **Agenti specializzati** per funzionalità avanzate del dominio veterinario
4. **Monitoring e feedback loop** per miglioramento continuo

**Raccomandazione principale:** Integrare **LangGraph + MLflow + Prefect** come stack core per orchestrazione agentica e MLOps automation, mantenendo Rasa come NLU engine principale.

---

## 1. Architettura Attuale GISA-AI: Analisi

### Stack Tecnologico Esistente

```
┌─────────────────────────────────────────┐
│   Web Application (Go 1.21)            │
│   • Gestione utenti GISA                │
│   • Sessioni conversazionali            │
└─────────────┬───────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────┐
│   RASA 3.x AI Engine                    │
│   • NLU italiano                        │
│   • Dialogue Management                 │
│   • Custom Actions (Python 3.10)        │
└─────────────┬───────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────┐
│   Business Logic Engine                 │
│   • Analisi semantica                   │
│   • Correlazioni statistiche            │
│   • Algoritmi prioritizzazione          │
└─────────────┬───────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────┐
│   Data Layer                            │
│   • PostgreSQL (dataset GISA)           │
│   • Piani monitoraggio                  │
│   • Controlli storici                   │
└─────────────────────────────────────────┘
```

### Funzionalità Core Implementate

1. **Ricerca intelligente** piani di monitoraggio (analisi semantica)
2. **Analisi statistica territoriale** (distribuzione controlli)
3. **Disambiguazione conversazionale** (gestione ambiguità)
4. **Prioritizzazione controlli** (programmazione + risk scoring)
5. **Help system intelligente** (guida contestuale)

### Limitazioni Identificate per Estensione Agentica

1. **Orchestrazione lineare:** Workflow attuale è principalmente sequenziale
2. **Mancanza di parallelizzazione:** Analisi multiple eseguite in serie
3. **Re-training manuale:** Aggiornamento modelli richiede intervento manuale
4. **Monitoring reattivo:** Assenza di feedback loop automatico
5. **Scalabilità limitata:** Difficoltà ad aggiungere nuovi agenti specializzati

---

## 2. Framework AI Agentic: Confronto e Selezione

### Criteri di Valutazione

| Criterio | Peso | Priorità |
|----------|------|----------|
| Open Source | ⭐⭐⭐⭐⭐ | CRITICO |
| Deployment On-Premise | ⭐⭐⭐⭐⭐ | CRITICO |
| Integrazione Rasa | ⭐⭐⭐⭐ | ALTA |
| Maturità Produzione | ⭐⭐⭐⭐ | ALTA |
| Community Support | ⭐⭐⭐ | MEDIA |
| Learning Curve | ⭐⭐⭐ | MEDIA |

### Framework Analizzati

#### 🥇 LangGraph (RACCOMANDATO - Core Orchestrator)

**Vantaggi chiave:**
- Graph-based workflow orchestration con gestione stato
- Nativamente progettato per multi-agent coordination
- Eccellente per pipeline complesse con cicli e condizioni
- Integration pronta con Python/Rasa custom actions
- 11,700+ GitHub stars, 4.2M downloads/mese (2025)

**Caso d'uso GISA-AI:**
- Orchestrare workflow tra agenti specializzati
- Gestire stati conversazionali complessi con branching
- Coordinare analisi parallele (semantica + statistica + risk scoring)

**Deployment:**
```bash
# Installazione semplice on-premise
pip install langgraph langchain-core
# Nessuna dipendenza cloud obbligatoria
```

**Integrazione con Rasa:**
```python
# Custom Rasa Action che coordina LangGraph workflow
from rasa_sdk import Action
from langgraph.graph import StateGraph

class ActionOrchestratePriority(Action):
    def run(self, dispatcher, tracker, domain):
        # Lanciare workflow LangGraph da Rasa action
        workflow = build_priority_workflow()
        result = workflow.invoke({"user_data": tracker.latest_message})
        dispatcher.utter_message(text=result)
```

**Architettura proposta:**
```
RASA (NLU) 
    ↓ intento riconosciuto
LangGraph Supervisor Agent
    ↓ orchestrazione
[Agent Semantico] [Agent Statistico] [Agent Risk]
    ↓ risultati aggregati
RASA (Dialogue) → Utente
```

---

#### 🥈 CrewAI (RACCOMANDATO - Task Delegation)

**Vantaggi chiave:**
- High-level abstraction per sistemi multi-agent
- Role-based agent definition (CEO, Researcher, Analyst)
- Ottimo per task decomposition automatica
- Sintassi semplice, curva apprendimento bassa
- Community attiva, ben documentato

**Caso d'uso GISA-AI:**
- Creare "team virtuale" di esperti veterinari AI
- Agente "Programmatore": analizza ritardi
- Agente "Analista Rischio": calcola priorità
- Agente "Esperto Normativa": verifica compliance

**Esempio configurazione:**
```python
from crewai import Agent, Task, Crew

# Definire agenti specializzati
programmatore = Agent(
    role="Esperto Programmazione Controlli",
    goal="Identificare piani in ritardo e stabilimenti prioritari",
    backstory="Veterinario esperto programmazione ASL"
)

analista_rischio = Agent(
    role="Analista Rischio Veterinario",
    goal="Valutare criticità stabilimenti mai controllati",
    backstory="Data scientist specializzato analisi NC storiche"
)

# Workflow collaborativo
crew = Crew(
    agents=[programmatore, analista_rischio],
    tasks=[task_priorita, task_rischio],
    process=Process.sequential
)
```

---

#### 🥉 Microsoft AutoGen (Considerato ma non prioritario)

**Pro:**
- Eccellente per free-form agent collaboration
- Microsoft-backed, evoluzione verso Agent Framework
- Human-in-the-loop capabilities

**Contro:**
- Più complesso da debuggare
- Overhead per casi d'uso strutturati come GISA
- Preferibile LangGraph per workflow deterministici

---

#### Alternative Valutate ma Scartate

| Framework | Motivazione Esclusione |
|-----------|----------------------|
| **Semantic Kernel** | Troppo enterprise-focused, overhead .NET non necessario |
| **OpenAI Swarm** | Dipendenza da OpenAI API, no on-premise garantito |
| **BabyAGI** | Troppo sperimentale, non production-ready |
| **Agent-S** | Focus GUI automation, non applicabile al dominio |

---

## 3. Pipeline DevOps Near Real-Time: Architettura Agent-Based

### Obiettivo

Automatizzare completamente il ciclo:
```
Dataset Update → Data Validation → Model Re-training → 
Testing → Deployment → Monitoring → Feedback Loop
```

### Stack Tecnologico Raccomandato

#### 🔧 MLflow (RACCOMANDATO - MLOps Core)

**Motivazione:**
- Open-source standard de facto per ML lifecycle
- Experiment tracking automatico
- Model registry centralizzato
- Deployment multi-target (local, Docker, K8s)
- 99,600 GitHub stars, 27M downloads/mese

**Funzionalità chiave per GISA:**
```python
import mlflow
import mlflow.sklearn

# Auto-tracking training Rasa NLU
with mlflow.start_run():
    # Training Rasa model
    model = train_rasa_model(data_path)
    
    # Log metrics automatici
    mlflow.log_metric("intent_accuracy", 0.95)
    mlflow.log_metric("entity_f1", 0.88)
    
    # Versionare modello
    mlflow.sklearn.log_model(model, "rasa_nlu_model")
```

**Integration with Rasa:**
- Tracciare ogni training run con hyperparameters
- Confrontare performance tra versioni
- Rollback automatico se accuracy < soglia

---

#### 🔄 Prefect (RACCOMANDATO - Workflow Orchestration)

**Motivazione:**
- Lightweight, Python-native
- Orchestrazione pipeline ML end-to-end
- UI Orion self-hosted (no cloud required)
- Retry logic, error handling, alerting built-in

**Pipeline GISA esempio:**
```python
from prefect import flow, task
from prefect.tasks import task_input_hash
from datetime import timedelta

@task(cache_key_fn=task_input_hash, cache_expiration=timedelta(hours=1))
def extract_new_data():
    """Estrai nuovi controlli da DB GISA"""
    return fetch_gisa_data_incremental()

@task
def validate_data(data):
    """Valida qualità dataset"""
    return data_quality_checks(data)

@task
def retrain_rasa_model(data):
    """Re-training Rasa con MLflow tracking"""
    with mlflow.start_run():
        model = rasa_train(data)
        return model

@task
def deploy_model(model, validation_metrics):
    """Deploy solo se metrics OK"""
    if validation_metrics['accuracy'] > 0.92:
        deploy_to_production(model)
        return "SUCCESS"
    else:
        send_alert("Model accuracy below threshold")
        return "FAILED"

@flow(name="GISA-AI Auto-Retrain Pipeline")
def gisa_mlops_pipeline():
    """Pipeline completa automatizzata"""
    raw_data = extract_new_data()
    validated_data = validate_data(raw_data)
    new_model = retrain_rasa_model(validated_data)
    metrics = evaluate_model(new_model)
    result = deploy_model(new_model, metrics)
    return result

# Schedulare esecuzione notturna
if __name__ == "__main__":
    gisa_mlops_pipeline.serve(
        name="gisa-nightly-retrain",
        cron="0 2 * * *"  # Alle 2 AM ogni giorno
    )
```

---

#### 📊 Evidently (RACCOMANDATO - Model Monitoring)

**Motivazione:**
- Monitoring ML-specific (data drift, model decay)
- Dashboard out-of-the-box
- Alerting su degradation performance
- Integrazione semplice con pipeline esistenti

**Monitoring GISA:**
```python
from evidently.report import Report
from evidently.metric_preset import DataDriftPreset
from evidently import ColumnMapping

# Setup monitoring
column_mapping = ColumnMapping()
column_mapping.target = 'intent'
column_mapping.prediction = 'predicted_intent'

# Report drift settimanale
drift_report = Report(metrics=[
    DataDriftPreset(),
])

drift_report.run(
    reference_data=training_data,  # Dataset originale
    current_data=production_data,  # Dati ultimi 7 giorni
    column_mapping=column_mapping
)

# Alert se drift rilevato
if drift_report.show()['data_drift']['share_of_drifted_columns'] > 0.3:
    trigger_agent_retrain_workflow()
```

---

#### Alternative MLOps Considerate

| Tool | Pro | Contro | Decisione |
|------|-----|--------|-----------|
| **Kubeflow** | Kubernetes-native, scalabile | Overhead K8s, complessità setup | ❌ Too complex per uso attuale |
| **Metaflow** | Netflix-proven, AWS integrato | Lock-in AWS | ❌ Preferenza on-premise |
| **ClearML** | All-in-one, UI ricca | Più pesante di MLflow | ⚠️ Valutare in futuro |
| **DVC** | Git-like data versioning | Solo versioning, non orchestration | ✅ Integrare con MLflow |

---

## 4. Architettura Proposta: Sistema Ibrido Rasa + LangGraph

### Diagramma Architetturale

```
┌────────────────────────────────────────────────────────────────┐
│                    WEB APPLICATION (Go)                        │
│                 • Autenticazione GISA                          │
│                 • Session Management                           │
└────────────────────────┬───────────────────────────────────────┘
                         │
                         ▼
┌────────────────────────────────────────────────────────────────┐
│                    RASA NLU ENGINE                             │
│  ┌──────────────────────────────────────────────────────────┐ │
│  │  NLU: Intenti + Entità (Lingua Italiana)                │ │
│  │  • recognise_intent_priority_controls                    │ │
│  │  • extract_entities: piano_id, ASL, UOC                 │ │
│  └──────────────────────────────────────────────────────────┘ │
│                         │                                       │
│                         ▼                                       │
│  ┌──────────────────────────────────────────────────────────┐ │
│  │  DIALOGUE POLICY                                         │ │
│  │  • Decide se chiamare agent semplice o workflow         │ │
│  │  • Routing intelligente verso LangGraph                 │ │
│  └──────────────────────────────────────────────────────────┘ │
└────────────────────────┬───────────────────────────────────────┘
                         │
            ┌────────────┴─────────────┐
            │                          │
            ▼                          ▼
    [Simple Action]          [LangGraph Workflow]
    (query diretta)          (orchestrazione agenti)
            │                          │
            │                          ▼
            │            ┌─────────────────────────────┐
            │            │  LangGraph Supervisor       │
            │            │  • Analizza complessità     │
            │            │  • Route verso agenti       │
            │            │  • Aggrega risultati        │
            │            └──────────┬──────────────────┘
            │                       │
            │         ┌─────────────┼─────────────┐
            │         ▼             ▼             ▼
            │    [Semantic    [Statistical   [Risk
            │     Agent]       Agent]         Scoring
            │         │             │          Agent]
            │         │             │             │
            │         └─────────────┴─────────────┘
            │                       │
            │                       ▼
            │            ┌────────────────────────┐
            │            │  Result Aggregator     │
            │            │  • Merge insights      │
            │            │  • Generate response   │
            │            └────────────────────────┘
            │                       │
            └───────────────────────┘
                         │
                         ▼
┌────────────────────────────────────────────────────────────────┐
│                    DATA & MODEL LAYER                          │
│  ┌──────────────┐  ┌──────────────┐  ┌────────────────────┐  │
│  │ PostgreSQL   │  │ MLflow       │  │ Model Registry     │  │
│  │ (GISA data)  │  │ Experiments  │  │ (Versioned models) │  │
│  └──────────────┘  └──────────────┘  └────────────────────┘  │
└────────────────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────────────┐
│                    MLOPS AUTOMATION LAYER                      │
│  ┌──────────────────────────────────────────────────────────┐ │
│  │  Prefect Workflow Orchestrator                           │ │
│  │                                                          │ │
│  │  [Data Extract] → [Validate] → [Retrain] → [Test] →    │ │
│  │  [Deploy] → [Monitor]                                   │ │
│  │       ↑                                         ↓        │ │
│  │       └─────────[Evidently Drift Detection]────┘        │ │
│  └──────────────────────────────────────────────────────────┘ │
└────────────────────────────────────────────────────────────────┘
```

### Flussi Operativi

#### Flusso 1: Query Semplice (Path diretto)

```
User: "attività del piano A1"
  ↓
Rasa NLU: intent=query_activities, entities={piano_id: "A1"}
  ↓
Rasa Action: query_direct_db()
  ↓
Response: "Piano A1 - Attività: [lista]"
```

#### Flusso 2: Query Complessa (Orchestrazione LangGraph)

```
User: "quale stabilimento dovrei controllare per primo nella mia ASL?"
  ↓
Rasa NLU: intent=priority_controls, entities={scope: "asl"}
  ↓
Rasa triggers: LangGraph Workflow
  ↓
LangGraph Supervisor analizza:
  - ASL/UOC da tracker context
  - Necessità di analisi multi-dimensionale
  ↓
Supervisor spawns parallel agents:
  ├─ Agent Programmazione: calcola ritardi
  ├─ Agent Statistico: correlazioni piani-attività
  └─ Agent Risk: scoring NC storiche
  ↓
Aggregatore LangGraph:
  - Merge risultati
  - Ranking finale
  - Motivazioni
  ↓
Rasa Dialogue:
  - Formatta risposta
  - Aggiunge "Cosa vuoi fare ora?"
  ↓
User riceve Top 15 stabilimenti prioritari con reasoning
```

#### Flusso 3: Pipeline MLOps Automatizzata (Near Real-Time)

```
[TRIGGER: Nuovi dati GISA / Scheduled 2AM]
  ↓
Prefect: gisa_mlops_pipeline()
  ↓
Task 1: Extract
  - Fetch incremental data da PostgreSQL
  - Timestamp: ultimi dati processati
  ↓
Task 2: Validate
  - Check data quality (nulls, outliers)
  - Evidently: compare vs baseline
  - If drift > 30% → Alert + continue
  ↓
Task 3: Prepare Training Data
  - Convert to Rasa NLU format
  - Augment with synonyms
  - Split train/test
  ↓
Task 4: Retrain (MLflow tracked)
  with mlflow.start_run():
    - rasa train nlu
    - Log: intent_accuracy, entity_f1, training_time
    - Tag: commit_hash, data_version
  ↓
Task 5: Evaluate
  - Test su holdout set
  - Compare vs production model
  - Decision: deploy if +2% accuracy
  ↓
Task 6: Deploy (Conditional)
  if new_model.accuracy > prod_model.accuracy + 0.02:
    - Stop Rasa container
    - Replace model files
    - Start Rasa container
    - Update MLflow: stage=Production
    - Notification: Slack/Email
  else:
    - Keep production model
    - Log reason for skip
  ↓
Task 7: Monitor
  - Evidently: schedule dashboard update
  - Setup alerts for next cycle
  ↓
[Pipeline Complete - Next run: domani 2AM]
```

---

## 5. Agenti Specializzati Proposti

### 5.1 Agent Supervisor (LangGraph Core)

**Responsabilità:**
- Ricevere richiesta da Rasa
- Analizzare complessità (semplice vs complessa)
- Routing intelligente verso agenti specializzati
- Coordinare esecuzione parallela/sequenziale
- Aggregare risultati finali

**Implementazione:**
```python
from langgraph.graph import StateGraph, END
from typing import TypedDict, Annotated
import operator

class SupervisorState(TypedDict):
    user_query: str
    user_context: dict  # ASL, UOC, ruolo
    intent: str
    complexity: str  # "simple", "complex"
    routing_decision: list[str]  # quali agenti attivare
    results: Annotated[list, operator.add]  # risultati agenti
    final_response: str

def analyze_complexity(state: SupervisorState) -> SupervisorState:
    """Determina complessità query"""
    intent = state['intent']
    
    # Query semplici: path diretto
    if intent in ['query_activities', 'query_establishments']:
        state['complexity'] = 'simple'
        state['routing_decision'] = []
    
    # Query complesse: orchestrazione multi-agent
    elif intent == 'priority_controls':
        state['complexity'] = 'complex'
        # Attivare tutti e 3 gli agenti in parallelo
        state['routing_decision'] = ['programming', 'statistical', 'risk']
    
    return state

def route_to_agents(state: SupervisorState) -> str:
    """Decide next step based on complexity"""
    if state['complexity'] == 'simple':
        return 'direct_query'
    else:
        return 'parallel_agents'

# Build workflow graph
workflow = StateGraph(SupervisorState)

workflow.add_node("analyze", analyze_complexity)
workflow.add_node("programming_agent", programming_agent_node)
workflow.add_node("statistical_agent", statistical_agent_node)
workflow.add_node("risk_agent", risk_agent_node)
workflow.add_node("aggregate", aggregate_results)

workflow.set_entry_point("analyze")

workflow.add_conditional_edges(
    "analyze",
    route_to_agents,
    {
        "direct_query": END,
        "parallel_agents": ["programming_agent", "statistical_agent", "risk_agent"]
    }
)

# Tutti gli agenti convergono su aggregatore
for agent in ["programming_agent", "statistical_agent", "risk_agent"]:
    workflow.add_edge(agent, "aggregate")

workflow.add_edge("aggregate", END)

app = workflow.compile()
```

---

### 5.2 Programming Analysis Agent

**Dominio:** Analisi ritardi programmazione vs esecuzione

**Input:**
- ASL/UOC utente
- Dataset programmazione 2025
- Dataset controlli eseguiti 2025

**Logica:**
```python
def programming_agent_node(state: SupervisorState):
    """Identifica piani in maggior ritardo"""
    user_uoc = state['user_context']['uoc']
    
    # Query DB
    programmati = fetch_programming_data(uoc=user_uoc)
    eseguiti = fetch_executed_controls(uoc=user_uoc)
    
    # Calcola gap
    ritardi = []
    for piano in programmati:
        gap = piano.programmati - eseguiti.get(piano.id, 0)
        if gap > 0:
            ritardi.append({
                'piano_id': piano.id,
                'gap': gap,
                'priority_score': gap / piano.programmati  # % ritardo
            })
    
    # Top 10 piani in ritardo
    top_ritardi = sorted(ritardi, key=lambda x: x['priority_score'], reverse=True)[:10]
    
    state['results'].append({
        'agent': 'programming',
        'data': top_ritardi
    })
    
    return state
```

**Output:**
```json
{
  "agent": "programming",
  "data": [
    {"piano_id": "A9_B", "gap": 45, "priority_score": 0.75},
    {"piano_id": "A32", "gap": 38, "priority_score": 0.68},
    ...
  ]
}
```

---

### 5.3 Statistical Correlation Agent

**Dominio:** Correlazione piani → attività controllabili

**Input:**
- Piano IDs da Programming Agent
- Dataset controlli storici (61,247 records)
- Master list attività (538 attività)

**Logica:**
```python
def statistical_agent_node(state: SupervisorState):
    """Trova quali attività correlate ai piani in ritardo"""
    programming_results = [r for r in state['results'] if r['agent'] == 'programming'][0]
    piano_ids = [p['piano_id'] for p in programming_results['data']]
    
    # Analisi correlazione statistica
    correlations = {}
    for piano_id in piano_ids:
        # Query: quali attività storicamente controllate per questo piano?
        controlli = fetch_controls_by_piano(piano_id)
        
        # Frequenza attività
        activity_freq = Counter([c.activity_type for c in controlli])
        total = len(controlli)
        
        # Top attività (>5% dei controlli)
        top_activities = {
            activity: (count / total)
            for activity, count in activity_freq.items()
            if (count / total) > 0.05
        }
        
        correlations[piano_id] = top_activities
    
    state['results'].append({
        'agent': 'statistical',
        'data': correlations
    })
    
    return state
```

**Output:**
```json
{
  "agent": "statistical",
  "data": {
    "A9_B": {
      "Macelli bovini": 0.85,
      "Allevamenti bovini": 0.12
    },
    "A32": {
      "Ristoranti": 0.62,
      "Mense scolastiche": 0.28
    }
  }
}
```

---

### 5.4 Risk Scoring Agent

**Dominio:** Calcolo rischio stabilimenti mai controllati

**Input:**
- Attività correlate da Statistical Agent
- Dataset stabilimenti mai controllati (154,406)
- Database NC storiche per tipologia attività

**Logica:**
```python
def risk_agent_node(state: SupervisorState):
    """Score di rischio per stabilimenti mai controllati"""
    statistical_results = [r for r in state['results'] if r['agent'] == 'statistical'][0]
    user_asl = state['user_context']['asl']
    
    risk_scores = []
    
    for piano_id, activities in statistical_results['data'].items():
        for activity_type, correlation in activities.items():
            # Fetch stabilimenti mai controllati di questo tipo nella ASL
            establishments = fetch_never_controlled(
                activity_type=activity_type,
                asl=user_asl
            )
            
            # Calcola risk score per ogni stabilimento
            for est in establishments:
                # Risk da storico NC nazionali per tipologia
                historic_risk = calculate_historic_nc_risk(activity_type)
                
                # Score finale: correlation * historic_risk
                combined_score = correlation * historic_risk
                
                risk_scores.append({
                    'establishment_id': est.id,
                    'establishment_name': est.name,
                    'activity_type': activity_type,
                    'piano_id': piano_id,
                    'risk_score': combined_score,
                    'reasoning': {
                        'correlation': correlation,
                        'historic_nc_rate': historic_risk
                    }
                })
    
    # Ranking finale
    top_risks = sorted(risk_scores, key=lambda x: x['risk_score'], reverse=True)[:15]
    
    state['results'].append({
        'agent': 'risk',
        'data': top_risks
    })
    
    return state
```

**Output:**
```json
{
  "agent": "risk",
  "data": [
    {
      "establishment_id": 12345,
      "establishment_name": "Macello XYZ - Avellino",
      "activity_type": "Macelli bovini",
      "piano_id": "A9_B",
      "risk_score": 0.68,
      "reasoning": {
        "correlation": 0.85,
        "historic_nc_rate": 0.80
      }
    },
    ...
  ]
}
```

---

### 5.5 Result Aggregator

**Responsabilità:**
- Merge risultati da tutti gli agenti
- Ranking finale cross-dimensionale
- Generazione reasoning trasparente

**Logica:**
```python
def aggregate_results(state: SupervisorState):
    """Aggrega e ranki risultati finali"""
    results = state['results']
    
    # Estrai risultati per tipo
    programming_data = [r for r in results if r['agent'] == 'programming'][0]['data']
    risk_data = [r for r in results if r['agent'] == 'risk'][0]['data']
    
    # Arricchisci risk data con info programmazione
    for item in risk_data:
        piano = next((p for p in programming_data if p['piano_id'] == item['piano_id']), None)
        if piano:
            item['programming_gap'] = piano['gap']
            item['programming_priority'] = piano['priority_score']
    
    # Ranking finale (già ordinato da risk agent)
    final_ranking = risk_data[:15]
    
    # Genera risposta human-readable
    response = generate_natural_language_response(final_ranking)
    
    state['final_response'] = response
    return state

def generate_natural_language_response(ranking):
    """Formatta risposta conversazionale"""
    response = "Ecco i 15 stabilimenti prioritari da controllare:\n\n"
    
    for i, item in enumerate(ranking, 1):
        response += f"{i}. **{item['establishment_name']}**\n"
        response += f"   - Tipologia: {item['activity_type']}\n"
        response += f"   - Piano di riferimento: {item['piano_id']} (ritardo: {item['programming_gap']} controlli)\n"
        response += f"   - Rischio calcolato: {item['risk_score']:.0%}\n"
        response += f"   - Motivazione: Piano in forte ritardo ({item['programming_priority']:.0%}) + Alta frequenza storica controlli ({item['reasoning']['correlation']:.0%}) + Tasso NC elevato ({item['reasoning']['historic_nc_rate']:.0%})\n\n"
    
    response += "\n💡 **Cosa vuoi fare ora?**\n"
    response += "• Dettagli su uno stabilimento specifico\n"
    response += "• Export lista in PDF\n"
    response += "• Analizzare altro piano di monitoraggio"
    
    return response
```

---

## 6. Piano di Implementazione Incrementale

### Fase 1: Foundation (1-2 mesi) ✅ PRIORITÀ ALTA

**Obiettivi:**
- Setup ambiente MLOps
- Integrazione base Rasa + LangGraph
- Pipeline manuale end-to-end

**Tasks:**
1. **Setup MLflow** (1 settimana)
   - Install on-premise (Docker o VM dedicata)
   - Configurare PostgreSQL backend
   - Artifact store su filesystem condiviso
   - Test: tracking manuale training Rasa

2. **Integrazione Rasa → LangGraph** (2 settimane)
   - Custom Rasa Action: `ActionLangGraphOrchestrator`
   - Build primo workflow: Programming Agent standalone
   - Test conversazione end-to-end
   - Validare latency < 3s

3. **Prefect Setup** (1 settimana)
   - Deploy Prefect Orion UI (self-hosted)
   - Create first flow: data extraction
   - Schedule test run ogni 6 ore
   - Dashboard monitoring

**Deliverable:** 
- Chatbot risponde a "piani in ritardo" usando LangGraph
- Pipeline Prefect esegue data sync automatico
- MLflow traccia esperimenti manuali

---

### Fase 2: Multi-Agent Orchestration (2-3 mesi)

**Obiettivi:**
- Implementare tutti e 3 gli agenti specializzati
- Orchestrazione parallela con LangGraph
- Gestione stato conversazionale avanzato

**Tasks:**
1. **Statistical Agent** (2 settimane)
   - Implementare logica correlazione
   - Ottimizzare query DB (indicizzazione)
   - Cache risultati frequenti (Redis)
   - Unit tests

2. **Risk Scoring Agent** (2 settimane)
   - Algoritmo risk calculation
   - Integrazione DB NC storiche
   - Tuning pesi scoring
   - Validation con esperti dominio

3. **LangGraph Supervisor** (2 settimane)
   - Routing intelligente
   - Parallel execution agents
   - Result aggregation
   - Error handling & retries

4. **Testing & Optimization** (1 settimana)
   - Load testing (100 concurrent users)
   - Ottimizzazione latency (target: <5s)
   - Monitoring performance agenti
   - Tuning timeout & retry

**Deliverable:**
- Query complessa "priorità controlli" funziona end-to-end
- Risposta include reasoning trasparente
- Latency media < 5 secondi

---

### Fase 3: MLOps Automation (1-2 mesi)

**Obiettivi:**
- Pipeline fully automated
- Monitoring continuo
- Auto-retraining con validation

**Tasks:**
1. **Prefect Pipeline Completa** (2 settimane)
   - Task 1-7 implementati
   - Conditional deployment logic
   - Error notifications (email/Slack)
   - Manual approval gate (opzionale)

2. **Evidently Integration** (1 settimana)
   - Data drift monitoring
   - Model performance tracking
   - Custom dashboards GISA-specific
   - Alert threshold configuration

3. **Automated Retraining** (2 settimane)
   - Trigger: drift > 30% OR weekly schedule
   - Rasa training automatizzato
   - Validation automatica vs baseline
   - Rollback mechanism se degradation

4. **Monitoring Dashboard** (1 settimana)
   - Grafana + Prometheus
   - Metriche custom: intent accuracy, entity F1
   - Agent performance (latency, success rate)
   - Data pipeline health

**Deliverable:**
- Pipeline esegue automaticamente ogni notte
- Deploy model solo se +2% accuracy
- Alert automatici su Slack se drift/error
- Dashboard real-time accessibile a team

---

### Fase 4: Advanced Features (2-3 mesi)

**Obiettivi:**
- CrewAI per decomposizione task avanzata
- Memory system conversazionale
- A/B testing framework

**Tasks:**
1. **CrewAI Integration** (2 settimane)
   - Setup Crew: Programmatore + Analista + Esperto
   - Task delegation automatica
   - Compare performance vs LangGraph puro
   - Hybrid approach evaluation

2. **Conversational Memory** (1 settimana)
   - Redis cache per context tracking
   - Multi-turn conversation handling
   - Clarification dialogs
   - Follow-up question support

3. **A/B Testing Framework** (2 settimane)
   - Feature flags (LaunchDarkly o open-source alternative)
   - Test: LangGraph vs CrewAI routing
   - Test: Different risk scoring algorithms
   - Analytics: user satisfaction, completion rate

4. **Export & Reporting** (1 settimana)
   - PDF export lista priorità
   - Excel export per import GISA
   - Email scheduled reports
   - Integration calendario controlli

**Deliverable:**
- Chatbot gestisce conversazioni multi-turn
- A/B test attivo su 20% utenti
- Export automatico risultati (PDF/Excel)
- Memoria conversazionale persistente

---

## 7. Stima Risorse e Costi

### Team Necessario

| Ruolo | FTE | Durata | Attività Principali |
|-------|-----|--------|---------------------|
| **ML Engineer** | 1.0 | 6 mesi | LangGraph, MLflow, pipeline automation |
| **Backend Developer** | 0.5 | 4 mesi | Integrazione Rasa, API, DB optimization |
| **Data Scientist** | 0.5 | 3 mesi | Risk scoring, algoritmi, validation |
| **DevOps Engineer** | 0.25 | 2 mesi | Deploy, monitoring, infrastructure |
| **Domain Expert (Veterinario)** | 0.25 | 6 mesi | Validation logica, testing, feedback |

**Totale effort:** ~16 person-months

---

### Infrastructure On-Premise

| Componente | Specs Minime | Specs Raccomandate | Costo Stimato |
|------------|--------------|-------------------|---------------|
| **MLflow Server** | 4 vCPU, 8GB RAM | 8 vCPU, 16GB RAM | VM dedicata |
| **Prefect Orion** | 2 vCPU, 4GB RAM | 4 vCPU, 8GB RAM | VM dedicata |
| **Redis Cache** | 2 vCPU, 4GB RAM | 4 vCPU, 8GB RAM | Container |
| **PostgreSQL** (esistente) | Upgrade storage | +100GB SSD | Storage |
| **Monitoring (Grafana)** | 2 vCPU, 4GB RAM | 4 vCPU, 8GB RAM | Container |

**Totale:** ~3-4 VM dedicate + storage (già disponibile su infra Regione Campania)

---

### Software Licenses

| Tool | License | Costo |
|------|---------|-------|
| LangGraph | Apache 2.0 | **€0** |
| MLflow | Apache 2.0 | **€0** |
| Prefect | Apache 2.0 | **€0** |
| Evidently | Apache 2.0 | **€0** |
| CrewAI | MIT | **€0** |
| Rasa | Apache 2.0 | **€0** |

**Totale software:** €0 (100% open-source)

---

### Costi Totali Stimati

| Categoria | One-Time | Ricorrente (annuo) |
|-----------|----------|-------------------|
| **Personale** | €80,000 - €120,000 | - |
| **Infrastructure** | Setup incluso | Manutenzione VM |
| **Software** | €0 | €0 |
| **Training & Support** | €5,000 | €2,000 |
| **Contingency (10%)** | €8,500 - €12,500 | €200 |
| **TOTALE** | **€93,500 - €137,500** | **€2,200** |

---

## 8. Rischi e Mitigazioni

### Rischi Tecnici

| Rischio | Probabilità | Impatto | Mitigazione |
|---------|-------------|---------|-------------|
| **Latency > 5s** | Media | Alto | • Ottimizzazione query DB<br>• Caching Redis<br>• Parallel agent execution |
| **LangGraph bugs** | Bassa | Medio | • Extensive testing<br>• Fallback a logica tradizionale<br>• Community support |
| **Data drift non rilevato** | Media | Alto | • Evidently monitoring<br>• Alert multi-soglia<br>• Review manuale weekly |
| **Deploy failed** | Bassa | Alto | • Canary deployment<br>• Automated rollback<br>• Manual approval gate |

---

### Rischi Organizzativi

| Rischio | Probabilità | Impatto | Mitigazione |
|---------|-------------|---------|-------------|
| **Resistenza utenti** | Media | Medio | • Pilot con early adopters<br>• Training hands-on<br>• Feedback loop continuo |
| **Mancanza esperti dominio** | Bassa | Alto | • Coinvolgimento veterinari ASL<br>• Workshop validation<br>• Documentazione dettagliata |
| **Dependency on key person** | Media | Alto | • Knowledge sharing sessions<br>• Documentazione codice<br>• Pair programming |

---

## 9. Metriche di Successo

### KPI Tecnici

| Metrica | Baseline | Target 6 mesi | Misurazione |
|---------|----------|---------------|-------------|
| **Intent Accuracy** | 95% | 97% | MLflow tracking |
| **Entity F1 Score** | 88% | 92% | Automated testing |
| **Query Latency (p95)** | 8s | 5s | Prometheus |
| **System Uptime** | 99.0% | 99.5% | Monitoring |
| **Deployment Frequency** | Manuale | 1x/settimana | Prefect logs |

---

### KPI Business

| Metrica | Baseline | Target 6 mesi | Misurazione |
|---------|----------|---------------|-------------|
| **Utenti Attivi** | 50 | 200 | Analytics |
| **Query/giorno** | 100 | 500 | DB logs |
| **User Satisfaction** | N/A | 4.2/5 | Survey |
| **Time to Answer** | 15 min (manuale) | 30 sec (auto) | User feedback |
| **Adoption Rate (ASL)** | 2/12 | 8/12 | User tracking |

---

## 10. Conclusioni e Raccomandazioni Finali

### Summary Decisionale

1. **✅ RACCOMANDATO:** Integrare **LangGraph** come orchestratore multi-agente
   - Vantaggio: Controllo fine-grained, stato gestito, on-premise ready
   - Svantaggio: Learning curve media
   - **Decisione:** IMPLEMENTARE in Fase 2

2. **✅ RACCOMANDATO:** Adottare **MLflow + Prefect + Evidently** come stack MLOps
   - Vantaggio: 100% open-source, production-proven, on-premise deployment
   - Svantaggio: Richiede setup iniziale dedicato
   - **Decisione:** IMPLEMENTARE in Fase 1 e Fase 3

3. **⚠️ VALUTARE IN FUTURO:** CrewAI per task decomposition avanzata
   - Vantaggio: Sintassi semplice, role-based delegation
   - Svantaggio: Meno controllo vs LangGraph
   - **Decisione:** SPERIMENTARE in Fase 4 come complemento

4. **❌ NON RACCOMANDATO:** Cloud-based solutions (AutoGen, OpenAI Swarm)
   - Motivazione: Vincolo deployment on-premise
   - Alternativa: Mantenere stack completamente self-hosted

---

### Architettura Finale Raccomandata

```
┌─────────────────────────────────────────────────┐
│         GISA-AI HYBRID ARCHITECTURE            │
│                                                 │
│  ┌──────────────────────────────────────────┐  │
│  │  RASA NLU (unchanged)                    │  │
│  │  • Intent recognition italiano           │  │
│  │  • Entity extraction                     │  │
│  │  • Dialogue management                   │  │
│  └─────────────┬────────────────────────────┘  │
│                │                                │
│    ┌───────────┴──────────┐                    │
│    │                      │                    │
│    ▼                      ▼                    │
│  [Simple Actions]  [LangGraph Orchestrator]   │
│  (direct DB)         │                         │
│                      ├─ Programming Agent      │
│                      ├─ Statistical Agent      │
│                      └─ Risk Scoring Agent     │
│                                                 │
│  ┌──────────────────────────────────────────┐  │
│  │  MLOps Layer (Prefect)                   │  │
│  │  • Auto data sync                        │  │
│  │  • Model retraining                      │  │
│  │  • Conditional deployment                │  │
│  │  • Performance monitoring (Evidently)    │  │
│  └──────────────────────────────────────────┘  │
│                                                 │
│  ┌──────────────────────────────────────────┐  │
│  │  Data & Model Storage                    │  │
│  │  • PostgreSQL (GISA data)                │  │
│  │  • MLflow (experiments, models)          │  │
│  │  • Redis (cache, session)                │  │
│  └──────────────────────────────────────────┘  │
└─────────────────────────────────────────────────┘
```

---

### Next Steps Immediati (Q1 2026)

1. **Settimana 1-2:** Approval stakeholder + Team allocation
2. **Settimana 3-4:** Setup environment MLflow + Prefect (Fase 1 start)
3. **Mese 2:** Prima integrazione Rasa → LangGraph (Programming Agent)
4. **Mese 3:** End-to-end test query complessa + Monitoring setup

---

### Contatti e Supporto

**Per domande tecniche:**
- LangGraph: https://github.com/langchain-ai/langgraph
- MLflow: https://mlflow.org/docs/latest/index.html
- Prefect: https://docs.prefect.io/

**Community:**
- LangChain Discord: https://discord.gg/langchain
- MLflow Slack: https://mlflow.org/community

---

## Appendice A: Esempi di Codice Completi

### A.1 Custom Rasa Action con LangGraph

```python
# file: actions/actions.py
from typing import Any, Text, Dict, List
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
from langgraph.graph import StateGraph, END
import logging

logger = logging.getLogger(__name__)

class ActionOrchestratePriorityControls(Action):
    """
    Custom Rasa Action che delega a LangGraph workflow
    per query complesse di prioritizzazione controlli.
    """
    
    def name(self) -> Text:
        return "action_orchestrate_priority_controls"
    
    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: Dict[Text, Any]
    ) -> List[Dict[Text, Any]]:
        
        # Estrai context utente da Rasa tracker
        user_context = {
            'asl': tracker.get_slot('user_asl'),
            'uoc': tracker.get_slot('user_uoc'),
            'role': tracker.get_slot('user_role')
        }
        
        # Estrai intento e query
        latest_message = tracker.latest_message.get('text')
        intent = tracker.latest_message.get('intent', {}).get('name')
        
        logger.info(f"Triggering LangGraph workflow for intent: {intent}")
        
        try:
            # Build LangGraph workflow
            workflow = build_priority_workflow()
            
            # Initial state
            initial_state = {
                'user_query': latest_message,
                'user_context': user_context,
                'intent': intent,
                'results': [],
                'final_response': ''
            }
            
            # Execute workflow
            final_state = workflow.invoke(initial_state)
            
            # Dispatch risposta finale
            response_text = final_state.get('final_response', 'Errore nell\'analisi')
            dispatcher.utter_message(text=response_text)
            
            # Suggerimenti next-step
            dispatcher.utter_message(
                text="💡 Cosa vuoi fare ora?",
                buttons=[
                    {"title": "Dettagli stabilimento", "payload": "/query_establishment_details"},
                    {"title": "Export PDF", "payload": "/export_priority_list"},
                    {"title": "Altro piano", "payload": "/query_another_plan"}
                ]
            )
            
        except Exception as e:
            logger.error(f"LangGraph workflow failed: {e}")
            dispatcher.utter_message(
                text="Mi dispiace, si è verificato un errore nell'analisi. Riprova o contatta il supporto."
            )
        
        return []

def build_priority_workflow() -> StateGraph:
    """Build complete LangGraph workflow"""
    from .langgraph_nodes import (
        analyze_complexity,
        programming_agent_node,
        statistical_agent_node,
        risk_agent_node,
        aggregate_results
    )
    
    workflow = StateGraph(SupervisorState)
    
    # Add nodes
    workflow.add_node("analyze", analyze_complexity)
    workflow.add_node("programming_agent", programming_agent_node)
    workflow.add_node("statistical_agent", statistical_agent_node)
    workflow.add_node("risk_agent", risk_agent_node)
    workflow.add_node("aggregate", aggregate_results)
    
    # Define edges
    workflow.set_entry_point("analyze")
    
    def route_decision(state):
        if state['complexity'] == 'simple':
            return END
        return ["programming_agent", "statistical_agent", "risk_agent"]
    
    workflow.add_conditional_edges("analyze", route_decision)
    
    # Parallel agents converge to aggregator
    for agent in ["programming_agent", "statistical_agent", "risk_agent"]:
        workflow.add_edge(agent, "aggregate")
    
    workflow.add_edge("aggregate", END)
    
    return workflow.compile()
```

---

### A.2 Prefect Pipeline Completo

```python
# file: mlops/gisa_pipeline.py
from prefect import flow, task
from prefect.tasks import task_input_hash
from datetime import timedelta, datetime
import mlflow
import pandas as pd
from evidently.report import Report
from evidently.metric_preset import DataDriftPreset
import logging

logger = logging.getLogger(__name__)

@task(
    cache_key_fn=task_input_hash,
    cache_expiration=timedelta(hours=1),
    retries=3,
    retry_delay_seconds=60
)
def extract_new_gisa_data(last_sync_timestamp: datetime) -> pd.DataFrame:
    """
    Estrae dati incrementali da DB GISA.
    
    Returns:
        DataFrame con nuovi controlli eseguiti
    """
    from sqlalchemy import create_engine
    
    engine = create_engine("postgresql://gisa_user:pwd@gisa-db:5432/gisa")
    
    query = f"""
    SELECT 
        piano_id,
        stabilimento_id,
        data_controllo,
        esito,
        non_conformita
    FROM controlli_eseguiti
    WHERE data_controllo > '{last_sync_timestamp}'
    """
    
    df = pd.read_sql(query, engine)
    logger.info(f"Extracted {len(df)} new controls since {last_sync_timestamp}")
    
    return df

@task
def validate_data_quality(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Valida qualità dataset con Evidently.
    
    Returns:
        Metrics di validazione + alert se drift rilevato
    """
    # Load reference data (baseline)
    reference_data = pd.read_parquet("data/reference_controls.parquet")
    
    # Run drift detection
    drift_report = Report(metrics=[DataDriftPreset()])
    drift_report.run(
        reference_data=reference_data,
        current_data=df,
        column_mapping={'target': 'piano_id'}
    )
    
    # Extract metrics
    drift_share = drift_report.as_dict()['metrics'][0]['result']['share_of_drifted_columns']
    
    validation_results = {
        'drift_share': drift_share,
        'null_rate': df.isnull().sum().sum() / df.size,
        'record_count': len(df)
    }
    
    # Alert se drift significativo
    if drift_share > 0.30:
        logger.warning(f"⚠️ Data drift detected: {drift_share:.1%} columns drifted")
        # TODO: Inviare notifica Slack/Email
    
    return validation_results

@task
def prepare_rasa_training_data(df: pd.DataFrame) -> str:
    """
    Converte dati in formato Rasa NLU.
    
    Returns:
        Path al file training data YAML
    """
    # Genera esempi training da dati reali
    training_examples = []
    
    for _, row in df.iterrows():
        # Esempio: generare varianti di query sui piani
        piano_id = row['piano_id']
        training_examples.append({
            'text': f"attività del piano {piano_id}",
            'intent': 'query_activities',
            'entities': [{'entity': 'piano_id', 'value': piano_id}]
        })
    
    # Write to YAML (formato Rasa)
    output_path = f"data/training/nlu_{datetime.now():%Y%m%d}.yml"
    # TODO: Implementare serializzazione YAML
    
    logger.info(f"Generated {len(training_examples)} training examples")
    return output_path

@task
def retrain_rasa_model(training_data_path: str) -> Dict[str, Any]:
    """
    Re-training Rasa model con MLflow tracking.
    
    Returns:
        Model URI + metrics
    """
    import subprocess
    
    # Start MLflow run
    with mlflow.start_run(run_name=f"rasa_retrain_{datetime.now():%Y%m%d_%H%M}"):
        
        # Log parameters
        mlflow.log_param("training_data", training_data_path)
        mlflow.log_param("rasa_version", "3.6.0")
        mlflow.log_param("pipeline", "supervised_embeddings")
        
        # Train model
        logger.info("Starting Rasa training...")
        result = subprocess.run(
            ["rasa", "train", "nlu", "--data", training_data_path, "--out", "models"],
            capture_output=True,
            text=True
        )
        
        if result.returncode != 0:
            raise Exception(f"Rasa training failed: {result.stderr}")
        
        # Extract model path
        model_path = "models/nlu-latest.tar.gz"  # Placeholder
        
        # Log model artifact
        mlflow.log_artifact(model_path, "model")
        
        # Evaluate model
        metrics = evaluate_rasa_model(model_path)
        
        # Log metrics
        for metric_name, value in metrics.items():
            mlflow.log_metric(metric_name, value)
        
        # Register model
        model_uri = mlflow.get_artifact_uri("model")
        
        logger.info(f"Model trained successfully. URI: {model_uri}")
        
        return {
            'model_uri': model_uri,
            'metrics': metrics
        }

def evaluate_rasa_model(model_path: str) -> Dict[str, float]:
    """Evaluate Rasa model on test set"""
    # TODO: Implement actual evaluation
    # Placeholder metrics
    return {
        'intent_accuracy': 0.96,
        'entity_f1_score': 0.91,
        'response_time_p95_ms': 150
    }

@task
def compare_with_production(new_metrics: Dict[str, float]) -> Dict[str, Any]:
    """
    Confronta nuovo modello vs modello in produzione.
    
    Returns:
        Decision: deploy or skip + reasoning
    """
    # Load production model metrics from MLflow
    client = mlflow.tracking.MlflowClient()
    
    # Get latest production model
    prod_models = client.search_model_versions(
        "name='rasa-gisa-nlu' AND tags.stage='Production'"
    )
    
    if not prod_models:
        # Nessun modello in prod, deploy comunque
        return {
            'decision': 'DEPLOY',
            'reason': 'No production model exists',
            'improvement': None
        }
    
    prod_model = prod_models[0]
    prod_run = client.get_run(prod_model.run_id)
    prod_accuracy = prod_run.data.metrics.get('intent_accuracy', 0)
    
    # Calcola miglioramento
    new_accuracy = new_metrics['intent_accuracy']
    improvement = new_accuracy - prod_accuracy
    
    # Decision logic
    if improvement >= 0.02:  # +2% threshold
        decision = 'DEPLOY'
        reason = f'Significant improvement: +{improvement:.1%}'
    elif improvement < -0.01:  # -1% degradation
        decision = 'SKIP'
        reason = f'Performance degradation: {improvement:.1%}'
    else:
        decision = 'SKIP'
        reason = f'Marginal improvement: +{improvement:.1%} (< 2% threshold)'
    
    logger.info(f"Comparison result: {decision} - {reason}")
    
    return {
        'decision': decision,
        'reason': reason,
        'improvement': improvement,
        'prod_accuracy': prod_accuracy,
        'new_accuracy': new_accuracy
    }

@task
def deploy_model_to_production(model_uri: str, comparison_result: Dict[str, Any]):
    """
    Deploy modello se decision == DEPLOY.
    Include rollback mechanism se deployment fallisce.
    """
    if comparison_result['decision'] != 'DEPLOY':
        logger.info(f"Skipping deployment: {comparison_result['reason']}")
        return
    
    logger.info("🚀 Starting deployment to production...")
    
    try:
        # Backup current production model
        backup_model()
        
        # Stop Rasa container
        import subprocess
        subprocess.run(["docker", "stop", "rasa-server"], check=True)
        
        # Replace model files
        import shutil
        shutil.copy(
            model_uri.replace("file://", ""),
            "/opt/rasa/models/nlu-production.tar.gz"
        )
        
        # Start Rasa container
        subprocess.run(["docker", "start", "rasa-server"], check=True)
        
        # Verify deployment
        import time
        time.sleep(10)
        health_check = subprocess.run(
            ["curl", "http://localhost:5005/status"],
            capture_output=True
        )
        
        if health_check.returncode != 0:
            raise Exception("Health check failed after deployment")
        
        # Update MLflow model stage
        client = mlflow.tracking.MlflowClient()
        client.transition_model_version_stage(
            name="rasa-gisa-nlu",
            version=get_model_version(model_uri),
            stage="Production"
        )
        
        logger.info("✅ Deployment successful")
        
        # Send success notification
        send_slack_notification(
            f"🎉 GISA-AI model deployed successfully\n"
            f"Accuracy: {comparison_result['new_accuracy']:.1%} "
            f"(+{comparison_result['improvement']:.1%})"
        )
        
    except Exception as e:
        logger.error(f"❌ Deployment failed: {e}")
        
        # Rollback
        logger.info("Rolling back to previous model...")
        restore_backup_model()
        subprocess.run(["docker", "restart", "rasa-server"])
        
        # Send error notification
        send_slack_notification(
            f"⚠️ GISA-AI deployment failed, rolled back\n"
            f"Error: {str(e)}"
        )
        
        raise

def backup_model():
    """Backup production model"""
    import shutil
    shutil.copy(
        "/opt/rasa/models/nlu-production.tar.gz",
        f"/opt/rasa/models/backup/nlu-{datetime.now():%Y%m%d_%H%M}.tar.gz"
    )

def restore_backup_model():
    """Restore last backup"""
    import glob
    backups = sorted(glob.glob("/opt/rasa/models/backup/*.tar.gz"), reverse=True)
    if backups:
        shutil.copy(backups[0], "/opt/rasa/models/nlu-production.tar.gz")

def send_slack_notification(message: str):
    """Send notification to Slack"""
    # TODO: Implement Slack webhook
    logger.info(f"Slack notification: {message}")

@flow(name="GISA-AI MLOps Pipeline", log_prints=True)
def gisa_mlops_pipeline():
    """
    Pipeline completo end-to-end:
    Extract → Validate → Prepare → Retrain → Compare → Deploy → Monitor
    """
    logger.info("🚀 Starting GISA-AI MLOps Pipeline")
    
    # 1. Extract
    last_sync = get_last_sync_timestamp()
    new_data = extract_new_gisa_data(last_sync)
    
    if len(new_data) < 10:
        logger.info("Insufficient new data, skipping pipeline")
        return
    
    # 2. Validate
    validation_results = validate_data_quality(new_data)
    
    # 3. Prepare
    training_data_path = prepare_rasa_training_data(new_data)
    
    # 4. Retrain
    retrain_results = retrain_rasa_model(training_data_path)
    
    # 5. Compare
    comparison_result = compare_with_production(retrain_results['metrics'])
    
    # 6. Deploy (conditional)
    deploy_model_to_production(
        retrain_results['model_uri'],
        comparison_result
    )
    
    # 7. Monitor
    # Evidently dashboard aggiornato automaticamente
    
    logger.info("✅ GISA-AI MLOps Pipeline completed")
    
    return {
        'status': 'SUCCESS',
        'new_data_count': len(new_data),
        'validation': validation_results,
        'comparison': comparison_result
    }

def get_last_sync_timestamp() -> datetime:
    """Get timestamp of last successful sync"""
    # TODO: Leggere da state store (Redis o file)
    return datetime(2025, 12, 1)  # Placeholder

if __name__ == "__main__":
    # Deploy flow per scheduling
    gisa_mlops_pipeline.serve(
        name="gisa-nightly-retrain",
        cron="0 2 * * *",  # Every day at 2 AM
        tags=["gisa", "mlops", "production"]
    )
```

---

### A.3 Monitoring Dashboard Configuration

```yaml
# file: monitoring/grafana-dashboard.json
{
  "dashboard": {
    "title": "GISA-AI MLOps Monitoring",
    "panels": [
      {
        "title": "Model Performance",
        "targets": [
          {
            "expr": "rasa_intent_accuracy",
            "legendFormat": "Intent Accuracy"
          },
          {
            "expr": "rasa_entity_f1",
            "legendFormat": "Entity F1 Score"
          }
        ]
      },
      {
        "title": "Agent Latency (p95)",
        "targets": [
          {
            "expr": "langgraph_agent_latency_p95",
            "legendFormat": "{{agent_name}}"
          }
        ]
      },
      {
        "title": "Data Drift Detection",
        "targets": [
          {
            "expr": "evidently_drift_share",
            "legendFormat": "Drift %"
          }
        ]
      },
      {
        "title": "Pipeline Execution Status",
        "targets": [
          {
            "expr": "prefect_flow_run_status",
            "legendFormat": "{{flow_name}}"
          }
        ]
      }
    ]
  }
}
```

---

## Appendice B: Glossario Tecnico

- **Agentic AI:** Sistema AI autonomo capace di pianificare, eseguire azioni e raggiungere obiettivi
- **LangGraph:** Framework orchestrazione multi-agent basato su grafi
- **MLflow:** Piattaforma open-source per ML lifecycle management
- **Prefect:** Workflow orchestration engine per data pipelines
- **Evidently:** Tool per monitoring data/model drift in production
- **Data Drift:** Cambiamento distribuzione dati nel tempo
- **Model Decay:** Degradazione performance modello in produzione
- **Supervisor Agent:** Agente coordinatore in architettura multi-agent
- **On-Premise:** Deploy su infrastruttura locale (vs cloud)

---

**Fine Documento**

*Prepared by: AI/ML Architecture Team*  
*Date: December 2025*  
*Version: 1.0*
