# Contribuindo

1. Crie um ambiente virtual com Python 3.12.
2. Instale `requirements.txt`.
3. Execute o diagnóstico antes de alterar a captura.
4. Preserve suporte a DirectShow e Media Foundation.
5. Não inclua `.venv`, `dist`, `build`, capturas pessoais ou dados locais.
6. Descreva no pull request como a mudança foi testada com uma câmera UVC.

O projeto é distribuído sob Apache-2.0. Contribuições são bem-vindas sob os termos da mesma licença.
## Builds e plataformas

- Não envie executáveis, DLLs, capturas, logs de bancada, identificadores de
  dispositivos ou dados privados ao repositório.
- Rode os testes headless antes de abrir PR; CI não exige câmera física.
- Windows: `packaging/windows/build.ps1` gera um pacote local em
  `artifacts/windows/`.
- Linux: `packaging/linux/build.sh` gera o candidato x86_64 em
  `artifacts/linux/`.
- Não trate o build Linux/macOS como validação do microscópio até realizar
  teste físico na plataforma.
- Revise `docs/distribution-licenses.md` antes de qualquer release; dúvidas de
  redistribuição de Qt/FFmpeg/VC-UCRT bloqueiam publicação.
