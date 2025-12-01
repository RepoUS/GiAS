Agisci come un Senior Rasa Developer e conduci un audit completo di questo progetto. Non modificare ancora nessun file, ma leggi ed analizza la struttura per generarmi un report dettagliato.

Esegui le seguenti verifiche incrociate:

1. **Analisi Versione e Compatibilità:**
   - Controlla  l'intestazione dei file YAML per determinare la versione di Rasa utilizzata (es. 2.x vs 3.x).
   - Verifica se la pipeline in `config.yml` usa componenti deprecati.

2. **Coerenza del Dominio (Cross-check):**
   - Confronta `domain.yml` con `data/nlu.yml` e `data/stories.yml`.
   - Elenca gli **Intent** definiti nel NLU ma che mancano nel `domain.yml` o non sono mai usati nelle Stories (Intent orfani).
   - Elenca le **Actions** o **Utterances** presenti nelle Stories ma non definite nel `domain.yml`.

3. **Qualità dei Dati di Training:**
   - Controlla se ci sono intenti con pochissimi esempi (< 5) in `nlu.yml`.
   - Verifica se in `data/stories.yml` ci sono flussi che si interrompono bruscamente senza un'azione finale o un loop.

4. **Code Review delle Custom Actions:**
   - Scansiona la cartella `actions/` (specialmente `actions.py`).
   - Identifica Classi o Metodi che contengono solo `pass`, commenti come "TODO", "FIXME" o logica incompleta.
   - Segnala la presenza di eventuali credenziali o API Key hard-coded nel codice.

**Output richiesto:**
Genera un report in Markdown chiamato `AUDIT_REPORT_01dic25.md` nella root del progetto con queste sezioni:
- **Stato del Progetto:** (Versione rilevata e salute generale).
- **Blocking Issues:** Errori critici che impedirebbero un `rasa train` immediato.
- **Missing Implementation:** Lista delle funzionalità (azioni/storie) iniziate ma non finite.
- **Action Plan:** Una lista numerata di 5 step consigliati per portare il bot in uno stato funzionante.

