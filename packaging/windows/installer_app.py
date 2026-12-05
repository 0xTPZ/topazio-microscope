import json
import os
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

from PySide6.QtCore import QObject, Qt, QSize, QThread, QUrl, Signal
from PySide6.QtGui import QDesktopServices, QIcon, QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QProgressBar,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

APP_TITLE = 'Topázio Microscope'
APP_EXE = 'TopazioMicroscopeUIPolishWindowed.exe'
INSTALL_FOLDER = 'TopazioMicroscope'
INSTALL_MANIFEST = '.topazio-install-manifest.json'
SUPPORT_URLS = {
    'GitHub': 'https://github.com/0xTPZ',
    'WhatsApp': 'https://wa.me/5517991233991',
    'E-mail': 'mailto:topaziocoin@gmail.com',
}


def open_support_url(url: str, opener=None) -> bool:
    """Solicita a abertura de um destino somente após ação explícita do usuário.

    O opener injetável permite testar os destinos sem abrir navegador nem enviar
    mensagens. Falhas do handler externo nunca interrompem a instalação.
    """
    opener = opener or QDesktopServices.openUrl
    try:
        return bool(opener(QUrl(url)))
    except Exception:
        return False


def resource_root() -> Path:
    return Path(getattr(sys, '_MEIPASS', Path(__file__).resolve().parent))


