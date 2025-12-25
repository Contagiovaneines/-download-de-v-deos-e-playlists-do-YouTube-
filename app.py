import customtkinter as ctk
from tkinter import filedialog
from yt_dlp import YoutubeDL
import threading
import os
from datetime import datetime
import time
import re

# Configuração da aparência (Dark Mode moderno)
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Configurações da Janela
        self.title("YouTube Downloader Pro 4K")
        self.geometry("700x600")
        self.minsize(600, 500)  # Tamanho mínimo
        self.resizable(True, True)  # Agora é responsivo!

        # Variáveis
        self.folder_path = ctk.StringVar(value=os.getcwd())
        self.total_videos = 0
        self.downloaded_videos = 0
        self.current_percent = 0
        self.is_downloading = False
        self.cancel_download = False
        self.download_thread = None
        self.start_time = None
        self.elapsed_time = 0
        self.eta_seconds = 0
        self.last_url_check = ""
        self.confirmation_dialog = None

        # --- CRIAÇÃO DOS ELEMENTOS DA TELA ---

        # Header com gradiente visual
        self.frame_header = ctk.CTkFrame(self, fg_color=("#1a1a2e", "#16213e"), corner_radius=15, height=100)
        self.frame_header.pack(pady=20, padx=20, fill="x")

        # Título com estilo moderno
        self.label_title = ctk.CTkLabel(
            self.frame_header, 
            text="🎬 YouTube Downloader Pro", 
            font=("Segoe UI", 28, "bold"),
            text_color=("#00d4ff", "#00d4ff")
        )
        self.label_title.pack(pady=25)

        # Container principal
        self.frame_main = ctk.CTkFrame(self, fg_color="transparent")
        self.frame_main.pack(pady=10, padx=20, fill="both", expand=True)

        # 1. Área do Link com estilo moderno
        self.label_url = ctk.CTkLabel(self.frame_main, text="Link do Vídeo/Playlist:", font=("Segoe UI", 12, "bold"))
        self.label_url.pack(anchor="w", padx=10, pady=(10, 5))
        
        self.entry_url = ctk.CTkEntry(
            self.frame_main, 
            placeholder_text="Cole o link do YouTube aqui...", 
            height=45,
            border_width=2,
            corner_radius=10,
            font=("Segoe UI", 12)
        )
        self.entry_url.pack(pady=5, padx=10, fill="x")
        
        # Bind para detectar quando URL é colada
        self.entry_url.bind("<KeyRelease>", self.check_url_pasted)
        self.entry_url.bind("<<Paste>>", lambda e: self.after(100, self.check_url_pasted))

        # 2. Área de Seleção de Pasta
        self.frame_folder = ctk.CTkFrame(self.frame_main, fg_color="transparent")
        self.frame_folder.pack(pady=15, padx=10, fill="x")

        self.btn_folder = ctk.CTkButton(
            self.frame_folder, 
            text="📁 Escolher Pasta", 
            command=self.select_folder, 
            width=150,
            height=40,
            corner_radius=10,
            fg_color=("#2a2a3e", "#1f1f2e"),
            hover_color=("#3a3a4e", "#2f2f3e"),
            font=("Segoe UI", 12, "bold")
        )
        self.btn_folder.pack(side="left", padx=5)

        self.label_folder = ctk.CTkLabel(
            self.frame_folder, 
            text="📂 " + self.folder_path.get(), 
            text_color=("#a0a0a0", "#808080"),
            font=("Segoe UI", 11)
        )
        self.label_folder.pack(side="left", padx=10)

        # 3. Estatísticas de Download (NOVO)
        self.frame_stats = ctk.CTkFrame(self.frame_main, fg_color=("#1e1e2e", "#1a1a2a"), corner_radius=12)
        self.frame_stats.pack(pady=15, padx=10, fill="x")

        # Grid para estatísticas
        self.label_stats_title = ctk.CTkLabel(
            self.frame_stats, 
            text="📊 Estatísticas", 
            font=("Segoe UI", 14, "bold"),
            text_color=("#00d4ff", "#00d4ff")
        )
        self.label_stats_title.grid(row=0, column=0, columnspan=3, pady=10)

        # Porcentagem
        self.label_percent_title = ctk.CTkLabel(self.frame_stats, text="Progresso:", font=("Segoe UI", 11))
        self.label_percent_title.grid(row=1, column=0, padx=20, pady=5, sticky="w")
        self.label_percent = ctk.CTkLabel(
            self.frame_stats, 
            text="0%", 
            font=("Segoe UI", 20, "bold"),
            text_color=("#00ff88", "#00cc66")
        )
        self.label_percent.grid(row=2, column=0, padx=20, pady=5)

        # Baixados
        self.label_downloaded_title = ctk.CTkLabel(self.frame_stats, text="Baixados:", font=("Segoe UI", 11))
        self.label_downloaded_title.grid(row=1, column=1, padx=20, pady=5)
        self.label_downloaded = ctk.CTkLabel(
            self.frame_stats, 
            text="0", 
            font=("Segoe UI", 20, "bold"),
            text_color=("#00d4ff", "#00a8cc")
        )
        self.label_downloaded.grid(row=2, column=1, padx=20, pady=5)

        # Restantes
        self.label_remaining_title = ctk.CTkLabel(self.frame_stats, text="Restantes:", font=("Segoe UI", 11))
        self.label_remaining_title.grid(row=1, column=2, padx=20, pady=5, sticky="e")
        self.label_remaining = ctk.CTkLabel(
            self.frame_stats, 
            text="0", 
            font=("Segoe UI", 20, "bold"),
            text_color=("#ff6b6b", "#ff5252")
        )
        self.label_remaining.grid(row=2, column=2, padx=20, pady=5)

        # Configurar grid para centralizar
        self.frame_stats.grid_columnconfigure(0, weight=1)
        self.frame_stats.grid_columnconfigure(1, weight=1)
        self.frame_stats.grid_columnconfigure(2, weight=1)

        # 3.5 Informações de Tempo (NOVO)
        self.frame_time = ctk.CTkFrame(self.frame_main, fg_color=("#1e1e2e", "#1a1a2a"), corner_radius=12)
        self.frame_time.pack(pady=10, padx=10, fill="x")

        # Grid para tempos
        self.label_time_title = ctk.CTkLabel(
            self.frame_time, 
            text="⏱️ Tempo", 
            font=("Segoe UI", 14, "bold"),
            text_color=("#00d4ff", "#00d4ff")
        )
        self.label_time_title.grid(row=0, column=0, columnspan=3, pady=10)

        # Tempo Iniciado
        self.label_start_title = ctk.CTkLabel(self.frame_time, text="Iniciado:", font=("Segoe UI", 11))
        self.label_start_title.grid(row=1, column=0, padx=20, pady=5, sticky="w")
        self.label_start_time = ctk.CTkLabel(
            self.frame_time, 
            text="--:--:--", 
            font=("Segoe UI", 16, "bold"),
            text_color=("#a0a0ff", "#8080dd")
        )
        self.label_start_time.grid(row=2, column=0, padx=20, pady=5)

        # Tempo Decorrido
        self.label_elapsed_title = ctk.CTkLabel(self.frame_time, text="Decorrido:", font=("Segoe UI", 11))
        self.label_elapsed_title.grid(row=1, column=1, padx=20, pady=5)
        self.label_elapsed_time = ctk.CTkLabel(
            self.frame_time, 
            text="00:00:00", 
            font=("Segoe UI", 16, "bold"),
            text_color=("#ffd700", "#ffcc00")
        )
        self.label_elapsed_time.grid(row=2, column=1, padx=20, pady=5)

        # Tempo Restante (ETA)
        self.label_eta_title = ctk.CTkLabel(self.frame_time, text="Restante:", font=("Segoe UI", 11))
        self.label_eta_title.grid(row=1, column=2, padx=20, pady=5, sticky="e")
        self.label_eta_time = ctk.CTkLabel(
            self.frame_time, 
            text="--:--:--", 
            font=("Segoe UI", 16, "bold"),
            text_color=("#ff9800", "#ff8800")
        )
        self.label_eta_time.grid(row=2, column=2, padx=20, pady=5)

        # Configurar grid para centralizar
        self.frame_time.grid_columnconfigure(0, weight=1)
        self.frame_time.grid_columnconfigure(1, weight=1)
        self.frame_time.grid_columnconfigure(2, weight=1)

        # 4. Barra de Progresso Moderna
        self.progress_bar = ctk.CTkProgressBar(
            self.frame_main, 
            height=20,
            corner_radius=10,
            progress_color=("#00ff88", "#00cc66")
        )
        self.progress_bar.set(0)
        self.progress_bar.pack(pady=10, padx=10, fill="x")

        # 5. Status
        self.label_status = ctk.CTkLabel(
            self.frame_main, 
            text="⏳ Aguardando...", 
            font=("Segoe UI", 13),
            text_color=("#a0a0a0", "#808080")
        )
        self.label_status.pack(pady=5)

        # 6. Frame de Botões (Iniciar e Cancelar)
        self.frame_buttons = ctk.CTkFrame(self.frame_main, fg_color="transparent")
        self.frame_buttons.pack(pady=20)
        
        self.btn_download = ctk.CTkButton(
            self.frame_buttons, 
            text="⬇️ INICIAR DOWNLOAD", 
            command=self.start_download_thread, 
            width=220, 
            height=55, 
            font=("Segoe UI", 16, "bold"), 
            fg_color=("#00C853", "#00a843"),
            hover_color=("#00a843", "#008833"),
            corner_radius=15
        )
        self.btn_download.pack(side="left", padx=5)
        
        self.btn_cancel = ctk.CTkButton(
            self.frame_buttons, 
            text="❌ CANCELAR", 
            command=self.cancel_download_action, 
            width=180, 
            height=55, 
            font=("Segoe UI", 16, "bold"), 
            fg_color=("#ff5252", "#ff3838"),
            hover_color=("#ff3838", "#ff1f1f"),
            corner_radius=15,
            state="disabled"
        )
        self.btn_cancel.pack(side="left", padx=5)
        
        # Nota sobre FFmpeg
        self.label_note = ctk.CTkLabel(
            self, 
            text="💡 Certifique-se que o ffmpeg.exe está na pasta ou instalado", 
            text_color=("#606060", "#505050"), 
            font=("Segoe UI", 9)
        )
        self.label_note.pack(side="bottom", pady=10)

    # --- FUNÇÕES ---

    def select_folder(self):
        folder_selected = filedialog.askdirectory()
        if folder_selected:
            self.folder_path.set(folder_selected)
            folder_name = os.path.basename(folder_selected) if os.path.basename(folder_selected) else folder_selected
            self.label_folder.configure(text=f"📂 .../{folder_name}")

    def is_valid_youtube_url(self, url):
        """Verifica se a URL é válida do YouTube"""
        youtube_patterns = [
            r'(https?://)?(www\.)?(youtube|youtu|youtube-nocookie)\.(com|be)/',
            r'(https?://)?(www\.)?youtu\.be/',
        ]
        return any(re.match(pattern, url) for pattern in youtube_patterns)

    def check_url_pasted(self, event=None):
        """Verifica se uma URL válida foi colada"""
        current_url = self.entry_url.get().strip()
        
        # Só mostra modal se:
        # 1. URL mudou
        # 2. É uma URL válida do YouTube
        # 3. Não está baixando
        # 4. Não há modal aberto
        if (current_url and 
            current_url != self.last_url_check and 
            self.is_valid_youtube_url(current_url) and 
            not self.is_downloading and
            self.confirmation_dialog is None):
            
            self.last_url_check = current_url
            self.show_confirmation_dialog()

    def show_confirmation_dialog(self):
        """Mostra modal de confirmação"""
        # Cria janela modal
        self.confirmation_dialog = ctk.CTkToplevel(self)
        self.confirmation_dialog.title("Iniciar Download?")
        self.confirmation_dialog.geometry("450x250")
        self.confirmation_dialog.resizable(False, False)
        
        # Centraliza na janela principal
        self.confirmation_dialog.transient(self)
        self.confirmation_dialog.grab_set()
        
        # Frame principal
        frame = ctk.CTkFrame(self.confirmation_dialog, fg_color="transparent")
        frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Ícone e título
        label_icon = ctk.CTkLabel(
            frame, 
            text="🎬", 
            font=("Segoe UI", 48)
        )
        label_icon.pack(pady=(10, 5))
        
        label_title = ctk.CTkLabel(
            frame, 
            text="Link do YouTube detectado!", 
            font=("Segoe UI", 18, "bold"),
            text_color=("#00d4ff", "#00d4ff")
        )
        label_title.pack(pady=5)
        
        label_question = ctk.CTkLabel(
            frame, 
            text="Deseja iniciar o download agora?", 
            font=("Segoe UI", 13)
        )
        label_question.pack(pady=10)
        
        # Frame de botões
        button_frame = ctk.CTkFrame(frame, fg_color="transparent")
        button_frame.pack(pady=20)
        
        # Botão Mudar Pasta
        btn_change_folder = ctk.CTkButton(
            button_frame,
            text="📁 Mudar Pasta",
            command=self.on_change_folder_click,
            width=140,
            height=45,
            font=("Segoe UI", 13, "bold"),
            fg_color=("#2a2a3e", "#1f1f2e"),
            hover_color=("#3a3a4e", "#2f2f3e"),
            corner_radius=10
        )
        btn_change_folder.pack(side="left", padx=5)
        
        # Botão Iniciar Agora
        btn_start_now = ctk.CTkButton(
            button_frame,
            text="⬇️ Iniciar Agora",
            command=self.on_start_now_click,
            width=140,
            height=45,
            font=("Segoe UI", 13, "bold"),
            fg_color=("#00C853", "#00a843"),
            hover_color=("#00a843", "#008833"),
            corner_radius=10
        )
        btn_start_now.pack(side="left", padx=5)
        
        # Botão Cancelar
        btn_cancel = ctk.CTkButton(
            button_frame,
            text="❌ Cancelar",
            command=self.close_confirmation_dialog,
            width=100,
            height=45,
            font=("Segoe UI", 13, "bold"),
            fg_color=("#ff5252", "#ff3838"),
            hover_color=("#ff3838", "#ff1f1f"),
            corner_radius=10
        )
        btn_cancel.pack(side="left", padx=5)
        
        # Bind para fechar com ESC
        self.confirmation_dialog.bind("<Escape>", lambda e: self.close_confirmation_dialog())
        
        # Centraliza a janela
        self.confirmation_dialog.update_idletasks()
        x = self.winfo_x() + (self.winfo_width() - self.confirmation_dialog.winfo_width()) // 2
        y = self.winfo_y() + (self.winfo_height() - self.confirmation_dialog.winfo_height()) // 2
        self.confirmation_dialog.geometry(f"+{x}+{y}")

    def on_change_folder_click(self):
        """Fecha modal e abre seletor de pasta"""
        self.close_confirmation_dialog()
        self.select_folder()
        # Após escolher pasta, mostra o modal novamente
        self.after(100, self.show_confirmation_dialog)

    def on_start_now_click(self):
        """Fecha modal e inicia download"""
        self.close_confirmation_dialog()
        self.start_download_thread()

    def close_confirmation_dialog(self):
        """Fecha o modal de confirmação"""
        if self.confirmation_dialog:
            self.confirmation_dialog.grab_release()
            self.confirmation_dialog.destroy()
            self.confirmation_dialog = None

    def format_time(self, seconds):
        """Formata segundos em HH:MM:SS"""
        if seconds < 0:
            return "--:--:--"
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"

    def update_stats(self):
        """Atualiza as estatísticas na tela"""
        self.label_percent.configure(text=f"{self.current_percent}%")
        self.label_downloaded.configure(text=f"{self.downloaded_videos}")
        remaining = max(0, self.total_videos - self.downloaded_videos)
        self.label_remaining.configure(text=f"{remaining}")

    def update_time_display(self):
        """Atualiza os displays de tempo"""
        if self.start_time:
            # Tempo decorrido
            self.elapsed_time = time.time() - self.start_time
            self.label_elapsed_time.configure(text=self.format_time(self.elapsed_time))
            
            # ETA (tempo restante)
            if self.eta_seconds > 0:
                self.label_eta_time.configure(text=self.format_time(self.eta_seconds))
            else:
                self.label_eta_time.configure(text="Calculando...")

    def cancel_download_action(self):
        """Cancela o download em andamento"""
        if self.is_downloading:
            self.cancel_download = True
            self.label_status.configure(text="🛑 Cancelando download...", text_color="#ff9800")
            self.btn_cancel.configure(state="disabled")

    def start_download_thread(self):
        url = self.entry_url.get()
        if not url:
            self.label_status.configure(text="❌ Erro: Cole uma URL válida!", text_color="#ff5252")
            return
        
        # Reset das estatísticas e flags
        self.total_videos = 0
        self.downloaded_videos = 0
        self.current_percent = 0
        self.cancel_download = False
        self.is_downloading = True
        self.start_time = time.time()
        self.elapsed_time = 0
        self.eta_seconds = 0
        
        # Atualiza display de tempo inicial
        start_datetime = datetime.fromtimestamp(self.start_time)
        self.label_start_time.configure(text=start_datetime.strftime("%H:%M:%S"))
        self.label_elapsed_time.configure(text="00:00:00")
        self.label_eta_time.configure(text="Calculando...")
        
        self.update_stats()
        
        # Atualiza estado dos botões
        self.btn_download.configure(state="disabled", text="⏳ Baixando...")
        self.btn_cancel.configure(state="normal")
        self.label_status.configure(text="🔍 Iniciando...", text_color="white")
        
        # Inicia download em thread separada
        self.download_thread = threading.Thread(target=self.run_download, args=(url,))
        self.download_thread.start()

    def progress_hook(self, d):
        # Para de atualizar se foi cancelado
        if self.cancel_download:
            return
            
        if d['status'] == 'downloading':
            p = d.get('_percent_str', '0%').replace('%','')
            try:
                percent_value = float(p)
                self.current_percent = int(percent_value)
                self.progress_bar.set(percent_value / 100)
                
                speed = d.get('_speed_str', 'N/A')
                eta_str = d.get('_eta_str', 'N/A')
                
                # Extrai ETA em segundos se disponível
                if 'eta' in d and d['eta']:
                    self.eta_seconds = d['eta']
                
                # Atualiza tempo decorrido
                self.update_time_display()
                
                self.label_status.configure(
                    text=f"⬇️ Baixando vídeo {self.downloaded_videos + 1}/{self.total_videos} | Vel: {speed}",
                    text_color="#00d4ff"
                )
                self.update_stats()
            except:
                pass
                
        elif d['status'] == 'finished':
            self.downloaded_videos += 1
            self.current_percent = 100
            self.eta_seconds = 0
            self.update_stats()
            self.update_time_display()
            self.label_status.configure(text="⚙️ Processando (Juntando Áudio/Vídeo)...", text_color="#ffa500")
            self.progress_bar.set(1)

    def run_download(self, url):
        path = self.folder_path.get()
        
        # Configuração customizada para permitir cancelamento
        class CancelException(Exception):
            pass
        
        def cancel_hook(d):
            if self.cancel_download:
                raise CancelException("Download cancelado pelo usuário")
            self.progress_hook(d)
        
        ydl_opts = {
            'format': 'bestvideo+bestaudio/best',
            'merge_output_format': 'mkv',
            'outtmpl': f'{path}/%(playlist_title)s/%(title)s.%(ext)s',
            'progress_hooks': [cancel_hook],
            'ignoreerrors': True,
            'quiet': True,
            'no_warnings': True,
            # Proteção contra rate limiting do YouTube
            'sleep_interval': 3,  # Pausa de 3 segundos entre downloads
            'max_sleep_interval': 6,  # Pausa máxima de 6 segundos
            'sleep_interval_requests': 1,  # Pausa de 1 segundo entre requisições
        }

        try:
            with YoutubeDL(ydl_opts) as ydl:
                # Verifica cancelamento antes de começar
                if self.cancel_download:
                    raise CancelException("Download cancelado")
                
                info = ydl.extract_info(url, download=False)
                
                # Verifica cancelamento após extrair info
                if self.cancel_download:
                    raise CancelException("Download cancelado")
                
                # Detecta se é playlist ou vídeo único
                if 'entries' in info:
                    self.total_videos = len(list(info['entries']))
                    title = info.get('title', 'Playlist')
                    self.label_status.configure(text=f"📋 Playlist encontrada: {title} ({self.total_videos} vídeos)")
                else:
                    self.total_videos = 1
                    title = info.get('title', 'Video')
                    self.label_status.configure(text=f"🎬 Vídeo encontrado: {title}")
                
                self.update_stats()
                
                ydl.download([url])
                
            # Se chegou aqui sem cancelar, foi sucesso
            if not self.cancel_download:
                self.label_status.configure(text="✅ Concluído com Sucesso!", text_color="#00C853")
                self.current_percent = 100
                self.eta_seconds = 0
                self.label_eta_time.configure(text="00:00:00")
                self.update_stats()
                self.update_time_display()
            
        except CancelException:
            self.label_status.configure(text="🛑 Download Cancelado!", text_color="#ff9800")
            
        except Exception as e:
            if not self.cancel_download:
                self.label_status.configure(text=f"❌ Erro: {str(e)}", text_color="#ff5252")
                print(e)
        
        finally:
            # Reset dos estados
            self.is_downloading = False
            self.cancel_download = False
            self.btn_download.configure(state="normal", text="⬇️ INICIAR DOWNLOAD")
            self.btn_cancel.configure(state="disabled")

if __name__ == "__main__":
    app = App()
    app.mainloop()