"""
Modul pentru transcrierea audio folosind Whisper
"""

import whisper
import srt
from datetime import timedelta
import os
import torch
from config import MODELE_DISPONIBILE, MODEL_DEFAULT, MAX_CARACTERE_PER_RAND, \
                   MAX_RANDURI_PER_SUBTITRU, DURATIE_MINIMA_SUBTITRU, DURATIE_MAXIMA_SUBTITRU
from database import DatabaseCorectii


class WhisperTranscriber:
    def __init__(self, model_name=None, device=None):
        self.model_name = model_name or MODEL_DEFAULT
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.model = None
        self.db = DatabaseCorectii()
        self.progress_callback = None
        
    def incarca_model(self, progress_callback=None):
        """Încarcă modelul Whisper specificat"""
        if progress_callback:
            progress_callback(0, f"Încărcare model {self.model_name}...")
        
        print(f"Încarc modelul {self.model_name} pe {self.device}...")
        self.model = whisper.load_model(self.model_name).to(self.device)
        
        if progress_callback:
            progress_callback(100, f"Model {self.model_name} încărcat!")
        
        return self.model
    
    def set_progress_callback(self, callback):
        """Setează funcția de callback pentru progres"""
        self.progress_callback = callback
    
    def update_progress(self, procent, mesaj):
        """Actualizează progresul"""
        if self.progress_callback:
            self.progress_callback(procent, mesaj)
    
    def transcrie(self, fisier_audio, limba="ro", aplic_corectii=True):
        """
        Transcrie un fișier audio
        
        Args:
            fisier_audio: Calea către fișierul audio
            limba: Codul limbii (ro, en, etc.)
            aplic_corectii: Dacă să aplice corecțiile din baza de date
            
        Returns:
            dict: Rezultatul transcrierii cu segments, text, etc.
        """
        if self.model is None:
            self.incarca_model()
        
        self.update_progress(10, "Pregătire fișier audio...")
        
        # Opțiuni pentru transcriere
        options = {
            "language": limba,
            "task": "transcribe",
            "verbose": False
        }
        
        self.update_progress(30, "Transcriere în curs... (poate dura ceva timp)")
        
        # Efectuează transcrierea
        result = self.model.transcribe(fisier_audio, **options)
        
        self.update_progress(80, "Procesare rezultate...")
        
        # Aplică corecțiile dacă e cazul
        numar_corectii = 0
        if aplic_corectii:
            for segment in result["segments"]:
                text_original = segment["text"]
                text_corectat = self.db.aplica_corectii(text_original)
                if text_original != text_corectat:
                    numar_corectii += 1
                segment["text"] = text_corectat
            
            # Recreează textul complet
            result["text"] = " ".join([s["text"] for s in result["segments"]])
        
        self.update_progress(100, "Transcriere completă!")
        
        return result, numar_corectii
    
    def genereaza_srt(self, segments, fisier_iesire=None):
        """
        Generează subtitrări SRT din segmentele de transcriere
        
        Args:
            segments: Lista de segmente de la Whisper
            fisier_iesire: Calea pentru fișierul SRT (opțional)
            
        Returns:
            str: Conținutul SRT sau calea fișierului
        """
        subtitrari = []
        index = 1
        
        for segment in segments:
            start = segment["start"]
            end = segment["end"]
            text = segment["text"].strip()
            
            if not text:
                continue
            
            # Împarte textul în mai multe subtitrări dacă e prea lung
            bucati_text = self._imparte_text(text)
            
            durata_totala = end - start
            durata_per_bucata = durata_totala / len(bucati_text)
            
            for i, bucata in enumerate(bucati_text):
                bucata_start = start + (i * durata_per_bucata)
                bucata_end = bucata_start + durata_per_bucata
                
                # Asigură durata minimă
                if bucata_end - bucata_start < DURATIE_MINIMA_SUBTITRU:
                    bucata_end = bucata_start + DURATIE_MINIMA_SUBTITRU
                
                # Limitează durata maximă
                if bucata_end - bucata_start > DURATIE_MAXIMA_SUBTITRU:
                    bucata_end = bucata_start + DURATIE_MAXIMA_SUBTITRU
                
                subtitrare = srt.Subtitle(
                    index=index,
                    start=timedelta(seconds=bucata_start),
                    end=timedelta(seconds=bucata_end),
                    content=bucata
                )
                subtitrari.append(subtitrare)
                index += 1
        
        # Generează conținutul SRT
        srt_content = srt.compose(subtitrari)
        
        # Salvează în fișier dacă e specificat
        if fisier_iesire:
            with open(fisier_iesire, 'w', encoding='utf-8') as f:
                f.write(srt_content)
            return fisier_iesire
        
        return srt_content
    
    def _imparte_text(self, text):
        """
        Împarte textul în bucăți care încap pe ecran
        
        Args:
            text: Textul de împărțit
            
        Returns:
            list: Lista de bucăți de text
        """
        cuvinte = text.split()
        bucati = []
        bucata_curenta = []
        
        for cuvant in cuvinte:
            bucata_curenta.append(cuvant)
            
            # Verifică dacă bucata curentă e prea lungă
            text_bucata = ' '.join(bucata_curenta)
            if len(text_bucata) > MAX_CARACTERE_PER_RAND * MAX_RANDURI_PER_SUBTITRU:
                # Găsește ultimul spațiu pentru a nu tăia cuvinte
                if len(bucata_curenta) > 1:
                    bucata_curenta.pop()
                    bucati.append(' '.join(bucata_curenta))
                    bucata_curenta = [cuvant]
                else:
                    bucati.append(text_bucata)
                    bucata_curenta = []
        
        # Adaugă bucata rămasă
        if bucata_curenta:
            bucati.append(' '.join(bucata_curenta))
        
        return bucati if bucati else [text]
    
    def schimba_model(self, model_name):
        """Schimbă modelul Whisper utilizat"""
        if model_name in MODELE_DISPONIBILE:
            self.model_name = model_name
            self.model = None  # Va fi reîncărcat la următoarea transcriere
            return True
        return False
    
    def get_info_model(self):
        """Returnează informații despre modelul curent"""
        return {
            "nume": self.model_name,
            "descriere": MODELE_DISPONIBILE.get(self.model_name, "Necunoscut"),
            "device": self.device,
            "incarcat": self.model is not None
        }