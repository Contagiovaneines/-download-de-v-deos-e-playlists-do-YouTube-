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

class VideoListItem(ctk.CTkFrame):
    """Widget para cada vídeo na lista com informações detalhadas"""
    def __init__(self, parent, video_num, title, **kwargs):
        super().__init__(parent, **kwargs)
        
        self.configure(fg_color=("#2a2a3e", "#1f1f2e"), corner_radius=8)
        
        # Container principal
        main_container = ctk.CTkFrame(self, fg_color="transparent")
        main_container.pack(fill="x", padx=10, pady=8)
        
        # Linha 1: Número, Status, Título, Porcentagem
        top_row = ctk.CTkFrame(main_container, fg_color="transparent")
        top_row.pack(fill="x")
        
        # Número
        self.label_num = ctk.CTkLabel(top_row, text=f"#{video_num}", font=("Segoe UI", 11, "bold"), width=40)
        self.label_num.pack(side="left", padx=(0, 10))
        
        # Status
        self.label_status = ctk.CTkLabel(top_row, text="⏳", font=("Segoe UI", 16), width=30)
        self.label_status.pack(side="left")
        
        # Título
        self.label_title = ctk.CTkLabel(top_row, text=title[:60] + "..." if len(title) > 60 else title, 
                                       font=("Segoe UI", 10), anchor="w")
        self.label_title.pack(side="left", fill="x", expand=True, padx=10)
        
        # Porcentagem
        self.label_percent = ctk.CTkLabel(top_row, text="0%", font=("Segoe UI", 11, "bold"), 
                                         width=50, text_color=("#a0a0a0", "#808080"))
        self.label_percent.pack(side="right")
        
        # Linha 2: Informações detalhadas (velocidade, tamanho, ETA)
        info_row = ctk.CTkFrame(main_container, fg_color="transparent")
        info_row.pack(fill="x", pady=(5, 0))
        
        # Velocidade
        self.label_speed = ctk.CTkLabel(info_row, text="⚡ -- MB/s", font=("Consolas", 9), 
                                       text_color=("#808080", "#606060"))
        self.label_speed.pack(side="left", padx=(50, 20))
        
        # Tamanho
        self.label_size = ctk.CTkLabel(info_row, text="📦 -- / --", font=("Consolas", 9), 
                                      text_color=("#808080", "#606060"))
        self.label_size.pack(side="left", padx=20)
        
        # ETA
        self.label_eta = ctk.CTkLabel(info_row, text="⏱ ETA: --", font=("Consolas", 9), 
                                     text_color=("#808080", "#606060"))
        self.label_eta.pack(side="left", padx=20)
        
        # Barra de progresso (maior)
        self.progress = ctk.CTkProgressBar(main_container, height=8, corner_radius=4)
        self.progress.set(0)
        self.progress.pack(fill="x", pady=(5, 0))
    
    def update_status(self, status, percent=0, speed=None, downloaded=None, total=None, eta=None):
        """Atualiza status com informações detalhadas"""
        status_icons = {
            "waiting": "⏳",
            "downloading": "⬇️",
            "done": "✅",
            "error": "❌",
            "delay": "⏱️"
        }
        self.label_status.configure(text=status_icons.get(status, "⏳"))
        self.progress.set(percent / 100)
        self.label_percent.configure(text=f"{int(percent)}%")
        
        # Atualiza velocidade
        if speed is not None:
            self.label_speed.configure(text=f"⚡ {speed:.2f} MB/s")
        
        # Atualiza tamanho
        if downloaded is not None and total is not None:
            self.label_size.configure(text=f"📦 {downloaded:.1f} / {total:.1f} MB")
        
        # Atualiza ETA
        if eta is not None:
            self.label_eta.configure(text=f"⏱ ETA: {eta}")
        
        # Cores por status
        if status == "done":
            self.label_percent.configure(text_color=("#00ff88", "#00cc66"))
            self.label_speed.configure(text="⚡ Concluído")
            self.label_eta.configure(text="⏱ Finalizado")
        elif status == "error":
            self.label_percent.configure(text_color=("#ff5252", "#ff3838"))
        elif status == "downloading":
            self.label_percent.configure(text_color=("#00d4ff", "#00a8cc"))


