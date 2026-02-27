"""
Interfața grafică pentru aplicația de transcriere Whisper
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
import os
from datetime import datetime
from transcriber import WhisperTranscriber
from database import DatabaseCorectii
from config import MODELE_DISPONIBILE, MODEL_DEFAULT, LIMBA_DEFAULT, OUTPUT_DIR


class WhisperGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Whisper Transcrier - cu Învățare")
        self.root.geometry("1000x800")
        self.root.minsize(900, 700)
        
        # Inițializează componentele
        self.db = DatabaseCorectii()
        self.transcriber = None
        self.fisier_curent = None
        self.transcriere_curenta = None
        
        # Stil
        self.style = ttk.Style()
        self.style.configure('Title.TLabel', font=('Helvetica', 16, 'bold'))
        self.style.configure('Header.TLabel', font=('Helvetica', 12, 'bold'))
        self.style.configure('Action.TButton', font=('Helvetica', 11))
        
        self.creaza_interfata()
        
    def creaza_interfata(self):
        """Creează toate elementele interfeței"""
        # Frame principal cu padding
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configurare grid
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        # === TITLU ===
        titlu = ttk.Label(main_frame, text="Whisper Transcrier Audio → SRT", 
                         style='Title.TLabel')
        titlu.grid(row=0, column=0, pady=(0, 20), sticky=tk.W)
        
        # === NOTEBOOK (Tab-uri) ===
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        
        # Tab 1: Transcriere
        self.tab_transcriere = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(self.tab_transcriere, text=" Transcriere ")
        self.creaza_tab_transcriere()
        
        # Tab 2: Corecții
        self.tab_corectii = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(self.tab_corectii, text=" Corecții & Învățare ")
        self.creaza_tab_corectii()
        
        # Tab 3: Vocabular
        self.tab_vocabular = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(self.tab_vocabular, text=" Vocabular Custom ")
        self.creaza_tab_vocabular()
        
        # Tab 4: Istoric
        self.tab_istoric = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(self.tab_istoric, text=" Istoric ")
        self.creaza_tab_istoric()
        
        # === STATUS BAR ===
        self.status_frame = ttk.Frame(main_frame)
        self.status_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(10, 0))
        
        self.status_label = ttk.Label(self.status_frame, text="Gata")
        self.status_label.pack(side=tk.LEFT)
        
        self.progress = ttk.Progressbar(self.status_frame, mode='determinate', length=200)
        self.progress.pack(side=tk.RIGHT)
        
    def creaza_tab_transcriere(self):
        """Creează tab-ul pentru transcriere"""
        self.tab_transcriere.columnconfigure(0, weight=1)
        self.tab_transcriere.rowconfigure(3, weight=1)
        
        # === SECȚIUNE SELECTARE FIȘIER ===
        frame_fisier = ttk.LabelFrame(self.tab_transcriere, text="Fișier Audio", padding="10")
        frame_fisier.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        frame_fisier.columnconfigure(0, weight=1)
        
        self.eticheta_fisier = ttk.Label(frame_fisier, text="Niciun fișier selectat")
        self.eticheta_fisier.grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        
        btn_selectare = ttk.Button(frame_fisier, text="Selectează Fișier", 
                                   command=self.selecteaza_fisier)
        btn_selectare.grid(row=0, column=1, padx=5)
        
        # === SECȚIUNE OPȚIUNI ===
        frame_optiuni = ttk.LabelFrame(self.tab_transcriere, text="Opțiuni", padding="10")
        frame_optiuni.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        
        # Model
        ttk.Label(frame_optiuni, text="Model:").grid(row=0, column=0, sticky=tk.W, padx=5)
        self.combo_model = ttk.Combobox(frame_optiuni, 
                                        values=list(MODELE_DISPONIBILE.keys()), 
                                        state="readonly", width=15)
        self.combo_model.set(MODEL_DEFAULT)
        self.combo_model.grid(row=0, column=1, sticky=tk.W, padx=5)
        
        self.label_descriere_model = ttk.Label(frame_optiuni, 
                                               text=MODELE_DISPONIBILE[MODEL_DEFAULT],
                                               foreground="gray")
        self.label_descriere_model.grid(row=0, column=2, sticky=tk.W, padx=10)
        self.combo_model.bind('<<ComboboxSelected>>', self.on_model_change)
        
        # Limbă
        ttk.Label(frame_optiuni, text="Limbă:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        self.combo_limba = ttk.Combobox(frame_optiuni, 
                                        values=["ro - Română", "en - Engleză", 
                                               "de - Germană", "fr - Franceză",
                                               "it - Italiană", "es - Spaniolă",
                                               "auto - Detectare automată"], 
                                        state="readonly", width=20)
        self.combo_limba.set("ro - Română")
        self.combo_limba.grid(row=1, column=1, sticky=tk.W, padx=5, pady=5)
        
        # Checkbox corecții
        self.var_corectii = tk.BooleanVar(value=True)
        ttk.Checkbutton(frame_optiuni, text="Aplică corecțiile învățate", 
                       variable=self.var_corectii).grid(row=1, column=2, sticky=tk.W, padx=10, pady=5)
        
        # === BUTON TRANSCRIERE ===
        self.btn_transcrie = ttk.Button(self.tab_transcriere, text="Începe Transcrierea", 
                                       command=self.incepe_transcrierea, 
                                       style='Action.TButton')
        self.btn_transcrie.grid(row=2, column=0, pady=15)
        self.btn_transcrie.config(state='disabled')
        
        # === REZULTAT ===
        frame_rezultat = ttk.LabelFrame(self.tab_transcriere, text="Rezultat Transcriere", padding="10")
        frame_rezultat.grid(row=3, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        frame_rezultat.columnconfigure(0, weight=1)
        frame_rezultat.rowconfigure(0, weight=1)
        
        self.text_rezultat = scrolledtext.ScrolledText(frame_rezultat, wrap=tk.WORD, 
                                                       height=15, font=('Consolas', 10))
        self.text_rezultat.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Butoane acțiuni
        frame_actiuni = ttk.Frame(frame_rezultat)
        frame_actiuni.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(10, 0))
        
        self.btn_salveaza_srt = ttk.Button(frame_actiuni, text="Salvează ca SRT", 
                                          command=self.salveaza_srt, state='disabled')
        self.btn_salveaza_srt.pack(side=tk.LEFT, padx=5)
        
        self.btn_salveaza_txt = ttk.Button(frame_actiuni, text="Salvează ca TXT", 
                                          command=self.salveaza_txt, state='disabled')
        self.btn_salveaza_txt.pack(side=tk.LEFT, padx=5)
        
        self.btn_corecteaza = ttk.Button(frame_actiuni, text="Corectează Textul", 
                                        command=self.deschide_fereastra_corectii, state='disabled')
        self.btn_corecteaza.pack(side=tk.LEFT, padx=5)
        
    def creaza_tab_corectii(self):
        """Creează tab-ul pentru gestionarea corecțiilor"""
        self.tab_corectii.columnconfigure(0, weight=1)
        self.tab_corectii.rowconfigure(1, weight=1)
        
        # === ADAUGĂ CORECȚIE ===
        frame_adauga = ttk.LabelFrame(self.tab_corectii, text="Adaugă Corecție Nouă", padding="10")
        frame_adauga.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        
        # Radio buttons pentru tip corecție
        self.tip_corectie = tk.StringVar(value="cuvant")
        ttk.Radiobutton(frame_adauga, text="Cuvânt", variable=self.tip_corectie, 
                       value="cuvant").grid(row=0, column=0, padx=5)
        ttk.Radiobutton(frame_adauga, text="Frază/Expresie", variable=self.tip_corectie, 
                       value="fraza").grid(row=0, column=1, padx=5)
        
        # Câmpuri de intrare
        ttk.Label(frame_adauga, text="Greșit:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.entry_gresit = ttk.Entry(frame_adauga, width=40)
        self.entry_gresit.grid(row=1, column=1, sticky=tk.W, padx=5, pady=5)
        
        ttk.Label(frame_adauga, text="Corect:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.entry_corect = ttk.Entry(frame_adauga, width=40)
        self.entry_corect.grid(row=2, column=1, sticky=tk.W, padx=5, pady=5)
        
        ttk.Label(frame_adauga, text="Context:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.entry_context = ttk.Entry(frame_adauga, width=40)
        self.entry_context.grid(row=3, column=1, sticky=tk.W, padx=5, pady=5)
        ttk.Label(frame_adauga, text="(opțional - ajută la identificare)", 
                 foreground="gray").grid(row=3, column=2, sticky=tk.W, padx=5)
        
        btn_adauga = ttk.Button(frame_adauga, text="Adaugă Corecția", 
                               command=self.adauga_corectie)
        btn_adauga.grid(row=4, column=1, sticky=tk.W, pady=10)
        
        # === LISTA CORECȚII ===
        frame_lista = ttk.LabelFrame(self.tab_corectii, text="Corecții Salvate", padding="10")
        frame_lista.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        frame_lista.columnconfigure(0, weight=1)
        frame_lista.rowconfigure(0, weight=1)
        
        # Treeview pentru corecții
        columns = ('gresit', 'corect', 'frecventa', 'tip')
        self.tree_corectii = ttk.Treeview(frame_lista, columns=columns, show='headings')
        
        self.tree_corectii.heading('gresit', text='Greșit')
        self.tree_corectii.heading('corect', text='Corect')
        self.tree_corectii.heading('frecventa', text='Frecvență')
        self.tree_corectii.heading('tip', text='Tip')
        
        self.tree_corectii.column('gresit', width=200)
        self.tree_corectii.column('corect', width=200)
        self.tree_corectii.column('frecventa', width=80)
        self.tree_corectii.column('tip', width=80)
        
        scrollbar = ttk.Scrollbar(frame_lista, orient=tk.VERTICAL, 
                                 command=self.tree_corectii.yview)
        self.tree_corectii.configure(yscrollcommand=scrollbar.set)
        
        self.tree_corectii.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Butoane pentru corecții
        frame_btn_corectii = ttk.Frame(frame_lista)
        frame_btn_corectii.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)
        
        ttk.Button(frame_btn_corectii, text="Șterge Selectat", 
                  command=self.sterge_corectie_selectata).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_btn_corectii, text="Reîncarcă Lista", 
                  command=self.incarca_corectii).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_btn_corectii, text="Exportă Corecții", 
                  command=self.exporta_corectii).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_btn_corectii, text="Importă Corecții", 
                  command=self.importa_corectii).pack(side=tk.LEFT, padx=5)
        
        # Încarcă corecțiile existente
        self.incarca_corectii()
        
    def creaza_tab_vocabular(self):
        """Creează tab-ul pentru vocabular custom"""
        self.tab_vocabular.columnconfigure(0, weight=1)
        self.tab_vocabular.rowconfigure(1, weight=1)
        
        # === ADAUGĂ CUVÂNT ===
        frame_adauga = ttk.LabelFrame(self.tab_vocabular, text="Adaugă Cuvânt la Vocabular", padding="10")
        frame_adauga.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        
        ttk.Label(frame_adauga, text="Cuvânt:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.entry_vocab_cuvant = ttk.Entry(frame_adauga, width=40)
        self.entry_vocab_cuvant.grid(row=0, column=1, sticky=tk.W, padx=5, pady=5)
        
        ttk.Label(frame_adauga, text="Pronunție:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.entry_vocab_pronuntie = ttk.Entry(frame_adauga, width=40)
        self.entry_vocab_pronuntie.grid(row=1, column=1, sticky=tk.W, padx=5, pady=5)
        ttk.Label(frame_adauga, text="(opțional - fonetic)", foreground="gray").grid(row=1, column=2, sticky=tk.W)
        
        ttk.Label(frame_adauga, text="Categorie:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.entry_vocab_categorie = ttk.Entry(frame_adauga, width=40)
        self.entry_vocab_categorie.grid(row=2, column=1, sticky=tk.W, padx=5, pady=5)
        self.entry_vocab_categorie.insert(0, "general")
        
        btn_adauga_vocab = ttk.Button(frame_adauga, text="Adaugă la Vocabular", 
                                     command=self.adauga_vocabular)
        btn_adauga_vocab.grid(row=3, column=1, sticky=tk.W, pady=10)
        
        # === LISTA VOCABULAR ===
        frame_lista = ttk.LabelFrame(self.tab_vocabular, text="Vocabular Salvat", padding="10")
        frame_lista.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        frame_lista.columnconfigure(0, weight=1)
        frame_lista.rowconfigure(0, weight=1)
        
        columns = ('cuvant', 'pronuntie', 'categorie')
        self.tree_vocabular = ttk.Treeview(frame_lista, columns=columns, show='headings')
        
        self.tree_vocabular.heading('cuvant', text='Cuvânt')
        self.tree_vocabular.heading('pronuntie', text='Pronunție')
        self.tree_vocabular.heading('categorie', text='Categorie')
        
        self.tree_vocabular.column('cuvant', width=250)
        self.tree_vocabular.column('pronuntie', width=200)
        self.tree_vocabular.column('categorie', width=150)
        
        scrollbar = ttk.Scrollbar(frame_lista, orient=tk.VERTICAL, 
                                 command=self.tree_vocabular.yview)
        self.tree_vocabular.configure(yscrollcommand=scrollbar.set)
        
        self.tree_vocabular.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Butoane
        frame_btn_vocab = ttk.Frame(frame_lista)
        frame_btn_vocab.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)
        
        ttk.Button(frame_btn_vocab, text="Șterge Selectat", 
                  command=self.sterge_vocab_selectat).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_btn_vocab, text="Reîncarcă Lista", 
                  command=self.incarca_vocabular).pack(side=tk.LEFT, padx=5)
        
        # Încarcă vocabularul
        self.incarca_vocabular()
        
    def creaza_tab_istoric(self):
        """Creează tab-ul pentru istoric"""
        self.tab_istoric.columnconfigure(0, weight=1)
        self.tab_istoric.rowconfigure(0, weight=1)
        
        frame_istoric = ttk.LabelFrame(self.tab_istoric, text="Istoric Transcrieri", padding="10")
        frame_istoric.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        frame_istoric.columnconfigure(0, weight=1)
        frame_istoric.rowconfigure(0, weight=1)
        
        columns = ('data', 'fisier', 'model', 'limba', 'durata', 'corectii')
        self.tree_istoric = ttk.Treeview(frame_istoric, columns=columns, show='headings')
        
        self.tree_istoric.heading('data', text='Data')
        self.tree_istoric.heading('fisier', text='Fișier Audio')
        self.tree_istoric.heading('model', text='Model')
        self.tree_istoric.heading('limba', text='Limbă')
        self.tree_istoric.heading('durata', text='Durată (s)')
        self.tree_istoric.heading('corectii', text='Corecții')
        
        self.tree_istoric.column('data', width=150)
        self.tree_istoric.column('fisier', width=250)
        self.tree_istoric.column('model', width=80)
        self.tree_istoric.column('limba', width=60)
        self.tree_istoric.column('durata', width=80)
        self.tree_istoric.column('corectii', width=80)
        
        scrollbar = ttk.Scrollbar(frame_istoric, orient=tk.VERTICAL, 
                                 command=self.tree_istoric.yview)
        self.tree_istoric.configure(yscrollcommand=scrollbar.set)
        
        self.tree_istoric.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Butoane
        frame_btn_istoric = ttk.Frame(frame_istoric)
        frame_btn_istoric.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)
        
        ttk.Button(frame_btn_istoric, text="Reîncarcă Istoric", 
                  command=self.incarca_istoric).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_btn_istoric, text="Deschide Fișier SRT", 
                  command=self.deschide_srt_din_istoric).pack(side=tk.LEFT, padx=5)
        
        self.incarca_istoric()
    
    # ============ METODE PENTRU TRANSCRIERE ============
    
    def selecteaza_fisier(self):
        """Deschide dialog pentru selectarea fișierului audio"""
        fisier = filedialog.askopenfilename(
            title="Selectează fișierul audio",
            filetypes=[
                ("Fișiere audio", "*.mp3 *.wav *.m4a *.flac *.ogg *.wma *.aac"),
                ("MP3", "*.mp3"),
                ("WAV", "*.wav"),
                ("M4A", "*.m4a"),
                ("FLAC", "*.flac"),
                ("Toate fișierele", "*.*")
            ]
        )
        
        if fisier:
            self.fisier_curent = fisier
            nume_scurt = os.path.basename(fisier)
            self.eticheta_fisier.config(text=nume_scurt)
            self.btn_transcrie.config(state='normal')
            self.set_status(f"Fișier selectat: {nume_scurt}")
    
    def on_model_change(self, event=None):
        """Actualizează descrierea când se schimbă modelul"""
        model = self.combo_model.get()
        self.label_descriere_model.config(text=MODELE_DISPONIBILE.get(model, ""))
    
    def incepe_transcrierea(self):
        """Pornește procesul de transcriere într-un thread separat"""
        if not self.fisier_curent:
            messagebox.showwarning("Atenție", "Selectează mai întâi un fișier audio!")
            return
        
        self.btn_transcrie.config(state='disabled')
        self.progress['value'] = 0
        
        # Pornește transcrierea în thread separat
        thread = threading.Thread(target=self.proceseaza_transcrierea)
        thread.daemon = True
        thread.start()
    
    def proceseaza_transcrierea(self):
        """Procesează transcrierea (rulează în thread separat)"""
        try:
            # Obține opțiunile
            model = self.combo_model.get()
            limba_completa = self.combo_limba.get()
            limba = limba_completa.split(' - ')[0] if ' - ' in limba_completa else limba_completa
            if limba == "auto":
                limba = None
            
            aplic_corectii = self.var_corectii.get()
            
            # Inițializează transcrierul dacă e necesar
            if self.transcriber is None or self.transcriber.model_name != model:
                self.transcriber = WhisperTranscriber(model_name=model)
                self.transcriber.set_progress_callback(self.update_progress_ui)
                self.transcriber.incarca_model()
            
            self.update_progress_ui(0, "Începere transcriere...")
            
            # Efectuează transcrierea
            result, numar_corectii = self.transcriber.transcrie(
                self.fisier_curent, 
                limba=limba, 
                aplic_corectii=aplic_corectii
            )
            
            self.transcriere_curenta = result
            
            # Afișează rezultatul
            text_complet = result["text"]
            self.root.after(0, lambda: self.afiseaza_rezultat(text_complet, numar_corectii))
            
            # Înregistrează în istoric
            durata = result["segments"][-1]["end"] if result["segments"] else 0
            self.db.inregistreaza_transcriere(
                self.fisier_curent,
                None,  # SRT nu e salvat încă
                model,
                limba or "auto",
                durata,
                numar_corectii
            )
            
        except Exception as e:
            self.root.after(0, lambda: self.arata_eroare(str(e)))
        finally:
            self.root.after(0, lambda: self.btn_transcrie.config(state='normal'))
    
    def update_progress_ui(self, procent, mesaj):
        """Actualizează progresul în UI (thread-safe)"""
        self.root.after(0, lambda: self._update_progress(procent, mesaj))
    
    def _update_progress(self, procent, mesaj):
        """Actualizează progresul în UI"""
        self.progress['value'] = procent
        self.set_status(mesaj)
        self.root.update_idletasks()
    
    def afiseaza_rezultat(self, text, numar_corectii):
        """Afișează rezultatul transcrierii"""
        self.text_rezultat.delete('1.0', tk.END)
        self.text_rezultat.insert('1.0', text)
        
        self.btn_salveaza_srt.config(state='normal')
        self.btn_salveaza_txt.config(state='normal')
        self.btn_corecteaza.config(state='normal')
        
        msg = "Transcriere completă!"
        if numar_corectii > 0:
            msg += f" ({numar_corectii} corecții aplicate)"
        self.set_status(msg)
        messagebox.showinfo("Succes", msg)
    
    def arata_eroare(self, mesaj):
        """Afișează o eroare"""
        self.set_status(f"Eroare: {mesaj}")
        messagebox.showerror("Eroare", f"A apărut o eroare:\n{mesaj}")
    
    def salveaza_srt(self):
        """Salvează transcrierea ca fișier SRT"""
        if not self.transcriere_curenta:
            return
        
        fisier_default = os.path.splitext(os.path.basename(self.fisier_curent))[0] + ".srt"
        fisier = filedialog.asksaveasfilename(
            defaultextension=".srt",
            initialdir=OUTPUT_DIR,
            initialfile=fisier_default,
            filetypes=[("Fișiere SRT", "*.srt")]
        )
        
        if fisier:
            self.transcriber.genereaza_srt(self.transcriere_curenta["segments"], fisier)
            self.set_status(f"SRT salvat: {fisier}")
            messagebox.showinfo("Succes", f"Fișierul SRT a fost salvat!\n{fisier}")
    
    def salveaza_txt(self):
        """Salvează transcrierea ca fișier text"""
        if not self.transcriere_curenta:
            return
        
        fisier_default = os.path.splitext(os.path.basename(self.fisier_curent))[0] + ".txt"
        fisier = filedialog.asksaveasfilename(
            defaultextension=".txt",
            initialdir=OUTPUT_DIR,
            initialfile=fisier_default,
            filetypes=[("Fișiere text", "*.txt")]
        )
        
        if fisier:
            with open(fisier, 'w', encoding='utf-8') as f:
                f.write(self.transcriere_curenta["text"])
            self.set_status(f"TXT salvat: {fisier}")
            messagebox.showinfo("Succes", f"Fișierul text a fost salvat!\n{fisier}")
    
    def deschide_fereastra_corectii(self):
        """Deschide fereastra pentru corectarea textului"""
        if not self.transcriere_curenta:
            return
        
        # Creează fereastră nouă
        fereastra = tk.Toplevel(self.root)
        fereastra.title("Corectează Transcrierea")
        fereastra.geometry("800x600")
        fereastra.transient(self.root)
        fereastra.grab_set()
        
        # Text editabil
        ttk.Label(fereastra, text="Editează textul și adaugă corecții:", 
                 font=('Helvetica', 12, 'bold')).pack(pady=10)
        
        text_editabil = scrolledtext.ScrolledText(fereastra, wrap=tk.WORD, 
                                                  height=20, font=('Consolas', 11))
        text_editabil.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        text_editabil.insert('1.0', self.transcriere_curenta["text"])
        
        # Frame pentru adăugare corecție rapidă
        frame_rapid = ttk.LabelFrame(fereastra, text="Adaugă Corecție Rapidă", padding="10")
        frame_rapid.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(frame_rapid, text="Cuvânt greșit:").grid(row=0, column=0, padx=5)
        entry_rapid_gresit = ttk.Entry(frame_rapid, width=25)
        entry_rapid_gresit.grid(row=0, column=1, padx=5)
        
        ttk.Label(frame_rapid, text="Corect:").grid(row=0, column=2, padx=5)
        entry_rapid_corect = ttk.Entry(frame_rapid, width=25)
        entry_rapid_corect.grid(row=0, column=3, padx=5)
        
        def adauga_corectie_rapida():
            gresit = entry_rapid_gresit.get().strip()
            corect = entry_rapid_corect.get().strip()
            if gresit and corect:
                self.db.adauga_corectie_cuvant(gresit, corect)
                # Înlocuiește în text
                text_curent = text_editabil.get('1.0', tk.END)
                text_nou = text_curent.replace(gresit, corect)
                text_editabil.delete('1.0', tk.END)
                text_editabil.insert('1.0', text_nou)
                entry_rapid_gresit.delete(0, tk.END)
                entry_rapid_corect.delete(0, tk.END)
                messagebox.showinfo("Succes", f"Corecție adăugată: '{gresit}' → '{corect}'")
        
        ttk.Button(frame_rapid, text="Adaugă & Înlocuiește", 
                  command=adauga_corectie_rapida).grid(row=0, column=4, padx=10)
        
        # Butoane
        frame_btn = ttk.Frame(fereastra)
        frame_btn.pack(pady=10)
        
        def salveaza_modificari():
            text_nou = text_editabil.get('1.0', tk.END).strip()
            self.transcriere_curenta["text"] = text_nou
            self.text_rezultat.delete('1.0', tk.END)
            self.text_rezultat.insert('1.0', text_nou)
            self.incarca_corectii()  # Reîncarcă lista de corecții
            fereastra.destroy()
            messagebox.showinfo("Succes", "Modificările au fost salvate!")
        
        ttk.Button(frame_btn, text="Salvează Modificările", 
                  command=salveaza_modificari).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_btn, text="Anulează", 
                  command=fereastra.destroy).pack(side=tk.LEFT, padx=5)
    
    # ============ METODE PENTRU CORECȚII ============
    
    def adauga_corectie(self):
        """Adaugă o corecție nouă în baza de date"""
        gresit = self.entry_gresit.get().strip()
        corect = self.entry_corect.get().strip()
        context = self.entry_context.get().strip() or None
        
        if not gresit or not corect:
            messagebox.showwarning("Atenție", "Completează ambele câmpuri!")
            return
        
        tip = self.tip_corectie.get()
        
        if tip == "cuvant":
            self.db.adauga_corectie_cuvant(gresit, corect, context)
        else:
            self.db.adauga_corectie_fraza(gresit, corect)
        
        # Golește câmpurile
        self.entry_gresit.delete(0, tk.END)
        self.entry_corect.delete(0, tk.END)
        self.entry_context.delete(0, tk.END)
        
        # Reîncarcă lista
        self.incarca_corectii()
        
        messagebox.showinfo("Succes", f"Corecție adăugată: '{gresit}' → '{corect}'")
    
    def incarca_corectii(self):
        """Încarcă și afișează toate corecțiile"""
        # Golește treeview
        for item in self.tree_corectii.get_children():
            self.tree_corectii.delete(item)
        
        # Adaugă corecții de cuvinte
        cuvinte = self.db.get_toate_corectiile()
        for gresit, info in cuvinte.items():
            self.tree_corectii.insert('', tk.END, values=(
                gresit, info["corect"], info["frecventa"], "Cuvânt"
            ))
        
        # Adaugă corecții de fraze
        fraze = self.db.get_toate_corectiile_fraze()
        for fraza_gresita, info in fraze.items():
            self.tree_corectii.insert('', tk.END, values=(
                fraza_gresita[:50] + "..." if len(fraza_gresita) > 50 else fraza_gresita,
                info["corect"][:50] + "..." if len(info["corect"]) > 50 else info["corect"],
                info["frecventa"],
                "Frază"
            ))
    
    def sterge_corectie_selectata(self):
        """Șterge corecția selectată"""
        selectat = self.tree_corectii.selection()
        if not selectat:
            messagebox.showwarning("Atenție", "Selectează o corecție de șters!")
            return
        
        item = self.tree_corectii.item(selectat[0])
        valori = item['values']
        gresit = valori[0]
        tip = valori[3]
        
        if messagebox.askyesno("Confirmare", f"Ești sigur că vrei să ștergi corecția pentru '{gresit}'?"):
            if tip == "Cuvânt":
                self.db.sterge_corectie_cuvant(gresit)
            else:
                self.db.sterge_corectie_fraza(gresit)
            self.incarca_corectii()
    
    def exporta_corectii(self):
        """Exportă corecțiile într-un fișier JSON"""
        fisier = filedialog.asksaveasfilename(
            defaultextension=".json",
            initialdir=OUTPUT_DIR,
            initialfile="corectii_export.json",
            filetypes=[("Fișiere JSON", "*.json")]
        )
        
        if fisier:
            self.db.export_corectii(fisier)
            messagebox.showinfo("Succes", f"Corecțiile au fost exportate în:\n{fisier}")
    
    def importa_corectii(self):
        """Importă corecții dintr-un fișier JSON"""
        fisier = filedialog.askopenfilename(
            title="Selectează fișierul de import",
            filetypes=[("Fișiere JSON", "*.json")]
        )
        
        if fisier:
            try:
                self.db.import_corectii(fisier)
                self.incarca_corectii()
                messagebox.showinfo("Succes", "Corecțiile au fost importate cu succes!")
            except Exception as e:
                messagebox.showerror("Eroare", f"Eroare la import: {str(e)}")
    
    # ============ METODE PENTRU VOCABULAR ============
    
    def adauga_vocabular(self):
        """Adaugă un cuvânt în vocabularul custom"""
        cuvant = self.entry_vocab_cuvant.get().strip()
        pronuntie = self.entry_vocab_pronuntie.get().strip() or None
        categorie = self.entry_vocab_categorie.get().strip() or "general"
        
        if not cuvant:
            messagebox.showwarning("Atenție", "Completează câmpul pentru cuvânt!")
            return
        
        self.db.adauga_cuvant_vocabular(cuvant, pronuntie, categorie)
        
        # Golește câmpurile
        self.entry_vocab_cuvant.delete(0, tk.END)
        self.entry_vocab_pronuntie.delete(0, tk.END)
        self.entry_vocab_categorie.delete(0, tk.END)
        self.entry_vocab_categorie.insert(0, "general")
        
        # Reîncarcă lista
        self.incarca_vocabular()
        
        messagebox.showinfo("Succes", f"Cuvântul '{cuvant}' a fost adăugat în vocabular!")
    
    def incarca_vocabular(self):
        """Încarcă și afișează vocabularul"""
        # Golește treeview
        for item in self.tree_vocabular.get_children():
            self.tree_vocabular.delete(item)
        
        # Adaugă cuvintele
        vocabular = self.db.get_vocabular_custom()
        for cuvant, pronuntie, categorie in vocabular:
            self.tree_vocabular.insert('', tk.END, values=(
                cuvant, pronuntie or "-", categorie
            ))
    
    def sterge_vocab_selectat(self):
        """Șterge cuvântul selectat din vocabular"""
        selectat = self.tree_vocabular.selection()
        if not selectat:
            messagebox.showwarning("Atenție", "Selectează un cuvânt de șters!")
            return
        
        item = self.tree_vocabular.item(selectat[0])
        cuvant = item['values'][0]
        
        if messagebox.askyesno("Confirmare", f"Ești sigur că vrei să ștergi cuvântul '{cuvant}'?"):
            # Implementare ștergere - necesită adăugare metodă în DatabaseCorectii
            self.incarca_vocabular()
    
    # ============ METODE PENTRU ISTORIC ============
    
    def incarca_istoric(self):
        """Încarcă și afișează istoricul transcrierilor"""
        # Golește treeview
        for item in self.tree_istoric.get_children():
            self.tree_istoric.delete(item)
        
        # Adaugă intrări
        istoric = self.db.get_istoric(limit=100)
        for intrare in istoric:
            fisier_audio, fisier_srt, model, limba, durata, corectii, data = intrare
            self.tree_istoric.insert('', tk.END, values=(
                data, os.path.basename(fisier_audio), model, limba,
                f"{durata:.1f}" if durata else "-", corectii
            ))
    
    def deschide_srt_din_istoric(self):
        """Deschide fișierul SRT selectat din istoric"""
        selectat = self.tree_istoric.selection()
        if not selectat:
            messagebox.showwarning("Atenție", "Selectează o intrare din istoric!")
            return
        
        # Implementare deschidere SRT
        messagebox.showinfo("Info", "Funcționalitate în dezvoltare...")
    
    # ============ UTILITARE ============
    
    def set_status(self, mesaj):
        """Setează mesajul de status"""
        self.status_label.config(text=mesaj)


def main():
    """Punctul de intrare principal"""
    root = tk.Tk()
    app = WhisperGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()