# Interface responsiva

O painel principal usa um `QSplitter` horizontal. A visualização fica no primeiro painel e os controles ficam em um `QScrollArea` recolhível no segundo painel. Os controles são organizados em abas e cada slider possui valor numérico e tooltip.

O divisor é salvo por `QSettings` em `TopazioLabs/TopazioMicroscope`. Se uma configuração antiga não couber, o Qt redistribui os painéis ao redimensionar a janela. A matriz validada inclui 1024×600, 1280×720, 1366×768, 1920×1080 e 2560×1440, com fatores Qt 1.25 e 1.5.

A imagem é escalada para preservar proporção. O zoom digital é independente do tamanho da janela; a tela de inspeção usa `QGraphicsView`, permitindo roda do mouse e pan com botão do meio ou ferramenta Pan.

## Navegação da Daily

Na aba **Captura**, a imagem fica no painel principal e as ações de uso frequente aparecem imediatamente abaixo dela:

- **Foto** salva a imagem original e a processada;
- **Gravar** inicia ou para o vídeo;
- **Congelar** pausa ou retoma o quadro exibido.

O cabeçalho mostra o estado da câmera (`pronta`, `iniciando`, `ao vivo`, `parando` ou `indisponível`) e a resolução/FPS realmente entregues pelo dispositivo. As ferramentas avançadas continuam nas abas laterais de Câmera, Imagem, Inspeção e Captura, sem remover os fluxos anteriores.

A interface mantém o painel lateral rolável e a galeria abaixo da imagem para continuar legível em 1024×600 e 1366×768. O teste responsivo usa apenas frames sintéticos e não inicializa uma câmera física.
