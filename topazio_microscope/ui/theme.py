TOPAZIO_QSS = '''
QMainWindow, QWidget { background: #080d14; color: #d7e1ee; }
QFrame#appHeader { background: #0d1622; border: 1px solid #21344a; border-radius: 10px; }
QLabel#brandEyebrow { color: #d9aa3a; font-size: 10px; font-weight: 700; }
QLabel#brandTitle { color: #f2f6fb; font-size: 17px; font-weight: 700; letter-spacing: 1px; }
QLabel#cameraState { color: #b7c8d9; font-size: 12px; font-weight: 600; padding: 5px 8px; border-radius: 5px; background: #16283a; }
QLabel#cameraState[state="live"] { color: #dff8e8; background: #16472f; border: 1px solid #2c9c67; }
QLabel#cameraState[state="starting"], QLabel#cameraState[state="stopping"] { color: #fff1c7; background: #4a3c19; border: 1px solid #a98930; }
QLabel#cameraState[state="error"] { color: #ffd9d9; background: #51252a; border: 1px solid #b94e4e; }
QLabel#actualResolution { color: #8ea6bd; font-size: 11px; padding: 4px 0; }
QLabel#sessionStatus { color: #8ea6bd; padding: 6px 0; }
QLabel#toolbarHint, QLabel#sectionTitle { color: #8ea6bd; font-size: 11px; font-weight: 600; }
QFrame#mediaToolbar { background: #0d1622; border: 1px solid #21344a; border-radius: 8px; }
QLabel#video { background: #0a111b; border: 1px solid #2c5d82; border-radius: 12px; color: #d9aa3a; font-size: 18px; font-weight: 600; }
QGroupBox { color: #48b8ff; border: 1px solid #21344a; border-radius: 8px; margin-top: 8px; padding-top: 12px; }
QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 4px; }
QPushButton { background: #16283a; border: 1px solid #2c5d82; border-radius: 6px; padding: 7px 10px; min-height: 24px; color: #f2f6fb; }
QPushButton:hover { background: #1d405c; border-color: #d9aa3a; }
QPushButton:pressed { background: #0e2030; }
QPushButton:disabled { color: #62758a; background: #101b28; border-color: #1a2b3d; }
QPushButton#primaryButton { background: #1d5d86; border-color: #48b8ff; }
QPushButton#photoButton { background: #d9aa3a; border-color: #f0c75e; color: #081018; font-weight: 700; min-width: 58px; }
QPushButton#photoButton:hover { background: #f0c75e; }
QPushButton#recordButton { background: #7f3039; border-color: #c9686f; font-weight: 700; min-width: 72px; }
QPushButton#recordButton:hover { background: #a13e49; }
QPushButton#freezeButton { min-width: 72px; }
QComboBox, QLineEdit, QSpinBox { background: #0d1622; border: 1px solid #2c5d82; border-radius: 4px; padding: 6px; color: #f2f6fb; min-height: 22px; }
QComboBox QAbstractItemView { background: #101c2a; color: #f2f6fb; selection-background-color: #1d5d86; }
QScrollArea { border: 0; background: transparent; }
QTabWidget::pane { border: 1px solid #21344a; background: #0e1722; }
QTabBar::tab { background: #111b28; padding: 8px 10px; color: #b7c8d9; min-height: 24px; }
QTabBar::tab:selected { color: #48b8ff; border-bottom: 2px solid #d9aa3a; }
QTabBar::tab:hover { color: #f2f6fb; background: #16283a; }
QProgressBar { border: 1px solid #2c5d82; border-radius: 4px; text-align: center; background: #0d1622; min-height: 18px; }
QProgressBar::chunk { background: #d9aa3a; border-radius: 3px; }
QSlider::groove:horizontal { height: 4px; background: #24405c; }
QSlider::handle:horizontal { width: 14px; margin: -5px 0; border-radius: 7px; background: #48b8ff; }
QListWidget { background: #0d1622; border: 1px solid #21344a; }
QSplitter::handle { background: #21344a; }
'''
