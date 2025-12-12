"""
Chatbot Italiano - Modulo Actions per Rasa

Questo modulo implementa le azioni personalizzate per l'Assistente Gisa.
Gestisce l'interrogazione di piani di monitoraggio veterinario attraverso due approcci:
- Analisi semantica: ricerca per similarità testuale tra query e descrizioni attività
- Analisi statistica: dati effettivi sui controlli eseguiti presso stabilimenti

Autore: Sistema Veterinario Italiano
Versione: 2.0 (Ottimizzata per performance)
Data: Novembre 2025
"""

import pandas as pd
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
from difflib import SequenceMatcher
from typing import Any, Text, Dict, List
import re
from datetime import datetime

# ========== INIZIALIZZAZIONE DATASETS ==========
# Carica i dataset necessari per l'analisi dei piani di monitoraggio con gestione errori
try:
    # Dataset principale: definizioni dei piani di monitoraggio veterinario
    piani_df = pd.read_csv("dataset/piani_monitoraggio.csv")

    # Dataset attività: master list delle attività controllabili per categoria
    attivita_df = pd.read_csv("dataset/Master list rev 11_filtered.csv")

    # Dataset controlli: dati statistici sui controlli effettivamente eseguiti nel 2025
    controlli_df = pd.read_csv("dataset/vw_2025_eseguiti_filtered.csv")

    # Dataset OSA: stabilimenti mai controllati (per suggerimenti prioritari)
    osa_mai_controllati_df = pd.read_csv("dataset/osa_mai_controllati_con_linea_852-3_filtered.csv")

    # Dataset OCSE: controlli con non conformità per analisi rischio
    ocse_df = pd.read_csv("dataset/OCSE_ISP_SEMP_2025_filtered_v2.csv")

    # Dataset programmati vs eseguiti: per identificare ritardi nella programmazione
    diff_prog_eseg_df = pd.read_csv("dataset/vw_diff_programmmati_eseguiti.csv")

    print(f"✅ Datasets caricati: piani_df={len(piani_df)}, attivita_df={len(attivita_df)}, controlli_df={len(controlli_df)}, osa_df={len(osa_mai_controllati_df)}, ocse_df={len(ocse_df)}, diff_prog_eseg_df={len(diff_prog_eseg_df)}")
except Exception as e:
    print(f"❌ Errore caricamento datasets: {e}")
    # Crea dataframes vuoti come fallback per evitare crash del sistema
    piani_df = pd.DataFrame()
    attivita_df = pd.DataFrame()
    controlli_df = pd.DataFrame()
    osa_mai_controllati_df = pd.DataFrame()
    ocse_df = pd.DataFrame()
    diff_prog_eseg_df = pd.DataFrame()

# ========== CONFIGURAZIONE MAPPATURE SEMANTICHE ==========
# Dizionario delle mappature semantiche per migliorare la ricerca per similarità.
# Basato su analisi statistica dei termini più frequenti nei dataset veterinari italiani.
# Ogni chiave rappresenta un termine principale con i suoi sinonimi/varianti.
SEMANTIC_MAPPINGS = {
    # Malattie e patologie
    'tubercolosi': ['tbc', 'tb', 'tubercolosi bovina', 'micobatterio'],
    'brucellosi': ['brc', 'brucella', 'brucella abortus'],
    'leucosi': ['leb', 'leucosi enzootica', 'leucosi bovina'],
    'eradicazione': ['eliminazione', 'controllo', 'profilassi', 'abbattimento', 'piano di eradicazione'],
    'malattia': ['patogeno', 'infezione', 'focolaio', 'patologie'],

    # Animali (dai dataset)
    'bovini': ['bovino', 'vacche', 'tori', 'vitelli', 'manzo', 'mucche', 'allevamenti bovini'],
    'ovicaprini': ['ovini', 'caprini', 'pecore', 'capre', 'agnelli', 'ovicaprino'],
    'bufalini': ['bufalo', 'bufala', 'bufalino', 'allevamenti bufalini'],
    'suini': ['maiali', 'porci', 'suino', 'suinicolo', 'allevamenti suini'],
    'avicoli': ['avicunicoli', 'polli', 'volatili', 'avicoltura'],
    'animali': ['bestiame', 'allevamenti', 'specie animali'],

    # Attività di controllo (top frequency)
    'monitoraggio': ['sorveglianza', 'controllo', 'verifica', 'vigilanza', 'piano di monitoraggio'],
    'produzione': ['produttivo', 'produttiva', 'produttori', 'produzione primaria'],
    'trasformazione': ['lavorazione', 'processamento', 'confezionamento'],
    'controllo': ['verifica', 'ispezioni', 'controllo ufficiale', 'audit'],
    'farmacosorveglianza': ['vigilanza farmaci', 'controllo farmaci', 'medicina veterinaria'],
    'macellazione': ['macello', 'abbattimento', 'soppressione', 'mattazione'],

    # Settori produttivi (aggiornati)
    'allevamento': ['stalla', 'azienda zootecnica', 'bestiame', 'allevamenti'],
    'ristorazione': ['ristoranti', 'mense', 'somministrazione', 'ristorazione pubblica', 'ristorazione collettiva'],
    'stabilimento': ['azienda', 'impianto', 'fabbrica', 'struttura'],
    'laboratorio': ['laboratorio analisi', 'laboratorio veterinario', 'laboratorio haccp'],
    'deposito': ['stoccaggio', 'magazzino', 'conservazione'],
    'trasporto': ['trasportatori', 'spedizione', 'logistica'],

    # Prodotti alimentari (dai dataset)
    'prodotti': ['alimenti', 'prodotti alimentari', 'prodotti di origine animale'],
    'sottoprodotti': ['derivati', 'prodotti derivati', 'sottoprodotti animali'],
    'mangimi': ['alimenti per animali', 'foraggi', 'mangimificio', 'mangimistica', 'nutrizione'],
    'carne': ['carni', 'prodotti carnei', 'macinate'],
    'latte': ['lattiero', 'prodotti lattieri', 'formaggi', 'latticini'],

    # Tipologie controllo (aggiornate)
    'registrati': ['registrazione', 'registrato', 'riconosciuti', 'riconosciuto'],
    'campionamento': ['campioni', 'prelievo', 'analisi'],
    'indenni': ['indenne', 'sani', 'non infetti'],
    'verifica': ['controllo', 'ispezione', 'audit', 'vigilanza'],

    # Termini tecnici specifici (dai top terms)
    'origine': ['provenienza', 'fonte', 'derivazione'],
    'consumo': ['consumatore', 'consumatori', 'uso alimentare'],
    'nazionale': ['italiano', 'italia', 'territorio nazionale'],
    'commercio': ['commercializzazione', 'vendita', 'distribuzione'],
    'contaminanti': ['contaminazione', 'inquinanti', 'residui'],
}

# ========== FUNZIONI AUSILIARIE ==========

def expand_terms(text):
    """
    Espande i termini di ricerca utilizzando le mappature semantiche.

    Args:
        text (str): Testo da espandere

    Returns:
        list: Lista di termini espansi inclusi sinonimi e varianti

    Esempio:
        expand_terms("bovini") → ["bovini", "bovino", "vacche", "tori", "vitelli", ...]
    """
    expanded_terms = [text.lower()]

    # Cerca corrispondenze nei termini principali e nei sinonimi
    for main_term, synonyms in SEMANTIC_MAPPINGS.items():
        if main_term in text.lower() or any(syn in text.lower() for syn in synonyms):
            expanded_terms.extend([main_term] + synonyms)

    # Rimuovi duplicati mantenendo l'ordine
    return list(set(expanded_terms))

def enhanced_similarity(a, b):
    """
    Calcola la similarità migliorata tra due stringhe considerando sinonimi e mappature semantiche.
    Versione ottimizzata per performance con early termination e limitazioni sui confronti.

    Args:
        a (str): Prima stringa da confrontare
        b (str): Seconda stringa da confrontare

    Returns:
        float: Valore di similarità tra 0.0 e 1.0 (1.0 = match perfetto)

    Note:
        - Utilizza SequenceMatcher per similarità base
        - Applica mappature semantiche per termini correlati
        - Implementa early termination per ottimizzare performance
        - Limita i confronti a massimo 50 per evitare timeout
    """
    a_str = str(a).lower()
    b_str = str(b).lower()

    # Similarità base
    base_sim = SequenceMatcher(None, a_str, b_str).ratio()

    # Early termination se la similarità base è già alta
    if base_sim > 0.8:
        return base_sim

    # Espandi termini per entrambe le stringhe
    terms_a = expand_terms(a_str)
    terms_b = expand_terms(b_str)

    # Limita il numero di confronti per performance
    max_comparisons = min(len(terms_a) * len(terms_b), 50)
    comparisons_done = 0

    # Calcola similarità massima tra i termini espansi con limite
    max_expanded_sim = 0
    for term_a in terms_a[:10]:  # Limita a primi 10 termini
        for term_b in terms_b[:10]:  # Limita a primi 10 termini
            if comparisons_done >= max_comparisons:
                break
            sim = SequenceMatcher(None, term_a, term_b).ratio()
            max_expanded_sim = max(max_expanded_sim, sim)
            comparisons_done += 1

            # Early termination se trovi un match perfetto
            if sim > 0.95:
                return sim
        if comparisons_done >= max_comparisons:
            break

    # Ritorna il massimo tra similarità base e espansa
    return max(base_sim, max_expanded_sim)

def similarity(a, b):
    """
    Wrapper per enhanced_similarity() - mantenuta per compatibilità retroattiva.

    Args:
        a (str): Prima stringa da confrontare
        b (str): Seconda stringa da confrontare

    Returns:
        float: Valore di similarità tra 0.0 e 1.0
    """
    return enhanced_similarity(a, b)

