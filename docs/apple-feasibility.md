# Apple — viabilidade e bloqueio atual

Esta revisão não gera IPA, não instala Xcode e não executa câmera em simulador.
O ambiente de desenvolvimento disponível é Windows, portanto não há SDK,
runner macOS ou assinatura Apple para um build iOS/iPadOS reproduzível local.

## O que a documentação oficial permite afirmar

- AVFoundation possui dispositivos externos em cenários suportados,
  especialmente no iPadOS compatível.
- `ExternalAccessory` atende acessórios dentro do ecossistema MFi; não é uma
  promessa de que qualquer microscópio USB UVC será aceito.
- iPhone e iPad não devem ser tratados como equivalentes: modelo, versão do
  sistema, adaptador, energia e suporte do acessório precisam ser verificados.

Fontes: [AVFoundation capture setup](https://developer.apple.com/documentation/avfoundation/capture-setup),
[AVCaptureDevice external](https://developer.apple.com/documentation/avfoundation/avcapturedevice/devicetype-swift.struct/external)
e [External Accessory](https://developer.apple.com/documentation/externalaccessory/).

## Próximo passo mínimo em um Mac

1. Criar um alvo separado de simulação nativa que abra, mostre e exporte um
   frame sintético, sem permissões de câmera.
2. Executar testes no simulador iPhone e iPadOS.
3. Só depois avaliar `AVCaptureDevice.DiscoverySession` para dispositivos
   externos em hardware real.
4. Testar o microscópio por cabo/adaptador compatível e registrar modelo do
   iPad, versão do sistema e resultado.

O CI agora tem um gate separado para inspecionar Xcode, SDK do simulador e
runtimes disponíveis no runner macOS. Isso valida somente a disponibilidade da
toolchain; como ainda não há um projeto iOS/iPadOS no repositório, não gera IPA
nem declara suporte Apple pronto.
