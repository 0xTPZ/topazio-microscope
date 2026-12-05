# Matriz de plataformas

## Estado atual

| Plataforma | Interface/build | Captura USB/UVC | Estado desta revisão |
|---|---|---|---|
| Windows 10/11 x64 | PySide6 + PyInstaller | DirectShow e Media Foundation | Homologado na bancada no payload Windows aprovado; o repositório contém a fonte e o build, não o binário |
| Linux x86_64 | PySide6 + PyInstaller | V4L2/Any | Candidato de CI/headless; build e testes sem câmera preparados, UVC físico ainda não testado |
| macOS | Fonte compartilhada | AVFoundation/Any | Candidato arquitetural; build, permissões e câmera ainda não testados |
| Android | Não há aplicativo móvel neste repositório | OTG/UVC depende de API, permissões e hardware | Não suportado; nenhum APK foi gerado |
| iOS/iPadOS | Não há aplicativo móvel neste repositório | USB/UVC depende de acessórios e APIs da Apple | Não suportado; nenhum IPA foi gerado |

O backend é escolhido por plataforma em `capture/camera.py`. No Windows, os
nomes e a ordem homologados permanecem `DirectShow` e `Media Foundation`.
Linux usa `V4L2`/`Any` e macOS usa `AVFoundation`/`Any`; isso não é evidência
de que um microscópio específico funcionará sem teste físico.

## Ordem recomendada

1. Windows: manter o payload e o instalador ShortcutSafe aprovados sem
   recompilar ou substituir a instalação diária.
2. Linux: executar o workflow e testar o pacote em uma distribuição x86_64;
   depois validar um dispositivo UVC real.
3. macOS: confirmar assinatura, permissões de câmera e AVFoundation em um Mac.
4. Android/iOS: tratar como projetos móveis separados, com pesquisa de OTG,
   permissões, ciclo de vida e UI touch antes de prometer suporte.

## Limites

Os testes de CI usam frames sintéticos e não abrem `/dev/video*`, webcam,
microscópio, DirectShow, Media Foundation ou AVFoundation. A continuidade
elétrica de uma placa também não é inferida pela imagem.