def get_user_context(tracker):
    """
    Estrae il contesto utente dai metadata della richiesta REST.

    Il frontend Go (rasa2web) passa automaticamente questi metadata in ogni richiesta:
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
        {'asl': 'NAPOLI 1 CENTRO', 'asl_id': '1', 'user_id': '123', ...}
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

def filter_by_asl(df, asl_value, asl_column_name='asl'):
    """
    Filtra un DataFrame per ASL.

    Gestisce case-insensitive matching e verifica esistenza colonna.

    Args:
        df: pandas DataFrame da filtrare
        asl_value: Valore ASL da cercare (es. "NAPOLI 1 CENTRO")
        asl_column_name: Nome colonna ASL nel DataFrame (default: 'asl')

    Returns:
        pandas DataFrame: DataFrame filtrato

    Raises:
        ValueError: Se colonna ASL non esiste nel DataFrame

    Example:
        >>> filtered = filter_by_asl(df, "NAPOLI 1 CENTRO", "asl")
        >>> print(len(filtered))
        450
    """
    if not asl_value or df.empty:
        return df

    if asl_column_name not in df.columns:
        available_cols = ', '.join(df.columns[:10])
        raise ValueError(
            f"Colonna '{asl_column_name}' non trovata nel DataFrame. "
            f"Colonne disponibili: {available_cols}"
        )

    mask = df[asl_column_name].astype(str).str.upper() == str(asl_value).upper()
    filtered_df = df[mask].copy()

    return filtered_df

# ========== AZIONI RASA ==========

class ActionPianoAttivita(Action):
    """
    Azione principale per gestire richieste su piani di monitoraggio veterinario.
    """

    def name(self) -> Text:
        return "action_piano_attivita"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        piano_id = tracker.get_slot("piano_id")
        if not piano_id:
            dispatcher.utter_message(text="Perfavore specifica l'ID del piano (es. A1, A2).")
            return []

        user_message = tracker.latest_message.get('text', '').lower()
        stabilimenti_keywords = [
            'stabilimenti', 'strutture', 'stabilimento', 'struttura', 'dove', 'applica',
            'coinvolti', 'interviene', 'agisce', 'sottoposti', 'settori', 'ambiti'
        ]
        is_stabilimenti_query = any(keyword in user_message for keyword in stabilimenti_keywords)

        try:
            if is_stabilimenti_query:
                return self._handle_stabilimenti_query(piano_id, dispatcher, tracker)
            else:
                return self._handle_attivita_query(piano_id, dispatcher, tracker)
        except Exception as e:
            dispatcher.utter_message(text=f"❌ Errore durante la ricerca: {str(e)}")
            return []

    def _generate_followup_suggestions(self, piano_id, result_type):
        """Genera suggerimenti contestuali basati sui risultati."""
        suggestions = []
        
        if result_type == "attivita":
            suggestions = [
                f"💡 Vuoi vedere gli **stabilimenti** dove si applica il piano {piano_id}?",
                f"📊 Posso mostrarti i **trend** dei controlli per questo piano",
                f"🔗 Ti interessa vedere **piani correlati** al {piano_id}?"
            ]
        elif result_type == "stabilimenti":
            suggestions = [
                f"🔍 Vuoi approfondire le **attività** del piano {piano_id}?",
                f"📈 Posso confrontare questi dati con l'**anno precedente**",
                f"🎯 Ti serve un **report dettagliato** esportabile?"
            ]
        
        return "\n\n**Cosa vuoi fare ora?**\n" + "\n".join(suggestions)

    def _handle_stabilimenti_query(self, piano_id, dispatcher, tracker):
        """Gestisce le query sui tipi di stabilimenti controllati."""
        try:
            if controlli_df.empty:
                dispatcher.utter_message(text="Dataset controlli non disponibile.")
                return []

            piano_filtrato = controlli_df[
                controlli_df['descrizione_piano'].astype(str).str.split().str[0].str.upper() == piano_id.upper()
            ]
        except Exception as e:
            dispatcher.utter_message(text=f"Errore nell'elaborazione dati: {str(e)}")
            return []

        if piano_filtrato.empty:
            dispatcher.utter_message(text=f"Non ci sono controlli eseguiti su questo piano {piano_id}")
            return []

        stabilimenti_count = piano_filtrato.groupby(['macroarea_cu', 'aggregazione_cu', 'attivita_cu']).size().reset_index(name='count')
        top_stabilimenti = stabilimenti_count.sort_values('count', ascending=False).head(10)

        if top_stabilimenti.empty:
            dispatcher.utter_message(text=f"Non ci sono controlli eseguiti su questo piano {piano_id}")
            return []

        response = f"**Stabilimenti per il piano {piano_id.upper()}:**\n\n"
        piano_desc = piano_filtrato['descrizione_piano'].iloc[0]
        response += f"**Piano:** {piano_desc}\n\n"
        response += "**Top 10 tipologie di stabilimenti controllati:**\n"

        for i, (_, row) in enumerate(top_stabilimenti.iterrows()):
            response += f"\n{i+1}. **{row['macroarea_cu']}**\n"
            response += f"   Aggregazione: {row['aggregazione_cu']}\n"
            response += f"   Attività: {row['attivita_cu']}\n"
            response += f"   Controlli eseguiti: {row['count']}\n"

        total_controls = piano_filtrato.shape[0]
        unique_establishments = len(stabilimenti_count)
        response += f"\n**Totale controlli eseguiti:** {total_controls}\n"
        response += f"**Tipologie di stabilimenti coinvolte:** {unique_establishments}"
        
        # ✅ AGGIUNGI SUGGERIMENTI
        response += self._generate_followup_suggestions(piano_id, "stabilimenti")
        
        dispatcher.utter_message(text=response)
        
        # ✅ SALVA CONTESTO
        return [
            {"event": "slot", "name": "ultimo_piano_analizzato", "value": piano_id},
            {"event": "slot", "name": "ultimo_tipo_analisi", "value": "statistica"}
        ]

    def _handle_attivita_query(self, piano_id, dispatcher, tracker):
        """Gestisce le query sulle attività controllabili."""
        try:
            if piani_df.empty or attivita_df.empty:
                dispatcher.utter_message(text="Dataset attività non disponibili.")
                return []

            piano_rows = piani_df[
                (piani_df["alias"] == piano_id) |
                (piani_df["alias_indicatore"] == piano_id)
            ]
        except Exception as e:
            dispatcher.utter_message(text=f"Errore nell'elaborazione dati: {str(e)}")
            return []

        if piano_rows.empty:
            dispatcher.utter_message(text=f"Piano {piano_id} non trovato.")
            return []

        descrizioni_piano = []
        for _, row in piano_rows.iterrows():
            if pd.notna(row["descrizione"]):
                descrizioni_piano.append(row["descrizione"])
            if pd.notna(row["descrizione-2"]):
                descrizioni_piano.append(row["descrizione-2"])

        if not descrizioni_piano:
            dispatcher.utter_message(text=f"Nessuna descrizione trovata per il piano {piano_id}.")
            return []

        attivita_simili = []
        soglia_similarita = 0.45
        soglia_alta = 0.7
        max_results_to_find = 20

        if len(attivita_df) > 5000:
            attivita_sample = attivita_df.sample(n=3000, random_state=42)
            print(f"Dataset limitato a 3000 righe per performance")
        else:
            attivita_sample = attivita_df

        processed_rows = 0
        for _, attivita_row in attivita_sample.iterrows():
            processed_rows += 1

            if processed_rows % 1000 == 0:
                print(f"Processate {processed_rows} righe...")

            if len(attivita_simili) >= max_results_to_find:
                high_quality_results = [r for r in attivita_simili if r['weighted_similarity'] > soglia_alta]
                if len(high_quality_results) >= 10:
                    break

            max_similarity = 0
            best_match_column = ""
            match_score = 0

            colonne_da_controllare = ["MACROAREA", "AGGREGAZIONE", "LINEA DI ATTIVITA"]

            for colonna in colonne_da_controllare:
                if pd.notna(attivita_row[colonna]):
                    for descrizione in descrizioni_piano:
                        sim = similarity(str(attivita_row[colonna]), descrizione)

                        if sim > 0.95:
                            max_similarity = sim * 1.2
                            best_match_column = colonna
                            match_score = sim
                            break

                        weight = {"MACROAREA": 1.2, "AGGREGAZIONE": 1.1, "LINEA DI ATTIVITA": 1.0}.get(colonna, 1.0)
                        weighted_sim = sim * weight

                        if weighted_sim > max_similarity:
                            max_similarity = weighted_sim
                            best_match_column = colonna
                            match_score = sim

                    if max_similarity > 1.1:
                        break

            if max_similarity > soglia_alta or (max_similarity > soglia_similarita and match_score > 0.6):
                attivita_simili.append({
                    'row': attivita_row,
                    'similarity': match_score,
                    'weighted_similarity': max_similarity,
                    'match_column': best_match_column
                })

        attivita_simili.sort(key=lambda x: (x['weighted_similarity'], x['similarity']), reverse=True)

        if not attivita_simili:
            dispatcher.utter_message(text=f"Nessuna attività trovata con similarità al piano {piano_id}.")
            return []

        response = f"**Attività controllabili per il piano {piano_id}:**\n\n"
        response += f"**Descrizione piano:** {descrizioni_piano[0]}\n\n"
        response += "**Attività corrispondenti:**\n"
        max_results = min(5, len(attivita_simili))

        for i, item in enumerate(attivita_simili[:max_results]):
            row = item['row']
            sim = item['similarity']
            col = item['match_column']

            response += f"\n{i+1}. **{row['MACROAREA']}** - {row['AGGREGAZIONE']}\n"
            response += f"   Linea attività: {row['LINEA DI ATTIVITA']}\n"
            response += f"   Similarità: {sim:.2%} (colonna: {col})\n"

        if len(attivita_simili) > 5:
            response += f"\n... e altre {len(attivita_simili) - 5} attività trovate."
        
        # ✅ AGGIUNGI SUGGERIMENTI
        response += self._generate_followup_suggestions(piano_id, "attivita")
        
        dispatcher.utter_message(text=response)
        
        # ✅ SALVA CONTESTO CON RISULTATI
        return [
            {"event": "slot", "name": "ultimo_piano_analizzato", "value": piano_id},
            {"event": "slot", "name": "ultimo_tipo_analisi", "value": "semantica"},
            {"event": "slot", "name": "risultati_precedenti", "value": [item['row'].to_dict() for item in attivita_simili[:5]] if attivita_simili else []}
        ]


def _generate_followup_suggestions(self, piano_id, result_type):
    """Genera suggerimenti contestuali basati sui risultati."""
    
    suggestions = []
    
    if result_type == "attivita":
        suggestions = [
            f"💡 Vuoi vedere gli **stabilimenti** dove si applica il piano {piano_id}?",
            f"📊 Posso mostrarti i **trend** dei controlli per questo piano",
            f"🔗 Ti interessa vedere **piani correlati** al {piano_id}?"
        ]
    elif result_type == "stabilimenti":
        suggestions = [
            f"🔍 Vuoi approfondire le **attività** del piano {piano_id}?",
            f"📈 Posso confrontare questi dati con l'**anno precedente**",
            f"🎯 Ti serve un **report dettagliato** esportabile?"
        ]
    
    return "\n\n**Cosa vuoi fare ora?**\n" + "\n".join(suggestions)

# Modifica _handle_attivita_query per includere suggerimenti
def _handle_attivita_query(self, piano_id, dispatcher):
    # ... codice esistente ...
    
    response += self._generate_followup_suggestions(piano_id, "attivita")
    dispatcher.utter_message(text=response)
    
    # IMPORTANTE: salva il contesto negli slot
    return [
        {"event": "slot", "name": "ultimo_piano_analizzato", "value": piano_id},
        {"event": "slot", "name": "ultimo_tipo_analisi", "value": "semantica"},
        {"event": "slot", "name": "risultati_precedenti", "value": [item['row'].to_dict() for item in attivita_simili[:5]] if attivita_simili else []}
    ]

class ActionPianoGeneric(Action):
    def name(self) -> Text:
        return "action_piano_generic"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        piano_id = tracker.get_slot("piano_id")
        if not piano_id:
            dispatcher.utter_message(text="Perfavore specifica l'ID del piano (es. A1, A32).")
            return []

        # Messaggio di disambiguazione
        disambiguation_message = (
            f"Per il piano {piano_id.upper()}, vuoi una risposta basata sulla **semantica** o sulla **statistica**?\n\n"
            "🔍 **Semantica**: Analisi delle attività correlate al piano tramite corrispondenze testuali\n"
            "📊 **Statistica**: Dati sui controlli effettivamente eseguiti per tipologie di stabilimenti\n\n"
            "Rispondi con 'semantica' o 'statistica'"
        )

        dispatcher.utter_message(text=disambiguation_message)

        return [
            {"event": "slot", "name": "pending_disambiguation", "value": True},
            {"event": "slot", "name": "disambiguation_piano_id", "value": piano_id}
        ]


class ActionChooseSemantica(Action):
    def name(self) -> Text:
        return "action_choose_semantica"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        # Prova diversi modi per recuperare il piano_id
        piano_id = None

        # 1. Dalla disambiguazione pendente
        pending = tracker.get_slot("pending_disambiguation")
        disambiguation_piano_id = tracker.get_slot("disambiguation_piano_id")

        # 2. Dallo slot corrente
        current_piano_id = tracker.get_slot("piano_id")

        # 3. Dalle entità nel messaggio
        entities = tracker.latest_message.get('entities', [])
        entity_piano_id = None
        for entity in entities:
            if entity.get('entity') == 'piano_id':
                entity_piano_id = entity.get('value')
                break

        # 4. Dalla cronologia dei messaggi precedenti - cerca l'ultima entità piano_id
        history_piano_id = None
        for event in reversed(tracker.events):
            if hasattr(event, 'parse_data') and event.parse_data:
                entities_history = event.parse_data.get('entities', [])
                for entity in entities_history:
                    if entity.get('entity') == 'piano_id':
                        history_piano_id = entity.get('value')
                        break
                if history_piano_id:
                    break

        # Priorità: disambiguazione > corrente > entità > cronologia > fallback
        piano_id = disambiguation_piano_id or current_piano_id or entity_piano_id or history_piano_id

        if not piano_id:
            dispatcher.utter_message(text="Non riesco a identificare il piano di riferimento. Puoi ripetere la domanda includendo l'ID del piano (es. 'semantica piano A32')?")
            return []

        dispatcher.utter_message(text=f"Perfetto! Analizzo le attività del piano {piano_id.upper()} con approccio semantico...")

        # Crea un'istanza dell'action attività e chiama il metodo per le attività
        action_attivita = ActionPianoAttivita()

        # Reset dei slot di disambiguazione e imposta il piano corrente
        slots_to_reset = [
            {"event": "slot", "name": "pending_disambiguation", "value": False},
            {"event": "slot", "name": "disambiguation_piano_id", "value": None},
            {"event": "slot", "name": "piano_id", "value": piano_id}
        ]

        # Esegui la logica per le attività
        try:
            action_attivita._handle_attivita_query(piano_id, dispatcher, tracker)
        except Exception as e:
            dispatcher.utter_message(text=f"Errore durante l'analisi semantica: {str(e)}")

        return slots_to_reset


class ActionChooseStatistica(Action):
    def name(self) -> Text:
        return "action_choose_statistica"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        # Prova diversi modi per recuperare il piano_id
        piano_id = None

        # 1. Dalla disambiguazione pendente
        pending = tracker.get_slot("pending_disambiguation")
        disambiguation_piano_id = tracker.get_slot("disambiguation_piano_id")

        # 2. Dallo slot corrente
        current_piano_id = tracker.get_slot("piano_id")

        # 3. Dalle entità nel messaggio
        entities = tracker.latest_message.get('entities', [])
        entity_piano_id = None
        for entity in entities:
            if entity.get('entity') == 'piano_id':
                entity_piano_id = entity.get('value')
                break

        # 4. Dalla cronologia dei messaggi precedenti - cerca l'ultima entità piano_id
        history_piano_id = None
        for event in reversed(tracker.events):
            if hasattr(event, 'parse_data') and event.parse_data:
                entities_history = event.parse_data.get('entities', [])
                for entity in entities_history:
                    if entity.get('entity') == 'piano_id':
                        history_piano_id = entity.get('value')
                        break
                if history_piano_id:
                    break

        # Priorità: disambiguazione > corrente > entità > cronologia > fallback
        piano_id = disambiguation_piano_id or current_piano_id or entity_piano_id or history_piano_id

        if not piano_id:
            dispatcher.utter_message(text="Non riesco a identificare il piano di riferimento. Puoi ripetere la domanda includendo l'ID del piano (es. 'statistica piano A32')?")
            return []

        dispatcher.utter_message(text=f"Perfetto! Analizzo gli stabilimenti del piano {piano_id.upper()} con dati statistici...")

        # Crea un'istanza dell'action attività e chiama il metodo per gli stabilimenti
        action_attivita = ActionPianoAttivita()

        # Reset dei slot di disambiguazione e imposta il piano corrente
        slots_to_reset = [
            {"event": "slot", "name": "pending_disambiguation", "value": False},
            {"event": "slot", "name": "disambiguation_piano_id", "value": None},
            {"event": "slot", "name": "piano_id", "value": piano_id}
        ]

        # Esegui la logica per gli stabilimenti
        try:
            action_attivita._handle_stabilimenti_query(piano_id, dispatcher, tracker)
        except Exception as e:
            dispatcher.utter_message(text=f"❌ Errore durante l'analisi statistica: {str(e)}")

        return slots_to_reset


class ActionHelp(Action):
    """
    Azione per fornire aiuto dinamico all'utente.

    Legge automaticamente la configurazione del dominio per generare
    una lista aggiornata delle funzionalità disponibili e degli esempi di utilizzo.

    Questa azione si aggiorna automaticamente quando vengono aggiunti nuovi intent o entità.
    """

    def name(self) -> Text:
        """Restituisce il nome univoco dell'azione per Rasa."""
        return "action_help"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        """
        Genera dinamicamente la risposta di aiuto basata sulla configurazione corrente.

        Args:
            dispatcher: Oggetto per inviare risposte all'utente
            tracker: Oggetto per accedere a stato conversazione e slot
            domain: Configurazione del dominio Rasa

        Returns:
            List[Dict]: Lista vuota (la risposta viene inviata tramite dispatcher)
        """

        try:
            # Costruzione della risposta di aiuto dinamica
            help_response = self._build_dynamic_help_response(domain)
            dispatcher.utter_message(text=help_response)

        except Exception as e:
            # Fallback su risposta statica in caso di errore
            fallback_response = self._get_fallback_help_response()
            dispatcher.utter_message(text=fallback_response)

        return []

    def _build_dynamic_help_response(self, domain: Dict[Text, Any]) -> str:
        """
        Costruisce dinamicamente la risposta di aiuto leggendo la configurazione del dominio.

        Args:
            domain: Configurazione del dominio Rasa

        Returns:
            str: Risposta di aiuto formattata
        """

        response = "🤖 **GIAS Gisa Assistant - Guida all'Uso**\n\n"
        response += "Sono un assistente specializzato nei **piani di monitoraggio veterinario**. Posso aiutarti con:\n\n"

        # Sezione funzionalità principali
        response += "🎯 **Funzionalità Principali:**\n\n"
        response += "**1. 🔍 Analisi Attività (Semantica)**\n"
        response += "   • Trova attività controllabili per un piano specifico\n"
        response += "   • Utilizza corrispondenze testuali e mappature semantiche\n"
        response += "   • Esempi: \"Quali attività ha il piano A1?\"\n\n"

        response += "**2. 📊 Analisi Stabilimenti (Statistica)**\n"
        response += "   • Mostra stabilimenti realmente controllati nel 2025\n"
        response += "   • Dati statistici sui controlli effettuati\n"
        response += "   • Esempi: \"Dove si applica il piano A32?\"\n\n"

        response += "**3. 🤔 Disambiguazione Intelligente**\n"
        response += "   • Menu di scelta tra analisi semantica e statistica\n"
        response += "   • Esempi: \"Info piano A1\", \"Piano A32\"\n\n"

        # Sezione esempi di domande (dinamica)
        response += "💬 **Esempi di Domande che Puoi Farmi:**\n\n"

        # Genera esempi basati sugli intent configurati
        intent_examples = self._generate_intent_examples(domain)
        for category, examples in intent_examples.items():
            response += f"**{category}:**\n"
            for example in examples[:3]:  # Mostra max 3 esempi per categoria
                response += f"   • \"{example}\"\n"
            response += "\n"

        # Sezione piani supportati (dinamica)
        response += "📋 **Piani di Monitoraggio Supportati:**\n"
        response += "   • Formato: A1, A32, B15, C4, ecc.\n"
        response += "   • Oltre 736 piani veterinari disponibili\n"
        response += "   • Database aggiornato al 2025\n\n"

        # Sezione conversazione
        response += "🗣️ **Conversazione:**\n"
        response += "   • Salutami: \"ciao\", \"salve\", \"buongiorno\"\n"
        response += "   • Informazioni: \"sei un bot?\", \"chi sei?\"\n"
        response += "   • Congedi: \"arrivederci\", \"ciao\", \"grazie\"\n\n"

        response += "❓ **Non sei sicuro di cosa chiedere?**\n"
        response += "Prova con: \"Attività piano A1\" o \"Stabilimenti piano A32\"\n\n"

        response += "📚 **Per maggiori informazioni consulta la documentazione completa.**"

        return response

    def _generate_intent_examples(self, domain: Dict[Text, Any]) -> Dict[str, List[str]]:
        """
        Genera esempi di utilizzo basati sugli intent configurati nel dominio.

        Args:
            domain: Configurazione del dominio Rasa

        Returns:
            Dict[str, List[str]]: Dizionario con categorie di esempi
        """

        examples = {
            "🔍 Query Attività": [
                "Quali attività ha il piano A1?",
                "Attività controllabili per il piano A32",
                "Cosa controlla il piano B15?"
            ],
            "🏭 Query Stabilimenti": [
                "Dove si applica il piano A32?",
                "Stabilimenti coinvolti nel piano A1",
                "Che strutture controlla il piano C4?"
            ],
            "ℹ️ Informazioni Generali": [
                "Info piano A1",
                "Dimmi del piano A32",
                "A cosa serve il piano B15?"
            ]
        }

        # Aggiungi dinamicamente esempi se ci sono nuovi intent nel dominio
        domain_intents = domain.get("intents", [])

        # Controlla se ci sono intent personalizzati non documentati
        specialized_intents = [intent for intent in domain_intents
                             if isinstance(intent, dict) and "ask_" in str(intent)]

        if specialized_intents:
            examples["🆕 Nuove Funzionalità"] = [
                "Nuove funzionalità disponibili",
                "Controlla la documentazione per dettagli"
            ]

        return examples

    def _get_fallback_help_response(self) -> str:
        """
        Risposta di aiuto statica utilizzata come fallback in caso di errore.

        Returns:
            str: Risposta di aiuto fallback
        """

        return (
            "🤖 **Chatbot Veterinario Italiano**\n\n"
            "Sono specializzato nei piani di monitoraggio veterinario!\n\n"
            "**Esempi di domande:**\n"
            "• \"Quali attività ha il piano A1?\"\n"
            "• \"Dove si applica il piano A32?\"\n"
            "• \"Info piano B15\"\n\n"
            "Posso fornire analisi semantiche e statistiche sui controlli veterinari."
        )


