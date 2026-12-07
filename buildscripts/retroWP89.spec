# -*- mode: python ; coding: utf-8 -*-
# retroWP89 PyInstaller spec ① 가벼운 묶음: Python, PySide6, Pillow, 아이콘을 묶고 hwpres/(글꼴)는 묶지 않는다.
#   실행 파일 옆(또는 현재 폴더)의 hwpres/ 에 HANGUL.SFT, ASCII.SFT 등 원본 글꼴을 따로 두어야 한다.
# 만들기:  pip install pyinstaller pillow PySide6
#          pyinstaller --noconfirm retroWP89.spec        -> dist/retroWP89(.exe) 한 개 (macOS는 dist/retroWP89.app)
# 아이콘:  Windows는 retrowp89.ico를 쓴다. macOS는 .icns가 필요하다 (Pillow가 있으면 PyInstaller가 .ico를 바꿔 준다).
import sys
block_cipher = None
APP = 'retroWP89'

a = Analysis(
    ['retrowp89.py'],
    pathex=['.'],
    binaries=[],
    datas=[('retrowp89.ico', '.')],                     # 창 아이콘 (프로그램이 묶음 폴더에서 찾는다)
    hiddenimports=['retrowp89_render', 'retrowp89_zen', 'retrowp89_line', 'retrowp89_pft', 'retrowp89_kbd', 'retrowp89_dj', 'retrowp89_oes', 'retrowp89_help', 'PIL.Image', 'PIL.ImageDraw', 'PIL.ImageOps'],
    hookspath=[], hooksconfig={}, runtime_hooks=[],
    excludes=['tkinter', 'unittest', 'pydoc', 'PySide6.QtWebEngineCore', 'PySide6.QtWebEngineWidgets', 'PySide6.QtQml', 'PySide6.QtQuick',
              'PySide6.QtMultimedia', 'PySide6.QtNetwork', 'PySide6.Qt3DCore', 'PySide6.QtCharts', 'PySide6.QtSql', 'PySide6.QtSvg',
              'PySide6.QtPdf', 'PySide6.QtOpenGL', 'PySide6.QtDesigner', 'PySide6.QtHelp', 'PySide6.QtTest', 'PySide6.QtBluetooth'],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz, a.scripts, a.binaries, a.datas, [],
    name=APP,
    debug=False, bootloader_ignore_signals=False, strip=False, upx=False,
    console=False,                                      # 창 프로그램 (콘솔 없음)
    icon='retrowp89.ico',
    runtime_tmpdir=None,
)
if sys.platform == 'darwin':
    app = BUNDLE(exe, name=APP + '.app', icon='retrowp89.ico', bundle_identifier='kr.novadehi.retrowp89',
                 info_plist={'CFBundleShortVersionString': '1.0.2', 'NSHighResolutionCapable': True})
