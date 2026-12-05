# Licenças e avisos de distribuição

## Projeto

O projeto permanece sob Apache License 2.0. Esta revisão não troca a licença
do repositório nem escolhe outra em nome do mantenedor.

## Componentes fixados

As versões de `requirements.txt` são a base reproduzível do build:

| Componente | Versão | Evidência/obrigação a revisar |
|---|---:|---|
| Python | 3.12.x no ambiente de build | PSF License e avisos dos componentes distribuídos |
| PySide6 | 6.8.2.1 | Qt sob LGPL/comercial; revisar avisos, linking e oferta de fonte correspondente quando aplicável |
| PySide6-Essentials | 6.8.2.1 | Mesmas obrigações do conjunto Qt/PySide6 efetivamente embarcado |
| PySide6-Addons | 6.8.2.1 | Mesmas obrigações do conjunto Qt/PySide6 efetivamente embarcado |
| Shiboken6 | 6.8.2.1 | Revisar licença e avisos do wheel efetivamente usado |
| OpenCV/opencv-python | 4.10.0 / 4.10.0.84 | OpenCV sob Apache-2.0; wrapper e componentes adicionais têm avisos próprios |
| FFmpeg do OpenCV | conforme DLL incluída pelo wheel | Identificar versão, licença LGPL/GPL aplicável e fonte/oferta correspondente do artefato real |
| NumPy | 2.1.3 | Licença e atribuições de NumPy/OpenBLAS e componentes incluídos |
| PyInstaller | 6.11.1 | Revisar GPL/exceção do bootloader e incluir `COPYING`/avisos correspondentes |
| VC++/UCRT no Windows | depende do build host | Redistribuição só após comprovar origem, termos Microsoft e arquivos efetivamente enviados |

## Gates

Não há release pública, loja ou promessa de distribuição automática nesta
branch. Antes de distribuir um pacote, o mantenedor deve fechar:

1. inventário dos DLLs/PySide6/Qt/FFmpeg realmente incluídos;
2. licenças e avisos dentro do pacote;
3. oferta de código-fonte correspondente quando exigida por LGPL/GPL;
4. termos do runtime Microsoft, se ele for incluído;
5. assinatura do executável/instalador e procedimento de verificação.

O build local não baixa drivers, não instala software no perfil do usuário,
não abre câmera e não publica artefatos. Binários e capturas permanecem fora
do repositório.

## Fontes oficiais para revisão

- Qt LGPL: <https://www.qt.io/development/open-source-lgpl-obligations>
- PySide6 6.8.2.1: <https://pypi.org/project/PySide6/6.8.2.1/>
- Shiboken6 6.8.2.1: <https://pypi.org/project/shiboken6/6.8.2.1/>
- OpenCV: <https://opencv.org/license/>
- FFmpeg legal: <https://ffmpeg.org/legal.html>
- Python: <https://docs.python.org/3/license.html>
- NumPy: <https://numpy.org/doc/stable/license.html>
- PyInstaller COPYING: <https://github.com/pyinstaller/pyinstaller/blob/v6.11.1/COPYING.txt>
- Microsoft Visual C++ Redistributable: <https://learn.microsoft.com/en-us/cpp/windows/redistributing-visual-cpp-files?view=msvc-170>

Este documento é uma lista técnica de revisão, não parecer jurídico.
