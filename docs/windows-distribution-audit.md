# Auditoria documental da distribuição Windows

Este documento descreve o que precisa ser verificado antes de distribuir o
pacote Windows aprovado. Não altera nem recompila a Daily.

## Componentes efetivamente envolvidos

| Componente | Uso | Evidência necessária antes da publicação |
|---|---|---|
| PySide6 / Qt6 / Shiboken6 | interface gráfica | versão exata, licença LGPL aplicável, avisos e fonte correspondente conforme a forma de empacotamento |
| OpenCV | captura/processamento | versão exata, licença OpenCV e inventário das DLLs incluídas |
| FFmpeg | somente se presente no backend/bundle | origem, licença e obrigações específicas do build efetivamente distribuído |
| Visual C++ Runtime/UCRT | execução nativa Windows | origem oficial e modalidade de redistribuição; não copiar DLL de site desconhecido |
| PyInstaller | empacotamento | versão, spec/scripts e reprodução do build |

As referências oficiais são [Qt LGPL obligations](https://www.qt.io/development/open-source-lgpl-obligations),
[OpenCV license](https://opencv.org/license/), [FFmpeg legal](https://ffmpeg.org/legal.html)
e [Microsoft Visual C++ redistribution](https://learn.microsoft.com/en-us/cpp/windows/redistributing-visual-cpp-files?view=msvc-170).

## Reprodução e verificação

1. Usar a revisão exata da fonte e um ambiente virtual isolado.
2. Registrar Python, PySide6, Shiboken6, OpenCV, PyInstaller e arquitetura.
3. Gerar o pacote fora da instalação Daily e calcular SHA-256 do ZIP e EXE.
4. Validar abertura sem câmera, diretório de trabalho correto e ausência de
   console; depois executar os testes físicos separadamente.
5. Conferir DLLs/plugins Qt, backend de captura e arquivos de aviso no pacote.
6. Preservar capturas do usuário em desinstalação e testar rollback.

## Gate de liberação

Assinatura Authenticode, certificado e SmartScreen são etapas independentes.
Nenhum certificado deve ser comprado ou usado sem autorização. Sem assinatura,
o pacote deve permanecer candidato privado, com hash e instruções de verificação,
sem ser apresentado como release estável.
