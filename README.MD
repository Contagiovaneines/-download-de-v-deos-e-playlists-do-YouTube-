# 🎬 YouTube Pro Downloader 4K/8K

<div align="center">

**Aplicativo profissional para download de vídeos e playlists do YouTube em máxima qualidade**

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)
![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey.svg)
![Quality](https://img.shields.io/badge/Quality-4K%2F8K-red.svg)

</div>

---

## ✨ Funcionalidades

### 🎯 **Recursos Principais**
- ✅ **Download em 4K/8K** - Máxima qualidade disponível com FFmpeg
- ✅ **Playlists Completas** - Download sequencial com delay inteligente
- ✅ **Detecção Automática** - Modal ao colar link do YouTube
- ✅ **Retomada Inteligente** - Pula vídeos já baixados automaticamente
- ✅ **Delay Adaptativo** - Previne bloqueio do YouTube (30s-3min)
- ✅ **Interface Moderna** - Design cyber-professional responsivo

### 📊 **Monitoramento em Tempo Real**
- **Progresso Individual** - Cada vídeo com barra própria
- **Velocidade de Download** - MB/s em tempo real
- **ETA Preciso** - Tempo estimado para conclusão
- **Estatísticas** - Vídeos baixados/total
- **Console de Log** - Informações detalhadas do sistema

### 🎨 **Interface Premium**
- Design dark mode com paleta cyber-professional
- Cards organizados com informações detalhadas
- Badges de status em tempo real
- Fila visual de downloads
- Animações suaves e feedback visual

---

## 📋 Requisitos

### 1️⃣ **Python 3.8 ou superior**
Verifique se o Python está instalado:
```bash
python --version
```

Se não tiver, baixe em: [python.org](https://www.python.org/downloads/)

### 2️⃣ **Pacotes Python**

Execute no terminal (na pasta do projeto):
```bash
pip install -r requirements.txt
```

**Pacotes instalados automaticamente:**
- `yt-dlp` - Engine de download do YouTube (versão mais recente)
- `customtkinter` - Interface gráfica moderna
- `brotli` - **CRÍTICO** para descompressão de vídeos 4K
- `pycryptodomex` - Descriptografia de streams protegidos
- `mutagen` - Manipulação de metadados de vídeo/áudio
- `Pillow` - Processamento de thumbnails
- `websockets` - Suporte a streams ao vivo
- `requests` - HTTP requests otimizados
- `urllib3` - Conexões HTTP/HTTPS
- `certifi` - Certificados SSL atualizados

### 3️⃣ **FFmpeg (OBRIGATÓRIO para 4K)**

O FFmpeg é **essencial** para fazer o merge de vídeo + áudio em alta qualidade.

#### **📥 Como Instalar o FFmpeg:**

1. **Acesse:** [https://www.gyan.dev/ffmpeg/builds/](https://www.gyan.dev/ffmpeg/builds/)

2. **Localize** a seção **"release builds"**

3. **Baixe** o arquivo que aparece escrito:
   ```
   ffmpeg-release-essentials.zip (~101 MB)
   ```

4. **Extraia** o arquivo `.zip` baixado

5. **Navegue** até a pasta extraída:
   ```
   ffmpeg-X.X.X-essentials_build/bin/
   ```

6. **Copie** o arquivo `ffmpeg.exe`

7. **Cole** na **mesma pasta** onde está o `app.py`

#### **✅ Estrutura Final da Pasta:**
```
📁 Nova pasta/
├── 📄 app.py
├── 📄 ffmpeg.exe                    ← IMPORTANTE!
├── 📄 requirements.txt
├── 📄 check_packages.py
└── 📄 README.MD
```

#### **🔍 Verificar Instalação:**
Execute para confirmar que tudo está correto:
```bash
python check_packages.py
```

Você deve ver:
```
[OK] yt-dlp
[OK] customtkinter
[OK] brotli
[OK] pycryptodomex
...
[OK] FFmpeg encontrado: ffmpeg.exe
```

---

## 🚀 Como Usar

### **Passo 1: Executar o Aplicativo**
```bash
python app.py
```

### **Passo 2: Colar Link do YouTube**
1. Copie um link do YouTube (vídeo ou playlist)
2. Cole no campo de entrada do app
3. **Modal aparece automaticamente** com opções:
   - 📁 **Mudar Pasta** - Escolhe onde salvar
   - ⬇️ **Iniciar Agora** - Começa o download
   - ❌ **Cancelar** - Fecha o modal

### **Passo 3: Selecionar Qualidade**
Escolha a qualidade desejada:
- **Melhor (4K)** - Máxima qualidade disponível (até 8K)
- **1080p, 720p, 480p, 360p, 240p** - Resoluções específicas
- **Áudio apenas** - Extrai apenas o áudio (MP3)

### **Passo 4: Acompanhar Progresso**
- Veja cada vídeo na fila com:
  - Barra de progresso individual
  - Velocidade de download (MB/s)
  - Tamanho (baixado/total)
  - ETA (tempo restante)
- Contador de vídeos baixados/total
- Tempo decorrido
- Console com logs do sistema

### **Passo 5: Aguardar Conclusão**
- O app baixa vídeos **sequencialmente**
- Delay automático entre vídeos (previne bloqueio)
- Vídeos já baixados são **pulados automaticamente**
- Ao finalizar, todos os arquivos estarão na pasta escolhida

---

## 📊 Fluxograma de Funcionamento

```mermaid
flowchart TD
    A[🚀 Iniciar App] --> B[👤 Usuário Cola Link]
    B --> C{Link Válido?}
    C -->|Não| B
    C -->|Sim| D[📋 Modal de Confirmação]
    
    D --> E{Escolha do Usuário}
    E -->|Mudar Pasta| F[📁 Selecionar Pasta]
    F --> D
    E -->|Cancelar| B
    E -->|Iniciar| G[🔍 Analisar URL]
    
    G --> H{Tipo de Conteúdo?}
    H -->|Vídeo Único| I[📝 Criar Item na Fila]
    H -->|Playlist| J[📝 Criar Lista de Vídeos]
    
    J --> K[🔍 Verificar Vídeos Já Baixados]
    I --> K
    
    K --> L[⏱️ Iniciar Timer]
    L --> M[📥 Download Sequencial]
    
    M --> N{Vídeo Existe?}
    N -->|Sim| O[⏭️ Pular Vídeo]
    N -->|Não| P[⬇️ Baixar Vídeo]
    
    P --> Q[🎬 FFmpeg: Merge Vídeo+Áudio]
    Q --> R[✅ Marcar como Concluído]
    O --> R
    
    R --> S{Mais Vídeos?}
    S -->|Sim| T[⏱️ Delay Adaptativo]
    T --> U[⏳ Countdown 30s-3min]
    U --> M
    
    S -->|Não| V[🎉 Todos Concluídos!]
    V --> B
    
    style A fill:#10b981
    style V fill:#10b981
    style P fill:#06b6d4
    style Q fill:#f43f5e
    style D fill:#fbbf24
```

### **Legenda do Fluxograma:**
- 🟢 **Verde** - Início/Fim
- 🔵 **Azul** - Download ativo
- 🔴 **Vermelho** - Processamento FFmpeg
- 🟡 **Amarelo** - Interação do usuário

---

## 🎯 Funcionalidades Avançadas

### **1. Delay Adaptativo Anti-Bloqueio**
O app calcula automaticamente o delay entre vídeos baseado no tamanho da playlist:

| Tamanho da Playlist | Delay entre Vídeos |
|---------------------|-------------------|
| ≤ 20 vídeos         | 30 segundos       |
| 21-50 vídeos        | 45 segundos       |
| 51-100 vídeos       | 60 segundos       |
| 101-500 vídeos      | 90 segundos       |
| 501-1000 vídeos     | 120 segundos      |
| 1000+ vídeos        | 180 segundos      |

### **2. Retomada Inteligente**
- Antes de baixar, verifica se o arquivo já existe
- Pula automaticamente vídeos já baixados
- Mostra quantos vídeos foram pulados
- Continua do ponto onde parou

### **3. Formato de Download Otimizado**
```python
# Modo "Melhor (4K)":
format = 'bestvideo[height>=2160]+bestaudio/bestvideo[height>=1440]+bestaudio/bestvideo+bestaudio/best'
```

**Prioridade:**
1. Vídeo ≥ 2160p (4K) + melhor áudio
2. Vídeo ≥ 1440p (2K) + melhor áudio
3. Melhor vídeo + melhor áudio
4. Melhor qualidade combinada

### **4. Organização de Arquivos**
- **Vídeo único:** `[Pasta]/Nome do Vídeo.mkv`
- **Playlist:** `[Pasta]/Nome do Vídeo.mkv` (todos na mesma pasta)
- Formato padrão: **MKV** (alta compatibilidade)

---

## 🐛 Solução de Problemas

### **❌ Erro: "FFmpeg não encontrado"**
**Solução:**
1. Verifique se `ffmpeg.exe` está na mesma pasta do `app.py`
2. Execute `python check_packages.py` para confirmar
3. Se necessário, baixe novamente em: [gyan.dev/ffmpeg/builds](https://www.gyan.dev/ffmpeg/builds/)

### **❌ Erro: "Pacotes não instalados"**
**Solução:**
```bash
pip install -r requirements.txt --upgrade
```

### **❌ Erro: "Rate Limiting" (YouTube bloqueou)**
**O que é:** YouTube detectou muitas requisições e bloqueou temporariamente.

**Soluções:**
1. ✅ **Aguarde 30-60 minutos** antes de tentar novamente
2. ✅ **Use delays maiores** (o app já faz isso automaticamente)
3. ✅ **Divida playlists grandes** em partes menores
4. ✅ **Reinicie seu roteador** para obter novo IP

### **❌ Vídeo sem áudio ou baixa qualidade**
**Soluções:**
1. ✅ Confirme que `ffmpeg.exe` está presente
2. ✅ Verifique se o vídeo tem 4K disponível no YouTube
3. ✅ Execute `python check_packages.py` para verificar pacotes

### **❌ Download muito lento**
**Soluções:**
1. ✅ Verifique sua conexão com a internet
2. ✅ YouTube pode limitar velocidade em horários de pico
3. ✅ Tente em outro horário

### **❌ Modal não aparece ao colar link**
**Soluções:**
1. ✅ Certifique-se que é um link válido do YouTube
2. ✅ Não cole durante um download ativo
3. ✅ Feche e abra o app novamente

---

## ⚙️ Configurações Técnicas

### **Timeouts e Retries**
```python
'socket_timeout': 300,      # 5 minutos
'retries': 10,              # 10 tentativas
'fragment_retries': 10,     # Retry de fragmentos
```

### **Anti-Rate Limit**
```python
'sleep_interval': 5,                # 5s entre requisições
'max_sleep_interval': 10,           # Máximo 10s
'sleep_interval_requests': 2,       # 2s entre requests
```

### **Headers Otimizados**
```python
'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) ...'
'Accept-Language': 'pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7'
```

---

## 📝 Notas Importantes

- ⚠️ **Respeite direitos autorais** - Use apenas para conteúdo permitido
- ⚠️ **Termos do YouTube** - Leia os Termos de Serviço
- ⚠️ **Uso pessoal** - Projeto para fins educacionais
- ⚠️ **FFmpeg obrigatório** - Sem ele, qualidade será limitada
- ⚠️ **Nem todos os vídeos têm 4K** - Vídeos antigos podem ter máximo 1080p

---

## 🔄 Manutenção

### **Atualizar yt-dlp (Recomendado mensalmente):**
```bash
pip install --upgrade yt-dlp
```

### **Atualizar todos os pacotes:**
```bash
pip install -r requirements.txt --upgrade
```

### **Verificar versões:**
```bash
python check_packages.py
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

**Checklist de Verificação:**
1. ✅ Python 3.8+ instalado
2. ✅ Todos os pacotes instalados (`pip install -r requirements.txt`)
3. ✅ FFmpeg.exe na pasta do projeto
4. ✅ Link do YouTube válido
5. ✅ Conexão com internet estável

**Teste Básico:**
1. Execute `python check_packages.py`
2. Verifique se todos mostram `[OK]`
3. Teste com um vídeo único primeiro
4. Depois teste com playlist pequena (2-3 vídeos)

---

<div align="center">

**Desenvolvido com ❤️ usando Python, CustomTkinter e FFmpeg**

🎬 **Aproveite seus downloads em 4K/8K!**

⭐ Se este projeto foi útil, considere dar uma estrela!

</div>