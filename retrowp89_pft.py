"""retroWP89: 24핀 프린터 글꼴(*.PFT) 읽기와 글자 만들기 (PDF 출력용)

HWP 1.2의 프린터 글꼴 PFT는 화면 글꼴 SFT와 같은 그릇(헤더 'HWP Font Editor v1.0')에 담겨 있지만
글리프 비트가 열 우선이다: 열마다 (세로 점 수 / 8)바이트, 한 바이트 안에서는 위쪽 점이 높은 비트.
  ASCII.PFT    14 x 24  991자  (ASCII.SFT와 같은 번호)
  SPECIAL2.PFT 14 x 24  760자  (SPECIAL2.SFT와 같은 번호)
  SPECIAL1.PFT 24 x 24  760자  (SPECIAL1.SFT의 앞 760자와 같은 번호. 끝의 두 자리 숫자 95자는 없음)
  JAPAN.PFT    24 x 24  340자  (JAPAN.SFT와 같은 번호)
  HANGUL1.PFT, HANGUL2.PFT  24 x 24  980자: 글꼴 세 벌을 이어 붙인 것 (명조, 고딕, 샘물)
     글꼴마다 (초성 벌 수, 중성 벌 수, 종성 벌 수) = (7,2,3), (7,2,2), (5,2,2)이고 시작은 0, 368, 705
     초성 벌은 31자, 중성 벌은 29자, 종성 벌은 31자씩. HANGUL2는 현대 한글 자모만 채워 놓았다.
  HANJA는 PFT가 없고 HANJA.SFT(16 x 16)를 그대로 쓴다.
벌 고르는 규칙은 SFT의 규칙과 글자 모양(겹침, 간격, 상관)을 견주어 모음별 표로 정했다.
"""
import os
from PIL import Image

HAN_LAYOUT = [(0, 7, 2, 3), (368, 7, 2, 2), (705, 5, 2, 2)]       # (시작, 초성 벌 수, 중성 벌 수, 종성 벌 수)
VN = 'ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'
CHO = 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'
# 모음(VN 순서)별 초성 벌 (받침 없음, 받침 있음), 종성 벌.  중성 벌은 받침 없음 0, 있음 1
INI_TAB = {0: ('000000001333113331130', '444444445666556665564'),
           1: ('000000001333123332130', '444444445666556665564'),
           2: ('000000003444334443340', '444444443444334443344')}
FIN_TAB = {0: '111111112111221112211', 1: '000000001000110001100', 2: '000000001000110001100'}
BRK = {'「': 59, '」': 61, '『': 91, '』': 93}


def load_pft(path):
    """PFT 파일 -> (글리프 바이트열 목록, 가로, 세로)"""
    d = open(path, 'rb').read()
    if not d.startswith(b'HWP Font Editor'): raise ValueError('PFT 글꼴이 아닙니다: ' + path)
    n = int.from_bytes(d[0x1c:0x1e], 'big'); w, h = d[0x1e] + 1, d[0x1f] + 1
    nb = w * h // 8
    return [d[32 + i * nb: 32 + (i + 1) * nb] for i in range(n)], w, h