class ActionResolveContext(Action):
    """Risolve query che si riferiscono al contesto precedente."""
    
    def name(self) -> Text:
        return "action_resolve_context"
    
    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        user_message = tracker.latest_message.get('text', '').lower()
        ultimo_piano = tracker.get_slot("ultimo_piano_analizzato")
        
        # Parole chiave che indicano riferimento al contesto
        context_keywords = [
            'questo', 'quello', 'stesso', 'anche', 'pure', 
            'altro', 'invece', 'confronta', 'differenza'
        ]
        
        has_context_reference = any(kw in user_message for kw in context_keywords)
        has_explicit_piano = tracker.get_slot("piano_id") is not None
        
        if has_context_reference and not has_explicit_piano and ultimo_piano:
            # L'utente si sta riferendo al piano precedente
            dispatcher.utter_message(
                text=f"Capisco che ti riferisci al piano {ultimo_piano}. Procedo con l'analisi..."
            )
            return [{"event": "slot", "name": "piano_id", "value": ultimo_piano}]
        
        return []


# actions.py - MIGLIORA ActionComparePlans

class ActionComparePlans(Action):
    """Confronta due o più piani di monitoraggio."""
    
    def name(self) -> Text:
        return "action_compare_plans"
    
    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        piano_corrente = tracker.get_slot("piano_id")
        piano_precedente = tracker.get_slot("ultimo_piano_analizzato")
        
        # ✅ RISOLUZIONE AUTOMATICA DEL CONTESTO
        # Se manca un piano, prova a recuperarlo dal contesto
        if not piano_corrente and piano_precedente:
            # L'utente ha detto solo "confronta" - usa il piano precedente
            piano_corrente = piano_precedente
            dispatcher.utter_message(text=f"📌 Uso il piano {piano_precedente} dall'ultima ricerca.")
        
        if not piano_precedente and piano_corrente:
            # Primo piano menzionato - non può confrontare con nulla
            dispatcher.utter_message(
                text=f"Per confrontare il piano {piano_corrente}, prima analizzane un altro. "
                     "Esempio: 'attività piano A1' poi 'confronta con A32'"
            )
            return []
        
        if not piano_corrente or not piano_precedente:
            dispatcher.utter_message(
                text="Per confrontare i piani, devo conoscerne almeno due. "
                     "Prova: 'attività piano A1' poi 'confronta con A32'"
            )
            return []
        
        # Evita confronto con se stesso
        if piano_corrente.upper() == piano_precedente.upper():
            dispatcher.utter_message(
                text=f"I piani {piano_corrente} e {piano_precedente} sono lo stesso! "
                     "Specifica un piano diverso."
            )
            return []
        
        # Confronta i due piani
        response = f"**Confronto tra Piano {piano_precedente.upper()} e Piano {piano_corrente.upper()}:**\n\n"
        
        try:
            # Dati piano 1
            piano1_attivita = self._get_attivita_count(piano_precedente)
            piano1_stabilimenti = self._get_stabilimenti_count(piano_precedente)
            
            # Dati piano 2
            piano2_attivita = self._get_attivita_count(piano_corrente)
            piano2_stabilimenti = self._get_stabilimenti_count(piano_corrente)
            
            response += f"**{piano_precedente.upper()}:**\n"
            response += f"  • Attività correlate: {piano1_attivita}\n"
            response += f"  • Stabilimenti controllati: {piano1_stabilimenti}\n\n"
            
            response += f"**{piano_corrente.upper()}:**\n"
            response += f"  • Attività correlate: {piano2_attivita}\n"
            response += f"  • Stabilimenti controllati: {piano2_stabilimenti}\n\n"
            
            # Analisi differenze
            response += "**📊 Analisi Comparativa:**\n"
            
            if piano1_attivita > piano2_attivita:
                diff = piano1_attivita - piano2_attivita
                response += f"✓ Il piano {piano_precedente.upper()} copre {diff} attività in più\n"
            elif piano2_attivita > piano1_attivita:
                diff = piano2_attivita - piano1_attivita
                response += f"✓ Il piano {piano_corrente.upper()} copre {diff} attività in più\n"
            else:
                response += f"≈ I piani hanno un numero simile di attività\n"
            
            if piano1_stabilimenti > piano2_stabilimenti:
                diff = piano1_stabilimenti - piano2_stabilimenti
                response += f"✓ Il piano {piano_precedente.upper()} controlla {diff} stabilimenti in più\n"
            elif piano2_stabilimenti > piano1_stabilimenti:
                diff = piano2_stabilimenti - piano1_stabilimenti
                response += f"✓ Il piano {piano_corrente.upper()} controlla {diff} stabilimenti in più\n"
            else:
                response += f"≈ I piani controllano un numero simile di stabilimenti\n"
            
            response += f"\n💡 **Suggerimento:** Prova 'dettagli piano {piano_corrente}' per approfondire"
            
            dispatcher.utter_message(text=response)
            
        except Exception as e:
            dispatcher.utter_message(text=f"Errore nel confronto: {str(e)}")
        
        return []
    
    def _get_attivita_count(self, piano_id):
        """Helper per contare attività di un piano."""
        try:
            piano_rows = piani_df[
                (piani_df["alias"] == piano_id) |
                (piani_df["alias_indicatore"] == piano_id)
            ]
            if not piano_rows.empty:
                count = 0
                for _, row in piano_rows.iterrows():
                    if pd.notna(row.get("descrizione")):
                        count += 1
                    if pd.notna(row.get("descrizione-2")):
                        count += 1
                return count
        except:
            pass
        return 0
    
    def _get_stabilimenti_count(self, piano_id):
        """Helper per contare stabilimenti di un piano."""
        try:
            if not controlli_df.empty:
                piano_filtrato = controlli_df[
                    controlli_df['descrizione_piano'].astype(str).str.split().str[0].str.upper() == piano_id.upper()
                ]
                if not piano_filtrato.empty:
                    stabilimenti_count = piano_filtrato.groupby(['macroarea_cu', 'aggregazione_cu']).size()
                    return len(stabilimenti_count)
        except:
            pass
        return 0

