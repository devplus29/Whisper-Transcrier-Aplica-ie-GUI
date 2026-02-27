# Whisper Transcrier - cu Învățare

## 📸 Interfața aplicației

<p align="center">
  <img src="whisper.png" width="900">
</p>

Aplicație desktop pentru transcrierea fișierelor audio în text și subtitrări SRT, cu sistem de învățare care îmbunătățește precizia transcrierilor prin corecții personalizate.

## Caracteristici

- **Transcriere audio** folosind modelele OpenAI Whisper
- **Export SRT** - generează fișiere de subtitrări sincronizate
- **Sistem de învățare** - învață din corecțiile tale pentru transcrieri mai bune
- **Vocabular custom** - adaugă nume proprii și termeni tehnici
- **Interfață grafică** - ușor de folosit, nu necesită cunoștințe tehnice
- **Suport multiple limbi** - inclusiv Română, Engleză, Germană, Franceză, etc.

## Instalare

### 1. Cerințe preliminare

- **Python 3.8 sau mai nou**: [python.org/downloads](https://python.org/downloads)
- **FFmpeg**: Necesar pentru procesarea audio
  - **Windows**: `winget install Gyan.FFmpeg` sau descarcă de la [ffmpeg.org](https://ffmpeg.org/download.html)
  - **Linux**: `sudo apt install ffmpeg`
  - **macOS**: `brew install ffmpeg`

### 2. Instalare aplicație

```bash
# Clonează sau descarcă folderul aplicației
cd whisper_transcrier

# Instalează dependențele
pip install -r requirements.txt
```

### 3. Utilizare cu Visual Studio Code

1. **Deschide folderul** în VS Code: `File → Open Folder → selectează whisper_transcrier`
2. **Deschide terminalul**: `` Ctrl + ` `` (backtick)
3. **Rulează aplicația**:
   ```bash
   python main.py
   ```

## Ghid de utilizare

### Transcriere audio

1. Deschide tab-ul **"Transcriere"**
2. Apasă **"Selectează Fișier"** și alege fișierul audio
3. Alege **modelul** (recomandat: `medium` pentru echilibru viteză/precizie)
4. Selectează **limba** (română = `ro`)
5. Apasă **"Începe Transcrierea"**
6. Așteaptă finalizarea (poate dura câteva minute)
7. Salvează rezultatul ca **SRT** sau **TXT**

### Modele disponibile

| Model | Viteză | Precizie | Utilizare |
|-------|--------|----------|-----------|
| tiny | Foarte rapid | Bazică | Teste rapide |
| base | Rapid | Decentă | Scurte |
| small | Medie | Bună | Utilizare generală |
| **medium** | Medie | **Foarte bună** | **Recomandat** |
| large | Lent | Excelentă | Când calitatea e critică |

### Sistem de corecții (Învățare)

Aplicația învață din corecțiile tale pentru a îmbunătăți transcrierile viitoare:

#### Adăugare corecție manuală

1. Mergi la tab-ul **"Corecții & Învățare"**
2. Alege tipul: **Cuvânt** sau **Frază/Expresie**
3. Completează:
   - **Greșit**: ce transcrie greșit Whisper
   - **Corect**: forma corectă
   - **Context** (opțional): ajută la identificare
4. Apasă **"Adaugă Corecția"**

#### Corectare rapidă din transcriere

1. După transcriere, apasă **"Corectează Textul"**
2. Editează textul direct
3. Folosește secțiunea **"Adaugă Corecție Rapidă"** pentru a adăuga corecții
4. Apasă **"Salvează Modificările"**

#### Exemple de corecții utile

| Tip | Greșit | Corect |
|-----|--------|--------|
| Nume | "maria popescu" | "Maria Popescu" |
| Termeni tehnici | "javascrip" | "JavaScript" |
| Abrevieri | "de exemplu" | "de ex." |
| Fraze | "în concluzie putem spune" | "în concluzie," |

### Vocabular Custom

Adaugă cuvinte specifice domeniului tău:

1. Mergi la tab-ul **"Vocabular Custom"**
2. Adaugă cuvinte precum:
   - **Nume proprii**: companii, persoane, locuri
   - **Termeni tehnici**: din industria ta
   - **Abrevieri**: specifice domeniului
3. Poți adăuga și **pronunție** fonetică (opțional)

### Export/Import corecții

- **Exportă Corecții**: salvează toate corecțiile într-un fișier JSON
- **Importă Corecții**: încarcă corecții dintr-un fișier JSON
- Util pentru:
  - Backup
  - Partajare cu echipa
  - Transfer pe alt calculator

## Structura fișierelor

```
whisper_transcrier/
├── main.py              # Punct de intrare
├── gui.py               # Interfața grafică
├── transcriber.py       # Logica Whisper
├── database.py          # Baza de date SQLite
├── config.py            # Configurări
├── requirements.txt     # Dependențe Python
├── corectii.db          # Baza de date (creată automat)
├── modele/              # Modele Whisper descărcate
└── output/              # Fișiere exportate
```

## Depanare

### "ModuleNotFoundError"

```bash
# Reinstalează dependențele
pip install --upgrade -r requirements.txt
```

### "FFmpeg not found"

```bash
# Verifică instalarea
ffmpeg -version

# Dacă nu funcționează, adaugă la PATH sau reinstalează
```

### Transcrierea e foarte lentă

- Folosește un model mai mic (`small` în loc de `large`)
- Verifică dacă GPU-ul e folosit: ar trebui să vadă "cuda" la pornire
- Pentru CPU, așteaptă mai mult sau redu calitatea audio

### Calitatea transcrierii e slabă

- Încearcă modelul `large` sau `large-v3`
- Adaugă corecții pentru cuvintele greșite frecvent
- Adaugă termeni în vocabularul custom
- Asigură-te că audio-ul e clar (fără zgomot de fundal)

## Comenzi rapide în VS Code

| Comandă | Scurtătură |
|---------|-----------|
| Deschide terminal | `` Ctrl + ` `` |
| Rulează Python | `F5` sau `Ctrl+F5` |
| Formatează cod | `Shift+Alt+F` |

## Licență

Această aplicație folosește OpenAI Whisper sub licența MIT.

## Resurse utile

- [OpenAI Whisper GitHub](https://github.com/openai/whisper)
- [Documentație Whisper](https://github.com/openai/whisper/blob/main/README.md)
- [FFmpeg](https://ffmpeg.org/)
