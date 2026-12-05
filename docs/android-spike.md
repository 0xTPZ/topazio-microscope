# Android spike — prova sintética

O módulo em `mobile/android` é uma prova de toolchain, não o aplicativo móvel
final. Ele não declara câmera, não enumera USB e não contém driver UVC.

Versões fixadas:

- Android Gradle Plugin: 8.7.3
- Gradle do CI: 8.9
- JDK: 17
- compileSdk/build-tools: 35 / 35.0.0
- minSdk/targetSdk: 26 / 35

O `MainActivity` desenha um frame sintético, mostra-o na tela e exporta
`synthetic_frame.png` para o armazenamento interno do aplicativo. O teste do
emulador deve confirmar instalação, abertura e existência desse arquivo. Isso
prova apenas que a camada Android básica funciona; não prova USB Host, Camera2,
UVC, captura ou compatibilidade com o microscópio.

O `UsbUvcManager` agora usa apenas `UsbManager`/`UsbDevice` públicos para
enumerar dispositivos com interface USB Video Class, observar conexão e
desconexão e solicitar permissão somente depois de uma seleção explícita. A
permissão não é solicitada automaticamente e nenhum dispositivo é reivindicado.
O módulo ainda não captura frames: USB Host não equivale a uma câmera Camera2,
e a conversão do transporte UVC exigiria suporte do fabricante, do sistema ou
uma biblioteca externa cuja origem, manutenção e licença deverão ser avaliadas
antes de ser adicionada.

Também existe uma ponte opcional `Camera2ExternalCapture`: ela lista somente
IDs que o sistema reporta com `LENS_FACING_EXTERNAL`, pede a permissão de
câmera em tempo de execução e entrega JPEGs ao aplicativo, encerrando com
mensagem clara em caso de recusa, desconexão ou ausência de saída Camera2.
Ela não transforma um USB UVC bruto em câmera Camera2 e não é iniciada
automaticamente pelo spike sintético.

O Android documenta USB Host e câmeras externas em aparelhos compatíveis, mas
a disponibilidade depende do hardware e do sistema. A próxima etapa física,
fora desta missão, é testar enumeração/permissão em um dispositivo Android com
adaptador OTG e só então investigar captura UVC.
