#!/usr/bin/env python3
"""
Script semplificato per analizzare i termini nei dataset
e suggerire miglioramenti ai vocabolari specializzati
"""

import pandas as pd
import re
from collections import Counter

def clean_text(text):
    """Pulisce e normalizza il testo"""
    if pd.isna(text):
        return ""

    # Converti in minuscolo
    text = str(text).lower()

    # Rimuovi caratteri speciali ma mantieni spazi e lettere
    text = re.sub(r'[^a-zA-ZÀ-ÿ\s]', ' ', text)

    # Rimuovi spazi multipli
    text = re.sub(r'\s+', ' ', text).strip()

    return text

def simple_tokenize(text):
    """Tokenizzazione semplice"""
    # Stopwords italiane comuni
    stop_words = {
        'di', 'per', 'in', 'con', 'da', 'su', 'a', 'e', 'il', 'la', 'le', 'gli', 'lo',
        'del', 'della', 'delle', 'dei', 'degli', 'al', 'alla', 'alle', 'ai', 'agli',
        'che', 'non', 'è', 'un', 'una', 'sono', 'ed', 'ad', 'o', 'se', 'come', 'anche',
        'nel', 'nella', 'nei', 'nelle', 'sul', 'sulla', 'sui', 'sulle', 'dal', 'dalla',
        'dai', 'dalle', 'presso', 'secondo', 'secondo', 'tra', 'fra', 'durante', 'verso',
        'contro', 'senza', 'mediante', 'relativ', 'relative', 'all', 'secondo', 'normativa',
        'vigente', 'stabilimenti', 'riconosciuti', 'sensi', 'reg', 'ce'
    }

    words = text.split()
    # Filtra parole troppo corte o stopwords
    words = [w for w in words if len(w) > 2 and w not in stop_words]
    return words

def extract_terms_from_datasets():
    """Estrae termini significativi dai dataset"""
    print("📊 Analizzando i dataset per estrarre vocabolari...")

    # Carica dataset
    try:
        piani_df = pd.read_csv("dataset/piani_monitoraggio.csv")
        attivita_df = pd.read_csv("dataset/Master list rev 11_filtered.csv")
    except FileNotFoundError as e:
        print(f"❌ Errore nel caricamento dei file: {e}")
        return

    all_terms = []

    # Analizza piani di monitoraggio
    for col in ['descrizione', 'descrizione-2']:
        if col in piani_df.columns:
            for text in piani_df[col].dropna():
                cleaned = clean_text(text)
                words = simple_tokenize(cleaned)
                all_terms.extend(words)

    # Analizza attività
    for col in ['MACROAREA', 'AGGREGAZIONE', 'LINEA DI ATTIVITA']:
        if col in attivita_df.columns:
            for text in attivita_df[col].dropna():
                cleaned = clean_text(text)
                words = simple_tokenize(cleaned)
                all_terms.extend(words)

    # Conta frequenze
    term_counts = Counter(all_terms)

    # Categorie automatiche basate su pattern
    categories = {
        'animali': [],
        'malattie_patologie': [],
        'attivita_controllo': [],
        'settori_produttivi': [],
        'tipologie_controllo': [],
        'prodotti_alimentari': [],
        'strutture_impianti': []
    }

    # Pattern migliorati per categorizzazione
    patterns = {
        'animali': ['bovini', 'suini', 'ovini', 'caprini', 'avicoli', 'pesci', 'animali', 'bestiame', 'equini', 'bufalini', 'ovicaprini', 'avicunicoli', 'acquacoltura'],
        'malattie_patologie': ['tubercolosi', 'brucellosi', 'leucosi', 'tbc', 'brc', 'leb', 'malattia', 'patogen', 'infezione', 'eradicazione'],
        'attivita_controllo': ['produzione', 'trasformazione', 'macellazione', 'controllo', 'monitoraggio', 'sorveglianza', 'eradicazione', 'lavorazione', 'confezionamento'],
        'settori_produttivi': ['stabilimento', 'azienda', 'laboratorio', 'macello', 'allevamento', 'caseificio', 'mangimificio', 'ristorazione', 'primaria'],
        'tipologie_controllo': ['ispezione', 'verifica', 'campionamento', 'analisi', 'test', 'diagnosi', 'controllo', 'indenni', 'registrat', 'riconosciut'],
        'prodotti_alimentari': ['carne', 'latte', 'formaggio', 'mangimi', 'alimenti', 'prodotti', 'sottoprodotti', 'carnr', 'lattiero'],
        'strutture_impianti': ['ambulatorio', 'veterinario', 'commerciant', 'deposito', 'stoccaggio', 'trasporto', 'vendita']
    }

    # Categorizza termini frequenti
    for term, count in term_counts.most_common(200):
        if count < 2:  # Ignora termini molto poco frequenti
            continue

        term_lower = term.lower()

        for category, pattern_list in patterns.items():
            if any(pattern in term_lower for pattern in pattern_list):
                categories[category].append((term, count))
                break

    # Stampa risultati
    print("\n🔍 TERMINI PIÙ FREQUENTI NEI DATASET (per categoria):")
    print("=" * 60)

    for category, terms in categories.items():
        if terms:
            print(f"\n📂 {category.upper().replace('_', ' ')}:")
            # Ordina per frequenza decrescente
            sorted_terms = sorted(terms, key=lambda x: x[1], reverse=True)
            for term, count in sorted_terms[:15]:  # Top 15 per categoria
                print(f"  - {term} ({count} occorrenze)")

    # Genera vocabolario migliorato
    print("\n💡 VOCABOLARIO MIGLIORATO PER LOOKUP TABLES:")
    print("=" * 60)

    print("\nversion: \"3.1\"")
    print("\nnlu:")

    for category, terms in categories.items():
        if terms:
            unique_terms = list(set([term for term, count in terms]))
            print(f"- lookup: {category}")
            print("  examples: |")
            for term in sorted(unique_terms)[:20]:  # Limita a 20 per categoria
                print(f"    - {term}")
            print()

    # Statistiche finali
    print(f"\n📈 STATISTICHE COMPLESSIVE:")
    print(f"  • Termini unici totali: {len(term_counts)}")
    print(f"  • Termini con 2+ occorrenze: {len([t for t, c in term_counts.items() if c >= 2])}")
    print(f"  • Termini categorizzati: {sum(len(terms) for terms in categories.values())}")

    # Top 30 termini più frequenti
    print(f"\n🏆 TOP 30 TERMINI PIÙ FREQUENTI:")
    print("-" * 40)
    for i, (term, count) in enumerate(term_counts.most_common(30), 1):
        print(f"{i:2d}. {term:<20} ({count} occorrenze)")

if __name__ == "__main__":
    extract_terms_from_datasets()