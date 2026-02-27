#!/bin/bash

echo "==========================================="
echo "   Whisper Transcrier - cu Învățare"
echo "==========================================="
echo ""

# Verifică dacă Python e instalat
if ! command -v python3 &> /dev/null; then
    echo "[EROARE] Python3 nu a fost găsit!"
    echo ""
    echo "Te rog să instalezi Python:"
    echo "  Ubuntu/Debian: sudo apt install python3 python3-pip"
    echo "  macOS: brew install python3"
    echo "  Sau de la: https://python.org/downloads"
    echo ""
    read -p "Apasă Enter pentru a ieși..."
    exit 1
fi

echo "Python detectat:"
python3 --version
echo ""

# Verifică dependențele
echo "Verificare dependențe..."
if ! python3 -c "import whisper, torch, srt" 2>/dev/null; then
    echo "[INFO] Instalare dependențe..."
    pip3 install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "[EROARE] Nu s-au putut instala dependențele!"
        read -p "Apasă Enter pentru a ieși..."
        exit 1
    fi
fi

echo "Dependențe OK"
echo ""
echo "==========================================="
echo "Pornire aplicație..."
echo "==========================================="
echo ""

python3 main.py

if [ $? -ne 0 ]; then
    echo ""
    echo "[EROARE] Aplicația s-a închis cu erori!"
    read -p "Apasă Enter pentru a ieși..."
fi

exit 0