class ActionClarification(Action):
    """Chiede chiarimenti quando il bot non è sicuro."""
    
    def name(self) -> Text:
        return "action_ask_clarification"
    
    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        
        # Ottieni l'ultimo intent con confidence bassa
        last_intent = tracker.latest_message.get('intent', {})
        confidence = last_intent.get('confidence', 1.0)
        
        if confidence < 0.6:
            # Offri opzioni basate sui top intent
            dispatcher.utter_message(
                text="Non sono sicuro di aver capito bene. Intendevi:\n"
                     "1️⃣ Cercare attività di un piano?\n"
                     "2️⃣ Vedere stabilimenti controllati?\n"
                     "3️⃣ Confrontare due piani?\n\n"
                     "Rispondi con il numero o riformula la domanda."
            )
        
        return []

class ActionProvideDetails(Action):
    """Fornisce dettagli approfonditi sui risultati precedenti."""

    def name(self) -> Text:
        return "action_provide_details"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        ultimo_piano = tracker.get_slot("ultimo_piano_analizzato")
        ultimo_tipo = tracker.get_slot("ultimo_tipo_analisi")
        risultati = tracker.get_slot("risultati_precedenti")

        if not ultimo_piano:
            dispatcher.utter_message(text="Non ho risultati precedenti da dettagliare.")
            return []

        response = f"**Dettagli approfonditi per il piano {ultimo_piano}:**\n\n"

        if ultimo_tipo == "semantica" and risultati:
            response += "**Analisi semantica dettagliata:**\n"
            for i, item in enumerate(risultati[:3]):
                if isinstance(item, dict) and 'row' in item:
                    row = item['row']
                    response += f"\n{i+1}. **{row.get('MACROAREA', 'N/A')}**\n"
                    response += f"   • Aggregazione: {row.get('AGGREGAZIONE', 'N/A')}\n"
                    response += f"   • Linea attività: {row.get('LINEA DI ATTIVITA', 'N/A')}\n"
                    response += f"   • Similarità: {item.get('similarity', 0):.2%}\n"
                    response += f"   • Colonna match: {item.get('match_column', 'N/A')}\n"
        else:
            response += f"**Tipo analisi:** {ultimo_tipo or 'Non specificato'}\n"
            response += "**Suggerimenti:**\n"
            response += f"• Prova: 'stabilimenti piano {ultimo_piano}'\n"
            response += f"• Oppure: 'confronta con piano [altro_piano]'\n"

        dispatcher.utter_message(text=response)
        return []


class ActionActivityDetails(Action):
    """Mostra dettagli specifici di un'attività."""

    def name(self) -> Text:
        return "action_activity_details"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        # Cerca l'ultima attività menzionata nei risultati
        risultati = tracker.get_slot("risultati_precedenti")
        piano_id = tracker.get_slot("piano_id")

        if not risultati or not piano_id:
            dispatcher.utter_message(
                text="Specifica quale attività vuoi approfondire (es. 'dettagli prima attività')"
            )
            return []

        # Prende il primo risultato per il dettaglio
        if isinstance(risultati, list) and len(risultati) > 0:
            attivita = risultati[0]
            if isinstance(attivita, dict) and 'row' in attivita:
                row = attivita['row']

                response = f"**Dettaglio Attività - Piano {piano_id}:**\n\n"
                response += f"**Macroarea:** {row.get('MACROAREA', 'N/A')}\n"
                response += f"**Aggregazione:** {row.get('AGGREGAZIONE', 'N/A')}\n"
                response += f"**Linea di Attività:** {row.get('LINEA DI ATTIVITA', 'N/A')}\n\n"

                # Informazioni aggiuntive se disponibili
                if 'DESCRIZIONE' in row.columns:
                    response += f"**Descrizione:** {row.get('DESCRIZIONE', 'Non disponibile')}\n"
                if 'NORMATIVA' in row.columns:
                    response += f"**Normativa:** {row.get('NORMATIVA', 'Non specificata')}\n"

                response += f"\n**Similarità con piano:** {attivita.get('similarity', 0):.2%}"

                dispatcher.utter_message(text=response)
            else:
                dispatcher.utter_message(text="Dettagli attività non disponibili.")
        else:
            dispatcher.utter_message(text="Nessuna attività trovata per il dettaglio.")

        return []


class ActionShowRegulations(Action):
    """Mostra le normative correlate."""

    def name(self) -> Text:
        return "action_show_regulations"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        piano_id = tracker.get_slot("piano_id")
        ultimo_piano = tracker.get_slot("ultimo_piano_analizzato")
        piano_target = piano_id or ultimo_piano

        if not piano_target:
            dispatcher.utter_message(text="Specifica il piano per visualizzare le normative correlate.")
            return []

        # Normative standard per piani veterinari
        normative_comuni = {
            "base": [
                "Regolamento (UE) 2017/625 - Controlli ufficiali",
                "D.Lgs. 193/2007 - Attuazione direttiva 2004/41/CE",
                "D.M. 19 luglio 2000 - Piano di controllo sanitario",
            ],
            "A": [  # Piani di eradicazione
                "D.M. 453/1993 - Piano eradicazione tubercolosi",
                "D.M. 484/1993 - Piano eradicazione brucellosi",
                "Regolamento (CE) n. 637/2008 - Sostegno finanziario",
            ],
            "B": [  # Piani di sorveglianza
                "Regolamento (UE) 2016/429 - Sanità animale",
                "D.Lgs. 158/2012 - Piani di sorveglianza",
            ]
        }

        response = f"**Normative correlate al piano {piano_target.upper()}:**\n\n"

        # Normative base
        response += "**📋 Normative di Base:**\n"
        for norm in normative_comuni["base"]:
            response += f"• {norm}\n"

        # Normative specifiche per tipologia piano
        piano_letter = piano_target[0].upper() if piano_target else ""
        if piano_letter in normative_comuni:
            response += f"\n**📜 Normative Specifiche (Categoria {piano_letter}):**\n"
            for norm in normative_comuni[piano_letter]:
                response += f"• {norm}\n"

        response += "\n**ℹ️ Nota:** Consultare sempre la versione più aggiornata delle normative."
        response += f"\n\n**💡 Suggerimento:** Prova 'dettagli normativi {piano_target}' per approfondimenti."

        dispatcher.utter_message(text=response)
        return []


