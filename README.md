# Topázio Microscope

Aplicativo open source para inspeção de placas eletrônicas com microscópios USB/UVC no Windows.

Autor e mantenedor: **0xTPZ** · Topázio Labs / Topazioverse

![Ícone Topázio Microscope](assets/topazio-microscope-256.png)

## Recursos atuais

- captura por DirectShow ou Media Foundation;
- seleção de câmera, backend e resolução;
- zoom digital e nitidez local;
- brilho, contraste, saturação e gama;
- perfis normal, alto contraste, trilhas, solda, cinza e bordas;
- indicador local de qualidade de foco;
- congelamento, captura PNG, gravação AVI e tela cheia;
- ícone Topázio integrado ao aplicativo.

Na aba **Captura**, a imagem ocupa a área principal e as ações **Foto**, **Gravar** e **Congelar** ficam junto da visualização. O cabeçalho informa o estado da câmera e a resolução/FPS reais; ajustes avançados continuam organizados nas abas laterais.

## v0.2

A branch `v0.2` adiciona layout responsivo para telas pequenas, controles em abas, captura assíncrona, resolução/FPS reais, galeria de sessão, anotações editáveis, planejamento visual de trilhas e foco assistido. O planejamento é apenas uma hipótese visual: qualquer reparo deve ser validado por esquema elétrico e multímetro.

O indicador de foco é heurístico. Ele não substitui o ajuste físico da lente e não apresenta medidas em milímetros sem calibração.

## Topázio Repair Assistant

A branch `feature/repair-assistant` adiciona a aba **Assistente**, com ROI em coordenadas da imagem, nitidez local, realce de bordas, candidatos geométricos visuais, comparação com overlay ajustável, alinhamento opcional por ORB/RANSAC, registro de medições e exportação de relatórios JSON/Markdown. O processamento é local e offline. Nenhuma análise visual confirma continuidade elétrica ou autoriza um reparo; valide a placa desenergizada com esquema e multímetro. Consulte [docs/repair-assistant.md](docs/repair-assistant.md).

## Instalação para desenvolvimento

Veja também o [guia de uso público e limites](docs/USAGE-069.md).

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m topazio_microscope.diagnostics --json
.\.venv\Scripts\python.exe run_app.py
```

No Windows, o diagnóstico testa DirectShow (`CAP_DSHOW`) e Media Foundation
(`CAP_MSMF`), percorre MJPG/YUY2 e salva uma amostra em `captures/` quando há
frame válido. Em CI e testes headless, não conecte nem abra câmera física.

## Uso e desinstalação

1. Abra o aplicativo e selecione o backend exibido para a plataforma.
2. Inicie a captura explicitamente; a enumeração não confirma que uma câmera
   específica é o microscópio.
3. Use Foto, Gravar e Congelar na área principal. O Repair Assistant trabalha
   localmente e distingue observação visual de hipótese.
4. Para remover uma instalação Windows criada pelo instalador, use o próprio
   assistente. Capturas e sessões ficam fora da pasta dos binários.

O instalador Windows ShortcutSafe não está no Git: o código-fonte e o script
reprodutível ficam em `packaging/windows/`. O pacote homologado continua sendo
preservado fora do repositório; não substitua a Daily durante builds.

## Builds reproduzíveis

```powershell
.\packaging\windows\build.ps1 -Python .\.venv\Scripts\python.exe
```

O script gera o aplicativo e o instalador em `artifacts/windows/`, sem
versionar executáveis, capturas ou DLLs. Para o candidato Linux:

```bash
./packaging/linux/build.sh
```

Consulte a [matriz de plataformas](docs/platform-support.md), o
[relatório de licenças](docs/distribution-licenses.md) e os gates de
[publicação Windows](packaging/windows/notices/PUBLICATION-GATES.md).

## Estrutura

`topazio_microscope/capture` contém a captura; `topazio_microscope/image` contém processamento e métricas; `topazio_microscope/ui` fica reservado para telas futuras; `docs` contém decisões técnicas.

## Roadmap

- anotações vetoriais e exportação com/sem anotações;
- comparação lado a lado e overlay;
- sessões de reparo com notas e histórico;
- grade e calibração de escala;
- detecção de diferenças;
- assistente de foco baseado em métricas locais;
- módulo opcional de IA somente quando houver benefício real.

## Matriz de plataformas

Windows é a única plataforma com validação física do microscópio registrada
nesta linha. Linux é o próximo candidato, com build/CI sem câmera. macOS ainda
precisa de build e validação física. Android e iOS não são suportados pelo
aplicativo desktop atual; não há APK/IPA neste repositório. Veja
[docs/platform-support.md](docs/platform-support.md).

## Licença

O projeto usa **Apache-2.0**. Esta revisão mantém a licença vigente e não
escolhe outra licença para o projeto.

Veja [LICENSE](LICENSE), [CONTRIBUTING.md](CONTRIBUTING.md),
[docs/focus-analysis.md](docs/focus-analysis.md) e
[docs/distribution-licenses.md](docs/distribution-licenses.md).
