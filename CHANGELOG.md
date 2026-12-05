# Changelog

## Próxima — Daily polish

- imagem de inspeção destacada na aba Captura;
- ações rápidas Foto, Gravar e Congelar junto da imagem;
- estado da câmera e resolução/FPS real visíveis no cabeçalho;
- botões rápidos sincronizados com os controles avançados existentes;
- layout e tipografia refinados para 1024×600 e 1366×768;
- regressões headless com frames sintéticos, sem abrir câmera física.

## Próxima — Topázio Repair Assistant

- nova aba Assistente com painel lateral recolhível e visualização de ROI;
- análise local de nitidez, bordas e possíveis descontinuidades geométricas;
- comparação com transparência ajustável e alinhamento opcional ORB/RANSAC;
- observações, hipóteses com incerteza, verificações sugeridas e resultados manuais;
- captura do melhor frame da ROI e histórico da sessão;
- exportação de imagem destacada e relatório JSON/Markdown;
- arquitetura separada em `vision`, `analysis`, `rules`, `models` e `reports`;
- testes com imagens sintéticas, interface headless e dispositivos simulados.

Limitação: o módulo não confirma rompimentos elétricos, não movimenta lentes e não executa reparos.

## 0.2.0 — responsividade e inspeção

- painel de captura reorganizado com `QSplitter` e `QScrollArea`;
- controles laterais separados em Câmera, Imagem, Inspeção e Captura;
- sliders com valor numérico, tooltip e restauração de padrões;
- estado do divisor persistido com `QSettings`;
- captura executada em worker Qt sem bloquear a interface;
- resolução entregue e FPS medido exibidos em tempo real;
- pasta de captura movida para `%LOCALAPPDATA%\TopazioLabs\TopazioMicroscope\captures`;
- base de anotações com camadas, ferramentas geométricas, texto, desenho livre, undo/redo e JSON;
- planejamento visual de trilhas com pontos, comprimento em pixels, notas e comparação antes/depois;
- foco assistido com histórico, melhor valor e tendência;
- distribuição Windows preparada na branch `v0.2`.

### Correções pós-revisão

- planejamento agora recebe o último frame, imagens da galeria ou arquivos importados;
- troca de imagem reinicia pontos e camadas do planejamento para preservar coordenadas coerentes;
- exportação do planejamento renderiza a imagem e suas marcações;
- gravação normaliza frames filtrados/zoom para o tamanho do `VideoRecorder`;
- falha ao abrir o gravador agora é informada ao usuário;
- ciclo de vida do worker captura exceções, libera a câmera em `finally` e aguarda a thread no fechamento;
- CI cobre interface v0.2, worker simulado, serialização, planejamento e dimensões de gravação.
## Unreleased — portabilidade e distribuição revisável

- preservada a base Windows homologada em `f62b96e` e o fluxo ShortcutSafe;
- adicionados build reproduzível do app/instalador Windows e candidato Linux;
- backends portáveis: Windows mantém DirectShow/Media Foundation, Linux usa
  V4L2/Any e macOS usa AVFoundation/Any;
- adicionada matriz honesta de plataformas, uso/desinstalação e gates de
  licenças/avisos de Qt, PySide6, Shiboken6, OpenCV/FFmpeg, PyInstaller e
  runtimes Microsoft;
- ampliadas regressões headless para destino, atalho preexistente, retry e
  limpeza transacional.

Esta entrada não representa release, assinatura, loja ou suporte físico novo.