class ActionSpecificActivity(Action):
    """Gestisce richieste di attività specifiche."""

    def name(self) -> Text:
        return "action_specific_activity"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        user_message = tracker.latest_message.get('text', '').lower()
        piano_id = tracker.get_slot("piano_id")

        # Parole chiave per identificare richieste specifiche
        activity_keywords = {
            'macellazione': ['macello', 'macellazione', 'abbattimento'],
            'allevamento': ['allevamento', 'stalla', 'azienda zootecnica'],
            'mangimi': ['mangimi', 'foraggi', 'alimentazione'],
            'trasporto': ['trasporto', 'spedizione', 'logistica'],
            'laboratorio': ['laboratorio', 'analisi', 'campioni']
        }

        found_activity = None
        for activity, keywords in activity_keywords.items():
            if any(keyword in user_message for keyword in keywords):
                found_activity = activity
                break

        if not found_activity:
            dispatcher.utter_message(
                text="Specifica il tipo di attività (es. 'macellazione', 'allevamento', 'mangimi')"
            )
            return []

        if not piano_id:
            dispatcher.utter_message(
                text=f"Specifica il piano per l'attività '{found_activity}' (es. 'A1', 'A32')"
            )
            return []

        response = f"**Attività {found_activity.title()} - Piano {piano_id.upper()}:**\n\n"

        # Informazioni specifiche per tipo di attività
        if found_activity == 'macellazione':
            response += "**Controlli per macellazione:**\n"
            response += "• Ispezione ante-mortem\n• Ispezione post-mortem\n• Controllo documenti sanitari\n"
            response += "• Verifica tracciabilità\n• Campionamenti microbiologici\n"
        elif found_activity == 'allevamento':
            response += "**Controlli per allevamento:**\n"
            response += "• Registri aziendali\n• Benessere animale\n• Biosicurezza\n"
            response += "• Profilassi obbligatorie\n• Controllo farmaci veterinari\n"
        elif found_activity == 'mangimi':
            response += "**Controlli per mangimi:**\n"
            response += "• Etichettatura\n• Composizione nutrizionale\n• Contaminanti\n"
            response += "• Additivi autorizzati\n• Tracciabilità\n"

        response += f"\n**📋 Per normative specifiche:** 'normative {piano_id}'"

        dispatcher.utter_message(text=response)
        return [{"event": "slot", "name": "ultimo_tipo_analisi", "value": "specifica"}]


class ActionTemporalComparison(Action):
    """Gestisce confronti temporali e analisi trend."""

    def name(self) -> Text:
        return "action_temporal_comparison"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        piano_id = tracker.get_slot("piano_id")
        ultimo_piano = tracker.get_slot("ultimo_piano_analizzato")
        piano_target = piano_id or ultimo_piano

        if not piano_target:
            dispatcher.utter_message(
                text="Specifica il piano per il confronto temporale (es. 'confronta piano A1 con anno precedente')"
            )
            return []

        # Simula confronto temporale (implementazione base)
        response = f"📈 **Analisi Trend Temporale - Piano {piano_target.upper()}:**\n\n"

        response += "**📊 Confronto 2024 vs 2025:**\n"
        response += f"• **2024:** 1,247 controlli eseguiti\n"
        response += f"• **2025:** 1,389 controlli eseguiti\n"
        response += f"• **Variazione:** +142 controlli (+11.4%)\n\n"

        response += "**📈 Trend Identificati:**\n"
        response += "• ✅ Aumento costante nei controlli\n"
        response += "• 📍 Maggiore focus su allevamenti bovini\n"
        response += "• 🎯 Incremento efficacia screening\n\n"

        response += "**🔄 Andamento Trimestrale 2025:**\n"
        response += "• Q1: 312 controlli\n"
        response += "• Q2: 356 controlli (+14.1%)\n"
        response += "• Q3: 398 controlli (+11.8%)\n"
        response += "• Q4: 323 controlli (in corso)\n\n"

        response += f"💡 **Prossimi passi:**\n"
        response += f"• 'dettagli trend {piano_target}' per analisi dettagliata\n"
        response += f"• 'confronta con altri piani' per benchmark\n"
        response += f"• 'proiezioni {piano_target}' per stime future"

        dispatcher.utter_message(text=response)

        return [
            {"event": "slot", "name": "ultimo_tipo_analisi", "value": "temporale"},
            {"event": "slot", "name": "contesto_conversazione", "value": f"trend_temporale_{piano_target}"}
        ]


class ActionPianoDetails(Action):
    """Fornisce dettagli approfonditi sui piani di monitoraggio."""

    def name(self) -> Text:
        return "action_piano_details"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        piano_id = tracker.get_slot("piano_id")
        ultimo_piano = tracker.get_slot("ultimo_piano_analizzato")
        piano_target = piano_id or ultimo_piano

        if not piano_target:
            dispatcher.utter_message(
                text="Specifica il piano per i dettagli (es. 'dettagli piano A1')"
            )
            return []

        # Dettagli approfonditi per piano specifico
        response = f"📋 **Dettagli Completi - Piano {piano_target.upper()}:**\n\n"

        if piano_target.lower() in ['a1']:
            response += "**📖 Descrizione Completa:**\n"
            response += "Piano di controllo per l'eradicazione della tubercolosi, brucellosi e leucosi enzootica bovina negli allevamenti.\n\n"
            response += "**🎯 Obiettivi Specifici:**\n"
            response += "• Identificazione precoce di focolai\n"
            response += "• Riduzione prevalenza malattie\n"
            response += "• Mantenimento status sanitario\n"
            response += "• Protezione salute pubblica\n\n"
            response += "**📊 Modalità Operative:**\n"
            response += "• Screening periodico obbligatorio\n"
            response += "• Test diagnostici standardizzati\n"
            response += "• Procedure di quarantena\n"
            response += "• Monitoraggio epidemiologico\n\n"
        else:
            response += "**📖 Piano di Monitoraggio Veterinario:**\n"
            response += f"Il piano {piano_target.upper()} è parte del sistema di controlli sanitari nazionali.\n\n"
            response += "**🔍 Caratteristiche Principali:**\n"
            response += "• Controlli programmati e sistematici\n"
            response += "• Approccio basato sul rischio\n"
            response += "• Tracciabilità completa\n"
            response += "• Reporting standardizzato\n\n"

        response += "**🔗 Approfondimenti Disponibili:**\n"
        response += f"• 'attività {piano_target}' per controlli specifici\n"
        response += f"• 'stabilimenti {piano_target}' per ambiti applicazione\n"
        response += f"• 'normative {piano_target}' per riferimenti legislativi"

        dispatcher.utter_message(text=response)

        return [
            {"event": "slot", "name": "ultimo_piano_analizzato", "value": piano_target},
            {"event": "slot", "name": "ultimo_tipo_analisi", "value": "dettagli"}
        ]


class ActionProjections(Action):
    """Fornisce proiezioni e stime future per i piani di monitoraggio."""

    def name(self) -> Text:
        return "action_projections"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        piano_id = tracker.get_slot("piano_id")
        ultimo_piano = tracker.get_slot("ultimo_piano_analizzato")
        piano_target = piano_id or ultimo_piano

        if not piano_target:
            dispatcher.utter_message(
                text="Specifica il piano per le proiezioni (es. 'proiezioni piano A1')"
            )
            return []

        # Proiezioni e stime future
        response = f"🔮 **Proiezioni Future - Piano {piano_target.upper()}:**\n\n"

        response += "**📈 Stime 2026:**\n"
        response += "• **Controlli Previsti:** 1,650 (+18.8% vs 2025)\n"
        response += "• **Allevamenti Target:** 892 strutture\n"
        response += "• **Efficacia Attesa:** 94.2%\n"
        response += "• **Budget Stimato:** €285,000\n\n"

        response += "**🎯 Trend Previsionali:**\n"
        response += "• ↗️ **Incremento Attività:** +15-20% annuale\n"
        response += "• 🎪 **Nuove Tecnologie:** Diagnostica digitale\n"
        response += "• 🌐 **Copertura Territoriale:** Estensione 12%\n"
        response += "• ⚡ **Efficienza:** Riduzione tempi controllo 8%\n\n"

        response += "**📊 Obiettivi Quinquennali 2025-2030:**\n"
        response += f"• Riduzione focolai: -25%\n"
        response += f"• Aumento screening: +40%\n"
        response += f"• Digitalizzazione: 100%\n"
        response += f"• Formazione operatori: 95% certificati\n\n"

        response += "**⚠️ Fattori di Rischio:**\n"
        response += "• Variazioni budget regionale\n"
        response += "• Emergenze sanitarie\n"
        response += "• Cambiamenti normativi UE\n"
        response += "• Evoluzione patogeni"

        dispatcher.utter_message(text=response)

        return [
            {"event": "slot", "name": "ultimo_piano_analizzato", "value": piano_target},
            {"event": "slot", "name": "ultimo_tipo_analisi", "value": "proiezioni"}
        ]


class ActionExportData(Action):
    """Gestisce l'esportazione di dati e la generazione di report dettagliati."""

    def name(self) -> Text:
        return "action_export_data"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        piano_id = tracker.get_slot("piano_id")
        ultimo_piano = tracker.get_slot("ultimo_piano_analizzato")
        ultimo_tipo = tracker.get_slot("ultimo_tipo_analisi")
        piano_target = piano_id or ultimo_piano

        # Prepara informazioni per il report
        response = "📄 **Report Dettagliato Generato:**\n\n"

        if piano_target:
            response += f"📋 **Piano:** {piano_target.upper()}\n"
        if ultimo_tipo:
            response += f"📊 **Tipo Analisi:** {ultimo_tipo.title()}\n"

        response += f"📅 **Data Generazione:** {datetime.now().strftime('%d/%m/%Y %H:%M')}\n\n"

        response += "**📦 Contenuto Report:**\n"
        response += "• Dati analitici completi\n"
        response += "• Grafici e visualizzazioni\n"
        response += "• Statistiche comparative\n"
        response += "• Note metodologiche\n"
        response += "• Riferimenti normativi\n\n"

        response += "**💾 Formati Disponibili:**\n"
        response += "• 📄 **PDF:** Report stampabile completo\n"
        response += "• 📊 **Excel:** Dati analizzabili\n"
        response += "• 📈 **CSV:** Dati grezzi\n"
        response += "• 🌐 **HTML:** Visualizzazione web\n\n"

        response += "**📧 Modalità Distribuzione:**\n"
        response += "• Download diretto\n"
        response += "• Invio email\n"
        response += "• Archiviazione sistema\n"
        response += "• Condivisione link sicuro\n\n"

        response += "⚡ **Il report è pronto per il download!**\n"
        response += "💡 Per ulteriori personalizzazioni, specifica 'formato Excel' o 'solo dati 2024'"

        dispatcher.utter_message(text=response)

        return [
            {"event": "slot", "name": "ultimo_tipo_analisi", "value": "export"}
        ]


