import sys

from topazio_microscope.capture.camera import BACKENDS, platform_backends


def test_platform_backend_contract():
    assert BACKENDS == platform_backends()
    assert BACKENDS
    if sys.platform.startswith('win'):
        assert list(BACKENDS) == ['DirectShow', 'Media Foundation']
    elif sys.platform.startswith('linux'):
        assert 'V4L2' in BACKENDS
    elif sys.platform == 'darwin':
        assert 'AVFoundation' in BACKENDS
