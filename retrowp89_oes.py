"""최현배(외솔) 풀어쓰기 글꼴(CMUOSerif-Roman.otf, 티제타카이의 Computer Modern Unicode Oesol)로 풀어쓰기 자모를 그린다.
이 글꼴은 자모마다 사용자 정의 영역 한 칸을 따로 쓴다 (OpenType 기능 없이 글자를 차례로 늘어놓기만 하면 된다).
글꼴 설명에 나온 범위: 대문자 ㄱ-ㅎ U+E000-E00D, 대문자 ㅏ-ㅣ U+E00E-E017, 소문자 ㄱ-ㅎ U+E01D-E02A, 소문자 ㅏ-ㅣ U+E02B-E034.
자모와 코드의 짝은 범위 안의 차례로 짝지은 것이다 (글자 모양을 보고 ㄱ, ㄴ, ㄷ, ㅗ, ㅜ, ㅣ 따위가 맞는 것을 확인했다).
글자는 8 x 16 점 한 칸(반각)에 넣는다. 자원 폴더에 글꼴이 있으면 쓰고 없으면 쓰지 않는다."""
import os
from PIL import Image, ImageDraw, ImageFont

CONS = 'ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎ'
VOWS = 'ㅏㅑㅓㅕㅗㅛㅜㅠㅡㅣ'
UP_C, UP_V, LO_C, LO_V = 0xE000, 0xE00E, 0xE01D, 0xE02B


def is_jamo(ch): return len(ch) == 1 and (ch in CONS or ch in VOWS)


DAN = {True: 0xE018, False: 0xE035}                    # 딴이(ㅚ ㅟ의 ㅣ): 대문자 U+E018, 소문자 U+E035
SHORT = {'ㅗ': 0, 'ㅜ': 1, 'ㅡ': 2, 'ㅣ': 3}           # 짧은 ㅗ ㅜ ㅡ ㅣ(뒤 모음과 결합할 때): 대문자 U+E019~E01C, 소문자 U+E036~E039


def pua(ch, cap, var=''):
    """풀어쓰기 자모 하나 -> 글꼴의 코드 (cap이면 대문자). var: 'd' 딴이(ㅣ 대신), 's' 짧은 모양(ㅗ ㅜ ㅡ ㅣ)"""
    if var == 'd' and ch == 'ㅣ': return DAN[bool(cap)]
    if var == 's' and ch in SHORT: return (0xE019 if cap else 0xE036) + SHORT[ch]
    if ch in CONS: return (UP_C if cap else LO_C) + CONS.index(ch)
    return (UP_V if cap else LO_V) + VOWS.index(ch)