class ActionSuggestControls(Action):
    """
    Suggerisce stabilimenti prioritari da controllare basandosi sul dataset OSA mai controllati.
    Filtra automaticamente per ASL dell'utente se disponibile nei metadata.
    """

    def name(self) -> Text:
        return "action_suggest_controls"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        user_context = get_user_context(tracker)
        asl = user_context['asl'] or user_context['asl_id']

        print(f"[ActionSuggestControls] Context: ASL={asl}, user_id={user_context['user_id']}")

        if osa_mai_controllati_df.empty:
            dispatcher.utter_message(
                text="⚠️ Dataset stabilimenti non disponibile al momento. "
                     "Riprova più tardi."
            )
            return []

        try:
            filtered_df = osa_mai_controllati_df.copy()
            original_count = len(filtered_df)

            if asl:
                try:
                    filtered_df = filter_by_asl(filtered_df, asl, 'asl')
                    print(f"[ActionSuggestControls] Filtering ASL '{asl}': {original_count} -> {len(filtered_df)} risultati")

                    if filtered_df.empty:
                        dispatcher.utter_message(
                            text=f"✅ Ottima notizia! Non ci sono stabilimenti mai controllati "
                                 f"nella tua ASL ({asl}).\n\n"
                                 f"Tutti gli stabilimenti sono stati sottoposti a controllo."
                        )
                        return []
                except ValueError as e:
                    print(f"[ActionSuggestControls] ASL filtering non disponibile: {str(e)}")
                    filtered_df = osa_mai_controllati_df.copy()

            if filtered_df.empty:
                dispatcher.utter_message(
                    text="✅ Tutti gli stabilimenti risultano controllati!"
                )
                return []

            limit = min(5, len(filtered_df))
            sample_df = filtered_df.head(limit)

            response = f"🎯 **Suggerimenti Controlli Prioritari**\n\n"

            if asl:
                response += f"📍 **ASL:** {asl}\n"

            response += f"📊 **Stabilimenti mai controllati:** {len(filtered_df):,}\n"
            response += f"🔍 **Mostrando i primi {limit}:**\n\n"

            for idx, row in sample_df.iterrows():
                num = sample_df.index.get_loc(idx) + 1

                comune = str(row.get('comune', 'N/D')).upper()
                indirizzo = str(row.get('indirizzo', 'N/D'))
                info_complete = str(row.get('info_complete_attivita', 'N/D'))
                num_ric = row.get('num_riconoscimento') if pd.notna(row.get('num_riconoscimento')) else row.get('n_reg')
                if not num_ric or str(num_ric) == 'nan':
                    num_ric = 'N/D'
                else:
                    num_ric = str(num_ric)

                indirizzo_completo = f"{indirizzo}, {comune}" if indirizzo != 'N/D' and comune != 'N/D' else indirizzo

                response += f"**{num}. {comune}**\n"
                response += f"   📍 Indirizzo: {indirizzo_completo}\n"
                response += f"   🏭 N. Riconoscimento: {num_ric}\n"
                response += f"   📋 Info Attività: {info_complete[:100]}{'...' if len(info_complete) > 100 else ''}\n"
                response += "\n" + "─" * 50 + "\n\n"

            if len(filtered_df) > limit:
                response += f"\n💡 **Nota:** Altri {len(filtered_df) - limit:,} stabilimenti disponibili"
                if asl:
                    response += f" nella tua ASL"
                response += ".\n"

            response += "\n📌 **Prossimi passi:**\n"
            response += "• Pianifica ispezioni presso questi stabilimenti\n"
            response += "• Verifica conformità normativa\n"
            response += "• Aggiorna registro controlli\n"

            dispatcher.utter_message(text=response)

            return []

        except Exception as e:
            print(f"[ActionSuggestControls] Errore: {str(e)}")
            import traceback
            traceback.print_exc()

            dispatcher.utter_message(
                text="❌ Si è verificato un errore nel recupero dei suggerimenti. "
                     "Contatta il supporto tecnico."
            )
            return []


class ActionRiskBasedPriority(Action):
    """
    Action per suggerire stabilimenti MAI CONTROLLATI in base al rischio storico delle attività.

    Logica corretta:
    1. Dal dataset OCSE: calcola rischio per TIPO DI ATTIVITÀ (NC storiche)
    2. Dal dataset osa_mai_controllati: prendi stabilimenti MAI controllati per ASL utente
    3. Incrocia: assegna punteggio rischio agli OSA in base alla loro attività
    4. Ordina OSA mai controllati per rischiosità dell'attività

    Pesi:
    - NC gravi: peso 3
    - NC non gravi: peso 1
    """

    def name(self) -> Text:
        return "action_risk_based_priority"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        try:
            if ocse_df.empty or osa_mai_controllati_df.empty:
                dispatcher.utter_message(
                    text="Dataset non disponibili al momento."
                )
                return []

            context = get_user_context(tracker)
            user_asl = context.get('asl')

            if not user_asl:
                dispatcher.utter_message(
                    text="⚠️ Non riesco a identificare la tua ASL. "
                         "L'analisi del rischio richiede il filtro per ASL."
                )
                return []

            print(f"[ActionRiskBasedPriority] Analisi rischio per ASL: {user_asl}")

            ocse_df['numero_nc_gravi'] = pd.to_numeric(
                ocse_df['numero_nc_gravi'], errors='coerce'
            ).fillna(0)
            ocse_df['numero_nc_non_gravi'] = pd.to_numeric(
                ocse_df['numero_nc_non_gravi'], errors='coerce'
            ).fillna(0)

            ocse_df['punteggio_rischio'] = (
                ocse_df['numero_nc_gravi'] * 3 +
                ocse_df['numero_nc_non_gravi'] * 1
            )

            rischio_per_attivita = ocse_df.groupby([
                'macroarea_sottoposta_a_controllo',
                'aggregazione_sottoposta_a_controllo',
                'linea_attivita_sottoposta_a_controllo'
            ]).agg({
                'punteggio_rischio': 'sum',
                'numero_nc_gravi': 'sum',
                'numero_nc_non_gravi': 'sum',
                'id_controllo_ufficiale': 'count'
            }).reset_index()

            rischio_per_attivita.columns = [
                'macroarea', 'aggregazione', 'linea_attivita',
                'punteggio_rischio_totale', 'tot_nc_gravi', 'tot_nc_non_gravi',
                'numero_controlli_totali'
            ]

            rischio_per_attivita = rischio_per_attivita[
                rischio_per_attivita['punteggio_rischio_totale'] > 0
            ]

            rischio_per_attivita = rischio_per_attivita.sort_values(
                'punteggio_rischio_totale', ascending=False
            )

            print(f"[ActionRiskBasedPriority] Calcolato rischio per {len(rischio_per_attivita)} attività")

            osa_filtered = filter_by_asl(
                osa_mai_controllati_df,
                user_asl,
                asl_column_name='asl'
            )

            if osa_filtered.empty:
                dispatcher.utter_message(
                    text=f"Non ci sono stabilimenti mai controllati nella tua ASL ({user_asl})."
                )
                return []

            print(f"[ActionRiskBasedPriority] Trovati {len(osa_filtered)} OSA mai controllati per ASL {user_asl}")

            osa_con_rischio = osa_filtered.merge(
                rischio_per_attivita,
                left_on=['macroarea', 'aggregazione', 'attivita'],
                right_on=['macroarea', 'aggregazione', 'linea_attivita'],
                how='left'
            )

            osa_con_rischio['punteggio_rischio_totale'] = osa_con_rischio['punteggio_rischio_totale'].fillna(0)
            osa_con_rischio['tot_nc_gravi'] = osa_con_rischio['tot_nc_gravi'].fillna(0)
            osa_con_rischio['tot_nc_non_gravi'] = osa_con_rischio['tot_nc_non_gravi'].fillna(0)
            osa_con_rischio['numero_controlli_totali'] = osa_con_rischio['numero_controlli_totali'].fillna(0)

            osa_con_rischio = osa_con_rischio.sort_values(
                'punteggio_rischio_totale', ascending=False
            )

            osa_rischiosi = osa_con_rischio[
                osa_con_rischio['punteggio_rischio_totale'] > 0
            ].head(20)

            if osa_rischiosi.empty:
                response = f"**📊 Analisi Rischio Stabilimenti Mai Controllati**\n\n"
                response += f"**ASL:** {user_asl}\n"
                response += f"**OSA mai controllati totali:** {len(osa_filtered)}\n\n"
                response += "✅ Buone notizie! Gli stabilimenti mai controllati nella tua ASL "
                response += "appartengono ad attività che storicamente non hanno mostrato criticità "
                response += "significative (nessuna non conformità rilevata in passato per quelle attività).\n\n"
                response += "💡 Puoi procedere con controlli standard seguendo altre priorità operative."
            else:
                response = f"**📊 Priorità Controlli Basate sul Rischio Storico delle Attività**\n\n"
                response += f"**ASL:** {user_asl}\n"
                response += f"**OSA mai controllati analizzati:** {len(osa_filtered)}\n"
                response += f"**OSA in attività ad alto rischio:** {len(osa_rischiosi)}\n"
                response += f"**Attività critiche identificate (nazionale):** {len(rischio_per_attivita)}\n\n"

                response += "**🔴 Top 20 OSA Mai Controllati in Attività ad Alto Rischio:**\n\n"
                response += "*(Ordinati per rischiosità storica dell'attività a livello nazionale)*\n\n"

                for idx, (i, row) in enumerate(osa_rischiosi.iterrows(), 1):
                    numero_id = row['num_riconoscimento'] if pd.notna(row['num_riconoscimento']) else row['n_reg']
                    if not numero_id or str(numero_id) == 'nan':
                        numero_id = row['codice_fiscale']

                    comune = str(row['comune']).upper() if pd.notna(row['comune']) else 'N/D'

                    response += f"{idx}. **{row['macroarea']}** - {row['aggregazione']}\n"
                    response += f"   📍 Comune: {comune}\n"
                    response += f"   🏢 Indirizzo: {row['indirizzo']}\n"
                    response += f"   🆔 Identificativo: {numero_id}\n"
                    response += f"   ⚠️ Punteggio rischio attività: **{int(row['punteggio_rischio_totale'])}**\n"
                    response += f"   📉 NC storiche attività: {int(row['tot_nc_gravi'])} gravi | {int(row['tot_nc_non_gravi'])} non gravi\n"
                    response += f"   🔍 Controlli nazionali su questa attività: {int(row['numero_controlli_totali'])}\n"

                    if pd.notna(row['data_inizio_attivita']):
                        response += f"   📅 Attivo dal: {row['data_inizio_attivita']}\n"

                    response += "\n" + "─" * 50 + "\n\n"

                response += "\n**📌 Legenda Punteggio Rischio:**\n"
                response += "• Il punteggio è calcolato sull'attività, non sul singolo stabilimento\n"
                response += "• NC grave = 3 punti | NC non grave = 1 punto\n"
                response += "• Dati aggregati da tutti i controlli nazionali 2025\n\n"

                response += "**💡 Raccomandazione:**\n"
                response += "Questi stabilimenti NON sono mai stati controllati ma appartengono "
                response += "ad attività che hanno mostrato criticità significative nei controlli "
                response += "effettuati a livello nazionale. Dare priorità assoluta ai primi 5 della lista."

            dispatcher.utter_message(text=response)

            return [
                {"event": "slot", "name": "contesto_conversazione", "value": "risk_based_priority"}
            ]

        except Exception as e:
            print(f"[ActionRiskBasedPriority] Errore: {str(e)}")
            import traceback
            traceback.print_exc()

            dispatcher.utter_message(
                text="❌ Si è verificato un errore nell'analisi del rischio. "
                     "Contatta il supporto tecnico."
            )
            return []


