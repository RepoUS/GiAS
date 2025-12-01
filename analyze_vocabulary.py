#!/usr/bin/env python3
"""
Script per analizzare automaticamente i termini nei dataset
e suggerire miglioramenti ai vocabolari specializzati
"""

import pandas as pd
import re
from collections import Counter
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize

# Download required NLTK data (run once)
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

def clean_text(text):
    """Pulisce e normalizza il testo"""
    if pd.isna(text):
        return ""

    # Converti in minuscolo
    text = str(text).lower()

    # Rimuovi caratteri speciali ma mantieni spazi e lettere
    text = re.sub(r'[^a-zA-Z\s]', ' ', text)

    # Rimuovi spazi multipli
    text = re.sub(r'\s+', ' ', text).strip()

    return text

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

    # Stopwords italiane
    stop_words = set(stopwords.words('italian'))
    stop_words.update(['di', 'per', 'in', 'con', 'da', 'su', 'a', 'e', 'il', 'la', 'le', 'gli', 'lo', 'del', 'della', 'delle', 'dei', 'degli', 'al', 'alla', 'alle', 'ai', 'agli'])

    all_terms = []

    # Analizza piani di monitoraggio
    for col in ['descrizione', 'descrizione-2']:
        if col in piani_df.columns:
            for text in piani_df[col].dropna():
                cleaned = clean_text(text)
                words = word_tokenize(cleaned, language='italian')
                words = [w for w in words if len(w) > 2 and w not in stop_words]
                all_terms.extend(words)

    # Analizza attività
    for col in ['MACROAREA', 'AGGREGAZIONE', 'LINEA DI ATTIVITA']:
        if col in attivita_df.columns:
            for text in attivita_df[col].dropna():
                cleaned = clean_text(text)
                words = word_tokenize(cleaned, language='italian')
                words = [w for w in words if len(w) > 2 and w not in stop_words]
                all_terms.extend(words)

    # Conta frequenze
    term_counts = Counter(all_terms)

    # Categorie automatiche basate su pattern
    categories = {
        'animali': [],
        'malattie': [],
        'attivita': [],
        'settori': [],
        'controlli': [],
        'prodotti': []
    }

    # Pattern per categorizzazione automatica
    animal_patterns = ['bovini', 'suini', 'ovini', 'caprini', 'avicoli', 'pesci', 'animali', 'bestiame', 'equini', 'bufalini']
    disease_patterns = ['tubercolosi', 'brucellosi', 'leucosi', 'tbc', 'brc', 'leb', 'malattia', 'patogen', 'infezione']
    activity_patterns = ['produzione', 'trasformazione', 'macellazione', 'controllo', 'monitoraggio', 'sorveglianza', 'eradicazione']
    sector_patterns = ['stabilimento', 'azienda', 'laboratorio', 'macello', 'allevamento', 'caseificio', 'mangimificio']
    control_patterns = ['ispezione', 'verifica', 'campionamento', 'analisi', 'test', 'diagnosi', 'controllo']
    product_patterns = ['carne', 'latte', 'formaggio', 'mangimi', 'alimenti', 'prodotti', 'sottoprodotti']

    # Categorizza termini frequenti (top 100)
    for term, count in term_counts.most_common(100):
        if count < 3:  # Ignora termini poco frequenti
            continue

        term_lower = term.lower()

        if any(pattern in term_lower for pattern in animal_patterns):
            categories['animali'].append(term)
        elif any(pattern in term_lower for pattern in disease_patterns):
            categories['malattie'].append(term)
        elif any(pattern in term_lower for pattern in activity_patterns):
            categories['attivita'].append(term)
        elif any(pattern in term_lower for pattern in sector_patterns):
            categories['settori'].append(term)
        elif any(pattern in term_lower for pattern in control_patterns):
            categories['controlli'].append(term)
        elif any(pattern in term_lower for pattern in product_patterns):
            categories['prodotti'].append(term)

    # Stampa risultati
    print("\n🔍 TERMINI PIÙ FREQUENTI NEI DATASET:")
    print("=" * 50)

    for category, terms in categories.items():
        if terms:
            print(f"\n📂 {category.upper()}:")
            for term in sorted(set(terms)):
                count = term_counts[term]
                print(f"  - {term} ({count} occorrenze)")

    # Genera suggerimenti per lookup tables
    print("\n💡 SUGGERIMENTI PER LOOKUP TABLES:")
    print("=" * 50)

    for category, terms in categories.items():
        if terms:
            unique_terms = sorted(set(terms))
            print(f"\n- lookup: {category}")
            print("  examples: |")
            for term in unique_terms[:10]:  # Limita a 10 per categoria
                print(f"    - {term}")

    print(f"\n📈 STATISTICHE:")
    print(f"  • Termini unici totali: {len(term_counts)}")
    print(f"  • Termini con 3+ occorrenze: {len([t for t, c in term_counts.items() if c >= 3])}")
    print(f"  • Termini categorizzati: {sum(len(terms) for terms in categories.values())}")

if __name__ == "__main__":
    extract_terms_from_datasets()