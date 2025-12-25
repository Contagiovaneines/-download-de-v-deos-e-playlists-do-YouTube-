# 🎬 YouTube Downloader Pro 4K

<div align="center">

**Aplicativo moderno e inteligente para download de vídeos e playlists do YouTube em máxima qualidade**

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)
![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey.svg)

</div>

---

## ✨ Funcionalidades

### 🎯 **Recursos Principais**
- ✅ **Download em 4K/8K** - Máxima qualidade disponível (vídeo + áudio)
- ✅ **Playlists Completas** - Baixa playlists inteiras automaticamente
- ✅ **Detecção Automática** - Identifica se é vídeo único ou playlist
- ✅ **Modal Inteligente** - Ao colar link, pergunta se quer iniciar ou mudar pasta
- ✅ **Cancelamento** - Pare downloads a qualquer momento
- ✅ **Interface Responsiva** - Janela redimensionável e adaptável

### � **Estatísticas em Tempo Real**
- **Porcentagem** - Progresso do download atual (0-100%)
- **Vídeos Baixados** - Quantos já foram concluídos
- **Vídeos Restantes** - Quantos faltam para terminar
- **Velocidade** - Taxa de download em tempo real

### ⏱️ **Rastreamento de Tempo**
- **Tempo Iniciado** - Hora exata que começou (HH:MM:SS)
- **Tempo Decorrido** - Quanto tempo já passou
- **Tempo Restante (ETA)** - Estimativa para conclusão

### 🎨 **Interface Moderna**
- Design dark mode premium com gradientes
- Cores vibrantes e ícones emoji
- Animações suaves e feedback visual
- Organização clara em painéis dedicados

---

## 📋 Pré-requisitos

### 1️⃣ **Python 3.8 ou superior**
Verifique se o Python está instalado:
```bash
python --version
```

### 2️⃣ **Instalar Dependências**
Execute no terminal:
```bash
pip install yt-dlp customtkinter packaging
```

**Bibliotecas necessárias:**
- `yt-dlp` - Engine de download do YouTube
- `customtkinter` - Interface gráfica moderna
- `packaging` - Gerenciamento de versões

### 3️⃣ **FFmpeg (Essencial para Alta Qualidade)**

O FFmpeg é **obrigatório** para baixar vídeos em 1080p, 4K ou superior com áudio.

#### **Instalação Rápida:**

