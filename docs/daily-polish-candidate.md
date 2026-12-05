# Candidato Daily polish

Este documento registra a validação da proposta de acabamento da navegação da
Daily, baseada em `feature/repair-assistant` no commit `e733a3d`.

## Alterações

- a visualização continua sendo a área principal da aba **Captura**;
- **Foto**, **Gravar** e **Congelar** ficam próximos da imagem e refletem o
  estado atual da captura;
- o cabeçalho exibe a identidade Topázio Labs, o estado da câmera e a
  resolução/FPS reais quando disponíveis;
- as ferramentas avançadas permanecem nas abas existentes, incluindo
  **Planejamento de Trilhas**, **Foco assistido** e **Assistente**;
- o painel lateral continua rolável e a galeria permanece acessível em telas
  de 1024×600 e 1366×768.

## Validação automatizada

Os testes da interface usam `QT_QPA_PLATFORM=offscreen` e frames sintéticos.
Eles não inicializam câmera, não leem capturas reais e não alteram drivers.

- testes existentes de processamento, anotações, captura, gravação e Repair
  Assistant: aprovados;
- `tests/test_ui_polish.py`: aprovado;
- `tests/layout_responsive.py`: aprovado em 1024×600, 1280×720, 1366×768,
  1920×1080 e 2560×1440;
- `py_compile` dos módulos alterados: aprovado;
- empacotamento portátil com PyInstaller: aprovado;
- inicialização do executável candidato sem câmera: aprovada.

## Ambiente do candidato

O pacote foi construído em ambiente virtual separado, sem alterar o ambiente
de desenvolvimento ou a instalação atual:

| Componente | Versão |
| --- | --- |
| Python | 3.12.10 |
| PySide6 / Essentials / Addons | 6.8.2.1 |
| Shiboken6 | 6.8.2.1 |
| NumPy | 2.1.3 |
| OpenCV | 4.10.0 |
| PyInstaller | 6.11.1 |

O projeto permanece sob Apache-2.0. As dependências são distribuídas sob as
licenças próprias indicadas em seus metadados; a distribuição portátil deve
preservar os avisos/licenças correspondentes. Nenhum componente externo ou
modelo de IA é incluído por esta alteração.

## Candidato portátil

O candidato Windows é gerado fora do repositório, com o nome
`TopazioMicroscopeDailyPolish`. O SHA-256 do executável validado é:

```text
1AB90043C46F8139DAE50FB99210FCD371E39F3E958531F9B5DC4E11B1927EEF
```

O hash identifica o artefato local desta rodada; ele não substitui a revisão
do código nem uma validação física com microscópio.

Para transporte, o pacote portátil ZIP desta rodada possui o SHA-256:

```text
7695AD60212B96C05EA8A3D886998EFB6A06738ECC0E80F0A47B062E2529BBCD
```

## Limites da validação

O pacote candidato foi iniciado sem câmera para verificar DLLs, Qt, recursos e
estrutura de interface. A câmera física não foi aberta nesta rodada por
decisão de segurança e continuidade da bancada. O uso físico já confirmado da
Daily instalada permanece separado e não é evidência de que este pacote novo
foi validado com o dispositivo.

Antes de qualquer adoção, revisar a branch e repetir manualmente, em uma
bancada segura, a detecção da câmera, captura, Foto, Gravar, Congelar e
encerramento.