class OESFont:
    def __init__(self, path):
        self.path = path; self.fonts = {}; self.cache = {}
        ImageFont.truetype(path, 16)                       # 읽을 수 없으면 여기서 예외

    def font(self, size):
        if size not in self.fonts: self.fonts[size] = ImageFont.truetype(self.path, size)
        return self.fonts[size]

    def mask(self, ch, cap, w, h, thr=110, var=''):
        """자모 하나를 가로 w, 세로 h 점의 'L' 그림으로. 글자 크기는 높이에 맞추고 칸보다 넓은 글자는 가로로만 줄인다"""
        k = (ch, cap, w, h, var)
        if k in self.cache: return self.cache[k]
        SS = 8; ft = self.font(h * SS); base = round(h * 0.8) * SS; OFF = h * SS // 2          # OFF: 위로 삐져나오는 점(ㅊ ㅎ의 꼭대기 점 따위)을 위해 위에 둔 여백
        big = Image.new('L', (w * SS * 3, h * SS + OFF + OFF // 2), 0)
        ImageDraw.Draw(big).text((w * SS * 3 // 2, base + OFF), chr(pua(ch, cap, var)), font=ft, fill=255, anchor='ms')
        bb = big.getbbox(); out = Image.new('L', (w, h), 0)
        if bb:
            ink = big.crop((bb[0], bb[1], bb[2], bb[3])); top = bb[1] - OFF; bot = bb[3] - OFF; by = base - top        # by: 잉크 맨 위에서 글줄 바닥까지
            if top < 0 and by > base:                                       # 칸 위로 넘치는 글자는 글줄 바닥 위쪽만 세로로 눌러 점이 잘리지 않게 한다
                up = ink.crop((0, 0, ink.width, by)).resize((ink.width, base), Image.LANCZOS)
                ink2 = Image.new('L', ink.size[:1] + (ink.height - by + base,), 0); ink2.paste(up, (0, 0)); ink2.paste(ink.crop((0, by, ink.width, ink.height)), (0, base)); ink = ink2; top = 0
            room = (w - max(1, round(w / 8))) * SS
            if ink.width > room: ink = ink.resize((room, ink.height), Image.LANCZOS)
            cell = Image.new('L', (w * SS, h * SS), 0); cell.paste(ink, ((w * SS - ink.width) // 2, max(0, top)))
            out = cell.resize((w, h), Image.BOX).point(lambda v: 255 if v >= thr else 0)
        self.cache[k] = out; return out

    def bits(self, ch, cap, w=8, h=16, var=''):
        """화면 글자 그림 -> 위에서 아래로, 왼쪽에서 오른쪽으로 비트를 늘어놓은 정수"""
        v = 0
        for p in self.mask(ch, cap, w, h, var=var).getdata(): v = (v << 1) | (1 if p else 0)
        return v


def find_oes(res):
    """자원 폴더에서 CMUOSerif*.otf(ttf)를 찾아 OESFont를 돌려준다 (없거나 읽을 수 없으면 None)"""
    try:
        for n in sorted(os.listdir(res)):
            l = n.lower()
            if l.startswith('cmuoserif') and l.endswith(('.otf', '.ttf')): return OESFont(os.path.join(res, n))
    except (OSError, ValueError): pass
    return None


# ----- 2벌식 글쇠 -> 풀어쓰기 낱자 (풀어쓰기에는 ㅐ, ㅔ, ㅘ, ㄲ 같은 합자가 없어서 낱자를 차례로 늘어놓는다) -----
SEQ = {'ㅐ': 'ㅏㅣ', 'ㅔ': 'ㅓㅣ', 'ㅒ': 'ㅑㅣ', 'ㅖ': 'ㅕㅣ', 'ㅃ': 'ㅂㅂ', 'ㅉ': 'ㅈㅈ', 'ㄸ': 'ㄷㄷ', 'ㄲ': 'ㄱㄱ', 'ㅆ': 'ㅅㅅ'}


# ----- 내보내기: 낱자 이어짐을 한글 음절로 합친다 -----
CHO = 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'
JUNG = 'ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'
JONG = ' ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ'
DBL = {'ㄱ': 'ㄲ', 'ㄷ': 'ㄸ', 'ㅂ': 'ㅃ', 'ㅅ': 'ㅆ', 'ㅈ': 'ㅉ'}
VPAIR = {'ㅗㅏ': 'ㅘ', 'ㅗㅣ': 'ㅚ', 'ㅜㅓ': 'ㅝ', 'ㅜㅣ': 'ㅟ', 'ㅡㅣ': 'ㅢ', 'ㅏㅣ': 'ㅐ', 'ㅑㅣ': 'ㅒ', 'ㅓㅣ': 'ㅔ', 'ㅕㅣ': 'ㅖ', 'ㅘㅣ': 'ㅙ', 'ㅝㅣ': 'ㅞ'}
JPAIR = {'ㄱㅅ': 'ㄳ', 'ㄴㅈ': 'ㄵ', 'ㄴㅎ': 'ㄶ', 'ㄹㄱ': 'ㄺ', 'ㄹㅁ': 'ㄻ', 'ㄹㅂ': 'ㄼ', 'ㄹㅅ': 'ㄽ', 'ㄹㅌ': 'ㄾ', 'ㄹㅍ': 'ㄿ', 'ㄹㅎ': 'ㅀ', 'ㅂㅅ': 'ㅄ', 'ㄱㄱ': 'ㄲ', 'ㅅㅅ': 'ㅆ'}


def compose(js):
    """낱자 문자열 -> [(합친 글자, 쓴 낱자 수)]. 2벌식 자동 기계와 같은 원칙: 모음 앞의 마지막 자음은 다음 음절의 첫 자음(한 글자).
    쌍자음 초성은 낱말 첫머리에서 같은 자음 둘 + 모음일 때만 (그 밖에는 앞 글자의 받침 + 다음 초성)."""
    n = len(js); out = []; i = 0
    isv = lambda k: k < n and js[k] in VOWS
    while i < n:
        c = js[i]
        if c in VOWS:                                                   # 첫소리 없는 모음은 낱자 그대로 (겹홀소리만 합침)
            v = c; k = i + 1
            while k < n and js[k] in VOWS and (v + js[k]) in VPAIR: v = VPAIR[v + js[k]]; k += 1
            out.append((v, k - i)); i = k; continue
        # 자음에서 시작
        k = i
        if c in DBL and i + 2 < n and js[i + 1] == c and isv(i + 2) and (i == 0 or js[i - 1] not in VOWS): cho = DBL[c]; k = i + 2
        elif isv(i + 1): cho = c; k = i + 1
        else: out.append((c, 1)); i += 1; continue
        v = js[k]; k += 1
        while k < n and js[k] in VOWS and (v + js[k]) in VPAIR: v = VPAIR[v + js[k]]; k += 1
        m = k
        while m < n and js[m] not in VOWS: m += 1
        cons = js[k:m]
        if isv(m) and cons: cons = cons[:-1]                       # 모음 앞의 마지막 자음은 다음 음절 첫소리
        jong = ''; used = 0
        if len(cons) >= 2 and cons[:2] in JPAIR: jong = JPAIR[cons[:2]]; used = 2
        elif len(cons) >= 1: jong = cons[0]; used = 1
        if jong and jong not in JONG: jong = ''; used = 0
        out.append((chr(0xAC00 + (CHO.index(cho) * 21 + JUNG.index(v)) * 28 + (JONG.index(jong) if jong else 0)), k + used - i))
        i = k + used
    return out