def package_root() -> Path:
    if getattr(sys, 'frozen', False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def default_install_root() -> Path:
    local_appdata = Path(os.environ.get('LOCALAPPDATA', Path.home() / 'AppData' / 'Local'))
    return local_appdata / 'Programs' / 'TopazioLabs' / 'Microscope'


def capture_root(local_appdata: Path | None = None) -> Path:
    base = local_appdata or Path(os.environ.get('LOCALAPPDATA', Path.home() / 'AppData' / 'Local'))
    return base / 'TopazioLabs' / 'TopazioMicroscope' / 'captures'


def desktop_path() -> Path:
    return Path(os.environ.get('USERPROFILE', Path.home())) / 'Desktop'


def _absolute_path(path: Path) -> Path:
    return Path(os.path.abspath(os.path.normpath(str(path.expanduser()))))


def _path_is_within(path: Path, parent: Path) -> bool:
    try:
        _absolute_path(path).relative_to(_absolute_path(parent))
        return True
    except ValueError:
        return False


def _path_has_reparse_component(path: Path) -> bool:
    current = _absolute_path(path)
    while True:
        if current.exists():
            is_junction = getattr(current, 'is_junction', lambda: False)()
            if current.is_symlink() or is_junction:
                return True
        if current.parent == current:
            return False
        current = current.parent


def _system_roots() -> list[Path]:
    values = (
        os.environ.get('SystemRoot'),
        os.environ.get('ProgramFiles'),
        os.environ.get('ProgramFiles(x86)'),
        os.environ.get('ProgramData'),
        os.environ.get('CommonProgramFiles'),
        os.environ.get('CommonProgramFiles(x86)'),
    )
    return [_absolute_path(Path(value)) for value in values if value]


def inspect_destination(path: Path, package_dir: Path | None = None) -> tuple[bool, str, str]:
    """Valida um destino sem criar, remover ou alterar nada."""
    path = _absolute_path(path)
    if not path.is_absolute() or not path.anchor:
        return False, 'invalid', 'Escolha um caminho absoluto, por exemplo E:\\Microscope.'
    if path.anchor == str(path):
        return False, 'invalid', 'A raiz da unidade não pode ser usada como destino final.'
    if _path_has_reparse_component(path):
        return False, 'invalid', 'O destino ou um diretório pai é uma junção/reparse point.'
    package_dir = _absolute_path(package_dir or package_root())
    if _path_is_within(path, package_dir):
        return False, 'invalid', 'Não use a pasta que contém o instalador ou o payload.'
    for system_root in _system_roots():
        if _path_is_within(path, system_root):
            return False, 'invalid', 'Pastas do sistema não podem ser usadas como destino.'
    if path.exists():
        if not path.is_dir():
            return False, 'invalid', 'O destino existe, mas não é uma pasta.'
        if not os.access(path, os.W_OK):
            return False, 'invalid', 'A pasta escolhida não é gravável pelo usuário atual.'
        if any(path.iterdir()):
            return True, 'nonempty', 'A pasta contém arquivos e não será sobrescrita.'
        return True, 'empty', 'A pasta está vazia e pode receber a instalação.'
    parent = path.parent
    if not parent.exists() or not parent.is_dir():
        return False, 'invalid', 'A pasta pai precisa existir e ser gravável.'
    if _path_has_reparse_component(parent) or not os.access(parent, os.W_OK):
        return False, 'invalid', 'A pasta pai não é gravável ou contém reparse point.'
    return True, 'new', 'A pasta será criada no início da instalação.'


def destination_for_install(path: Path) -> tuple[Path | None, str]:
    """Retorna o destino final somente quando a escolha é segura."""
    valid, state, message = inspect_destination(path)
    if not valid:
        return None, message
    if state != 'nonempty':
        return _absolute_path(path), message
    suggested = _absolute_path(path) / INSTALL_FOLDER
    valid_suggested, suggested_state, suggested_message = inspect_destination(suggested)
    if not valid_suggested or suggested_state == 'nonempty':
        return None, (
            'A pasta escolhida contém arquivos e a subpasta segura '
            f'{suggested} não está disponível. Escolha outra pasta.'
        )
    return suggested, (
        'A pasta escolhida contém arquivos. A instalação será feita na '
        f'subpasta nova {suggested}, preservando o conteúdo existente.'
    )


def prepare_shortcut(shortcut: Path | None) -> tuple[Path | None, str | None]:
    """Valida o atalho sem bloquear uma instalação válida."""
    if shortcut is None:
        return None, None
    shortcut = _absolute_path(shortcut)
    if shortcut.exists():
        return None, f'Atalho existente preservado; não será sobrescrito: {shortcut}'
    if _path_has_reparse_component(shortcut.parent):
        return None, f'Atalho indisponível por reparse point; a instalação seguirá sem ele: {shortcut}'
    if not shortcut.parent.exists() or not shortcut.parent.is_dir() or not os.access(shortcut.parent, os.W_OK):
        return None, f'Pasta do atalho indisponível; a instalação seguirá sem ele: {shortcut}'
    return shortcut, None


def create_shortcut(target: Path, shortcut: Path) -> None:
    shortcut.parent.mkdir(parents=True, exist_ok=True)
    if shortcut.exists():
        raise FileExistsError(f'O atalho já existe e não será sobrescrito: {shortcut}')
    env = os.environ.copy()
    env['TPZ_SHORTCUT'] = str(shortcut)
    env['TPZ_TARGET'] = str(target)
    env['TPZ_WORKING'] = str(target.parent)
    script = (
        '$shell = New-Object -ComObject WScript.Shell; '
        '$link = $shell.CreateShortcut($env:TPZ_SHORTCUT); '
        '$link.TargetPath = $env:TPZ_TARGET; '
        '$link.WorkingDirectory = $env:TPZ_WORKING; '
        '$link.IconLocation = ($env:TPZ_TARGET + ",0"); '
        '$link.Description = "Topázio Microscope"; '
        '$link.Save()'
    )
    startup = subprocess.STARTUPINFO()
    startup.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    startup.wShowWindow = 0
    subprocess.run(
        ['powershell.exe', '-NoProfile', '-NonInteractive', '-Command', script],
        env=env,
        startupinfo=startup,
        creationflags=subprocess.CREATE_NO_WINDOW,
        check=True,
        capture_output=True,
        text=True,
    )


class InstallCancelled(Exception):
    """Sinaliza cancelamento cooperativo durante a cópia do payload."""


def install_app(
    source_payload: Path,
    install_root: Path,
    shortcut: Path | None = None,
    progress=None,
    cancel_event=None,
    result_info=None,
) -> Path:
    source_payload = source_payload.resolve()
    install_root = install_root.resolve()
    if not source_payload.is_dir() or not (source_payload / APP_EXE).is_file():
        raise FileNotFoundError(f'Payload inválido: {source_payload}')
    valid_destination, destination_state, destination_message = inspect_destination(install_root)
    if not valid_destination:
        raise ValueError(f'Destino recusado: {destination_message}')
    if destination_state == 'nonempty':
        raise FileExistsError(f'O destino não está vazio: {install_root}')
    shortcut, shortcut_warning = prepare_shortcut(shortcut)
    if result_info is not None and shortcut_warning:
        result_info['shortcut_warning'] = shortcut_warning
    root_existed = install_root.exists()
    if root_existed:
        if not install_root.is_dir():
            raise FileExistsError(f'O destino não é uma pasta: {install_root}')
        if any(install_root.iterdir()):
            raise FileExistsError(f'O destino não está vazio: {install_root}')
        if not os.access(install_root, os.W_OK):
            raise PermissionError(f'O destino não é gravável: {install_root}')
    else:
        if not install_root.parent.exists() or not install_root.parent.is_dir():
            raise FileNotFoundError(f'A pasta pai não existe: {install_root.parent}')
        install_root.mkdir()
    files = [path for path in source_payload.rglob('*') if path.is_file()]
    total_steps = len(files) + (1 if shortcut else 0)
    completed_steps = 0
    created_files = []
    created_dirs = []
    shortcut_created = False

    def cleanup_partial():
        if shortcut_created and shortcut and shortcut.exists():
            shortcut.unlink()
        for created_file in reversed(created_files):
            if created_file.exists():
                created_file.unlink()
        for created_dir in sorted(created_dirs, key=lambda item: len(str(item)), reverse=True):
            if created_dir.exists() and not any(created_dir.iterdir()):
                created_dir.rmdir()
        if not root_existed and install_root.exists() and not any(install_root.iterdir()):
            install_root.rmdir()

    try:
        for source_file in files:
            if cancel_event is not None and cancel_event.is_set():
                raise InstallCancelled()
            relative = source_file.relative_to(source_payload)
            destination = install_root / relative
            missing_dirs = []
            current = destination.parent
            while current != install_root and not current.exists():
                missing_dirs.append(current)
                current = current.parent
            for directory in reversed(missing_dirs):
                directory.mkdir()
                created_dirs.append(directory)
            shutil.copy2(source_file, destination)
            created_files.append(destination)
            completed_steps += 1
            if progress:
                percent = round(completed_steps * 100 / max(total_steps, 1))
                progress(percent, f'Copiando {relative.name} ({completed_steps}/{len(files)})')
        executable = install_root / APP_EXE
        if shortcut:
            if cancel_event is not None and cancel_event.is_set():
                raise InstallCancelled()
            if progress:
                progress(round(completed_steps * 100 / max(total_steps, 1)), 'Criando atalho…')
            shortcut_preexisted = shortcut.exists()
            try:
                create_shortcut(executable, shortcut)
                shortcut_created = True
                completed_steps += 1
            except Exception as exc:
                if shortcut.exists() and not shortcut_preexisted:
                    shortcut.unlink()
                shortcut_warning = f'Atalho não criado; a instalação seguiu sem ele: {exc}'
                if result_info is not None:
                    result_info['shortcut_warning'] = shortcut_warning
                if progress:
                    progress(round(completed_steps * 100 / max(total_steps, 1)), 'Atalho indisponível; continuando…')
        manifest_path = install_root / INSTALL_MANIFEST
        created_files.append(manifest_path)
        manifest_path.write_text(
            json.dumps(
                {
                    'install_root': str(install_root),
                    'files': [str(path.relative_to(install_root)) for path in created_files if path != manifest_path],
                    'shortcut': str(shortcut.resolve()) if shortcut and shortcut_created else None,
                    'shortcut_created': shortcut_created,
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding='utf-8',
        )
        if progress:
            progress(100, 'Instalação concluída')
        return executable
    except Exception:
        cleanup_partial()
        raise


def uninstall_app(install_root: Path, shortcut: Path | None = None) -> None:
    install_root = install_root.resolve()
    if not install_root.exists():
        return
    manifest_path = install_root / INSTALL_MANIFEST
    if not manifest_path.is_file():
        raise RuntimeError(
            f'A pasta não possui o manifesto do Topázio e foi preservada: {install_root}'
        )
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    expected_root = _absolute_path(Path(manifest.get('install_root', '')))
    if expected_root != install_root:
        raise RuntimeError('Manifesto de instalação não corresponde ao destino informado.')
    for relative in manifest.get('files', []):
        candidate = _absolute_path(install_root / relative)
        if not _path_is_within(candidate, install_root) or candidate == install_root:
            continue
        if candidate.is_file():
            candidate.unlink()
    if manifest.get('shortcut_created') and shortcut:
        expected_shortcut = manifest.get('shortcut')
        if expected_shortcut and _absolute_path(Path(expected_shortcut)) == _absolute_path(shortcut) and shortcut.exists():
            shortcut.unlink()
    if manifest_path.exists():
        manifest_path.unlink()
    for directory in sorted(install_root.rglob('*'), key=lambda item: len(str(item)), reverse=True):
        if directory.is_dir() and not directory.is_symlink() and not any(directory.iterdir()):
            directory.rmdir()
    if install_root.exists() and not any(install_root.iterdir()):
        install_root.rmdir()


def launch_installed_app(executable: Path, popen_factory=None):
    """Abre uma única instância com cwd correto e sem console filho."""
    executable = executable.resolve()
    if not executable.is_file():
        raise FileNotFoundError(f'Executável instalado não encontrado: {executable}')
    if popen_factory is None:
        return subprocess.Popen(
            [str(executable)],
            cwd=str(executable.parent),
            creationflags=subprocess.CREATE_NO_WINDOW,
            close_fds=True,
        )
    return popen_factory([str(executable)], cwd=str(executable.parent))


def launch_once(executable: Path, state: dict, popen_factory=None) -> bool:
    """Impede duas aberturas para a mesma confirmação de instalação."""
    if state.get('started'):
        return False
    try:
        process = launch_installed_app(executable, popen_factory=popen_factory)
    except Exception:
        return False
    state['started'] = True
    state['process'] = process
    return True


class InstallWorker(QObject):
    progress = Signal(int, str)
    succeeded = Signal(str, str)
    failed = Signal(str)
    cancelled = Signal()
    finished = Signal()

    def __init__(self, source_payload: Path, install_root: Path, shortcut: Path | None):
        super().__init__()
        self.source_payload = source_payload
        self.install_root = install_root
        self.shortcut = shortcut
        self.cancel_event = threading.Event()
        self.result_info = {}

    def request_cancel(self):
        self.cancel_event.set()

    def run(self):
        try:
            executable = install_app(
                self.source_payload,
                self.install_root,
                self.shortcut,
                progress=lambda value, message: self.progress.emit(value, message),
                cancel_event=self.cancel_event,
                result_info=self.result_info,
            )
            if not executable.is_file():
                raise RuntimeError('A instalação não produziu todos os arquivos esperados.')
            self.succeeded.emit(str(executable), self.result_info.get('shortcut_warning', ''))
        except InstallCancelled:
            self.cancelled.emit()
        except Exception as exc:
            self.failed.emit(str(exc))
        finally:
            self.finished.emit()


def self_test(test_root: Path) -> dict:
    test_root = test_root.resolve()
    if test_root.exists() and any(test_root.iterdir()):
        raise FileExistsError(f'O sandbox precisa estar vazio: {test_root}')
    test_root.mkdir(parents=True, exist_ok=True)
    source_payload = package_root() / 'payload' / 'TopazioMicroscopeUIPolishWindowed'
    install_root = test_root / 'install' / INSTALL_FOLDER
    shortcut = test_root / 'shortcuts' / 'Topázio Microscope.lnk'
    install_root.parent.mkdir(parents=True, exist_ok=True)
    shortcut.parent.mkdir(parents=True, exist_ok=True)
    user_data = capture_root(test_root / 'user-data' / 'LocalAppData')
    user_data.mkdir(parents=True, exist_ok=True)
    sentinel = user_data / 'sessao-de-teste.txt'
    sentinel.write_text('captura de teste — preservar durante a desinstalação', encoding='utf-8')
    executable = install_app(source_payload, install_root, shortcut)
    installed_ok = executable.is_file() and shortcut.is_file()
    uninstall_app(install_root, shortcut)
    preserved_ok = sentinel.is_file() and sentinel.read_text(encoding='utf-8').startswith('captura de teste')
    removed_ok = not install_root.exists() and not shortcut.exists()
    simulated_urls = []

    def record_url(qurl):
        simulated_urls.append(qurl.toString())
        return True

    def failing_opener(_qurl):
        raise RuntimeError('simulated browser failure')

    for support_url in SUPPORT_URLS.values():
        open_support_url(support_url, record_url)
    support_links_ok = (
        simulated_urls == list(SUPPORT_URLS.values())
        and not open_support_url(SUPPORT_URLS['GitHub'], failing_opener)
    )
    result = {
        'install_ok': installed_ok,
        'uninstall_ok': removed_ok,
        'user_data_preserved': preserved_ok,
        'support_links_simulated': support_links_ok,
        'camera_started': False,
        'drivers_changed': False,
        'install_root': str(install_root),
        'capture_root': str(user_data),
        'timestamp': time.strftime('%Y-%m-%dT%H:%M:%S'),
    }
    (test_root / 'installer-self-test.json').write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8'
    )
    if not all((installed_ok, removed_ok, preserved_ok, support_links_ok)):
        raise RuntimeError(json.dumps(result, ensure_ascii=False))
    return result


def flow_self_test(test_root: Path) -> dict:
    """Exercita sucesso, erro, cancelamento e abertura única sem executar o app."""
    test_root = test_root.resolve()
    if test_root.exists() and any(test_root.iterdir()):
        raise FileExistsError(f'O sandbox precisa estar vazio: {test_root}')
    test_root.mkdir(parents=True, exist_ok=True)
    source_payload = package_root() / 'payload' / 'TopazioMicroscopeUIPolishWindowed'

    success_root = test_root / 'success' / INSTALL_FOLDER
    success_shortcut = test_root / 'success' / 'Topázio Microscope.lnk'
    success_root.parent.mkdir(parents=True, exist_ok=True)
    progress_values = []
    installed = install_app(
        source_payload,
        success_root,
        success_shortcut,
        progress=lambda value, _message: progress_values.append(value),
    )
    success_ok = installed.is_file() and success_shortcut.is_file()
    progress_ok = bool(progress_values) and progress_values[-1] == 100 and progress_values == sorted(progress_values)

    existing_shortcut_root = test_root / 'existing-shortcut' / INSTALL_FOLDER
    existing_shortcut_root.parent.mkdir(parents=True, exist_ok=True)
    preexisting_shortcut = existing_shortcut_root.parent / 'Topázio Microscope.lnk'
    preexisting_shortcut.write_text('sentinel de outro instalador', encoding='utf-8')
    shortcut_info = {}
    existing_shortcut_install = install_app(
        source_payload,
        existing_shortcut_root,
        preexisting_shortcut,
        result_info=shortcut_info,
    )
    existing_shortcut_ok = (
        existing_shortcut_install.is_file()
        and shortcut_info.get('shortcut_warning')
        and preexisting_shortcut.read_text(encoding='utf-8') == 'sentinel de outro instalador'
    )
    uninstall_app(existing_shortcut_root, preexisting_shortcut)
    preexisting_shortcut_preserved = preexisting_shortcut.is_file()

    retry_parent = test_root / 'retry with spaces'
    retry_parent.mkdir(parents=True, exist_ok=True)
    retry_root = retry_parent / INSTALL_FOLDER
    failure_values = []

    def fail_after_first_copy(value, _message):
        failure_values.append(value)
        if len(failure_values) == 1:
            raise RuntimeError('induced copy failure')

    induced_failure_clean = False
    try:
        install_app(source_payload, retry_root, progress=fail_after_first_copy)
    except RuntimeError as exc:
        induced_failure_clean = str(exc) == 'induced copy failure' and not retry_root.exists()
    retry_install = install_app(source_payload, retry_root)
    retry_same_destination = retry_install.is_file()
    uninstall_app(retry_root)

    protected_root = test_root / 'third-party-files'
    protected_root.mkdir(parents=True, exist_ok=True)
    protected_sentinel = protected_root / 'do-not-delete.txt'
    protected_sentinel.write_text('preserve', encoding='utf-8')
    third_party_preserved = False
    try:
        install_app(source_payload, protected_root)
    except FileExistsError:
        third_party_preserved = protected_sentinel.read_text(encoding='utf-8') == 'preserve'

    error_root = test_root / 'error' / INSTALL_FOLDER
    error_no_launch = False
    try:
        install_app(test_root / 'payload-inexistente', error_root)
    except FileNotFoundError:
        error_no_launch = not error_root.exists()

    cancel_root = test_root / 'cancel' / INSTALL_FOLDER
    cancel_shortcut = test_root / 'cancel' / 'Topázio Microscope.lnk'
    cancel_root.parent.mkdir(parents=True, exist_ok=True)
    cancel_event = threading.Event()
    cancel_event.set()
    cancel_no_launch = False
    try:
        install_app(source_payload, cancel_root, cancel_shortcut, cancel_event=cancel_event)
    except InstallCancelled:
        uninstall_app(cancel_root, cancel_shortcut)
        cancel_no_launch = not cancel_root.exists() and not cancel_shortcut.exists()

    launch_calls = []

    def fake_popen(args, cwd):
        launch_calls.append({'args': args, 'cwd': cwd})
        return object()

    launch_state = {}
    first_launch = launch_once(installed, launch_state, fake_popen)
    second_launch = launch_once(installed, launch_state, fake_popen)
    open_once_ok = (
        first_launch
        and not second_launch
        and len(launch_calls) == 1
        and launch_calls[0]['args'] == [str(installed)]
        and launch_calls[0]['cwd'] == str(installed.parent)
    )
    uninstall_app(success_root, success_shortcut)
    result = {
        'success_ready': success_ok,
        'progress_real_and_completed': progress_ok,
        'existing_shortcut_nonblocking': bool(existing_shortcut_ok),
        'preexisting_shortcut_preserved': preexisting_shortcut_preserved,
        'induced_failure_clean': induced_failure_clean,
        'retry_same_destination': retry_same_destination,
        'third_party_preserved': third_party_preserved,
        'error_no_launch': error_no_launch,
        'cancel_no_launch': cancel_no_launch,
        'open_once_after_ok_simulated': open_once_ok,
        'camera_started': False,
        'drivers_changed': False,
        'timestamp': time.strftime('%Y-%m-%dT%H:%M:%S'),
    }
    (test_root / 'installer-flow-test.json').write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8'
    )
    if not all(
        result[key]
        for key in (
            'success_ready',
            'progress_real_and_completed',
            'existing_shortcut_nonblocking',
            'preexisting_shortcut_preserved',
            'induced_failure_clean',
            'retry_same_destination',
            'third_party_preserved',
            'error_no_launch',
            'cancel_no_launch',
            'open_once_after_ok_simulated',
        )
    ):
        raise RuntimeError(json.dumps(result, ensure_ascii=False))
    return result


STYLE = '''
QMainWindow, QWidget { background: #101419; color: #e2edf2; }
QFrame#hero { background: #171e26; border: 1px solid #2e4652; border-radius: 14px; }
QFrame#support { background: #151b21; border: 1px solid #344a55; border-radius: 10px; }
QLabel#eyebrow { color: #e6b64d; font-size: 11px; font-weight: 700; letter-spacing: 1px; }
QLabel#title { color: #f4fbff; font-size: 25px; font-weight: 800; }
QLabel#subtitle { color: #a9c1cb; font-size: 13px; }
QLabel#supportTitle { color: #65d5f2; font-weight: 700; }
QPushButton#supportButton { background: #202d35; border-color: #4a7180; padding: 5px 9px; min-height: 20px; }
QPushButton#supportButton:hover { background: #285263; border-color: #65d5f2; }
QLineEdit { background: #0e141a; border: 1px solid #3a6573; border-radius: 6px; padding: 8px; color: #f4fbff; }
QPushButton { background: #202d35; border: 1px solid #4a7180; border-radius: 7px; padding: 9px 14px; color: #f2f8fa; min-height: 26px; }
QPushButton:hover { background: #285263; border-color: #65d5f2; }
QPushButton#install { background: #12607b; border-color: #65d5f2; font-weight: 700; }
QPushButton#install:hover { background: #197e9d; }
QPushButton#uninstall { background: #423a24; border-color: #d9a943; }
QCheckBox { color: #c2d1d8; spacing: 8px; }
QLabel#status { color: #9eb6c0; padding: 6px 0; }
'''


class InstallerWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self._install_thread = None
        self._install_worker = None
        self._install_result = None
        self._install_error = None
        self._install_was_cancelled = False
        self._shortcut_warning = None
        self._launch_state = {'started': False, 'process': None}
        self.setWindowTitle(f'{APP_TITLE} — Instalação')
        self.setWindowIcon(QIcon(str(resource_root() / 'assets' / 'topazio-microscope.ico')))
        self.resize(720, 560)
        self.setMinimumSize(640, 500)
        self.setStyleSheet(STYLE)
        self.build_ui()

    def build_ui(self):
        root = QWidget()
        layout = QVBoxLayout(root)
        layout.setContentsMargins(24, 22, 24, 22)
        layout.setSpacing(14)

        hero = QFrame()
        hero.setObjectName('hero')
        hero_layout = QHBoxLayout(hero)
        hero_layout.setContentsMargins(18, 16, 18, 16)
        logo = QLabel()
        logo.setPixmap(QPixmap(str(resource_root() / 'assets' / 'topazio-microscope-512.png')).scaled(116, 116, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        logo.setFixedSize(QSize(122, 122))
        hero_layout.addWidget(logo)
        text = QVBoxLayout()
        eyebrow = QLabel('TOPÁZIO LABS')
        eyebrow.setObjectName('eyebrow')
        title = QLabel('Topázio Microscope')
        title.setObjectName('title')
        subtitle = QLabel('Instalação por usuário para inspeção eletrônica')
        subtitle.setObjectName('subtitle')
        subtitle.setWordWrap(True)
        text.addWidget(eyebrow)
        text.addWidget(title)
        text.addWidget(subtitle)
        text.addStretch()
        hero_layout.addLayout(text, 1)
        layout.addWidget(hero)

        support = QFrame()
        support.setObjectName('support')
        support_layout = QHBoxLayout(support)
        support_layout.setContentsMargins(12, 8, 12, 8)
        support_img = QLabel()
        support_img.setPixmap(QPixmap(str(resource_root() / 'assets' / '0xTPZ.png')).scaled(58, 58, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        support_img.setFixedSize(QSize(62, 62))
        support_layout.addWidget(support_img)
        support_text = QVBoxLayout()
        support_title = QLabel('Suporte público')
        support_title.setObjectName('supportTitle')
        support_actions = QHBoxLayout()
        for label, url in SUPPORT_URLS.items():
            button = QPushButton(label)
            button.setObjectName('supportButton')
            button.clicked.connect(lambda _checked=False, target=url: self.support_clicked(target))
            support_actions.addWidget(button)
        support_note = QLabel('Os links só abrem após clique; falhas do navegador não interrompem a instalação.')
        support_note.setObjectName('subtitle')
        support_text.addWidget(support_title)
        support_text.addLayout(support_actions)
        support_text.addWidget(support_note)
        support_layout.addLayout(support_text, 1)
        layout.addWidget(support)

        destination_label = QLabel('Pasta de instalação por usuário')
        layout.addWidget(destination_label)
        destination_row = QHBoxLayout()
        self.destination = QLineEdit(str(default_install_root()))
        browse = QPushButton('Escolher…')
        browse.clicked.connect(self.choose_destination)
        destination_row.addWidget(self.destination, 1)
        destination_row.addWidget(browse)
        layout.addLayout(destination_row)

        self.shortcut_check = QCheckBox('Criar atalho na Área de Trabalho')
        self.shortcut_check.setChecked(True)
        layout.addWidget(self.shortcut_check)

        actions = QHBoxLayout()
        self.install_button = QPushButton('Instalar Topázio Microscope')
        self.install_button.setObjectName('install')
        self.install_button.clicked.connect(self.install_clicked)
        self.uninstall_button = QPushButton('Remover aplicativo')
        self.uninstall_button.setObjectName('uninstall')
        self.uninstall_button.clicked.connect(self.uninstall_clicked)
        actions.addWidget(self.install_button, 1)
        actions.addWidget(self.uninstall_button)
        self.cancel_button = QPushButton('Cancelar')
        self.cancel_button.setObjectName('uninstall')
        self.cancel_button.clicked.connect(self.cancel_install)
        self.cancel_button.setVisible(False)
        actions.addWidget(self.cancel_button)
        layout.addLayout(actions)

        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.progress.setTextVisible(True)
        self.progress.setVisible(False)
        layout.addWidget(self.progress)

        self.status = QLabel('As capturas ficam fora da pasta instalada e não são removidas.')
        self.status.setObjectName('status')
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        layout.addStretch()
        self.setCentralWidget(root)

    def choose_destination(self):
        path = QFileDialog.getExistingDirectory(self, 'Escolher pasta de instalação', self.destination.text())
        if path:
            self.destination.setText(path)

    def _destination_before_install(self) -> Path | None:
        requested = Path(self.destination.text().strip()).expanduser()
        valid, state, message = inspect_destination(requested)
        if not valid:
            self.status.setText(f'Destino recusado: {message}')
            return None
        final_target = _absolute_path(requested)
        if state == 'nonempty':
            suggested = final_target / INSTALL_FOLDER
            suggested_valid, suggested_state, suggested_message = inspect_destination(suggested)
            if not suggested_valid or suggested_state == 'nonempty':
                self.status.setText(
                    'A pasta contém arquivos e a subpasta segura não está disponível. '
                    'Escolha outra pasta.'
                )
                return None
            choice = QMessageBox(self)
            choice.setIcon(QMessageBox.Icon.Warning)
            choice.setWindowTitle('Pasta não vazia')
            choice.setText('A pasta escolhida contém arquivos e não será misturada.')
            choice.setInformativeText(
                f'Instalar em uma subpasta nova?\n\n{suggested}\n\n'
                'O conteúdo existente será preservado.'
            )
            install_subfolder = choice.addButton(
                f'Instalar em {INSTALL_FOLDER}', QMessageBox.ButtonRole.AcceptRole
            )
            choose_other = choice.addButton('Escolher outra pasta', QMessageBox.ButtonRole.RejectRole)
            choice.exec()
            if choice.clickedButton() is not install_subfolder:
                self.status.setText('Escolha de destino cancelada; nenhum aplicativo foi aberto.')
                return None
            final_target = suggested
        final_valid, _final_state, final_message = inspect_destination(final_target)
        if not final_valid:
            self.status.setText(f'Destino recusado: {final_message}')
            return None
        self.destination.setText(str(final_target))
        answer = QMessageBox.question(
            self,
            'Confirmar destino',
            f'Destino final da instalação:\n\n{final_target}\n\n'
            'Deseja iniciar a instalação nesse local?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            self.status.setText('Instalação cancelada; nenhum aplicativo foi aberto.')
            return None
        return final_target

    def support_clicked(self, url: str):
        if open_support_url(url):
            self.status.setText('Link de suporte solicitado no navegador padrão.')
        else:
            self.status.setText('Não foi possível abrir o link; a instalação continua disponível.')

    def payload(self) -> Path:
        return package_root() / 'payload' / 'TopazioMicroscopeUIPolishWindowed'

    def shortcut(self) -> Path:
        return desktop_path() / 'Topázio Microscope.lnk'

    def install_clicked(self):
        if self._install_thread is not None:
            return
        target = self._destination_before_install()
        if target is None:
            return
        requested_shortcut = self.shortcut() if self.shortcut_check.isChecked() else None
        shortcut, self._shortcut_warning = prepare_shortcut(requested_shortcut)
        if self._shortcut_warning:
            self.status.setText(self._shortcut_warning)
        self._install_result = None
        self._install_error = None
        self._install_was_cancelled = False
        self._set_install_busy(True)
        self.progress.setRange(0, 0)
        self.progress.setFormat('Preparando instalação…')
        self.status.setText('Preparando os arquivos…')

        thread = QThread(self)
        worker = InstallWorker(self.payload(), target, shortcut)
        worker.moveToThread(thread)
        thread.started.connect(worker.run)
        worker.progress.connect(self.install_progress)
        worker.succeeded.connect(self.install_succeeded)
        worker.failed.connect(self.install_failed)
        worker.cancelled.connect(self.install_cancelled)
        worker.finished.connect(thread.quit)
        worker.finished.connect(worker.deleteLater)
        thread.finished.connect(self.install_thread_finished)
        thread.finished.connect(thread.deleteLater)
        self._install_thread = thread
        self._install_worker = worker
        thread.start()

    def _set_install_busy(self, busy: bool):
        self.destination.setEnabled(not busy)
        self.shortcut_check.setEnabled(not busy)
        self.install_button.setEnabled(not busy)
        self.uninstall_button.setEnabled(not busy)
        self.cancel_button.setVisible(busy)
        self.cancel_button.setEnabled(busy)
        if not busy:
            self.progress.setVisible(False)

    def install_progress(self, value: int, message: str):
        self.progress.setVisible(True)
        if self.progress.minimum() == self.progress.maximum():
            self.progress.setRange(0, 100)
        self.progress.setValue(value)
        self.progress.setFormat(f'{value}% — {message}')
        self.status.setText(message)

    def install_succeeded(self, executable: str, shortcut_warning: str):
        self._install_result = Path(executable)
        if shortcut_warning:
            self._shortcut_warning = shortcut_warning

    def install_failed(self, message: str):
        self._install_error = message

    def install_cancelled(self):
        self._install_was_cancelled = True

    def cancel_install(self):
        if self._install_worker is None:
            return
        self.cancel_button.setEnabled(False)
        self.progress.setRange(0, 0)
        self.progress.setFormat('Cancelando…')
        self.status.setText('Cancelando e limpando os arquivos parciais…')
        self._install_worker.request_cancel()

    def install_thread_finished(self):
        self._install_thread = None
        self._install_worker = None
        result = self._install_result
        error = self._install_error
        cancelled = self._install_was_cancelled
        self._set_install_busy(False)
        self.progress.setRange(0, 100)
        self.progress.setValue(100 if result else 0)
        if result is not None:
            self.progress.setVisible(True)
            self.progress.setFormat('100% — Instalação concluída')
            self.status.setText(f'Instalação concluída em {result.parent}.')
            if self._shortcut_warning:
                completion_text = (
                    'Os arquivos estão prontos. O atalho existente ou indisponível '
                    'foi preservado e não foi sobrescrito.\n\n'
                    f'{self._shortcut_warning}\n\n'
                    'Clique em OK para abrir o Topázio Microscope.'
                )
            elif self.shortcut_check.isChecked():
                completion_text = (
                    'Os arquivos e o atalho solicitado estão prontos.\n\n'
                    'Clique em OK para abrir o Topázio Microscope.'
                )
            else:
                completion_text = (
                    'Os arquivos estão prontos; nenhum atalho foi solicitado.\n\n'
                    'Clique em OK para abrir o Topázio Microscope.'
                )
            answer = QMessageBox.information(
                self,
                'Instalação concluída',
                completion_text,
                QMessageBox.StandardButton.Ok,
            )
            if answer == QMessageBox.StandardButton.Ok:
                if launch_once(result, self._launch_state):
                    self.status.setText('Topázio Microscope aberto sem iniciar a câmera.')
                else:
                    self.status.setText(
                        'Não foi possível abrir o aplicativo automaticamente. '
                        f'Abra manualmente: {result}'
                    )
        elif cancelled:
            self.progress.setVisible(False)
            self.status.setText('Instalação cancelada; nenhum aplicativo foi aberto.')
        else:
            self.progress.setVisible(False)
            self.status.setText(f'Falha na instalação; nenhum aplicativo foi aberto: {error}')

    def uninstall_clicked(self):
        if self._install_thread is not None:
            return
        target = Path(self.destination.text()).expanduser()
        try:
            uninstall_app(target, self.shortcut())
        except Exception as exc:
            self.status.setText(f'Falha na remoção: {exc}')
            return
        self.status.setText('Aplicativo removido. Capturas e sessões do usuário foram preservadas.')

    def closeEvent(self, event):
        if self._install_thread is not None:
            self.status.setText('Aguarde a instalação terminar ou cancele-a antes de fechar.')
            event.ignore()
            return
        event.accept()


def main() -> int:
    if len(sys.argv) == 3 and sys.argv[1] == '--self-test':
        try:
            result = self_test(Path(sys.argv[2]))
            print(json.dumps(result, ensure_ascii=False))
            return 0
        except Exception as exc:
            print(f'self-test failed: {exc}', file=sys.stderr)
            return 1
    if len(sys.argv) == 3 and sys.argv[1] == '--flow-test':
        try:
            result = flow_self_test(Path(sys.argv[2]))
            print(json.dumps(result, ensure_ascii=False))
            return 0
        except Exception as exc:
            print(f'flow-test failed: {exc}', file=sys.stderr)
            return 1
    app = QApplication(sys.argv)
    window = InstallerWindow()
    window.show()
    return app.exec()


if __name__ == '__main__':
    raise SystemExit(main())