class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Configurações da Janela
        self.title("YouTube Downloader Pro 4K - Sequential Mode")
        self.geometry("900x800")
        self.minsize(800, 700)
        self.resizable(True, True)

        # Variáveis
        self.folder_path = ctk.StringVar(value=os.getcwd())
        self.quality_var = ctk.StringVar(value="Melhor (4K)")
        self.format_var = ctk.StringVar(value="MKV")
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
        self.video_list_items = []
        self.playlist_videos = []
        self.current_video_index = 0
        self.delay_countdown = 0
        self.calculated_delay = 30  # Delay padrão

        # --- CRIAÇÃO DOS ELEMENTOS DA TELA ---

        # Header
        self.frame_header = ctk.CTkFrame(self, fg_color=("#1a1a2e", "#16213e"), corner_radius=15, height=80)
        self.frame_header.pack(pady=15, padx=20, fill="x")

        self.label_title = ctk.CTkLabel(
            self.frame_header, 
            text="🎬 YouTube Downloader Pro - Sequential", 
            font=("Segoe UI", 24, "bold"),
            text_color=("#00d4ff", "#00d4ff")
        )
        self.label_title.pack(pady=20)

        # Container principal
        self.frame_main = ctk.CTkFrame(self, fg_color="transparent")
        self.frame_main.pack(pady=5, padx=20, fill="both", expand=True)

        # Área do Link
        self.label_url = ctk.CTkLabel(self.frame_main, text="Link do Vídeo/Playlist:", font=("Segoe UI", 11, "bold"))
        self.label_url.pack(anchor="w", padx=10, pady=(5, 3))
        
        self.entry_url = ctk.CTkEntry(
            self.frame_main, 
            placeholder_text="Cole o link do YouTube aqui...", 
            height=40,
            border_width=2,
            corner_radius=10,
            font=("Segoe UI", 11)
        )
        self.entry_url.pack(pady=3, padx=10, fill="x")
        self.entry_url.bind("<KeyRelease>", self.check_url_pasted)
        self.entry_url.bind("<<Paste>>", lambda e: self.after(100, self.check_url_pasted))

        # Área de Seleção de Pasta
        self.frame_folder = ctk.CTkFrame(self.frame_main, fg_color="transparent")
        self.frame_folder.pack(pady=8, padx=10, fill="x")

        self.btn_folder = ctk.CTkButton(
            self.frame_folder, 
            text="📁 Escolher Pasta", 
            command=self.select_folder, 
            width=130,
            height=35,
            corner_radius=8,
            fg_color=("#2a2a3e", "#1f1f2e"),
            hover_color=("#3a3a4e", "#2f2f3e"),
            font=("Segoe UI", 11, "bold")
        )
        self.btn_folder.pack(side="left", padx=5)

        self.label_folder = ctk.CTkLabel(
            self.frame_folder, 
            text="📂 " + self.folder_path.get(), 
            text_color=("#a0a0a0", "#808080"),
            font=("Segoe UI", 10)
        )
        self.label_folder.pack(side="left", padx=10)

        # Frame de configurações de download
        self.frame_config = ctk.CTkFrame(self.frame_main, fg_color=("#1e1e2e", "#1a1a2a"), corner_radius=10)
        self.frame_config.pack(pady=8, padx=10, fill="x")

        config_grid = ctk.CTkFrame(self.frame_config, fg_color="transparent")
        config_grid.pack(pady=10, padx=10, fill="x")

        # Qualidade
        ctk.CTkLabel(config_grid, text="Qualidade:", font=("Segoe UI", 11, "bold")).grid(row=0, column=0, padx=10, sticky="w")
        self.quality_menu = ctk.CTkOptionMenu(
            config_grid,
            values=["Melhor (4K)", "1080p", "720p", "480p", "360p", "240p", "Áudio apenas"],
            variable=self.quality_var,
            width=150,
            fg_color=("#00C853", "#00a843"),
            button_color=("#00a843", "#008833"),
            button_hover_color=("#008833", "#006622")
        )
        self.quality_menu.grid(row=0, column=1, padx=10)

        # Formato
        ctk.CTkLabel(config_grid, text="Formato:", font=("Segoe UI", 11, "bold")).grid(row=0, column=2, padx=10, sticky="w")
        self.format_menu = ctk.CTkOptionMenu(
            config_grid,
            values=["MKV", "MP4", "WEBM"],
            variable=self.format_var,
            width=100,
            fg_color=("#2a2a3e", "#1f1f2e"),
            button_color=("#3a3a4e", "#2f2f3e"),
            button_hover_color=("#4a4a5e", "#3f3f4e")
        )
        self.format_menu.grid(row=0, column=3, padx=10)

        # LISTA DE VÍDEOS (NOVO)
        self.frame_video_list_container = ctk.CTkFrame(self.frame_main, fg_color=("#1e1e2e", "#1a1a2a"), corner_radius=10)
        self.frame_video_list_container.pack(pady=10, padx=10, fill="both", expand=True)

        self.label_list_title = ctk.CTkLabel(
            self.frame_video_list_container,
            text="📋 Lista de Vídeos",
            font=("Segoe UI", 13, "bold"),
            text_color=("#00d4ff", "#00d4ff")
        )
        self.label_list_title.pack(pady=10)

        # Frame rolável para lista
        self.scrollable_frame = ctk.CTkScrollableFrame(
            self.frame_video_list_container,
            fg_color="transparent",
            height=250
        )
        self.scrollable_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        # Label quando vazio
        self.label_empty = ctk.CTkLabel(
            self.scrollable_frame,
            text="Cole um link para ver a lista de vídeos",
            font=("Segoe UI", 11),
            text_color=("#606060", "#505050")
        )
        self.label_empty.pack(pady=30)

        # Console de log
        self.frame_log = ctk.CTkFrame(self.frame_main, fg_color=("#1e1e2e", "#1a1a2a"), corner_radius=10)
        self.frame_log.pack(pady=8, padx=10, fill="x")  # Removido expand=True

        ctk.CTkLabel(
            self.frame_log,
            text="📝 Console de Log",
            font=("Segoe UI", 11, "bold")
        ).pack(pady=5)

        self.log_text = ctk.CTkTextbox(
            self.frame_log,
            height=80,  # Reduzido de 100 para 80
            font=("Consolas", 9),
            fg_color=("#0a0a0a", "#000000"),
            text_color=("#00ff00", "#00cc00")
        )
        self.log_text.pack(fill="x", padx=10, pady=(0, 10))  # Mudado de fill="both", expand=True


        # Estatísticas compactas
        self.frame_stats = ctk.CTkFrame(self.frame_main, fg_color=("#1e1e2e", "#1a1a2a"), corner_radius=10)
        self.frame_stats.pack(pady=8, padx=10, fill="x")

        stats_grid = ctk.CTkFrame(self.frame_stats, fg_color="transparent")
        stats_grid.pack(pady=10)

        # Baixados
        ctk.CTkLabel(stats_grid, text="Baixados:", font=("Segoe UI", 10)).grid(row=0, column=0, padx=15)
        self.label_downloaded = ctk.CTkLabel(stats_grid, text="0/0", font=("Segoe UI", 16, "bold"), text_color=("#00d4ff", "#00a8cc"))
        self.label_downloaded.grid(row=1, column=0, padx=15)

        # Próximo vídeo em
        ctk.CTkLabel(stats_grid, text="Próximo em:", font=("Segoe UI", 10)).grid(row=0, column=1, padx=15)
        self.label_countdown = ctk.CTkLabel(stats_grid, text="--", font=("Segoe UI", 16, "bold"), text_color=("#ffd700", "#ffcc00"))
        self.label_countdown.grid(row=1, column=1, padx=15)

        # Delay configurado
        ctk.CTkLabel(stats_grid, text="Delay:", font=("Segoe UI", 10)).grid(row=0, column=3, padx=15)
        self.label_delay_time = ctk.CTkLabel(stats_grid, text="30s", font=("Segoe UI", 16, "bold"), text_color=("#a0a0ff", "#8080dd"))
        self.label_delay_time.grid(row=1, column=3, padx=15)

        # Tempo decorrido
        ctk.CTkLabel(stats_grid, text="Decorrido:", font=("Segoe UI", 10)).grid(row=0, column=2, padx=15)
        self.label_elapsed = ctk.CTkLabel(stats_grid, text="00:00:00", font=("Segoe UI", 16, "bold"), text_color=("#ff9800", "#ff8800"))
        self.label_elapsed.grid(row=1, column=2, padx=15)

        # Status
        self.label_status = ctk.CTkLabel(
            self.frame_main, 
            text="⏳ Aguardando...", 
            font=("Segoe UI", 12),
            text_color=("#a0a0a0", "#808080")
        )
        self.label_status.pack(pady=5)

        # Botões
        self.frame_buttons = ctk.CTkFrame(self.frame_main, fg_color="transparent")
        self.frame_buttons.pack(pady=10)
        
        self.btn_download = ctk.CTkButton(
            self.frame_buttons, 
            text="⬇️ INICIAR DOWNLOAD", 
            command=self.start_download_thread, 
            width=240, 
            height=50, 
            font=("Segoe UI", 13, "bold"), 
            fg_color=("#00C853", "#00a843"),
            hover_color=("#00a843", "#008833"),
            corner_radius=12
        )
        self.btn_download.pack(side="left", padx=5)
        
        self.btn_cancel = ctk.CTkButton(
            self.frame_buttons, 
            text="❌ CANCELAR", 
            command=self.cancel_download_action, 
            width=180, 
            height=50, 
            font=("Segoe UI", 13, "bold"), 
            fg_color=("#ff5252", "#ff3838"),
            hover_color=("#ff3838", "#ff1f1f"),
            corner_radius=12,
            state="disabled"
        )
        self.btn_cancel.pack(side="left", padx=5)

    # --- FUNÇÕES ---

    def log_message(self, message):
        """Adiciona mensagem ao console de log"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.insert("end", f"[{timestamp}] {message}\n")
        self.log_text.see("end")

    def select_folder(self):
        folder_selected = filedialog.askdirectory()
        if folder_selected:
            self.folder_path.set(folder_selected)
            folder_name = os.path.basename(folder_selected) if os.path.basename(folder_selected) else folder_selected
            self.label_folder.configure(text=f"📂 .../{folder_name}")

    def is_valid_youtube_url(self, url):
        youtube_patterns = [
            r'(https?://)?(www\.)?(youtube|youtu|youtube-nocookie)\.(com|be)/',
            r'(https?://)?(www\.)?youtu\.be/',
        ]
        return any(re.match(pattern, url) for pattern in youtube_patterns)

    def check_url_pasted(self, event=None):
        current_url = self.entry_url.get().strip()
        
        if (current_url and 
            current_url != self.last_url_check and 
            self.is_valid_youtube_url(current_url) and 
            not self.is_downloading and
            self.confirmation_dialog is None):
            
            self.last_url_check = current_url
            self.show_confirmation_dialog()

    def show_confirmation_dialog(self):
        self.confirmation_dialog = ctk.CTkToplevel(self)
        self.confirmation_dialog.title("Iniciar Download?")
        self.confirmation_dialog.geometry("450x250")
        self.confirmation_dialog.resizable(False, False)
        self.confirmation_dialog.transient(self)
        self.confirmation_dialog.grab_set()
        
        frame = ctk.CTkFrame(self.confirmation_dialog, fg_color="transparent")
        frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        ctk.CTkLabel(frame, text="🎬", font=("Segoe UI", 48)).pack(pady=(10, 5))
        ctk.CTkLabel(frame, text="Link do YouTube detectado!", font=("Segoe UI", 18, "bold"), text_color=("#00d4ff", "#00d4ff")).pack(pady=5)
        ctk.CTkLabel(frame, text="Deseja iniciar o download agora?", font=("Segoe UI", 13)).pack(pady=10)
        
        button_frame = ctk.CTkFrame(frame, fg_color="transparent")
        button_frame.pack(pady=20)
        
        ctk.CTkButton(button_frame, text="📁 Mudar Pasta", command=self.on_change_folder_click, width=140, height=45, font=("Segoe UI", 13, "bold"), fg_color=("#2a2a3e", "#1f1f2e"), hover_color=("#3a3a4e", "#2f2f3e"), corner_radius=10).pack(side="left", padx=5)
        ctk.CTkButton(button_frame, text="⬇️ Iniciar Agora", command=self.on_start_now_click, width=140, height=45, font=("Segoe UI", 13, "bold"), fg_color=("#00C853", "#00a843"), hover_color=("#00a843", "#008833"), corner_radius=10).pack(side="left", padx=5)
        ctk.CTkButton(button_frame, text="❌ Cancelar", command=self.close_confirmation_dialog, width=100, height=45, font=("Segoe UI", 13, "bold"), fg_color=("#ff5252", "#ff3838"), hover_color=("#ff3838", "#ff1f1f"), corner_radius=10).pack(side="left", padx=5)
        
        self.confirmation_dialog.bind("<Escape>", lambda e: self.close_confirmation_dialog())
        self.confirmation_dialog.update_idletasks()
        x = self.winfo_x() + (self.winfo_width() - self.confirmation_dialog.winfo_width()) // 2
        y = self.winfo_y() + (self.winfo_height() - self.confirmation_dialog.winfo_height()) // 2
        self.confirmation_dialog.geometry(f"+{x}+{y}")

    def on_change_folder_click(self):
        self.close_confirmation_dialog()
        self.select_folder()
        self.after(100, self.show_confirmation_dialog)

    def on_start_now_click(self):
        self.close_confirmation_dialog()
        self.start_download_thread()

    def close_confirmation_dialog(self):
        if self.confirmation_dialog:
            self.confirmation_dialog.grab_release()
            self.confirmation_dialog.destroy()
            self.confirmation_dialog = None

    def calculate_adaptive_delay(self, total_videos):
        """Calcula delay adaptativo baseado no tamanho da playlist"""
        if total_videos <= 20:
            return 30  # 30 segundos
        elif total_videos <= 50:
            return 45  # 45 segundos
        elif total_videos <= 100:
            return 60  # 1 minuto
        elif total_videos <= 500:
            return 90  # 1.5 minutos
        elif total_videos <= 1000:
            return 120  # 2 minutos
        else:
            return 180  # 3 minutos para playlists gigantes (1000+)

    def format_time(self, seconds):
        if seconds < 0:
            return "--:--:--"
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"

    def cancel_download_action(self):
        if self.is_downloading:
            self.cancel_download = True
            self.label_status.configure(text="🛑 Cancelando download...", text_color="#ff9800")
            self.btn_cancel.configure(state="disabled")

    def start_download_thread(self):
        url = self.entry_url.get()
        if not url:
            self.label_status.configure(text="❌ Erro: Cole uma URL válida!", text_color="#ff5252")
            return
        
        self.cancel_download = False
        self.is_downloading = True
        self.start_time = time.time()
        self.downloaded_videos = 0
        
        self.btn_download.configure(state="disabled", text="⏳ Carregando...")
        self.btn_cancel.configure(state="normal")
        self.label_status.configure(text="🔍 Carregando informações da playlist...", text_color="white")
        
        self.download_thread = threading.Thread(target=self.run_download, args=(url,))
        self.download_thread.start()

    def update_elapsed_time(self):
        """Atualiza tempo decorrido"""
        if self.start_time and self.is_downloading:
            elapsed = time.time() - self.start_time
            self.label_elapsed.configure(text=self.format_time(elapsed))
            self.after(1000, self.update_elapsed_time)

    def run_download(self, url):
        path = self.folder_path.get()
        
        try:
            # FASE 1: Carregar informações da playlist
            self.label_status.configure(text="🔍 Lendo playlist...")
            self.log_message("🔍 Carregando informações da playlist/vídeo...")
            with YoutubeDL({'quiet': True, 'no_warnings': True, 'extract_flat': True, 'socket_timeout': 300}) as ydl:
                info = ydl.extract_info(url, download=False)
                
                if self.cancel_download:
                    return
                
                # Detecta se é playlist ou vídeo único
                if 'entries' in info:
                    # É uma playlist - extrai URLs individuais
                    self.playlist_videos = []
                    for entry in info['entries']:
                        if entry:
                            video_url = f"https://www.youtube.com/watch?v={entry.get('id', '')}" if entry.get('id') else entry.get('url', '')
                            self.playlist_videos.append({
                                'title': entry.get('title', 'Unknown'),
                                'url': video_url
                            })
                    
                    self.total_videos = len(self.playlist_videos)
                    playlist_title = info.get('title', 'Playlist')
                    
                    # Calcula delay adaptativo
                    self.calculated_delay = self.calculate_adaptive_delay(self.total_videos)
                    self.label_delay_time.configure(text=f"{self.calculated_delay}s")
                    
                    # Calcula tempo estimado total
                    estimated_delay_total = (self.total_videos - 1) * self.calculated_delay
                    estimated_time_str = self.format_time(estimated_delay_total)
                    
                    # Mostra aviso se playlist muito grande
                    if self.total_videos > 100:
                        warning = f" ⚠️ Playlist grande! Tempo estimado de espera: {estimated_time_str}"
                    else:
                        warning = ""
                    
                    self.label_status.configure(text=f"📋 Playlist: {playlist_title} ({self.total_videos} vídeos){warning}")
                else:
                    self.playlist_videos = [{'title': info.get('title', 'Video'), 'url': url}]
                    self.total_videos = 1
                    self.calculated_delay = 0  # Sem delay para vídeo único
                    self.label_status.configure(text=f"🎬 Vídeo: {info.get('title', 'Video')}")
                
                # Cria lista visual
                self.create_video_list()
                
                # PRÉ-SCAN: Verifica quais vídeos já foram baixados
                self.label_status.configure(text="🔍 Verificando vídeos já baixados...")
                already_downloaded = 0
                
                for idx, video in enumerate(self.playlist_videos):
                    video_title = video['title']
                    safe_title = "".join(c for c in video_title if c.isalnum() or c in (' ', '-', '_', '.')).strip()
                    video_path = os.path.join(path, f"{safe_title}.mkv")
                    
                    if os.path.exists(video_path):
                        # Marca como já baixado na UI
                        self.video_list_items[idx].update_status("done", 100)
                        already_downloaded += 1
                
                # Atualiza contador inicial
                self.downloaded_videos = already_downloaded
                self.update_stats_display()
                
                if already_downloaded > 0:
                    self.label_status.configure(
                        text=f"✅ {already_downloaded} vídeos já baixados! Continuando do vídeo {already_downloaded + 1}...",
                        text_color="#00ff88"
                    )
                    time.sleep(2)  # Pausa para mostrar mensagem
                
                # Inicia timer de tempo decorrido
                self.after(0, self.update_elapsed_time)
                
                # FASE 2: Download sequencial
                for idx, video in enumerate(self.playlist_videos):
                    if self.cancel_download:
                        break
                    
                    self.current_video_index = idx
                    self.download_single_video(idx, video, path)
                    
                    # Delay entre vídeos (exceto no último)
                    if idx < len(self.playlist_videos) - 1 and not self.cancel_download:
                        self.countdown_delay(self.calculated_delay)
                
                if not self.cancel_download:
                    self.label_status.configure(text="✅ Todos os downloads concluídos!", text_color="#00C853")
                    
        except Exception as e:
            if not self.cancel_download:
                self.label_status.configure(text=f"❌ Erro: {str(e)}", text_color="#ff5252")
                print(f"Erro: {e}")
        
        finally:
            self.is_downloading = False
            self.cancel_download = False
            self.btn_download.configure(state="normal", text="⬇️ INICIAR DOWNLOAD")
            self.btn_cancel.configure(state="disabled")

    def create_video_list(self):
        """Cria lista visual de vídeos"""
        # Limpa lista anterior
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        
        self.video_list_items = []
        
        for idx, video in enumerate(self.playlist_videos):
            item = VideoListItem(self.scrollable_frame, idx + 1, video['title'])
            item.pack(fill="x", pady=3, padx=5)
            self.video_list_items.append(item)

    def download_single_video(self, idx, video, path):
        """Baixa um único vídeo"""
        if self.cancel_download:
            return
        
        # Verifica se o vídeo já foi baixado
        video_title = video['title']
        # Remove caracteres inválidos do nome do arquivo
        safe_title = "".join(c for c in video_title if c.isalnum() or c in (' ', '-', '_', '.')).strip()
        
        # Verifica se arquivo já existe (com extensão .mkv)
        video_path = os.path.join(path, f"{safe_title}.mkv")
        
        if os.path.exists(video_path):
            # Vídeo já existe, pula
            self.video_list_items[idx].update_status("done", 100)
            self.downloaded_videos += 1
            self.update_stats_display()
            self.label_status.configure(text=f"⏭️ Pulando: {video['title'][:50]}... (já baixado)", text_color="#00ff88")
            time.sleep(1)  # Pequena pausa para mostrar mensagem
            return
        
        # Atualiza status para "downloading"
        self.video_list_items[idx].update_status("downloading", 0)
        self.label_status.configure(text=f"⬇️ Baixando: {video['title'][:50]}...", text_color="#00d4ff")
        self.log_message(f"⬇️ Iniciando download do vídeo #{idx + 1}: {video['title'][:50]}...")
        
        def progress_hook(d):
            if self.cancel_download:
                return
            
            if d['status'] == 'downloading':
                # Porcentagem
                p = d.get('_percent_str', '0%').replace('%', '')
                try:
                    percent = float(p)
                except:
                    percent = 0
                
                # Velocidade (bytes/s -> MB/s)
                speed_bytes = d.get('speed', 0)
                speed_mb = speed_bytes / (1024 * 1024) if speed_bytes else 0
                
                # Tamanho
                downloaded_bytes = d.get('downloaded_bytes', 0)
                total_bytes = d.get('total_bytes', 0) or d.get('total_bytes_estimate', 0)
                downloaded_mb = downloaded_bytes / (1024 * 1024)
                total_mb = total_bytes / (1024 * 1024) if total_bytes else 0
                
                # ETA
                eta_seconds = d.get('eta', 0)
                eta_str = self.format_time(eta_seconds) if eta_seconds else "--"
                
                # Atualiza UI
                self.video_list_items[idx].update_status(
                    "downloading", 
                    percent, 
                    speed=speed_mb,
                    downloaded=downloaded_mb,
                    total=total_mb,
                    eta=eta_str
                )
            elif d['status'] == 'finished':
                self.video_list_items[idx].update_status("done", 100)
                self.downloaded_videos += 1
                self.update_stats_display()
        
        # Determina formato baseado na seleção
        quality = self.quality_var.get()
        format_ext = self.format_var.get().lower()

        if quality == "Melhor (4K)":
            format_string = 'bestvideo+bestaudio/best'
        elif quality == "Áudio apenas":
            format_string = 'bestaudio/best'
            format_ext = 'mp3'
        else:
            # Extrai resolução (ex: "1080p" -> "1080")
            height = quality.replace('p', '')
            format_string = f'bestvideo[height<={height}]+bestaudio/best[height<={height}]'
        
        ydl_opts = {
            'format': format_string,
            'merge_output_format': format_ext,
            'outtmpl': f'{path}/%(title)s.%(ext)s',
            'progress_hooks': [progress_hook],
            
            # LOGS E DEBUG
            'quiet': False,  # Mudado para mostrar logs
            'no_warnings': False,  # Mostrar avisos
            'verbose': True,  # Modo verbose para debug
            
            # TIMEOUTS AUMENTADOS
            'socket_timeout': 300,  # 60 → 300 segundos (5 minutos)
            'retries': 10,  # 5 → 10 tentativas
            'fragment_retries': 10,  # Retry de fragmentos
            'file_access_retries': 5,  # Retry de acesso a arquivo
            
            # ANTI-BLOQUEIO
            'nocheckcertificate': True,  # Ignora erros SSL
            'age_limit': None,  # Bypass restrição de idade
            'extractor_args': {  # Configurações específicas do YouTube
                'youtube': {
                    'player_client': ['android', 'web'],
                    'player_skip': ['webpage', 'configs'],
                }
            },
            
            # Headers atualizados
            'http_headers': {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'Accept-Language': 'pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7',
                'Sec-Fetch-Mode': 'navigate',
            },
            
            # Não baixa novamente se já existe
            'nooverwrites': True,
            
            # PROTEÇÃO ANTI-RATE LIMIT
            'sleep_interval': 5,
            'max_sleep_interval': 10,
            'sleep_interval_requests': 2,
            'sleep_interval_subtitles': 3,
        }
        
        try:
            with YoutubeDL(ydl_opts) as ydl:
                if self.cancel_download:
                    return
                ydl.download([video['url']])
                
        except Exception as e:
            if not self.cancel_download:
                error_msg = str(e)
                self.video_list_items[idx].update_status("error", 0)
                self.log_message(f"❌ ERRO no vídeo {idx + 1}: {error_msg}")
                print(f"Erro no vídeo {idx + 1}: {e}")
                
                # Mensagens específicas para erros comuns
                if "403" in error_msg or "Forbidden" in error_msg:
                    self.label_status.configure(
                        text="❌ Erro 403: YouTube bloqueou. Tente: 1) Fazer login no Chrome 2) Atualizar yt-dlp",
                        text_color="#ff5252"
                    )
                    self.log_message("💡 SOLUÇÃO: Execute 'pip install --upgrade yt-dlp' e faça login no YouTube pelo Chrome")
                elif "429" in error_msg:
                    self.label_status.configure(
                        text="❌ Erro 429: Muitas requisições. Aguarde alguns minutos.",
                        text_color="#ff5252"
                    )
                    self.log_message("💡 SOLUÇÃO: Aguarde 5-10 minutos antes de tentar novamente")
                else:
                    self.label_status.configure(
                        text=f"❌ Erro: {error_msg[:100]}",
                        text_color="#ff5252"
                    )

    def countdown_delay(self, seconds):
        """Countdown de delay entre vídeos"""
        for remaining in range(seconds, 0, -1):
            if self.cancel_download:
                break
            
            self.delay_countdown = remaining
            self.label_countdown.configure(text=f"{remaining}s")
            self.label_status.configure(text=f"⏱️ Aguardando {remaining}s para evitar bloqueio...", text_color="#ffa500")
            
            # Marca vídeo atual como "delay"
            if self.current_video_index < len(self.video_list_items):
                self.video_list_items[self.current_video_index].update_status("delay", 100)
            
            time.sleep(1)
        
        self.label_countdown.configure(text="--")

    def update_stats_display(self):
        """Atualiza display de estatísticas"""
        self.label_downloaded.configure(text=f"{self.downloaded_videos}/{self.total_videos}")


if __name__ == "__main__":
    app = App()
    app.mainloop()