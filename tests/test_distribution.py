import importlib.util
import tempfile
from pathlib import Path


def _installer_module():
    source = Path(__file__).parents[1] / 'packaging' / 'windows' / 'installer_app.py'
    spec = importlib.util.spec_from_file_location('topazio_distribution_installer', source)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_existing_shortcut_is_non_blocking_and_preserved():
    installer = _installer_module()
    with tempfile.TemporaryDirectory(prefix='topazio distribution ') as raw:
        root = Path(raw)
        payload = root / 'payload'
        payload.mkdir()
        (payload / installer.APP_EXE).write_bytes(b'payload')
        destination = root / 'empty destination with spaces'
        destination.mkdir()
        shortcut = root / 'Desktop' / 'Topázio Microscope.lnk'
        shortcut.parent.mkdir()
        shortcut.write_text('foreign shortcut', encoding='utf-8')
        info = {}
        installed = installer.install_app(payload, destination, shortcut, result_info=info)
        assert installed.is_file()
        assert shortcut.read_text(encoding='utf-8') == 'foreign shortcut'
        assert info.get('shortcut_warning')
        installer.uninstall_app(destination, shortcut)
        assert shortcut.is_file()


def test_failed_copy_cleans_only_own_attempt_and_retry_succeeds():
    installer = _installer_module()
    with tempfile.TemporaryDirectory(prefix='topazio retry ') as raw:
        root = Path(raw)
        payload = root / 'payload'
        payload.mkdir()
        (payload / installer.APP_EXE).write_bytes(b'payload')
        (payload / 'data.bin').write_bytes(b'data')
        destination = root / 'retry destination with spaces' / installer.INSTALL_FOLDER
        destination.parent.mkdir()
        values = []

        def fail_after_first(value, _message):
            values.append(value)
            if len(values) == 1:
                raise RuntimeError('induced test failure')

        try:
            installer.install_app(payload, destination, progress=fail_after_first)
        except RuntimeError as exc:
            assert str(exc) == 'induced test failure'
        else:
            raise AssertionError('expected induced failure')
        assert not destination.exists()
        installed = installer.install_app(payload, destination)
        assert installed.is_file()
        installer.uninstall_app(destination)

        protected = root / 'third-party'
        protected.mkdir()
        sentinel = protected / 'keep.txt'
        sentinel.write_text('keep', encoding='utf-8')
        try:
            installer.install_app(payload, protected)
        except FileExistsError:
            pass
        else:
            raise AssertionError('non-empty destination was accepted')
        assert sentinel.read_text(encoding='utf-8') == 'keep'


def test_launch_once_uses_installed_cwd_and_deduplicates():
    installer = _installer_module()
    with tempfile.TemporaryDirectory(prefix='topazio launch ') as raw:
        executable = Path(raw) / installer.APP_EXE
        executable.write_bytes(b'executable')
        calls = []

        def fake_popen(args, cwd):
            calls.append((args, cwd))
            return object()

        state = {}
        assert installer.launch_once(executable, state, fake_popen)
        assert not installer.launch_once(executable, state, fake_popen)
        assert len(calls) == 1
        resolved = executable.resolve()
        assert calls[0] == ([str(resolved)], str(resolved.parent))
