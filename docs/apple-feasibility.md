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

O repositório agora contém um alvo nativo mínimo em `mobile/apple`. O CI
comprovou a compilação sem assinatura do app universal do simulador (arm64 e
x86_64), mas a etapa de instalação/execução e verificação de
`Documents/synthetic_frame.png` continua falhando no runner macOS. Portanto,
o alvo está marcado como **compilado, simulador não validado** e não há ZIP
Apple candidato/hash a arquivar.

O pacote pretendido seria exclusivo do simulador, não um IPA para iPhone/iPad
físico e não provaria câmera, USB ou UVC.

O gate adicional continua inspecionando Xcode, SDK e runtimes no runner macOS.

O log do run 47573108360 também registrou que `simctl bootstatus` não aceita a
opção `-t` no Xcode disponível; essa opção foi removida no commit seguinte.
Mesmo após essa correção, o teste de runtime permaneceu sem aprovação, então
não se deve tratar a compilação como teste de instalação.

## Fechamento desta rodada — 2026-12-05

Escopo encerrado sem iOS/iPadOS. O protótipo nativo fica preservado como referência; não é uma versão para download. Não há IPA, pacote de simulador validado nem teste em aparelhos físicos.

- Windows: instalador aprovado pelo responsável, mantido sem alterações.
- Android: APK de teste, validado em emulador com imagem sintética; câmera USB física não testada.
- Linux x86_64 e macOS Intel: candidatos portáteis compilados no CI; não equivalem a instalações validadas em máquinas físicas. Apple Silicon não validado.
- Pacotes existentes correspondem às revisões indicadas nos nomes; a documentação de encerramento não altera os binários.
- Referência: [testes dos pacotes arquivados](https://github.com/0xTPZ/topazio-microscope/actions/runs/47571017677) e [último teste do alvo Apple](https://github.com/0xTPZ/topazio-microscope/actions/runs/47574363643).

Licença e distribuição serão tratadas em outra rodada. Não houve merge ou release neste fechamento.
