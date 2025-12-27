import customtkinter as ctk
from tkinter import filedialog
from yt_dlp import YoutubeDL
import threading
import os
from datetime import datetime
import time
import re

# Configuração da aparência (Cyber-Professional)
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

# PALETA DE CORES CYBER-PROFESSIONAL
COLORS = {
    # Fundo
    'bg_primary': '#0f172a',      # Slate-950
    'bg_secondary': '#1e293b',    # Slate-900
    'bg_tertiary': '#334155',     # Slate-700
    
    # Ação
    'cyan_primary': '#06b6d4',
    'cyan_hover': '#0891b2',
    'emerald_primary': '#10b981',
    'emerald_hover': '#059669',
    'rose_primary': '#f43f5e',
    'rose_hover': '#e11d48',
    
    # Texto
    'text_primary': '#cbd5e1',    # Slate-300
    'text_secondary': '#94a3b8',  # Slate-400
    'text_accent': '#06b6d4',     # Cyan
}


class VideoListItem(ctk.CTkFrame):
    """Widget para cada vídeo na lista com informações detalhadas - Estilo Cyber"""
    def __init__(self, parent, video_num, title, **kwargs):
        super().__init__(parent, **kwargs)
        
        self.configure(
            fg_color=("#2a2a3e", "#1f1f2e"),
            corner_radius=8
        )
        
        # Container principal
        main_container = ctk.CTkFrame(self, fg_color="transparent")
        main_container.pack(fill="x", padx=10, pady=8)
        
        # Linha 1: Número, Status, Título, Porcentagem
        top_row = ctk.CTkFrame(main_container, fg_color="transparent")
        top_row.pack(fill="x")
        
        # Número
        self.label_num = ctk.CTkLabel(
            top_row,
            text=f"#{video_num}",
            font=("Segoe UI", 11, "bold"),
            width=40
        )
        self.label_num.pack(side="left", padx=(0, 10))
        
        # Status
        self.label_status = ctk.CTkLabel(
            top_row,
            text="⏳",
            font=("Segoe UI", 16),
            width=30
        )
        self.label_status.pack(side="left")
        
        # Título
        self.label_title = ctk.CTkLabel(
            top_row,
            text=title[:60] + "..." if len(title) > 60 else title,
            font=("Segoe UI", 10),
            anchor="w"
        )
        self.label_title.pack(side="left", fill="x", expand=True, padx=10)
        
        # Porcentagem
        self.label_percent = ctk.CTkLabel(
            top_row,
            text="0%",
            font=("Segoe UI", 11, "bold"),
            text_color=("#a0a0a0", "#808080"),
            width=50
        )
        self.label_percent.pack(side="right")
        
        # Linha 2: Informações detalhadas (velocidade, tamanho, ETA)
        info_row = ctk.CTkFrame(main_container, fg_color="transparent")
        info_row.pack(fill="x", pady=(5, 0))
        
        # Velocidade
        self.label_speed = ctk.CTkLabel(
            info_row,
            text="⚡ -- MB/s",
            font=("Consolas", 9),
            text_color=("#808080", "#606060")
        )
        self.label_speed.pack(side="left", padx=(50, 20))
        
        # Tamanho
        self.label_size = ctk.CTkLabel(
            info_row,
            text="📦 -- / --",
            font=("Consolas", 9),
            text_color=("#808080", "#606060")
        )
        self.label_size.pack(side="left", padx=20)
        
        # ETA
        self.label_eta = ctk.CTkLabel(
            info_row,
            text="⏱ ETA: --",
            font=("Consolas", 9),
            text_color=("#808080", "#606060")
        )
        self.label_eta.pack(side="left", padx=20)
        
        # Barra de progresso (maior)
        self.progress = ctk.CTkProgressBar(
            main_container,
            height=8,
            corner_radius=4
        )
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

        # Configurações da Janela - Cyber Professional
        self.title("YouTube Pro Downloader")
        self.geometry("1200x800")
        self.minsize(1000, 700)
        self.resizable(True, True)
        self.configure(fg_color=COLORS['bg_primary'])  # Fundo Slate-950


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

        # Header Cyber-Professional
        self.frame_header = ctk.CTkFrame(
            self,
            fg_color=COLORS['bg_secondary'],
            corner_radius=0,
            height=70
        )
        self.frame_header.pack(fill="x", padx=0, pady=0)
        self.frame_header.pack_propagate(False)

        # Container do header
        header_container = ctk.CTkFrame(self.frame_header, fg_color="transparent")
        header_container.pack(fill="both", expand=True, padx=20, pady=15)

        # Logo e Título (Esquerda)
        logo_frame = ctk.CTkFrame(header_container, fg_color="transparent")
        logo_frame.pack(side="left")

        # Ícone
        logo_icon = ctk.CTkLabel(
            logo_frame,
            text="📽",
            font=("Segoe UI", 24),
            text_color=COLORS['cyan_primary']
        )
        logo_icon.pack(side="left", padx=(0, 10))

        # Título e subtítulo
        title_container = ctk.CTkFrame(logo_frame, fg_color="transparent")
        title_container.pack(side="left")

        title_label = ctk.CTkLabel(
            title_container,
            text="YouTube Pro Downloader",
            font=("Segoe UI", 16, "bold"),
            text_color=COLORS['text_primary']
        )
        title_label.pack(anchor="w")

        subtitle_label = ctk.CTkLabel(
            title_container,
            text="ADVANCED SEQUENTIAL ENGINE V4.0",
            font=("Consolas", 8),
            text_color=COLORS['text_secondary']
        )
        subtitle_label.pack(anchor="w")

        # Status e Timer (Direita)
        status_frame = ctk.CTkFrame(header_container, fg_color="transparent")
        status_frame.pack(side="right")

        # Badge de Status
        self.status_badge = ctk.CTkLabel(
            status_frame,
            text="STATUS\nOcioso",
            font=("Consolas", 9),
            text_color=COLORS['text_secondary'],
            fg_color=COLORS['bg_tertiary'],
            corner_radius=6,
            padx=15,
            pady=8
        )
        self.status_badge.pack(side="left", padx=10)

        # Badge de Timer
        self.timer_badge = ctk.CTkLabel(
            status_frame,
            text="DECORRIDO\n00:00:00",
            font=("Consolas", 9, "bold"),
            text_color=COLORS['cyan_primary'],
            fg_color=COLORS['bg_tertiary'],
            corner_radius=6,
            padx=15,
            pady=8
        )
        self.timer_badge.pack(side="left")

        # Container principal com 2 colunas
        self.frame_main = ctk.CTkFrame(self, fg_color=COLORS['bg_primary'])
        self.frame_main.pack(fill="both", expand=True, padx=20, pady=20)

        # Grid de 2 colunas
        self.frame_main.grid_columnconfigure(0, weight=1, minsize=300)  # Controles
        self.frame_main.grid_columnconfigure(1, weight=2, minsize=500)  # Monitoramento
        self.frame_main.grid_rowconfigure(0, weight=1)

        # COLUNA ESQUERDA - Controles
        self.frame_controls = ctk.CTkFrame(
            self.frame_main,
            fg_color="transparent"
        )
        self.frame_controls.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        # COLUNA DIREITA - Monitoramento
        self.frame_monitor = ctk.CTkFrame(
            self.frame_main,
            fg_color="transparent"
        )
        self.frame_monitor.grid(row=0, column=1, sticky="nsew")

        # ===== COLUNA ESQUERDA - CARDS DE CONTROLE =====

        # Card: Link do Vídeo/Playlist
        card_url = ctk.CTkFrame(
            self.frame_controls,
            fg_color=COLORS['bg_secondary'],
            corner_radius=10,
            border_width=1,
            border_color=COLORS['bg_tertiary']
        )
        card_url.pack(fill="x", pady=(0, 15))

        # Header do card
        url_header = ctk.CTkLabel(
            card_url,
            text="LINK DO VÍDEO OU PLAYLIST",
            font=("Segoe UI", 10, "bold"),
            text_color=COLORS['text_secondary'],
            anchor="w"
        )
        url_header.pack(fill="x", padx=15, pady=(15, 5))

        # Input com ícone
        url_input_frame = ctk.CTkFrame(card_url, fg_color="transparent")
        url_input_frame.pack(fill="x", padx=15, pady=(0, 15))

        url_icon = ctk.CTkLabel(
            url_input_frame,
            text="🔗",
            font=("Segoe UI", 14)
        )
        url_icon.pack(side="left", padx=(0, 5))

        self.entry_url = ctk.CTkEntry(
            url_input_frame,
            placeholder_text="Cole o link do YouTube aqui...",
            height=40,
            border_width=0,
            corner_radius=8,
            fg_color=COLORS['bg_primary'],
            text_color=COLORS['text_primary'],
            placeholder_text_color=COLORS['text_secondary'],
            font=("Segoe UI", 10)
        )
        self.entry_url.pack(side="left", fill="x", expand=True)
        self.entry_url.bind("<KeyRelease>", self.check_url_pasted)
        self.entry_url.bind("<<Paste>>", lambda e: self.after(100, self.check_url_pasted))

        # Card: Destino dos Arquivos
        card_dest = ctk.CTkFrame(
            self.frame_controls,
            fg_color=COLORS['bg_secondary'],
            corner_radius=10,
            border_width=1,
            border_color=COLORS['bg_tertiary']
        )
        card_dest.pack(fill="x", pady=(0, 15))

        dest_header = ctk.CTkLabel(
            card_dest,
            text="DESTINO DOS ARQUIVOS",
            font=("Segoe UI", 10, "bold"),
            text_color=COLORS['text_secondary'],
            anchor="w"
        )
        dest_header.pack(fill="x", padx=15, pady=(15, 5))

        dest_content = ctk.CTkFrame(card_dest, fg_color="transparent")
        dest_content.pack(fill="x", padx=15, pady=(0, 15))

        folder_icon = ctk.CTkLabel(
            dest_content,
            text="📁",
            font=("Segoe UI", 14)
        )
        folder_icon.pack(side="left", padx=(0, 5))

        self.label_folder = ctk.CTkLabel(
            dest_content,
            text="/Downloads/YouTube-Pro",
            font=("Consolas", 9),
            text_color=COLORS['text_secondary'],
            anchor="w"
        )
        self.label_folder.pack(side="left", fill="x", expand=True)

        self.btn_folder = ctk.CTkButton(
            dest_content,
            text="Alterar",
            command=self.select_folder,
            width=70,
            height=30,
            corner_radius=6,
            fg_color=COLORS['bg_tertiary'],
            hover_color=COLORS['cyan_hover'],
            font=("Segoe UI", 9, "bold"),
            text_color=COLORS['text_primary']
        )
        self.btn_folder.pack(side="right")

        # Card: Qualidade e Formato
        card_config = ctk.CTkFrame(
            self.frame_controls,
            fg_color=COLORS['bg_secondary'],
            corner_radius=10,
            border_width=1,
            border_color=COLORS['bg_tertiary']
        )
        card_config.pack(fill="x", pady=(0, 15))

        config_header = ctk.CTkLabel(
            card_config,
            text="QUALIDADE E FORMATO",
            font=("Segoe UI", 10, "bold"),
            text_color=COLORS['text_secondary'],
            anchor="w"
        )
        config_header.pack(fill="x", padx=15, pady=(15, 10))

        config_grid = ctk.CTkFrame(card_config, fg_color="transparent")
        config_grid.pack(fill="x", padx=15, pady=(0, 15))

        # Qualidade
        quality_label = ctk.CTkLabel(
            config_grid,
            text="Qualidade",
            font=("Segoe UI", 9),
            text_color=COLORS['text_secondary']
        )
        quality_label.grid(row=0, column=0, sticky="w", pady=(0, 5))

        self.quality_menu = ctk.CTkOptionMenu(
            config_grid,
            values=["Melhor (4K)", "1080p", "720p", "480p", "360p", "240p", "Áudio apenas"],
            variable=self.quality_var,
            width=200,
            height=35,
            corner_radius=6,
            fg_color=COLORS['bg_primary'],
            button_color=COLORS['cyan_primary'],
            button_hover_color=COLORS['cyan_hover'],
            dropdown_fg_color=COLORS['bg_secondary'],
            dropdown_hover_color=COLORS['bg_tertiary'],
            font=("Segoe UI", 10),
            text_color=COLORS['text_primary']
        )
        self.quality_menu.grid(row=1, column=0, sticky="ew", pady=(0, 10))

        # Formato
        format_label = ctk.CTkLabel(
            config_grid,
            text="Formato",
            font=("Segoe UI", 9),
            text_color=COLORS['text_secondary']
        )
        format_label.grid(row=2, column=0, sticky="w", pady=(0, 5))

        self.format_menu = ctk.CTkOptionMenu(
            config_grid,
            values=["MKV", "MP4", "WEBM"],
            variable=self.format_var,
            width=200,
            height=35,
            corner_radius=6,
            fg_color=COLORS['bg_primary'],
            button_color=COLORS['bg_tertiary'],
            button_hover_color=COLORS['cyan_hover'],
            dropdown_fg_color=COLORS['bg_secondary'],
            dropdown_hover_color=COLORS['bg_tertiary'],
            font=("Segoe UI", 10),
            text_color=COLORS['text_primary']
        )
        self.format_menu.grid(row=3, column=0, sticky="ew")

        config_grid.grid_columnconfigure(0, weight=1)

        # Card: Estatísticas
        card_stats = ctk.CTkFrame(
            self.frame_controls,
            fg_color=COLORS['bg_secondary'],
            corner_radius=10,
            border_width=1,
            border_color=COLORS['bg_tertiary']
        )
        card_stats.pack(fill="x", pady=(0, 15))

        stats_header = ctk.CTkLabel(
            card_stats,
            text="ITENS PROCESSADOS",
            font=("Segoe UI", 10, "bold"),
            text_color=COLORS['text_secondary'],
            anchor="w"
        )
        stats_header.pack(fill="x", padx=15, pady=(15, 10))

        stats_content = ctk.CTkFrame(card_stats, fg_color="transparent")
        stats_content.pack(fill="x", padx=15, pady=(0, 15))

        self.label_downloaded = ctk.CTkLabel(
            stats_content,
            text="0 / 0",
            font=("Consolas", 24, "bold"),
            text_color=COLORS['cyan_primary']
        )
        self.label_downloaded.pack()

        stats_subtitle = ctk.CTkLabel(
            stats_content,
            text="Próximo em: --",
            font=("Consolas", 9),
            text_color=COLORS['text_secondary']
        )
        stats_subtitle.pack()
        self.label_countdown = stats_subtitle

        # Botão de Ação Principal
        self.btn_download = ctk.CTkButton(
            self.frame_controls,
            text="⬇️  INICIAR DOWNLOAD",
            command=self.start_download_thread,
            height=50,
            corner_radius=10,
            fg_color=COLORS['emerald_primary'],
            hover_color=COLORS['emerald_hover'],
            font=("Segoe UI", 13, "bold"),
            text_color="#ffffff"
        )
        self.btn_download.pack(fill="x", pady=(0, 10))

        self.btn_cancel = ctk.CTkButton(
            self.frame_controls,
            text="❌  CANCELAR",
            command=self.cancel_download_action,
            height=40,
            corner_radius=10,
            fg_color=COLORS['rose_primary'],
            hover_color=COLORS['rose_hover'],
            font=("Segoe UI", 11, "bold"),
            text_color="#ffffff",
            state="disabled"
        )
        self.btn_cancel.pack(fill="x")

        # ===== COLUNA DIREITA - MONITORAMENTO =====

        # Card: Fila de Itens
        card_queue = ctk.CTkFrame(
            self.frame_monitor,
            fg_color=COLORS['bg_secondary'],
            corner_radius=10,
            border_width=1,
            border_color=COLORS['bg_tertiary']
        )
        card_queue.pack(fill="both", expand=True, pady=(0, 15))

        queue_header = ctk.CTkFrame(card_queue, fg_color="transparent")
        queue_header.pack(fill="x", padx=15, pady=15)

        queue_icon = ctk.CTkLabel(
            queue_header,
            text="📋",
            font=("Segoe UI", 14)
        )
        queue_icon.pack(side="left", padx=(0, 8))

        queue_title = ctk.CTkLabel(
            queue_header,
            text="Fila de Itens",
            font=("Segoe UI", 12, "bold"),
            text_color=COLORS['text_primary']
        )
        queue_title.pack(side="left")

        # Frame rolável para lista
        self.scrollable_frame = ctk.CTkScrollableFrame(
            card_queue,
            fg_color="transparent",
            scrollbar_button_color=COLORS['bg_tertiary'],
            scrollbar_button_hover_color=COLORS['cyan_primary']
        )
        self.scrollable_frame.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        # Mensagem quando vazio
        self.label_empty = ctk.CTkFrame(self.scrollable_frame, fg_color="transparent")
        self.label_empty.pack(expand=True, pady=50)

        empty_icon = ctk.CTkLabel(
            self.label_empty,
            text="📂",
            font=("Segoe UI", 48),
            text_color=COLORS['text_secondary']
        )
        empty_icon.pack()

        empty_text = ctk.CTkLabel(
            self.label_empty,
            text="Cole um link para carregar a fila de download...",
            font=("Segoe UI", 11),
            text_color=COLORS['text_secondary']
        )
        empty_text.pack(pady=(10, 0))

        # Card: Console de Logs
        card_console = ctk.CTkFrame(
            self.frame_monitor,
            fg_color=COLORS['bg_secondary'],
            corner_radius=10,
            border_width=1,
            border_color=COLORS['bg_tertiary'],
            height=150
        )
        card_console.pack(fill="x")
        card_console.pack_propagate(False)

        console_header = ctk.CTkFrame(card_console, fg_color="transparent")
        console_header.pack(fill="x", padx=15, pady=(15, 10))

        console_icon = ctk.CTkLabel(
            console_header,
            text="💻",
            font=("Segoe UI", 12)
        )
        console_icon.pack(side="left", padx=(0, 8))

        console_title = ctk.CTkLabel(
            console_header,
            text="Console de Log do Sistema",
            font=("Segoe UI", 10, "bold"),
            text_color=COLORS['text_secondary']
        )
        console_title.pack(side="left")

        self.log_text = ctk.CTkTextbox(
            card_console,
            height=80,
            font=("Consolas", 9),
            fg_color=COLORS['bg_primary'],
            text_color=COLORS['cyan_primary'],
            border_width=0,
            corner_radius=6
        )
        self.log_text.pack(fill="both", expand=True, padx=15, pady=(0, 15))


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
            self.status_badge.configure(text="STATUS\n🛑 Cancelando...")
            self.btn_cancel.configure(state="disabled")

    def start_download_thread(self):
        url = self.entry_url.get()
        if not url:
            self.status_badge.configure(text="STATUS\n❌ URL Inválida")
            return
        
        self.cancel_download = False
        self.is_downloading = True
        self.start_time = time.time()
        self.downloaded_videos = 0
        
        self.btn_download.configure(state="disabled", text="⏳ Carregando...")
        self.btn_cancel.configure(state="normal")
        self.status_badge.configure(text="STATUS\n🔍 Carregando...")
        
        self.download_thread = threading.Thread(target=self.run_download, args=(url,))
        self.download_thread.start()

    def update_elapsed_time(self):
        """Atualiza tempo decorrido"""
        if self.start_time and self.is_downloading:
            elapsed = time.time() - self.start_time
            self.timer_badge.configure(text=f"DECORRIDO\n{self.format_time(elapsed)}")
            self.after(1000, self.update_elapsed_time)

    def run_download(self, url):
        path = self.folder_path.get()
        
        try:
            # FASE 1: Carregar informações da playlist
            self.status_badge.configure(text="STATUS\n🔍 Lendo...")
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
                    
                    self.status_badge.configure(text=f"STATUS\n📋 {self.total_videos} vídeos")
                else:
                    self.playlist_videos = [{'title': info.get('title', 'Video'), 'url': url}]
                    self.total_videos = 1
                    self.calculated_delay = 0  # Sem delay para vídeo único
                    self.status_badge.configure(text="STATUS\n🎬 1 vídeo")
                
                # Cria lista visual
                self.create_video_list()
                
                # PRÉ-SCAN: Verifica quais vídeos já foram baixados
                self.status_badge.configure(text="STATUS\n🔍 Verificando...")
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
                    self.status_badge.configure(text=f"STATUS\n✅ {already_downloaded} prontos")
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
                    self.status_badge.configure(text="STATUS\n✅ Concluído")
                    self.log_message("🎉 Todos os downloads foram concluídos com sucesso!")
                    
        except Exception as e:
            if not self.cancel_download:
                self.log_message(f"❌ Erro: {str(e)}")
                self.status_badge.configure(text="STATUS\n❌ Erro")
                print(f"Erro: {e}")
        
        finally:
            self.is_downloading = False
            self.cancel_download = False
            self.btn_download.configure(state="normal", text="⬇️ INICIAR DOWNLOAD")
            self.btn_cancel.configure(state="disabled")
            
            # Limpa o campo de URL para novo download
            self.entry_url.delete(0, 'end')
            self.last_url_check = ""
            
            # Reset do status badge
            self.status_badge.configure(text="STATUS\nOcioso")
            
            # Reset do timer badge
            self.timer_badge.configure(text="DECORRIDO\n00:00:00")
            
            # Log de prontidão
            self.log_message("✅ Sistema pronto para novo download!")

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
            self.status_badge.configure(text="STATUS\n⏭️ Pulando...")
            time.sleep(1)  # Pequena pausa para mostrar mensagem
            return
        
        # Atualiza status para "downloading"
        self.video_list_items[idx].update_status("downloading", 0)
        self.status_badge.configure(text="STATUS\n⬇️ Baixando...")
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
            # FORÇA download em MÁXIMA resolução disponível (8K > 4K > 1440p > 1080p)
            # Prioriza resoluções altíssimas explicitamente
            format_string = 'bestvideo[height>=2160]+bestaudio/bestvideo[height>=1440]+bestaudio/bestvideo+bestaudio/best'
            self.log_message("🎬 Modo: MÁXIMA QUALIDADE (4K/8K se disponível)")
        elif quality == "Áudio apenas":
            format_string = 'bestaudio/best'
            format_ext = 'mp3'
        else:
            # Extrai resolução (ex: "1080p" -> "1080")
            height = quality.replace('p', '')
            format_string = f'bestvideo[height<={height}]+bestaudio/best[height<={height}]'
        
        # Verifica e configura ffmpeg
        ffmpeg_path = os.path.join(os.getcwd(), 'ffmpeg.exe')
        ffmpeg_bin_path = os.path.join(os.getcwd(), 'ffmpeg-8.0.1-essentials_build', 'bin', 'ffmpeg.exe')
        
        if os.path.exists(ffmpeg_path):
            self.log_message(f"✅ FFmpeg encontrado: {ffmpeg_path}")
            ffmpeg_location = ffmpeg_path
        elif os.path.exists(ffmpeg_bin_path):
            self.log_message(f"✅ FFmpeg encontrado: {ffmpeg_bin_path}")
            ffmpeg_location = ffmpeg_bin_path
        else:
            self.log_message("⚠️ AVISO: FFmpeg não encontrado! A qualidade pode ser inferior.")
            self.log_message("💡 Baixe em: https://www.gyan.dev/ffmpeg/builds/")
            ffmpeg_location = None
        
        ydl_opts = {
            'format': format_string,
            'merge_output_format': format_ext,
            'outtmpl': f'{path}/%(title)s.%(ext)s',
            'progress_hooks': [progress_hook],
            
            # LOGS E DEBUG
            'quiet': False,  # Mostra progresso
            'no_warnings': False,  # Mostrar avisos importantes
            'verbose': False,  # Desabilitado para não poluir console
            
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
        
        # Adiciona ffmpeg se encontrado
        if ffmpeg_location:
            ydl_opts['ffmpeg_location'] = ffmpeg_location
            self.log_message(f"🎬 Usando FFmpeg para merge de alta qualidade")
        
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
                    self.status_badge.configure(text="STATUS\n❌ Erro 403")
                    self.log_message("💡 SOLUÇÃO: Execute 'pip install --upgrade yt-dlp' e faça login no YouTube pelo Chrome")
                elif "429" in error_msg:
                    self.status_badge.configure(text="STATUS\n❌ Erro 429")
                    self.log_message("💡 SOLUÇÃO: Aguarde 5-10 minutos antes de tentar novamente")
                else:
                    self.status_badge.configure(text="STATUS\n❌ Erro")

    def countdown_delay(self, seconds):
        """Countdown de delay entre vídeos"""
        for remaining in range(seconds, 0, -1):
            if self.cancel_download:
                break
            
            self.delay_countdown = remaining
            self.label_countdown.configure(text=f"{remaining}s")
            self.status_badge.configure(text=f"STATUS\n⏱️ Aguardando {remaining}s")
            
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