def to_mask(raw, w, h):
    """열 우선 글리프 -> 'L' 그림 (켜진 점 255)"""
    bpc = h // 8; m = Image.new('L', (w, h)); px = []
    for y in range(h):
        for x in range(w): px.append(255 if (raw[x * bpc + y // 8] >> (7 - y % 8)) & 1 else 0)
    m.putdata(px); return m


class PFT:
    def __init__(self, d, which=1):
        """d: 글꼴 폴더. 쓸 수 없으면 ok = False.  which: HANGUL1 또는 HANGUL2"""
        self.ok = False; self.cache = {}
        def get(name):
            try: return load_pft(os.path.join(d, name))
            except (OSError, ValueError): return None
        self.asc = get('ASCII.PFT'); self.han = get('HANGUL%d.PFT' % which) or get('HANGUL%d.PFT' % (3 - which))
        self.sp1 = get('SPECIAL1.PFT'); self.sp2 = get('SPECIAL2.PFT'); self.jp = get('JAPAN.PFT')
        self.ok = bool(self.asc and self.han and self.asc[1:] == (14, 24) and self.han[1:] == (24, 24) and len(self.han[0]) >= 980)

    # --- 글리프 번호 찾기 (retrowp89_render.Fonts 와 같은 규칙) ---
    @staticmethod
    def ascii_idx(ch, eset=0):
        o = ord(ch)
        if eset == 0 and 0x20 <= o <= 0x7E: return 77 + o
        if 1 <= eset <= 4 and 0x20 <= o <= 0xB2: return 224 + 147 * eset + o
        return 224 + o

    def _han_parts(self, font, ini_set, c, mid_set, v, fin_set, fi):
        base, ni, nm, nf = HAN_LAYOUT[font]; g = self.han[0]; z = bytes(72)
        a = g[base + ini_set * 31 + c]; b = g[base + ni * 31 + mid_set * 29 + v]
        if a == z or b == z: return None
        out = int.from_bytes(a, 'big') | int.from_bytes(b, 'big')
        if fi:
            f = g[base + ni * 31 + nm * 29 + fin_set * 31 + fi - 1]
            if f == z: return None
            out |= int.from_bytes(f, 'big')
        return out.to_bytes(72, 'big')

    def raw(self, ch, fk=0, fe=0):
        """글자 -> (열 우선 바이트열, 가로 점 수) 또는 None (이 글자는 PFT에 없다: SFT로 대신)"""
        o = ord(ch); fk = min(max(fk, 0), 2)
        if o < 0x80:
            if o < 0x20: return None
            return self.asc[0][self.ascii_idx(ch, fe)], 14
        if ch in BRK and self.sp2: return self.sp2[0][BRK[ch]], 14
        if 0xF400 <= o < 0xF400 + 760 and self.sp2: return self.sp2[0][o - 0xF400], 14
        if 0xAC00 <= o <= 0xD7A3:
            s = o - 0xAC00; c, v, f = s // 588, (s // 28) % 21, s % 28
            hasf = 1 if f else 0
            r = self._han_parts(fk, int(INI_TAB[fk][hasf][v]), c, hasf, v, int(FIN_TAB[fk][v]), f)
            return (r, 24) if r else None
        if 0x3131 <= o <= 0x3163 or o in (0x318D, 0x318E):
            base, ni, nm, nf = HAN_LAYOUT[fk]; g = self.han[0]
            if ch in CHO: r = g[base + CHO.index(ch)]
            elif ch == 'ㆍ': r = g[base + ni * 31 + (29 if fk == 0 else 0) + 27]
            elif ch == 'ㆎ': r = g[base + ni * 31 + (29 if fk == 0 else 0) + 28]
            elif ch in VN: r = g[base + ni * 31 + (29 if fk == 0 else 0) + VN.index(ch)]
            else: return None
            return (r, 24) if r != bytes(72) else None
        if 0xFF00 <= o < 0xFF00 + 95 and self.sp1: return self.sp1[0][o - 0xFF00], 24         # 전각 영문·기호
        if 0xF000 + 95 <= o < 0xF000 + 760 and self.sp1: return self.sp1[0][o - 0xF000], 24
        if self.jp and (0x3041 <= o <= 0x3093 or 0x30A1 <= o <= 0x30F6):
            i = 1 + o - 0x3041 if o <= 0x3093 else 84 + o - 0x30A1
            return self.jp[0][(170 if fk else 0) + i], 24
        return None

    def mask(self, ch, fk=0, fe=0):
        """글자 -> ('L' 그림 (가로 14 또는 24 x 세로 24), ) 또는 None"""
        k = (ch, fk, fe)
        if k not in self.cache:
            r = self.raw(ch, fk, fe)
            self.cache[k] = to_mask(r[0], r[1], 24) if r else None
        return self.cache[k]


def find_pft(d, mode='auto'):
    """모드: 'auto'(HANGUL1 우선), '1', '2', 'off'. 쓸 수 없으면 None"""
    mode = str(mode).lower()
    if mode in ('off', 'no', '0', 'false'): return None
    p = PFT(d, 2 if mode == '2' else 1)
    return p if p.ok else None
