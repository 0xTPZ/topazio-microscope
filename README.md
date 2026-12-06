# Topázio Microscope

Aplicativo open source, local e offline para inspeção visual de placas
eletrônicas com microscópios USB/UVC no Windows.

Autor e mantenedor: **0xTPZ** · Topázio Labs / Topazioverse

![Ícone Topázio Microscope](assets/topazio-microscope-256.png)

> Ferramenta de bancada para técnicos que precisam observar soldas, trilhas,
> conectores e defeitos visuais, registrar evidências e organizar hipóteses de
> reparo sem substituir esquema elétrico, multímetro ou validação humana.

## Para quem é

O Topázio Microscope foi pensado para técnicos de manutenção, laboratórios de
eletrônica e estudantes que usam um microscópio USB para documentar inspeções.
O processamento ocorre localmente; as imagens e relatórios permanecem sob o
controle do usuário.

## Recursos atuais

- captura por DirectShow ou Media Foundation;
- seleção de câmera, backend e resolução;
- zoom digital e nitidez local;
- brilho, contraste, saturação e gama;
- perfis normal, alto contraste, trilhas, solda, cinza e bordas;
- indicador local de qualidade de foco;
- congelamento, captura PNG, gravação AVI e tela cheia;
- ícone Topázio integrado ao aplicativo.

O indicador de foco é heurístico. Ele não substitui o ajuste físico da lente e não apresenta medidas em milímetros sem calibração.

## Estado do projeto

O fluxo principal validado fisicamente é o aplicativo Windows com o microscópio
USB usado na bancada. Linux e macOS possuem candidatos de CI com testes
headless e empacotamento, mas ainda exigem validação física de câmera e
permissões. O Android possui um APK sintético validado em emulador e uma ponte
para câmeras externas expostas pelo Camera2; USB/UVC físico ainda não foi
validado. O alvo Apple/iOS permanece experimental e não é um IPA para aparelho
real.

As melhorias de estabilização e do Repair Assistant estão em revisão na [PR
#6](https://github.com/0xTPZ/topazio-microscope/pull/6), que permanece draft e
não foi mesclada.

Não há instalador público ou release estável disponível neste repositório.
Pacotes de bancada e materiais privados não são publicados aqui.

## Instalação para desenvolvimento

Veja também o [guia de uso público e limites](docs/USAGE-069.md).

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m topazio_microscope.diagnostics --json
.\.venv\Scripts\python.exe run_app.py
```

O diagnóstico testa DirectShow (`CAP_DSHOW`) e Media Foundation (`CAP_MSMF`), percorre MJPG/YUY2 e salva uma amostra em `captures/` quando há frame válido.

## Executável

```powershell
.\.venv\Scripts\pyinstaller.exe --noconfirm --clean --windowed --icon assets\topazio-microscope.ico --add-data "assets;assets" --name TopazioMicroscope --paths . run_app.py
```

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

## Licença

O projeto usa **Apache-2.0**: permite uso comercial e distribuição, inclui uma concessão explícita de patentes e mantém uma base permissiva para contribuições. MIT seria mais curta, mas não oferece a mesma proteção de patentes; GPL exigiria que derivados fossem distribuídos sob GPL, o que reduziria a flexibilidade de integração.

Veja [LICENSE](LICENSE), [CONTRIBUTING.md](CONTRIBUTING.md) e [docs/focus-analysis.md](docs/focus-analysis.md).