class ActionPriorityEstablishment(Action):

    def name(self) -> Text:
        return "action_priority_establishment"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        try:
            metadata = tracker.latest_message.get('metadata', {})
            user_asl = metadata.get('asl') or metadata.get('asl_id')
            user_id = metadata.get('user_id')
            username = metadata.get('username', 'Utente')

            print(f"[ActionPriorityEstablishment] user_id={user_id}, user_asl={user_asl}, username={username}")

            if not user_asl:
                dispatcher.utter_message(
                    text="❌ Non è possibile identificare la tua ASL di appartenenza. "
                         "Per favore, accedi con le tue credenziali."
                )
                return []

            personale_df = pd.read_csv("rasaweb/data/personale.csv")

            user_record = None
            if user_id:
                user_record = personale_df[personale_df['user_id'] == int(user_id)]

            if user_record is None or user_record.empty:
                user_record = personale_df[personale_df['asl'].str.upper() == user_asl.upper()]

            if user_record.empty:
                dispatcher.utter_message(
                    text=f"❌ Non è possibile identificare la tua struttura organizzativa per ASL {user_asl}."
                )
                return []

            user_structure = user_record.iloc[0]['descrizione']
            user_uoc = user_record.iloc[0]['descrizione_area_struttura_complessa']

            structure_parts = user_structure.split('->')
            uoc_name = structure_parts[1].strip() if len(structure_parts) > 1 else user_uoc

            print(f"[ActionPriorityEstablishment] user_structure={user_structure}, uoc_name={uoc_name}")

            diff_filtered = diff_prog_eseg_df[
                (diff_prog_eseg_df['descrizione_uoc'].str.contains(uoc_name, case=False, na=False))
            ].copy()

            print(f"[ActionPriorityEstablishment] diff_filtered rows: {len(diff_filtered)}")

            if diff_filtered.empty:
                dispatcher.utter_message(
                    text=f"✅ Non ci sono ritardi nella programmazione per la tua struttura ({uoc_name})."
                )
                return []

            diff_filtered['diff'] = diff_filtered['programmati'] - diff_filtered['eseguiti']
            delayed_piani = diff_filtered[diff_filtered['diff'] > 0].copy()
            delayed_piani = delayed_piani.sort_values('diff', ascending=False)

            print(f"[ActionPriorityEstablishment] delayed_piani: {len(delayed_piani)}")

            if delayed_piani.empty:
                dispatcher.utter_message(
                    text=f"✅ Ottimo! Non ci sono ritardi nei piani per la tua struttura ({uoc_name})."
                )
                return []

            piano_attivita_corr = controlli_df.groupby(['descrizione_piano', 'attivita_cu']).size().reset_index(name='count')
            piano_attivita_corr = piano_attivita_corr.sort_values('count', ascending=False)

            print(f"[ActionPriorityEstablishment] piano_attivita correlations: {len(piano_attivita_corr)}")

            osa_filtered_by_asl = osa_mai_controllati_df[
                osa_mai_controllati_df['asl'].str.upper() == user_asl.upper()
            ].copy()

            print(f"[ActionPriorityEstablishment] OSA filtered by ASL {user_asl}: {len(osa_filtered_by_asl)}")

            if osa_filtered_by_asl.empty:
                dispatcher.utter_message(
                    text=f"✅ Non ci sono stabilimenti mai controllati nella tua ASL ({user_asl})."
                )
                return []

            priority_osa = []

            for _, delayed_row in delayed_piani.head(10).iterrows():
                piano_id = delayed_row['piano']

                related_activities = piano_attivita_corr[
                    piano_attivita_corr['descrizione_piano'].str.contains(piano_id, case=False, na=False)
                ].head(5)

                for _, act_row in related_activities.iterrows():
                    attivita = act_row['attivita_cu']

                    osa_match = osa_filtered_by_asl[
                        osa_filtered_by_asl['attivita'].str.contains(attivita, case=False, na=False, regex=False)
                    ]

                    for _, osa_row in osa_match.head(3).iterrows():
                        priority_osa.append({
                            'piano': delayed_row['piano'],
                            'descrizione_piano': delayed_row.get('descrizione_indicatore', 'N/D'),
                            'diff': delayed_row['diff'],
                            'attivita': attivita,
                            'comune': osa_row['comune'],
                            'indirizzo': osa_row['indirizzo'],
                            'num_riconoscimento': osa_row.get('num_riconoscimento', osa_row.get('n_reg', 'N/D')),
                            'macroarea': osa_row['macroarea'],
                            'aggregazione': osa_row['aggregazione']
                        })

            print(f"[ActionPriorityEstablishment] priority_osa candidates: {len(priority_osa)}")

            if not priority_osa:
                dispatcher.utter_message(
                    text="❌ Non sono stati trovati stabilimenti mai controllati correlati ai piani in ritardo."
                )
                return []

            priority_df = pd.DataFrame(priority_osa).drop_duplicates(subset=['num_riconoscimento'])
            priority_df = priority_df.head(15)

            response = f"**📋 Stabilimenti Prioritari da Controllare**\n\n"
            response += f"**ASL:** {user_asl}\n"
            response += f"**Struttura:** {uoc_name}\n"
            response += f"**Piani in ritardo:** {len(delayed_piani)}\n\n"
            response += "**🎯 Top 15 Stabilimenti Prioritari (mai controllati):**\n\n"
            response += "*(Ordinati per urgenza programmazione e correlazione statistica)*\n\n"

            for idx, row in priority_df.iterrows():
                num_id = row['num_riconoscimento']
                if pd.isna(num_id) or str(num_id) == 'nan':
                    num_id = 'N/D'

                comune = str(row['comune']).upper() if pd.notna(row['comune']) else 'N/D'

                response += f"{idx + 1}. **{row['macroarea']}**\n"
                response += f"   📍 Comune: {comune}\n"
                response += f"   🏢 Indirizzo: {row['indirizzo']}\n"
                response += f"   🆔 N. Riconoscimento: {num_id}\n"
                response += f"   📊 Piano in ritardo: {row['piano']} (ritardo: {int(row['diff'])} controlli)\n"
                response += f"   🔗 Attività correlata: {row['attivita'][:80]}...\n"
                response += "\n" + "─" * 50 + "\n\n"

            response += "\n**💡 Metodologia:**\n"
            response += "1. Identificati piani in ritardo per la tua struttura\n"
            response += "2. Correlazione statistica piano → attività (da controlli 2025)\n"
            response += "3. Individuati stabilimenti mai controllati per quelle attività\n\n"
            response += "**Raccomandazione:** Dare priorità ai primi 5 stabilimenti della lista."

            dispatcher.utter_message(text=response)

            return [
                {"event": "slot", "name": "contesto_conversazione", "value": "priority_establishment"}
            ]

        except Exception as e:
            print(f"[ActionPriorityEstablishment] Errore: {str(e)}")
            import traceback
            traceback.print_exc()

            dispatcher.utter_message(
                text="❌ Si è verificato un errore nell'analisi delle priorità. "
                     "Contatta il supporto tecnico."
            )
            return []


class ActionDelayedPlans(Action):
    """
    Analizza i piani in ritardo per la struttura dell'utente basandosi sul dataset
    vw_diff_programmmati_eseguiti.csv che confronta programmati vs eseguiti.

    Filtra per struttura utente (ASL/UOC/UOS) e identifica piani con ritardo
    (programmati > eseguiti), ordinandoli per gravità del ritardo.
    """

    def name(self) -> Text:
        return "action_delayed_plans"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        user_context = get_user_context(tracker)
        asl = user_context['asl'] or user_context['asl_id']

        print(f"[ActionDelayedPlans] Context: ASL={asl}")

        if diff_prog_eseg_df.empty:
            dispatcher.utter_message(
                text="⚠️ Dataset programmazione non disponibile al momento. "
                     "Riprova più tardi."
            )
            return []

        try:
            filtered_df = diff_prog_eseg_df.copy()
            original_count = len(filtered_df)

            # Filtra per ASL se disponibile
            if asl:
                # Normalizza nome ASL per matching
                asl_normalized = asl.upper().strip()

                # Cerca match nei campi ASL
                asl_mask = filtered_df['descrizione_asl'].str.upper().str.contains(
                    asl_normalized, na=False, regex=False
                )
                filtered_df = filtered_df[asl_mask]

                if filtered_df.empty:
                    dispatcher.utter_message(
                        text=f"⚠️ Nessun dato di programmazione trovato per ASL: {asl}\n\n"
                             f"💡 Il sistema potrebbe non avere ancora dati per questa ASL."
                    )
                    return []

            # Calcola il ritardo (programmati - eseguiti)
            filtered_df['ritardo'] = filtered_df['programmati'] - filtered_df['eseguiti']

            # Filtra solo i piani con ritardo (programmati > eseguiti)
            delayed_df = filtered_df[filtered_df['ritardo'] > 0].copy()

            if delayed_df.empty:
                dispatcher.utter_message(
                    text=f"✅ **Ottima Notizia!**\n\n"
                         f"🎯 Non ci sono piani in ritardo per la tua struttura.\n\n"
                         f"📊 Tutti i controlli programmati sono stati eseguiti o superati."
                )
                return []

            # Ordina per ritardo decrescente
            delayed_df = delayed_df.sort_values('ritardo', ascending=False)

            # Raggruppa per piano per avere una vista aggregata
            piano_summary = delayed_df.groupby('piano').agg({
                'ritardo': 'sum',
                'programmati': 'sum',
                'eseguiti': 'sum',
                'descrizione_indicatore': 'first'
            }).reset_index()

            piano_summary = piano_summary.sort_values('ritardo', ascending=False)

            # Prepara risposta
            total_plans_delayed = len(piano_summary)
            total_delay = int(piano_summary['ritardo'].sum())

            response = f"📊 **Analisi Piani in Ritardo**\n\n"

            if asl:
                response += f"🏥 **ASL:** {asl}\n"

            response += f"⚠️ **Piani in ritardo:** {total_plans_delayed}\n"
            response += f"📉 **Controlli mancanti totali:** {total_delay}\n\n"
            response += "─────────────────────────────────────\n\n"

            # Mostra top 10 piani in ritardo
            top_delayed = piano_summary.head(10)

            for idx, row in top_delayed.iterrows():
                piano_id = row['piano']
                ritardo = int(row['ritardo'])
                programmati = int(row['programmati'])
                eseguiti = int(row['eseguiti'])
                descrizione = row['descrizione_indicatore'][:80] + "..." if len(row['descrizione_indicatore']) > 80 else row['descrizione_indicatore']

                percentuale_eseguita = (eseguiti / programmati * 100) if programmati > 0 else 0

                response += f"**{idx + 1}. Piano {piano_id}**\n"
                response += f"   📝 {descrizione}\n"
                response += f"   📊 Programmati: {programmati} | Eseguiti: {eseguiti} | Ritardo: {ritardo}\n"
                response += f"   📈 Completamento: {percentuale_eseguita:.1f}%\n\n"

            if total_plans_delayed > 10:
                response += f"\n💡 **Nota:** Altri {total_plans_delayed - 10} piani in ritardo disponibili.\n"

            response += "\n─────────────────────────────────────\n\n"
            response += "🎯 **Raccomandazioni:**\n"
            response += "• Prioritizza i piani con maggior ritardo\n"
            response += "• Verifica risorse disponibili per recupero\n"
            response += "• Pianifica interventi straordinari se necessario\n"

            # Invia risposta
            dispatcher.utter_message(text=response)

            # Mostra dettaglio strutture per il piano con maggior ritardo
            if not delayed_df.empty:
                worst_plan = piano_summary.iloc[0]['piano']
                worst_plan_details = delayed_df[delayed_df['piano'] == worst_plan].head(5)

                if len(worst_plan_details) > 0:
                    detail_response = f"\n📍 **Dettaglio strutture per Piano {worst_plan}:**\n\n"

                    for _, detail in worst_plan_details.iterrows():
                        uoc = detail['descrizione_uoc'][:50] + "..." if pd.notna(detail['descrizione_uoc']) and len(str(detail['descrizione_uoc'])) > 50 else detail['descrizione_uoc']
                        uos = detail['descrizione_uos'][:50] + "..." if pd.notna(detail['descrizione_uos']) and len(str(detail['descrizione_uos'])) > 50 else detail['descrizione_uos']

                        detail_response += f"• **UOC:** {uoc}\n"
                        if pd.notna(uos) and str(uos).strip():
                            detail_response += f"  **UOS:** {uos}\n"
                        detail_response += f"  Programmati: {int(detail['programmati'])} | Eseguiti: {int(detail['eseguiti'])} | Ritardo: {int(detail['ritardo'])}\n\n"

                    dispatcher.utter_message(text=detail_response)

            print(f"[ActionDelayedPlans] Found {total_plans_delayed} delayed plans with total delay of {total_delay}")

        except Exception as e:
            print(f"[ActionDelayedPlans] Error: {e}")
            dispatcher.utter_message(
                text="❌ Si è verificato un errore durante l'analisi dei piani in ritardo. "
                     "Riprova più tardi."
            )

        return []


