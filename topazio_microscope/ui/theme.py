TOPAZIO_QSS = '''
QMainWindow, QWidget { background: #101419; color: #d9e5ee; }
QWidget#mainTabs { background: #0d1116; }
QFrame#appHeader { background: #171d24; border: 1px solid #2a3946; border-radius: 10px; }
QLabel#brandEyebrow { color: #e6b64d; font-size: 10px; font-weight: 700; letter-spacing: 1px; }
QLabel#brandTitle { color: #f4f8fb; font-size: 17px; font-weight: 700; letter-spacing: 1px; }
QLabel#cameraState { color: #b9cbd7; font-size: 12px; font-weight: 600; padding: 6px 9px; border-radius: 6px; background: #202b34; border: 1px solid #354753; }
QLabel#cameraState[state="live"] { color: #dff8e8; background: #174b38; border: 1px solid #3ba878; }
QLabel#cameraState[state="starting"], QLabel#cameraState[state="stopping"] { color: #fff1c7; background: #4d3d1b; border: 1px solid #b48a35; }
QLabel#cameraState[state="error"] { color: #ffd9d9; background: #542b31; border: 1px solid #c75c68; }
QLabel#actualResolution { color: #a9bdc9; font-size: 11px; padding: 4px 0; }
QLabel#sessionStatus { color: #9bb0bc; padding: 6px 0; }
QLabel#toolbarHint, QLabel#sectionTitle { color: #b4c9d5; font-size: 11px; font-weight: 700; }
QLabel#galleryHint { color: #718691; font-size: 10px; }
QFrame#mediaToolbar, QFrame#sessionGallery { background: #171e26; border: 1px solid #2a3a46; border-radius: 8px; }
QLabel#video { background: #0b0f13; border: 1px solid #2d6078; border-radius: 12px; color: #e6b64d; font-size: 18px; font-weight: 600; padding: 18px; }
QLabel#video[state="empty"] { border: 1px dashed #3d6d7f; color: #d1a94e; }
QLabel#video[state="live"] { border: 1px solid #4aaec8; }
QLabel#video[state="frozen"] { border: 2px solid #e6b64d; }
QGroupBox { color: #65d5f2; border: 1px solid #2d4551; border-radius: 8px; margin-top: 9px; padding-top: 14px; }
QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 5px; background: #101419; }
QPushButton { background: #202b34; border: 1px solid #3a6472; border-radius: 6px; padding: 8px 11px; min-height: 26px; color: #eef5f8; }
QPushButton:hover { background: #284552; border-color: #69d7ee; }
QPushButton:pressed { background: #16252d; }
QPushButton:disabled { color: #687b84; background: #171d22; border-color: #28363d; }
QPushButton#primaryButton { background: #15536d; border-color: #65d5f2; color: #f1fcff; font-weight: 700; }
QPushButton#primaryButton:hover { background: #1d708d; }
QPushButton#photoButton { background: #d9a943; border-color: #f0c969; color: #101419; font-weight: 700; min-width: 72px; }
QPushButton#photoButton:hover { background: #f0c969; }
QPushButton#photoButton:disabled { color: #81764f; background: #413b27; border-color: #685d37; }
QPushButton#recordButton, QPushButton#recordControlButton { background: #63343a; border-color: #bb6570; font-weight: 700; min-width: 82px; }
QPushButton#recordButton:hover, QPushButton#recordControlButton:hover { background: #80434b; }
QPushButton#recordButton[state="active"], QPushButton#recordControlButton[state="active"] { background: #aa454f; border-color: #f08088; color: #fff4f4; }
QPushButton#recordButton:disabled, QPushButton#recordControlButton:disabled { color: #806369; background: #34282b; border-color: #55363b; }
QPushButton#freezeButton, QPushButton#freezeControlButton { background: #204254; border-color: #4db4cf; min-width: 82px; }
QPushButton#freezeButton:hover, QPushButton#freezeControlButton:hover { background: #2b5a6d; }
QPushButton#freezeButton[state="active"], QPushButton#freezeControlButton[state="active"] { background: #80672d; border-color: #edc766; color: #fff9e6; }
QPushButton#freezeButton:disabled, QPushButton#freezeControlButton:disabled { color: #62747b; background: #1b252a; border-color: #30424a; }
QComboBox, QLineEdit, QSpinBox { background: #171e26; border: 1px solid #3b6572; border-radius: 5px; padding: 7px; color: #f2f7fa; min-height: 22px; }
QComboBox:focus, QLineEdit:focus, QSpinBox:focus { border-color: #65d5f2; }
QComboBox QAbstractItemView { background: #171e26; color: #f2f7fa; selection-background-color: #15536d; }
QScrollArea { border: 0; background: transparent; }
QTabWidget::pane { border: 1px solid #2a3a46; background: #141a20; }
QTabBar::tab { background: #171e26; padding: 7px 8px; color: #a8bdc8; min-height: 25px; }
QTabBar::tab:selected { color: #65d5f2; border-bottom: 2px solid #e6b64d; background: #1e2a31; }
QTabBar::tab:hover { color: #f4f8fb; background: #253a43; }
QProgressBar { border: 1px solid #3b6572; border-radius: 4px; text-align: center; background: #171e26; min-height: 18px; }
QProgressBar::chunk { background: #e6b64d; border-radius: 3px; }
QSlider::groove:horizontal { height: 4px; background: #294955; }
QSlider::handle:horizontal { width: 14px; margin: -5px 0; border-radius: 7px; background: #65d5f2; }
QListWidget { background: #11171c; border: 1px solid #2a3a46; border-radius: 5px; padding: 4px; }
QListWidget::item { color: #b9cbd3; padding: 3px; }
QListWidget::item:hover { background: #1f3943; }
QListWidget::item:selected { background: #15536d; border: 1px solid #65d5f2; }
QSplitter::handle { background: #2a3a46; }
QSplitter::handle:hover { background: #65d5f2; }
QScrollBar:vertical { background: #11171c; width: 12px; margin: 2px; }
QScrollBar::handle:vertical { background: #3b6572; border-radius: 5px; min-height: 28px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
'''
