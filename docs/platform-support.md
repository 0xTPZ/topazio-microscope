# Matriz de plataformas

## Estado atual

| Plataforma | Interface/build | Captura USB/UVC | Estado desta revisão |
|---|---|---|---|
| Windows 10/11 x64 | PySide6 + PyInstaller | DirectShow e Media Foundation | Homologado na bancada no payload Windows aprovado; o repositório contém a fonte e o build, não o binário |
| Linux x86_64 | PySide6 + PyInstaller | V4L2/Any | Candidato de CI/headless; build e testes sem câmera preparados, UVC físico ainda não testado |
| macOS | PySide6 + PyInstaller | AVFoundation/Any | Candidato CI nativo x86_64; build e testes headless preparados, câmera física e permissões ainda não testadas |
| Android | Spike nativo mínimo em CI + enumeração USB passiva | USB Host/Camera2/UVC depende de API, permissões e hardware | APK debug sintético e emulador validados; enumeração/permissão ainda não exercitadas em hardware; captura UVC não implementada |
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
3. macOS: baixar o artefato do CI, testar abertura no macOS e confirmar
   assinatura, permissões de câmera e AVFoundation em um Mac com o dispositivo.
4. Android: o spike mínimo de toolchain está em
   [`docs/android-spike.md`](android-spike.md); o próximo gate é testar USB
   Host/OTG e avaliar se o dispositivo é exposto como câmera externa pelo
   Camera2. O motor Python/PySide6 desktop não é um APK.
5. iOS/iPadOS: tratar como projeto móvel separado e confirmar primeiro se o
   hardware UVC é suportado pelo modelo de iPad e pelo caminho de acessórios;
   não há IPA nem fluxo de câmera neste repositório.

O estudo detalhado e os gates para esses dois projetos estão em
[`docs/mobile-feasibility.md`](mobile-feasibility.md).

Os hashes e a retenção dos candidatos CI estão registrados em
[`docs/ci-artifacts-20261205.md`](ci-artifacts-20261205.md).

Em ambas as plataformas móveis, permissões, ciclo de vida, UI touch e
compatibilidade do hardware precisam ser validados antes de prometer suporte.

### Evidência de viabilidade móvel

- O Android oferece USB Host para enumerar dispositivos e Camera2 pode expor
  câmeras externas quando o hardware e o sistema fornecem essa capacidade;
  isso não garante que este microscópio UVC seja aceito em todo aparelho.
  Fontes: [USB Host do Android](https://developer.android.com/develop/connectivity/usb/host)
  e [enumeração de câmeras externas](https://developer.android.com/media/camera/camera2/camera-enumeration).
- No iOS/iPadOS, a rota de acessórios é condicionada ao tipo de dispositivo,
  ao suporte UVC e às APIs/entitlements disponíveis; a documentação da Apple
  descreve External Accessory para acessórios MFi e AVFoundation para captura.
  Fontes: [External Accessory](https://developer.apple.com/documentation/externalaccessory/),
  [AVFoundation Capture](https://developer.apple.com/documentation/avfoundation/capture-setup)
  e [dispositivo externo UVC no iPad](https://developer.apple.com/documentation/avfoundation/avcapturedevice/devicetype-swift.struct/external).

## Limites

Os testes de CI usam frames sintéticos e não abrem `/dev/video*`, webcam,
microscópio, DirectShow, Media Foundation ou AVFoundation. A continuidade
elétrica de uma placa também não é inferida pela imagem.
