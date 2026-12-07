"""retroWP89 py2app setup (macOS)

별칭(alias) 앱 만들기 - 소스를 고치면 바로 반영되는 개발용 .app:
    python3 -m venv venv && source venv/bin/activate
    pip install py2app PySide6 pillow
    python setup.py py2app -A          ->  dist/retroWP89.app  (소스 폴더와 이 파이썬 환경을 가리키는 별칭)

묶음(standalone) 앱은 PySide6와 py2app의 궁합이 좋지 않으므로 PyInstaller(retroWP89.spec)를 권한다.
    python setup.py py2app             ->  (시도해 볼 수는 있다)

원본 글꼴(HANGUL.SFT, ASCII.SFT ...)은 다음 가운데 한 곳의 hwpres/ 폴더에 둔다.
  - 이 소스 폴더 (별칭 앱은 소스를 그대로 실행하므로 retrowp89.py 옆)
  - dist/retroWP89.app 이 있는 폴더 (.app 옆)
설정 파일 retrowp89.cfg 도 같은 폴더(소스 옆 또는 .app 옆)에 둔다.
"""
import os
import sys
from setuptools import setup

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
APP_NAME = 'retroWP89'
VERSION = '1.0.2'
MAIN = 'retrowp89.py'


def make_icns():
    """retrowp89.ico -> retrowp89.icns (py2app의 iconfile은 .icns만 받는다). 만들 수 없으면 None"""
    icns = os.path.join(HERE, 'retrowp89.icns')
    if os.path.exists(icns):
        return icns
    ico = os.path.join(HERE, 'retrowp89.ico')
    if not os.path.exists(ico):
        return None
    try:
        from PIL import Image
        im = Image.open(ico)
        try:                                          # .ico 안에서 가장 큰 그림을 쓴다
            best = max(im.ico.sizes())
            im = im.ico.getimage(best)
        except Exception:
            pass
        im = im.convert('RGBA')
        if im.width < 512:
            im = im.resize((512, 512), Image.NEAREST)  # 도트 아이콘이므로 늘려도 뭉개지 않는다
        im.save(icns, format='ICNS')
        return icns
    except Exception as e:                            # 아이콘이 없어도 앱은 만든다
        print('아이콘(.icns)을 만들지 못했습니다:', e, file=sys.stderr)
        return None


OPTIONS = {
    'argv_emulation': False,                          # Qt와 함께 쓰면 문제가 되므로 끈다
    'iconfile': make_icns(),
    'includes': ['retrowp89_render', 'retrowp89_zen', 'retrowp89_line', 'retrowp89_help', 'retrowp89_pft', 'retrowp89_kbd', 'retrowp89_dj', 'retrowp89_oes',
                 'PIL.Image', 'PIL.ImageDraw', 'PIL.ImageOps'],
    'excludes': ['tkinter', 'unittest', 'pydoc'],
    'plist': {
        'CFBundleName': APP_NAME,
        'CFBundleDisplayName': APP_NAME,
        'CFBundleIdentifier': 'kr.novadehi.retrowp89',
        'CFBundleShortVersionString': VERSION,
        'CFBundleVersion': VERSION,
        'NSHighResolutionCapable': True,
        'LSMinimumSystemVersion': '11.0',
        'NSHumanReadableCopyright': 'retroWP89',
    },
}
if not OPTIONS['iconfile']:
    del OPTIONS['iconfile']

setup(
    app=[MAIN],
    name=APP_NAME,
    version=VERSION,
    data_files=[('', ['retrowp89.ico'])] if os.path.exists('retrowp89.ico') else [],
    options={'py2app': OPTIONS},
    setup_requires=['py2app'],
)
