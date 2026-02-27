"""
Gestionarea bazei de date pentru corecții și învățare
"""

import sqlite3
import json
from datetime import datetime
from config import DATABASE_PATH


class DatabaseCorectii:
    def __init__(self):
        self.db_path = DATABASE_PATH
        self.init_db()
    
    def init_db(self):
        """Inițializează baza de date cu tabelele necesare"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Tabel pentru corecții de cuvinte
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS corectii_cuvinte (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                gresit TEXT UNIQUE NOT NULL,
                corect TEXT NOT NULL,
                context TEXT,
                frecventa INTEGER DEFAULT 1,
                data_adaugare TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                ultima_utilizare TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Tabel pentru corecții de fraze/expresii
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS corectii_fraze (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fraza_gresita TEXT UNIQUE NOT NULL,
                fraza_corecta TEXT NOT NULL,
                frecventa INTEGER DEFAULT 1,
                data_adaugare TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                ultima_utilizare TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Tabel pentru istoric transcrieri
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS istoric_transcrieri (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fisier_audio TEXT NOT NULL,
                fisier_srt TEXT,
                model_utilizat TEXT,
                limba TEXT,
                durata REAL,
                data_transcriere TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                numar_corectii_aplicate INTEGER DEFAULT 0
            )
        ''')
        
        # Tabel pentru cuvinte custom (nume proprii, termeni tehnici)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS vocabular_custom (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cuvant TEXT UNIQUE NOT NULL,
                pronuntie TEXT,
                categorie TEXT DEFAULT 'general',
                frecventa INTEGER DEFAULT 1,
                data_adaugare TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def adauga_corectie_cuvant(self, gresit, corect, context=None):
        """Adaugă sau actualizează o corecție de cuvânt"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO corectii_cuvinte (gresit, corect, context, frecventa)
                VALUES (?, ?, ?, 1)
                ON CONFLICT(gresit) DO UPDATE SET
                    corect = excluded.corect,
                    context = COALESCE(excluded.context, corectii_cuvinte.context),
                    frecventa = corectii_cuvinte.frecventa + 1,
                    ultima_utilizare = CURRENT_TIMESTAMP
            ''', (gresit.lower().strip(), corect.strip(), context))
            conn.commit()
        except Exception as e:
            print(f"Eroare la adăugarea corecției: {e}")
        finally:
            conn.close()
    
    def adauga_corectie_fraza(self, fraza_gresita, fraza_corecta):
        """Adaugă sau actualizează o corecție de frază"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO corectii_fraze (fraza_gresita, fraza_corecta, frecventa)
                VALUES (?, ?, 1)
                ON CONFLICT(fraza_gresita) DO UPDATE SET
                    fraza_corecta = excluded.fraza_corecta,
                    frecventa = corectii_fraze.frecventa + 1,
                    ultima_utilizare = CURRENT_TIMESTAMP
            ''', (fraza_gresita.lower().strip(), fraza_corecta.strip()))
            conn.commit()
        except Exception as e:
            print(f"Eroare la adăugarea corecției de frază: {e}")
        finally:
            conn.close()
    
    def adauga_cuvant_vocabular(self, cuvant, pronuntie=None, categorie='general'):
        """Adaugă un cuvânt la vocabularul custom"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO vocabular_custom (cuvant, pronuntie, categorie, frecventa)
                VALUES (?, ?, ?, 1)
                ON CONFLICT(cuvant) DO UPDATE SET
                    pronuntie = COALESCE(excluded.pronuntie, vocabular_custom.pronuntie),
                    categorie = excluded.categorie,
                    frecventa = vocabular_custom.frecventa + 1
            ''', (cuvant.lower().strip(), pronuntie, categorie))
            conn.commit()
        except Exception as e:
            print(f"Eroare la adăugarea cuvântului: {e}")
        finally:
            conn.close()
    
    def get_toate_corectiile(self):
        """Returnează toate corecțiile de cuvinte"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT gresit, corect, context, frecventa 
            FROM corectii_cuvinte 
            ORDER BY frecventa DESC, ultima_utilizare DESC
        ''')
        
        rezultate = cursor.fetchall()
        conn.close()
        
        return {r[0]: {"corect": r[1], "context": r[2], "frecventa": r[3]} for r in rezultate}
    
    def get_toate_corectiile_fraze(self):
        """Returnează toate corecțiile de fraze"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT fraza_gresita, fraza_corecta, frecventa 
            FROM corectii_fraze 
            ORDER BY frecventa DESC, ultima_utilizare DESC
        ''')
        
        rezultate = cursor.fetchall()
        conn.close()
        
        return {r[0]: {"corect": r[1], "frecventa": r[2]} for r in rezultate}
    
    def get_vocabular_custom(self):
        """Returnează vocabularul custom"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT cuvant, pronuntie, categorie 
            FROM vocabular_custom 
            ORDER BY frecventa DESC
        ''')
        
        rezultate = cursor.fetchall()
        conn.close()
        
        return rezultate
    
    def aplica_corectii(self, text):
        """Aplică toate corecțiile cunoscute pe text"""
        # Aplică corecții de fraze întâi (ordine descrescătoare după lungime)
        fraze = self.get_toate_corectiile_fraze()
        for fraza_gresita, info in sorted(fraze.items(), key=lambda x: -len(x[0])):
            text = text.replace(fraza_gresita, info["corect"])
            text = text.replace(fraza_gresita.capitalize(), info["corect"].capitalize())
        
        # Aplică corecții de cuvinte
        cuvinte = self.get_toate_corectiile()
        cuvinte_text = text.split()
        for i, cuvant in enumerate(cuvinte_text):
            cuvant_curat = cuvant.lower().strip('.,!?;:"()[]{}')
            if cuvant_curat in cuvinte:
                # Păstrează capitalizarea originală
                if cuvant[0].isupper():
                    cuvinte_text[i] = cuvinte[cuvant_curat]["corect"].capitalize()
                else:
                    cuvinte_text[i] = cuvinte[cuvant_curat]["corect"]
        
        return ' '.join(cuvinte_text)
    
    def sterge_corectie_cuvant(self, gresit):
        """Șterge o corecție de cuvânt"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM corectii_cuvinte WHERE gresit = ?', (gresit.lower().strip(),))
        conn.commit()
        conn.close()
    
    def sterge_corectie_fraza(self, fraza_gresita):
        """Șterge o corecție de frază"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM corectii_fraze WHERE fraza_gresita = ?', (fraza_gresita.lower().strip(),))
        conn.commit()
        conn.close()
    
    def inregistreaza_transcriere(self, fisier_audio, fisier_srt, model, limba, durata, numar_corectii):
        """Înregistrează o transcriere în istoric"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO istoric_transcrieri 
            (fisier_audio, fisier_srt, model_utilizat, limba, durata, numar_corectii_aplicate)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (fisier_audio, fisier_srt, model, limba, durata, numar_corectii))
        
        conn.commit()
        conn.close()
    
    def get_istoric(self, limit=50):
        """Returnează istoricul transcrierilor"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT fisier_audio, fisier_srt, model_utilizat, limba, 
                   durata, numar_corectii_aplicate, data_transcriere
            FROM istoric_transcrieri
            ORDER BY data_transcriere DESC
            LIMIT ?
        ''', (limit,))
        
        rezultate = cursor.fetchall()
        conn.close()
        
        return rezultate
    
    def export_corectii(self, fisier_json):
        """Exportă toate corecțiile într-un fișier JSON"""
        data = {
            "cuvinte": self.get_toate_corectiile(),
            "fraze": self.get_toate_corectiile_fraze(),
            "vocabular": self.get_vocabular_custom()
        }
        
        with open(fisier_json, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def import_corectii(self, fisier_json):
        """Importă corecții dintr-un fișier JSON"""
        with open(fisier_json, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        if "cuvinte" in data:
            for gresit, info in data["cuvinte"].items():
                self.adauga_corectie_cuvant(gresit, info["corect"], info.get("context"))
        
        if "fraze" in data:
            for fraza_gresita, info in data["fraze"].items():
                self.adauga_corectie_fraza(fraza_gresita, info["corect"])
        
        if "vocabular" in data:
            for item in data["vocabular"]:
                if len(item) >= 3:
                    self.adauga_cuvant_vocabular(item[0], item[1], item[2])
                elif len(item) >= 2:
                    self.adauga_cuvant_vocabular(item[0], item[1])
                else:
                    self.adauga_cuvant_vocabular(item[0])