1. Acesse: [gyan.dev/ffmpeg/builds](https://www.gyan.dev/ffmpeg/builds/)
2. Na seção **"release builds"**, baixe: **`ffmpeg-release-essentials.zip`**
3. Extraia o arquivo `.zip`
4. Navegue até: `ffmpeg-xxx-essentials_build/bin/`
5. Copie o arquivo **`ffmpeg.exe`**
6. Cole na **mesma pasta** onde está o `app.py`

**Estrutura final da pasta:**
```
📁 Nova pasta/
├── 📄 app.py
├── 📄 ffmpeg.exe
└── 📄 README.MD
```

---

## 🚀 Como Usar

### **Passo 1: Executar o Aplicativo**
Abra o terminal na pasta do projeto e execute:
```bash
python app.py
```

### **Passo 2: Interface Automática**
Quando a janela abrir:

1. **Cole um link do YouTube** no campo de texto
2. **Modal aparece automaticamente** com 3 opções:
   - ⬇️ **Iniciar Agora** - Começa o download imediatamente
   - 📁 **Mudar Pasta** - Escolhe onde salvar e volta ao modal
   - ❌ **Cancelar** - Fecha o modal

3. **Acompanhe o progresso** em tempo real:
   - Barra de progresso animada
   - Estatísticas de vídeos (baixados/restantes)
   - Tempos (iniciado/decorrido/restante)
   - Velocidade de download

4. **Cancele se necessário** - Clique no botão vermelho "❌ CANCELAR"

### **Exemplo de Uso:**
```
1. Cole: https://www.youtube.com/watch?v=dQw4w9WgXcQ
2. Modal aparece → Clique "Iniciar Agora"
3. Aguarde o download completar
4. Arquivo salvo em: [Pasta Escolhida]/Nome do Vídeo.mkv
```

---

## 📸 Capturas de Tela

### **Tela Principal**
```
┌─────────────────────────────────────────┐
│   🎬 YouTube Downloader Pro (Header)    │
├─────────────────────────────────────────┤
│  Link do Vídeo/Playlist:                │
│  [Cole o link do YouTube aqui...]       │
│                                         │
│  📁 Escolher Pasta  📂 C:/Downloads     │
│                                         │
│  ┌───────────────────────────────────┐ │
│  │  📊 Estatísticas                  │ │
│  │  Progresso:  Baixados:  Restantes:│ │
│  │     75%         3          2      │ │
│  └───────────────────────────────────┘ │
│                                         │
│  ┌───────────────────────────────────┐ │
│  │  ⏱️ Tempo                          │ │
│  │  Iniciado:  Decorrido:  Restante: │ │
│  │  20:30:15   00:05:23    00:02:10  │ │
│  └───────────────────────────────────┘ │
│                                         │
│  [████████████░░░░░░░] 75%             │
│  ⬇️ Baixando vídeo 4/5 | Vel: 5.2MB/s  │
│                                         │
│  [⬇️ INICIAR DOWNLOAD] [❌ CANCELAR]    │
└─────────────────────────────────────────┘
```

### **Modal de Confirmação**
```
┌──────────────────────────────┐
│   Iniciar Download?          │
├──────────────────────────────┤
│                              │
│           🎬                 │
│                              │
│  Link do YouTube detectado!  │
│                              │
│ Deseja iniciar o download    │
│         agora?               │
│                              │
│  [📁 Mudar Pasta]            │
│  [⬇️ Iniciar Agora]          │
│  [❌ Cancelar]               │
│                              │
└──────────────────────────────┘
```

---

## 🎯 Funcionalidades Detalhadas

### **1. Detecção Automática de URL**
- Detecta quando você cola um link do YouTube
- Valida se é uma URL válida
- Mostra modal automaticamente
- Não interrompe downloads em andamento

### **2. Organização Inteligente**
- **Vídeo único**: Salvo diretamente na pasta escolhida
- **Playlist**: Cria subpasta com nome da playlist
- Formato: `[Pasta]/[Nome da Playlist]/[Nome do Vídeo].mkv`

### **3. Qualidade Máxima**
- Baixa melhor vídeo disponível (até 8K)
- Baixa melhor áudio disponível
- FFmpeg junta vídeo + áudio automaticamente
- Formato final: MKV (alta compatibilidade)

### **4. Controle Total**
- Pause/cancele downloads
- Escolha pasta de destino
- Redimensione a janela
- Feche com ESC (modal)

---

## ⚙️ Configurações Técnicas

### **Formato de Download**
```python
'format': 'bestvideo+bestaudio/best'
'merge_output_format': 'mkv'
```

### **Padrão de Nomenclatura**
```python
'outtmpl': '{pasta}/%(playlist_title)s/%(title)s.%(ext)s'
```

### **Recursos Avançados**
- Threading para não travar interface
- Progress hooks para atualização em tempo real
- Tratamento de erros robusto
- Ignorar vídeos com erro em playlists

---

## 🐛 Solução de Problemas

### **⚠️ ERRO: Rate Limiting do YouTube (COMUM)**
```
ERROR: [youtube] Video unavailable. This content isn't available, try again later.
The current session has been rate-limited by YouTube...
```

**O que é?**
O YouTube detectou muitas requisições em pouco tempo e bloqueou temporariamente seu IP.

**✅ Solução Automática:**
O app já inclui delays automáticos entre downloads:
- 3 segundos de pausa entre vídeos
- 1 segundo entre requisições
- Isso previne a maioria dos bloqueios

**✅ Se ainda ocorrer:**
1. **Aguarde 30-60 minutos** antes de tentar novamente
2. **Baixe playlists menores** (divida em partes)
3. **Use VPN** para mudar seu IP (opcional)
4. **Reinicie seu roteador** para obter novo IP

**💡 Dica:** Para playlists muito grandes (100+ vídeos), divida em partes menores.

---

### **Erro: "ffmpeg.exe não encontrado"**
✅ Certifique-se que `ffmpeg.exe` está na mesma pasta do `app.py`

### **Erro: "Nenhum módulo chamado 'customtkinter'"**
✅ Execute: `pip install customtkinter`

### **Erro: "Nenhum módulo chamado 'yt_dlp'"**
✅ Execute: `pip install yt-dlp`

### **Download muito lento**
✅ Verifique sua conexão com a internet
✅ YouTube pode limitar velocidade em horários de pico

### **Vídeo sem áudio ou baixa qualidade**
✅ Confirme que `ffmpeg.exe` está presente
✅ Alguns vídeos podem não ter 4K disponível

### **Modal não aparece ao colar link**
✅ Certifique-se que é um link válido do YouTube
✅ Não cole durante um download ativo

---

## 📝 Notas Importantes

- ⚠️ **Respeite direitos autorais** - Use apenas para conteúdo que você tem permissão
- ⚠️ **Termos do YouTube** - Leia os Termos de Serviço do YouTube
- ⚠️ **Uso pessoal** - Este projeto é para fins educacionais
- ⚠️ **FFmpeg obrigatório** - Sem ele, qualidade será limitada

---

## 🔄 Atualizações

Para manter o `yt-dlp` atualizado (recomendado):
```bash
pip install --upgrade yt-dlp
```

---

## 📄 Licença

Este projeto é fornecido "como está", sem garantias. Use por sua conta e risco.

---

## 🤝 Contribuições

Sinta-se à vontade para:
- Reportar bugs
- Sugerir melhorias
- Fazer fork do projeto
- Compartilhar com amigos

---

## 📞 Suporte

Se encontrar problemas:
1. Verifique se todas as dependências estão instaladas
2. Confirme que `ffmpeg.exe` está na pasta correta
3. Teste com um vídeo simples primeiro
4. Verifique sua conexão com a internet

---

<div align="center">

**Desenvolvido com ❤️ usando Python e CustomTkinter**

⭐ Se este projeto foi útil, considere dar uma estrela!

</div>