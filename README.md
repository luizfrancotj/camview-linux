# CamView Linux

Visualizador de câmeras IP para Linux, com suporte a streams RTSP/RTSPS e descoberta de dispositivos ONVIF na rede local.

> **Estado:** protótipo experimental (MVP). Ainda não é recomendado para uso crítico ou monitoramento de segurança sem validação no ambiente real.

## Recursos do MVP
- Cadastro manual de URLs RTSP/RTSPS
- Exibição simultânea de até quatro câmeras
- Grade dinâmica ou posições fixas básicas
- Reconexão automática após falhas de stream
- Descoberta ONVIF por WS-Discovery
- Modo tela cheia
- Configurações persistidas em SQLite

## Tecnologias
- Python 3.10+
- PySide6 / Qt
- PyAV / FFmpeg
- SQLite
- WS-Discovery

## Requisitos e execução
Linux com Python 3.10+ e dependências de sistema para PySide6/PyAV.

```bash
chmod +x run.sh
./run.sh
```

O script cria um ambiente virtual local em `.venv`, instala as dependências e inicia a interface.

### Bazzite
No Bazzite, recomendamos testar primeiro em um Distrobox Fedora para manter as dependências isoladas do sistema base.

## Cadastro de câmera
Informe um nome e uma URL RTSP/RTSPS, por exemplo:

```text
rtsp://usuario:senha@192.168.1.10:554/caminho-do-stream
```

O caminho varia conforme o fabricante e o modelo.

## Descoberta ONVIF
O botão **Descobrir ONVIF** procura dispositivos compatíveis via WS-Discovery. Neste MVP, identifica endereços dos dispositivos, mas ainda não consulta perfis nem recupera automaticamente uma URL RTSP autenticada.

## Segurança
URLs RTSP são armazenadas no banco SQLite local. Como podem conter usuário e senha, proteja o arquivo de configuração e não compartilhe backups ou logs com credenciais. Armazenamento via Secret Service/keyring é uma melhoria planejada.

Não exponha streams RTSP diretamente à internet. Prefira uma rede local ou VPN confiável.

## Limitações conhecidas
- A descoberta ONVIF não configura automaticamente as câmeras.
- A decodificação usa CPU; VAAPI/GStreamer ainda não foi implementado.
- Estabilidade, reconexão e encerramento de threads precisam de testes prolongados.
- Posições fixas personalizadas serão evoluídas em versões futuras.

## Desenvolvimento
O projeto usa versionamento SemVer. Consulte [CHANGELOG.md](CHANGELOG.md).

## Licença
MIT. Consulte [LICENSE](LICENSE).
