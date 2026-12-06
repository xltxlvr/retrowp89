"""직결식 글꼴(direct.ttf, DirectHangeul)로 직결 글쇠열(ASCII)을 그린다.
이 글꼴은 글쇠 하나가 초성, 중성, 종성 가운데 하나이고, 종성과 ㅗ·ㅜ 계열 모음은 폭이 거의 없고 왼쪽 여백이 음수라서
글자를 차례로 이어 그리면 앞 글자 밑에 겹쳐서 모아쓰기가 된다. 자원 폴더에 direct.ttf가 있으면 쓰고 없으면 쓰지 않는다."""
import os
from PIL import Image, ImageDraw, ImageFont


class DJFont:
    def __init__(self, path):
        self.path = path; self.fonts = {}; self.cache = {}
        ImageFont.truetype(path, 16)                        # 읽을 수 없으면 여기서 예외

    def font(self, size):
        if size not in self.fonts: self.fonts[size] = ImageFont.truetype(self.path, size)
        return self.fonts[size]

    def mask(self, keys, w, h, thr=120):
        """글쇠열 keys 를 가로 w, 세로 h 점의 'L' 그림으로 (가운데 맞춤, 글꼴 크기 = h점)"""
        k = (keys, w, h)
        if k in self.cache: return self.cache[k]
        ft = self.font(h); adv = [ft.getlength(c) for c in keys]
        base = round(h * 410 / 512); x = (w - sum(adv)) / 2
        big = Image.new('L', (w * 3, h), 0); d = ImageDraw.Draw(big)
        for c, a in zip(keys, adv): d.text((x + w, base), c, font=ft, fill=255, anchor='ls'); x += a
        m = big.crop((w, 0, 2 * w, h)).point(lambda v: 255 if v >= thr else 0)
        self.cache[k] = m; return m

    def bits(self, keys, w=16, h=16):
        """화면 글자 그림 (가로 w, 세로 h 점) -> 위에서 아래로, 왼쪽에서 오른쪽으로 비트를 늘어놓은 정수"""
        m = self.mask(keys, w, h); px = m.getdata(); v = 0
        for p in px: v = (v << 1) | (1 if p else 0)
        return v


def find_dj(res):
    """자원 폴더에서 direct.ttf를 찾아 DJFont를 돌려준다 (없거나 읽을 수 없으면 None)"""
    try:
        for n in os.listdir(res):
            if n.lower() == 'direct.ttf': return DJFont(os.path.join(res, n))
    except (OSError, ValueError): pass
    return None
