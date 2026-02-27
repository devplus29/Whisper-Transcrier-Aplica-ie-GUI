#!/usr/bin/env python3
"""
Whisper Transcrier - Aplicație de transcriere audio cu învățare

Această aplicație folosește OpenAI Whisper pentru a transcrie fișiere audio
și are capacitatea de a "învăța" corecții pentru a îmbunătăți transcrierile
viitoare.

Pentru Visual Studio Code:
1. Deschide folderul în VS Code
2. Creează un terminal (Ctrl+`)
3. Rulează: python main.py
"""

import sys
import os

# Verifică dependențele
try:
    import whisper
    import torch
    import srt
except ImportError as e:
    print("=" * 60)
    print("EROARE: Lipsește o dependență!")
    print("=" * 60)
    print(f"\n{str(e)}")
    print("\nTe rog să instalezi dependențele rulând:")
    print("  pip install -r requirements.txt")
    print("\nSau:")
    print("  pip install openai-whisper torch srt numpy tqdm ffmpeg-python pydub soundfile")
    print("=" * 60)
    sys.exit(1)

# Verifică FFmpeg
try:
    import subprocess
    result = subprocess.run(['ffmpeg', '-version'], capture_output=True, text=True)
    if result.returncode != 0:
        raise Exception("FFmpeg nu e disponibil")
except Exception:
    print("=" * 60)
    print("AVERTISMENT: FFmpeg nu a fost găsit!")
    print("=" * 60)
    print("\nFFmpeg este necesar pentru procesarea fișierelor audio.")
    print("\nInstalare FFmpeg:")
    print("  Windows: https://ffmpeg.org/download.html")
    print("  sau: winget install Gyan.FFmpeg")
    print("  Linux: sudo apt install ffmpeg")
    print("  macOS: brew install ffmpeg")
    print("=" * 60)
    print("\nContinuăm oricum...")
    print("=" * 60)

from gui import main

if __name__ == "__main__":
    print("=" * 60)
    print("  Whisper Transcrier - cu Învățare")
    print("=" * 60)
    print("\nPornire aplicație...")
    print("\nFuncționalități:")
    print("  ✓ Transcriere audio în text")
    print("  ✓ Export fișiere SRT (subtitrări)")
    print("  ✓ Sistem de corecții care învață")
    print("  ✓ Vocabular custom")
    print("  ✓ Istoric transcrieri")
    print("=" * 60)
    
    main()