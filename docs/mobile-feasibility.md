# Viabilidade móvel

Esta revisão não inclui APK, IPA, credenciais, assinatura ou publicação móvel.
O objetivo deste documento é registrar o menor caminho técnico antes de abrir
um projeto Android ou iOS separado.

## Android — menor candidato futuro

O primeiro spike deve ser um aplicativo nativo Kotlin que:

1. declare e verifique `android.hardware.usb.host`;
2. enumere dispositivos com `UsbManager`, mostre fabricante/modelo quando
   reportados e peça a permissão do usuário;
3. identifique se o dispositivo expõe uma interface UVC utilizável;
4. prefira Camera2 quando o sistema expuser uma câmera externa;
5. só adote uma biblioteca UVC específica depois de validar licença, formato,
   estabilidade e o microscópio real.

O Android documenta USB Host para enumerar e comunicar-se com periféricos e
Camera2 para câmeras externas em aparelhos compatíveis. Isso não garante que
um microscópio UVC genérico seja aceito em todos os telefones, tablets ou
adaptadores OTG. O menor candidato, portanto, é uma prova de enumeração e
permissão; captura, gravação e Repair Assistant ficam bloqueados até o teste
físico.

Fontes oficiais: [USB Host](https://developer.android.com/develop/connectivity/usb/host),
[USB Host e Accessory](https://developer.android.com/develop/connectivity/usb) e
[câmeras externas no Camera2](https://developer.android.com/media/camera/camera2/camera-enumeration).

## iOS/iPadOS — viabilidade condicionada

Não há candidato executável nesta branch. A investigação precisa começar por
um iPad compatível, conexão USB adequada e o caminho de captura suportado pelo
sistema. External Accessory é voltado a acessórios MFi/protocolos declarados;
AVFoundation documenta captura e dispositivos externos, mas a disponibilidade
de UVC depende do modelo e da API efetivamente oferecida pelo sistema.

Sem dispositivo Apple, hardware UVC e projeto Xcode para validar permissões,
entitlements e captura, qualquer APK/IPA seria apenas uma demonstração e não
um produto funcional. Não há promessa de suporte para iPhone.

Fontes oficiais: [External Accessory](https://developer.apple.com/documentation/externalaccessory/),
[AVFoundation Capture](https://developer.apple.com/documentation/avfoundation/capture-setup) e
[dispositivo externo UVC no iPad](https://developer.apple.com/documentation/avfoundation/avcapturedevice/devicetype-swift.struct/external).

## Gates para abrir um projeto móvel

- dispositivo físico e adaptador OTG/USB-C compatível;
- enumeração e permissão confirmadas sem acessar drivers do Windows;
- captura de frame real validada no sistema móvel;
- gravação e permissões de armazenamento testadas;
- licença de qualquer biblioteca UVC revisada;
- build assinado somente por processo autorizado pelo mantenedor;
- nenhum resultado visual tratado como confirmação elétrica.
