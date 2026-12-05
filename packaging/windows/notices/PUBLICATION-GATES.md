# Gates de publicação do pacote Windows

Este diretório não contém binários. Antes de publicar um instalador, revisar:

- texto e obrigações aplicáveis de Qt/PySide6/Shiboken6 6.8.2.1;
- avisos do OpenCV/opencv-python 4.10.0.84 e do FFmpeg efetivamente
  redistribuído;
- origem, termos e oferta correspondente de qualquer VC++/UCRT incluído;
- cópia das licenças no pacote e, quando exigido, oferta de fonte
  correspondente para componentes LGPL;
- assinatura Authenticode, hash e política de SmartScreen.

A ausência de uma dessas evidências bloqueia release pública. O script de
build gera um pacote local para revisão e não publica, assina ou instala.
