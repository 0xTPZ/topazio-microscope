import os
import sys
from pathlib import Path

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
sys.path.insert(0, str(Path(__file__).parents[1]))

import numpy as np
from PySide6.QtWidgets import QApplication

from topazio_microscope.app_v02 import MainWindowV02


def test_capture_surface_keeps_quick_actions_and_advanced_tabs():
    app = QApplication.instance() or QApplication([])
    window = MainWindowV02()

    assert window.tabs.count() == 5
    assert window.tool_tabs.count() == 4
    assert window.quick_photo.text() == 'Foto'
    assert window.quick_record.text() == 'Gravar'
    assert window.quick_freeze.text() == 'Congelar'
    assert window.camera_state.text().startswith('● Câmera pronta')
    assert window.worker is None

    frame = np.zeros((240, 320, 3), dtype=np.uint8)
    window.on_frame(frame)
    assert window.last is not None
    assert window.quick_photo.isEnabled()
    assert window.quick_record.isEnabled()
    assert window.worker is None, 'o teste usa frame sintético e não deve iniciar câmera'

    window.close()
    app.processEvents()


def test_capture_surface_is_readable_at_supported_sizes():
    app = QApplication.instance() or QApplication([])
    window = MainWindowV02()

    for width, height in ((1024, 600), (1366, 768)):
        window.resize(width, height)
        window.show()
        app.processEvents()
        assert window.video.isVisible()
        assert window.video.width() > 220
        assert window.video.height() > 120
        assert window.quick_photo.isVisible()
        assert window.quick_record.isVisible()
        assert window.camera_state.isVisible()

    window.close()
    app.processEvents()
