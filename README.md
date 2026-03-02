# Remote Desktop Control

Sistema de controle remoto de desktop que permite visualizar e controlar um computador remotamente através da rede.

## O que faz

Este projeto implementa um sistema cliente-servidor para controle remoto:

- **Servidor** (`src/server/server.py`): Captura a tela do computador e transmite o vídeo em tempo real. Recebe comandos de mouse e teclado do cliente e os executa localmente.

- **Cliente** (`src/client/host.py`): Conecta-se ao servidor, exibe a tela remota em uma janela e envia os movimentos do mouse, cliques e teclas pressionadas para o servidor.

## Funcionalidades

- Transmissão de vídeo da tela em tempo real (compressão JPEG)
- Controle remoto do mouse (movimento e cliques)
- Controle remoto do teclado
- Comunicação via sockets TCP com protocolo binário customizado

## Requisitos

```bash
pip install opencv-python numpy mss pynput python-dotenv
```

## Configuração

1. Crie o arquivo `src/.env` com as configurações de rede:

```env
PORT=7001
HOST=IP
```

2. Ajuste o `HOST` para o IP do computador que rodará o servidor.

## Como usar

1. **No computador que será controlado** (servidor):
```bash
python src/server/server.py
```

2. **No computador que controlará** (cliente):
```bash
python src/client/host.py
```

3. A janela "Remote Screen" abrirá mostrando a tela do servidor. Mova o mouse e digite para controlar remotamente.

4. Pressione `q` na janela de vídeo para desconectar.

## Protocolo de Comunicação

O sistema usa um protocolo binário simples:
- Cada mensagem tem 4 bytes de tamanho + canal (1 byte) + payload
- Canal `V`: frames de vídeo (servidor → cliente)
- Canal `I`: eventos de input (cliente → servidor)


