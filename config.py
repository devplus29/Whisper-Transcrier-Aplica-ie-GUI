"""
Configurări pentru aplicația de transcriere Whisper
"""

import os

# Căi și directoare
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_PATH = os.path.join(BASE_DIR, "corectii.db")
MODELE_DIR = os.path.join(BASE_DIR, "modele")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

# Creează directoarele dacă nu există
os.makedirs(MODELE_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Setări Whisper
MODELE_DISPONIBILE = {
    "tiny": "Cel mai rapid, precizie bazică",
    "base": "Rapid, precizie decentă",
    "small": "Echilibrat viteză/precizie",
    "medium": "Bun precizie",
    "large": "Cel mai bun precizie, lent",
    "large-v2": "Versiunea 2 large",
    "large-v3": "Cea mai recentă versiune"
}

MODEL_DEFAULT = "medium"

# Setări limbă
LIMBA_DEFAULT = "ro"  # Română

# Setări SRT
MAX_CARACTERE_PER_RAND = 40
MAX_RANDURI_PER_SUBTITRU = 2
DURATIE_MINIMA_SUBTITRU = 1.0  # secunde
DURATIE_MAXIMA_SUBTITRU = 7.0  # secunde