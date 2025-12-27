"""
Script de Verificação - Pacotes para Download 4K
Verifica se todos os pacotes necessários estão instalados corretamente
"""

import sys

def check_package(package_name, import_name=None):
    """Verifica se um pacote está instalado"""
    if import_name is None:
        import_name = package_name
    
    try:
        __import__(import_name)
        print(f"[OK] {package_name}")
        return True
    except ImportError:
        print(f"[ERRO] {package_name}: NAO INSTALADO")
        return False

def main():
    print("=" * 60)
    print("VERIFICAÇÃO DE PACOTES PARA DOWNLOAD 4K")
    print("=" * 60)
    print()
    
    packages = [
        ("yt-dlp", "yt_dlp"),
        ("customtkinter", "customtkinter"),
        ("brotli", "brotli"),
        ("pycryptodomex", "Cryptodome"),
        ("mutagen", "mutagen"),
        ("Pillow", "PIL"),
        ("websockets", "websockets"),
        ("requests", "requests"),
        ("urllib3", "urllib3"),
        ("certifi", "certifi"),
    ]
    
    all_ok = True
    for package_name, import_name in packages:
        if not check_package(package_name, import_name):
            all_ok = False
    
    print()
    print("=" * 60)
    
    if all_ok:
        print("[OK] TODOS OS PACOTES ESTAO INSTALADOS!")
        print("Seu app esta pronto para download em 4K/8K")
    else:
        print("[ERRO] ALGUNS PACOTES ESTAO FALTANDO")
        print("Execute: pip install -r requirements.txt")
    
    print("=" * 60)
    
    # Verifica FFmpeg
    print()
    print("VERIFICAÇÃO DO FFMPEG:")
    print("-" * 60)
    
    import os
    ffmpeg_paths = [
        "ffmpeg.exe",
        "ffmpeg-8.0.1-essentials_build\\bin\\ffmpeg.exe"
    ]
    
    ffmpeg_found = False
    for path in ffmpeg_paths:
        if os.path.exists(path):
            print(f"[OK] FFmpeg encontrado: {path}")
            ffmpeg_found = True
            break
    
    if not ffmpeg_found:
        print("[ERRO] FFmpeg NAO encontrado")
        print("Baixe em: https://www.gyan.dev/ffmpeg/builds/")
    
    print("=" * 60)

if __name__ == "__main__":
    main()
