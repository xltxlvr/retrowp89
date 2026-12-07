# -*- mode: python ; coding: utf-8 -*-
# retroWP89 PyInstaller spec ② 모두 묶음: ①에 hwpres/ 아래 파일(글꼴, 한자 사전, 샘플 등)을 통째로 넣는다.
#   다른 플랫폼에서 파일 하나만 가져가 시험하려는 용도. 원본 글꼴이 들어 있으므로 이 실행 파일은 남에게 배포하지 말 것.
# 준비:    이 spec과 같은 폴더에 hwpres/ (HANGUL.SFT, ASCII.SFT, JAPAN.SFT, SPECIAL1.SFT, SPECIAL2.SFT, HANJA.SFT, hanja_ko.txt ...)
# 만들기:  pip install pyinstaller pillow PySide6
#          pyinstaller --noconfirm retroWP89_hwpres.spec  -> dist/retroWP89_full(.exe) (macOS는 dist/retroWP89_full.app)
import os, sys
block_cipher = None
APP = 'retroWP89_full'
if not os.path.exists(os.path.join('hwpres', 'HANGUL.SFT')):
    raise SystemExit('hwpres/HANGUL.SFT 가 없습니다. spec과 같은 폴더에 hwpres/ 를 두세요.')

a = Analysis(
    ['retrowp89.py'],
    pathex=['.'],
    binaries=[],
    datas=[('retrowp89.ico', '.'), ('hwpres', 'hwpres')],      # hwpres/ 아래 모든 파일 -> 묶음 안의 hwpres/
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
    console=False,
    icon='retrowp89.ico',
    runtime_tmpdir=None,
)
if sys.platform == 'darwin':
    app = BUNDLE(exe, name=APP + '.app', icon='retrowp89.ico', bundle_identifier='kr.novadehi.retrowp89.full',
                 info_plist={'CFBundleShortVersionString': '1.0.2', 'NSHighResolutionCapable': True})