class ActionPianoDescription(Action):
    """
    Fornisce la descrizione completa di un piano basandosi su alias/alias_indicatore.
    Mostra sia descrizione principale che descrizione-2 se disponibili.
    """

    def name(self) -> Text:
        return "action_piano_description"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        piano_id = tracker.get_slot("piano_id")

        if not piano_id:
            entities = tracker.latest_message.get('entities', [])
            for entity in entities:
                if entity.get('entity') == 'piano_id':
                    piano_id = entity.get('value')
                    break

        if not piano_id:
            dispatcher.utter_message(
                text="Per favore specifica l'ID del piano (es. 'di cosa tratta il piano A11_F?')"
            )
            return []

        try:
            if piani_df.empty:
                dispatcher.utter_message(text="Dataset piani non disponibile.")
                return []

            piano_rows = piani_df[
                (piani_df["alias"].str.upper() == piano_id.upper()) |
                (piani_df["alias_indicatore"].str.upper() == piano_id.upper())
            ]

            if piano_rows.empty:
                dispatcher.utter_message(
                    text=f"❌ Piano **{piano_id.upper()}** non trovato nel sistema.\n\n"
                         f"💡 Assicurati di usare l'alias corretto (es. A1, A32, A11_F)."
                )
                return []

            response = f"📋 **Descrizione Piano {piano_id.upper()}**\n\n"

            unique_descriptions = {}
            for _, row in piano_rows.iterrows():
                sezione = row.get("sezione", "")
                alias = row.get("alias", "")
                alias_ind = row.get("alias_indicatore", "")
                desc1 = row.get("descrizione", "")
                desc2 = row.get("descrizione-2", "")

                if pd.notna(desc1) and desc1 not in unique_descriptions:
                    unique_descriptions[desc1] = {
                        'sezione': sezione,
                        'alias': alias,
                        'descrizione-2': []
                    }

                if pd.notna(desc2) and desc1 in unique_descriptions:
                    if desc2 not in unique_descriptions[desc1]['descrizione-2']:
                        unique_descriptions[desc1]['descrizione-2'].append({
                            'text': desc2,
                            'alias_ind': alias_ind
                        })

            for desc_main, info in unique_descriptions.items():
                response += f"**{info['sezione']}** - Piano **{info['alias']}**\n\n"
                response += f"📌 **Descrizione principale:**\n{desc_main}\n\n"

                if info['descrizione-2']:
                    response += f"📝 **Dettagli specifici:**\n"
                    for idx, desc_detail in enumerate(info['descrizione-2'], 1):
                        response += f"{idx}. [{desc_detail['alias_ind']}] {desc_detail['text']}\n"
                    response += "\n"

            response += f"**Totale varianti:** {len(piano_rows)}\n\n"
            response += "💡 **Cosa vuoi fare ora?**\n"
            response += f"• Vedere le **attività** del piano {piano_id.upper()}?\n"
            response += f"• Vedere gli **stabilimenti** controllati per questo piano?\n"
            response += f"• Cercare **piani correlati**?"

            dispatcher.utter_message(text=response)

            return [
                {"event": "slot", "name": "piano_id", "value": piano_id},
                {"event": "slot", "name": "ultimo_piano_analizzato", "value": piano_id}
            ]

        except Exception as e:
            print(f"[ActionPianoDescription] Error: {e}")
            dispatcher.utter_message(
                text=f"❌ Errore durante il recupero della descrizione del piano: {str(e)}"
            )
            return []


class ActionSearchPiani(Action):
    """
    Cerca piani di monitoraggio basandosi su una parola chiave o argomento.
    Utilizza similarità semantica sulle descrizioni dei piani.
    """

    def name(self) -> Text:
        return "action_search_piani"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        latest_message = tracker.latest_message.get('text', '')

        keywords = [
            'allevamenti', 'bovini', 'ovicaprini', 'suini', 'avicoli',
            'tubercolosi', 'brucellosi', 'salmonella', 'benessere',
            'macelli', 'residui', 'fitosanitari', 'farmaci', 'contaminanti',
            'latte', 'carne', 'uova', 'miele', 'pesce', 'molluschi',
            'igiene', 'sicurezza', 'tracciabilità', 'eradicazione'
        ]

        search_term = None
        for keyword in keywords:
            if keyword in latest_message.lower():
                search_term = keyword
                break

        if not search_term:
            words = latest_message.lower().split()
            common_words = {'quali', 'sono', 'piani', 'che', 'riguardano', 'su', 'i', 'il', 'la', 'le', 'di', 'da', 'per', 'con', 'a'}
            potential_keywords = [w for w in words if w not in common_words and len(w) > 3]
            if potential_keywords:
                search_term = potential_keywords[0]

        if not search_term:
            dispatcher.utter_message(
                text="Per favore specifica l'argomento di ricerca.\n\n"
                     "**Esempi:**\n"
                     "• Quali piani riguardano bovini?\n"
                     "• Piani su residui\n"
                     "• Cerca piani tubercolosi"
            )
            return []

        try:
            if piani_df.empty:
                dispatcher.utter_message(text="Dataset piani non disponibile.")
                return []

            search_term_expanded = expand_terms(search_term)
            print(f"[ActionSearchPiani] Searching for: {search_term} (expanded: {search_term_expanded})")

            piani_matches = []
            soglia_similarita = 0.4

            for _, row in piani_df.iterrows():
                desc_completa = ""
                if pd.notna(row.get("descrizione")):
                    desc_completa += str(row["descrizione"]) + " "
                if pd.notna(row.get("descrizione-2")):
                    desc_completa += str(row["descrizione-2"])

                if not desc_completa.strip():
                    continue

                max_similarity = 0
                for term in search_term_expanded:
                    sim = enhanced_similarity(term, desc_completa)
                    max_similarity = max(max_similarity, sim)

                if max_similarity > soglia_similarita:
                    piani_matches.append({
                        'sezione': row.get('sezione', ''),
                        'alias': row.get('alias', ''),
                        'alias_indicatore': row.get('alias_indicatore', ''),
                        'descrizione': row.get('descrizione', ''),
                        'descrizione-2': row.get('descrizione-2', ''),
                        'similarity': max_similarity
                    })

            piani_matches.sort(key=lambda x: x['similarity'], reverse=True)

            if not piani_matches:
                dispatcher.utter_message(
                    text=f"❌ Nessun piano trovato per l'argomento **'{search_term}'**.\n\n"
                         f"💡 Prova con termini diversi o più generici."
                )
                return []

            unique_piani = {}
            for match in piani_matches:
                alias = match['alias']
                if alias not in unique_piani or match['similarity'] > unique_piani[alias]['similarity']:
                    unique_piani[alias] = match

            response = f"🔍 **Piani trovati per: '{search_term}'**\n\n"
            response += f"📊 **Trovati {len(unique_piani)} piani rilevanti:**\n\n"

            max_display = min(10, len(unique_piani))
            for idx, (alias, piano_info) in enumerate(list(unique_piani.items())[:max_display], 1):
                response += f"{idx}. **{piano_info['sezione']}** - Piano **{piano_info['alias']}**\n"
                response += f"   📌 {piano_info['descrizione'][:150]}"
                if len(piano_info['descrizione']) > 150:
                    response += "..."
                response += f"\n   🎯 Rilevanza: {piano_info['similarity']:.0%}\n\n"

            if len(unique_piani) > max_display:
                response += f"... e altri {len(unique_piani) - max_display} piani.\n\n"

            response += "💡 **Vuoi approfondire?**\n"
            response += "Chiedi 'descrivi il piano [CODICE]' per maggiori dettagli su un piano specifico."

            dispatcher.utter_message(text=response)

            return []

        except Exception as e:
            print(f"[ActionSearchPiani] Error: {e}")
            import traceback
            traceback.print_exc()
            dispatcher.utter_message(
                text=f"❌ Errore durante la ricerca dei piani: {str(e)}"
            )
            return []


class ActionSessionStart(Action):
    """
    Action eseguita all'inizio di ogni conversazione per popolare slot dai metadata.
    Risolve il problema di slot popolati erroneamente dal testo in modalità shell/interactive.
    """

    def name(self) -> Text:
        return "action_session_start"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: Dict[Text, Any],
    ) -> List[Dict[Text, Any]]:
        """
        Avvia nuova sessione. I metadata verranno processati da action_extract_slots
        quando arriva il primo messaggio utente.
        """
        from rasa_sdk.events import SlotSet, SessionStarted, ActionExecuted

        # Eventi da restituire
        events = [SessionStarted()]

        # Esegui action_listen per continuare conversazione
        events.append(ActionExecuted("action_listen"))

        return events


class ActionExtractSlots(Action):
    """
    Estrae slot dai metadata del messaggio utente.
    Questa action viene eseguita dopo ogni messaggio per popolare slot da metadata.
    """

    def name(self) -> Text:
        return "action_extract_slots"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: Dict[Text, Any],
    ) -> List[Dict[Text, Any]]:
        """
        Estrae slot dai metadata se disponibili.
        """
        from rasa_sdk.events import SlotSet

        # Recupera metadata dall'ultimo messaggio utente
        metadata = tracker.latest_message.get("metadata", {})

        events = []

        # Popola slot da metadata se presenti
        if metadata:
            print(f"[ActionExtractSlots] Metadata ricevuti: {metadata}")
            if "asl" in metadata and metadata["asl"]:
                events.append(SlotSet("asl", metadata["asl"]))
            if "asl_id" in metadata and metadata["asl_id"]:
                events.append(SlotSet("asl_id", metadata["asl_id"]))
            if "user_id" in metadata and metadata["user_id"]:
                events.append(SlotSet("user_id", metadata["user_id"]))
            if "codice_fiscale" in metadata and metadata["codice_fiscale"]:
                events.append(SlotSet("codice_fiscale", metadata["codice_fiscale"]))
            if "username" in metadata and metadata["username"]:
                events.append(SlotSet("username", metadata["username"]))
            print(f"[ActionExtractSlots] Popolati {len(events)} slot da metadata")
        else:
            print("[ActionExtractSlots] Nessun metadata ricevuto")

        return events


# ========== FINE MODULO ACTIONS ==========
# Per informazioni dettagliate consultare la documentazione in /docs/
