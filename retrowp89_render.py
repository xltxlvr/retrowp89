#!/usr/bin/env python3
"""HWP 1.x(도스 한글) 화면 재현 - 1단계: 글꼴 읽기 + SAMPLE.HWP 한 쪽을 640x480 PNG로 그리기.

사용:  python3 retrowp89_render.py --dir <HWP 폴더> [--file SAMPLE.HWP] [--out out.png] [--scale 1]
필요:  Pillow  (pip install pillow)
HWP 폴더에는 HANGUL.SFT, ASCII.SFT, (HANJA.SFT)와 문서 파일이 있어야 합니다.
"""
import argparse, os, time
from PIL import Image
import retrowp89_line as LN
from retrowp89_kbd import EXT_LATIN

# ---------- 글꼴 읽기 (HWP Font Editor v1.0 형식) ----------
def load_sft(path):
    d = open(path, 'rb').read()
    assert d.startswith(b'HWP Font Editor'), 'SFT 글꼴이 아닙니다: ' + path
    n = int.from_bytes(d[0x1c:0x1e], 'big')      # 글자 수
    w, h = d[0x1e] + 1, d[0x1f] + 1              # 가로, 세로 (픽셀)
    bpr = (w + 7) // 8
    glyphs = [int.from_bytes(d[32 + i*bpr*h: 32 + (i+1)*bpr*h], 'big') for i in range(n)]
    return glyphs, w, h

# ---------- 조합형 2바이트 코드 ----------
MID_OLD = [8, 9, 16, 17, 24, 25, 30, 31]
# 옛 자모 -> 유니코드 한글 자모(1100~11FF) 번호.  초성: 글리프 번호 19~30 (모양을 보고 맞춘 것), 중성: 옛 중성 글리프 21~28 (21 ㅛㅑ, 22 ㅛㅒ, 23 ㅛㅣ, 24 ㅠㅕ, 25 ㅠㅖ, 26 ㅠㅣ, 27 ㆍ, 28 ㆎ)
OLD_CHO_U = {19: 0x112B, 20: 0x111E, 21: 0x112D, 22: 0x1120, 23: 0x112F, 24: 0x1132, 25: 0x1121, 26: 0x1140, 27: 0x114C, 28: 0x1127, 29: 0x1136, 30: 0x1159}
OLD_JUNG_U = {21: 0x1184, 22: 0x1185, 23: 0x1188, 24: 0x1191, 25: 0x1192, 26: 0x1194, 27: 0x119E, 28: 0x11A1}
OLD_CHO_C = {u: c for c, u in OLD_CHO_U.items()}
OLD_FIN = {18: 28, 30: 29, 31: 30, 0: 31}      # 옛 종성 코드 -> 종성 번호(글리프 번호 + 1).  ㆆ(번호 30) = 코드 31, ㆁ(번호 31) = 코드 0
OLD_JUNG_V = {u: v for v, u in OLD_JUNG_U.items()}
MID_CODE = [3,4,5,6,7,10,11,12,13,14,15,18,19,20,21,22,23,26,27,28,29]  # 현대 중성 21자
VN = 'ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'
# 초성 벌: 중성 그룹(0~4) (+5 받침 있음)   [Hanterm 10/4/4 규칙을 따름]
GRP = {}
for grp, vs in enumerate(['ㅏㅐㅑㅒㅓㅔㅕㅖㅣ', 'ㅗㅛㅡ', 'ㅜㅠ', 'ㅘㅙㅚㅢ', 'ㅝㅞㅟ']):
    for v in vs: GRP[v] = grp
# 종성 벌: 중성에 따라
FGRP = {}
for grp, vs in enumerate(['ㅏㅑㅘ', 'ㅓㅕㅚㅝㅟㅢㅣ', 'ㅐㅒㅔㅖㅙㅞ', 'ㅗㅛㅜㅠㅡ']):
    for v in vs: FGRP[v] = grp

class Fonts:
    # HANGUL.SFT는 글꼴 세 벌(명조·고딕·샘물 순으로 보임)을 이어 붙인 파일:  (초성 벌 수, 시작, 중성 시작, 종성 시작)
    HAN_FONTS = [(10, 0, 310, 426), (7, 550, 767, 825), (6, 887, 1073, 1131)]
    # 글꼴별 초성 벌 고르기: [받침 없음일 때 모음 묶음(0~4)별 벌, 받침 있을 때 ...]
    INI_MAP = [None,
               ([0, 1, 2, 3, 3], [4, 5, 5, 6, 6]),
               ([0, 1, 1, 2, 2], [3, 4, 4, 5, 5])]

    def __init__(self, d):
        self.han, hw, hh = load_sft(os.path.join(d, 'HANGUL.SFT'))
        self.asc, aw, ah = load_sft(os.path.join(d, 'ASCII.SFT'))
        self.hw, self.hh, self.aw = hw, hh, aw
        self.INI, self.MID, self.FIN = 0, 310, 426      # 첫 글꼴(명조): 초성 10벌x31, 중성 4벌x29, 종성 4벌x31
        try: self.jp = load_sft(os.path.join(d, 'JAPAN.SFT'))[0]      # 일어 글꼴: 두 벌 x 170 (0 = 빈 칸 모양, 1~83 히라가나 ぁ~ん, 84~169 가타카나 ァ~ヶ)
        except (OSError, AssertionError): self.jp = None
        try: self.sp2 = load_sft(os.path.join(d, 'SPECIAL2.SFT'))[0]      # 반각 특수 글자 760개 (8x16): 「 」 『 』 등
        except (OSError, AssertionError): self.sp2 = None
        try: self.sp1 = load_sft(os.path.join(d, 'SPECIAL1.SFT'))[0]      # 전각 특수 글자 855개 (16x16): 전각 영문·기호·원문자·그리스 문자 등
        except (OSError, AssertionError): self.sp1 = None
        self.ascii_base = 224                    # ASCII.SFT 첫 영문 벌 (코드 0x00 = 224)

    def syllable(self, code, font=0):
        """조합형 코드 -> 16x16 비트맵(256비트 정수). 조합 불가면 None.  font: 0 명조, 1 고딕, 2 샘물"""
        i, m, f = (code >> 10) & 31, (code >> 5) & 31, code & 31
        if not (2 <= i <= 31): return None                  # 21~31: 옛 초성 11자 (ㅸ ㅂㄱ ㅅㄱ ㅂㄷ ㅅㄷ ㅅㅂ ㅂㅅ ㅿ ㆁ ㅂㅈ ㅅㅈ)
        if m in MID_CODE: v = MID_CODE.index(m)
        elif m in MID_OLD: v = 21 + MID_OLD.index(m)
        else: return None
        if f == 1: fi = 0
        elif 2 <= f <= 17: fi = f - 1
        elif 19 <= f <= 29: fi = f - 2
        elif f in OLD_FIN: fi = OLD_FIN[f]                   # 옛 종성 (글리프 27~30). 코드 배당은 원본을 몰라 임의로 정한 것: 18, 30, 31, 0
        else: return None
        c = i - 2
        vch = VN[v] if v < 21 else 'ㅛ' if m in (8, 9, 16) else 'ㅠ' if m in (17, 24, 25) else 'ㅣ' if m == 31 else 'ㅡ'      # 옛 중성: ㅛㅑ ㅛㅒ ㅛㅣ는 ㅛ 계열, ㅠㅕ ㅠㅖ ㅠㅣ는 ㅠ 계열, 아래아(ㆍ)는 ㅡ 계열, 아래아+ㅣ(ㆎ)는 ㅣ 계열 (추정)
        hasf = 1 if fi else 0
        g0 = GRP[vch]
        ni, bi, bm, bf = self.HAN_FONTS[font]
        if font == 0:
            s = g0 + 5 * hasf
            ms = 2*hasf + (0 if c in (0, 15) else 1)     # ㄱ,ㅋ은 다른 중성 벌
            fs = FGRP[vch]
        else:
            s = self.INI_MAP[font][hasf][g0]
            ms = hasf
            fs = 1 if FGRP[vch] == 3 else 0
        g = self.han[bi + s*31 + c] | self.han[bm + ms*29 + v]
        if hasf: g |= self.han[bf + fs*31 + fi - 1]
        return g

    def jamo(self, ch, font=0):
        """낱자모(ㄱ, ㅏ 등) 글리프"""
        ni, bi, bm, bf = self.HAN_FONTS[font]
        if ch in 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ': return self.han[bi + 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'.index(ch)]
        o = ord(ch)
        if o in OLD_CHO_C: return self.han[bi + OLD_CHO_C[o]]            # 낱 옛 초성 (U+1100 자모 블록의 글자)
        if o in OLD_JUNG_V: return self.han[bm + (29 if font == 0 else 0) + OLD_JUNG_V[o]]
        if ch == 'ㆍ': return self.han[bm + (29 if font == 0 else 0) + 27]      # 낱 아래아 (옛 중성 30 = 번호 27)
        if ch == 'ㆎ': return self.han[bm + (29 if font == 0 else 0) + 28]      # 낱 아래아+ㅣ (옛 중성 31 = 번호 28)
        if ch in VN: return self.han[bm + (29 if font == 0 else 0) + VN.index(ch)]
        return 0

    BRK = {'「': 59, '」': 61, '『': 91, '』': 93}      # SPECIAL2.SFT 안의 번호 (원본 화면과 픽셀 대조로 확인)
    def special(self, ch):
        return self.sp2[self.BRK[ch]] if self.sp2 is not None else 0
    def kana(self, ch, font=0):
        o = ord(ch)
        if self.jp is None: return 0
        if 0x3041 <= o <= 0x3093: i = 1 + o - 0x3041
        elif 0x30A1 <= o <= 0x30F6: i = 84 + o - 0x30A1
        else: return 0
        return self.jp[(170 if font else 0) + i]       # 명조 = 첫 벌, 그 밖 = 둘째 벌 (둘째 벌의 글꼴 이름은 미확인)
    def ascii(self, ch, eset=0):
        o = ord(ch)
        if eset == 0 and 0x20 <= o <= 0xB2: return self.asc[77 + o]      # 0x7F~0xB2: 영문 확장 글자 (¡ À Ä ... §)          # 영문 명조(굵은 글꼴, 기본): ASCII.SFT 77+코드
        if 1 <= eset <= 4 and 0x20 <= o <= 0xB2: return self.asc[self.ascii_base + 147*eset + o]
        return self.asc[self.ascii_base + o]

# ---------- 문서 읽기 (HWP Document File V1.10: 글자 = 코드 2바이트 + 속성 2바이트) ----------
CHO = 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'
def johab_to_unicode(code):
    i, m, f = (code >> 10) & 31, (code >> 5) & 31, code & 31
    if 2 <= i <= 20 and m in MID_CODE and (f == 1 or 2 <= f <= 17 or 19 <= f <= 29):
        fi = 0 if f == 1 else (f - 1 if f <= 17 else f - 2)
        return chr(0xAC00 + ((i-2)*21 + MID_CODE.index(m))*28 + fi)
    return None

# V1.20 문서의 1바이트 코드 0xB3~0xBD 는 괘선 글자 (┌ ┬ ┐ ├ ┼ ┤ └ ┴ ┘ ─ │ = 괘선 종류 0번)
LINE_CODE = {0xB3: 2, 0xB4: 8, 0xB5: 3, 0xB6: 6, 0xB7: 10, 0xB8: 7, 0xB9: 4, 0xBA: 9, 0xBB: 5, 0xBC: 0, 0xBD: 1}
def v120_char(c):
    """V1.20 글자 코드(2바이트) -> 조합형 코드(int) 또는 문자 (알 수 없는 제어 코드는 None)"""
    if c >= 0x8000: return c
    if 0x20 <= c <= 0x7E: return chr(c)
    if 0x7F <= c <= 0xB2: return EXT_LATIN[c - 0x7F]                      # 영문 확장 글자 (스페인·프랑스·독일 자판 따위)
    if 23 <= c <= 25: return chr(0xF370 + c - 23)                      # 목차·표·그림 표식 (조판 > 특수 문자): 코드 23~25, 글리프도 ASCII.SFT 23~25번
    if c in LINE_CODE: return LN.lchar(0, LINE_CODE[c])
    if 0x100 <= c < 0x100 + 760: return chr(0xF400 + c - 0x100)        # 반각 특수 글자(SPECIAL2): 0x100 + 글리프 번호 (“ ” 등)
    if 0x1B00 <= c < 0x1F00: return chr(0xFA00 + c - 0x1B00)        # 반각 사용자 정의 글자 (USER SFT)
    if 0x2400 <= c < 0x2400 + 855: i = c - 0x2400; return '\u3000' if i == 0 else chr(0xFF00 + i) if i < 95 else chr(0xF000 + i)       # 전각 특수 글자(SPECIAL1) - 추정
    return None

def read_hwp_v120(d):
    """HWP Document File V1.20: 서명 30바이트 + 문서 정보 128바이트(0x61부터 덧붙이는 말, 조합형 2바이트 한글) + 문단들.
    문단 = 머리 + 글자(2바이트씩, 낱글자는 리틀엔디안) + 0D 00. 머리 첫 2바이트(빅엔디안) = 글자 수 + 1, 머리 길이 = 21 + 6 x (글자 모양 구간 수)."""
    rem, i = '', 0x61
    while i < 0x9E and d[i]:
        if d[i] >= 0x80 and i + 1 < 0x9E: u = johab_to_unicode(d[i] << 8 | d[i+1]); rem += u or '?'; i += 2
        else: rem += chr(d[i]); i += 1
    paras, pos, cur = [], 0x9E, (0, 0)
    cp, ci = d[0x20] | d[0x21] << 8, d[0x22]            # 저장해 둔 커서 위치: 문단 번호(0부터), 그 문단 안의 글자 번호(줄 끝 표시 0000 포함)
    while pos + 24 <= len(d):
        n = (d[pos] << 8 | d[pos+1]) - 1               # 글자 수 (끝 표시 제외): 머리 첫 2바이트(빅엔디안) = 글자 수 + 1
        if n < 0: break
        # 머리 = 21바이트 + 글자 모양 구간마다 6바이트 (글자가 없으면 24바이트). 구간 수는 끝 표시 위치가 맞는 것으로 정한다
        hl = 24 if n == 0 else next((21 + 6*r for r in range(1, 40) if d[pos+21+6*r+2*n:pos+21+6*r+2*n+2] == b'\r\x00'), None)
        if hl is None or pos + hl + 2*n + 2 > len(d):
            if all(b == 0 for b in d[pos:]) : break
            raise ValueError('문단 끝 표시를 찾을 수 없습니다 (%#x)' % pos)
        par = RPar()
        for k in range(n):
            if len(paras) == cp and k == ci: cur = (cp, len(par))
            w = d[pos+hl+2*k] | d[pos+hl+2*k+1] << 8
            it = v120_char(w)
            if it is not None: par.append(it)
        if len(paras) == cp and ci >= n: cur = (cp, len(par))
        par.fmt = {'left': d[pos+7] + 1, 'indent': d[pos+5], 'right': d[pos+9] + 1, 'spacing': d[pos+3]}      # 머리의 줄 간격(3번째 바이트), 들여쓰기(5), 왼쪽 여백(7), 오른쪽 여백(9) - 원본 화면과 대조해 정함
        paras.append(par); pos += hl + 2*n + 2
    cur = (min(cur[0], len(paras) - 1), cur[1]) if paras else (0, 0)
    mg = [d[0x25 + 2*k] | d[0x26 + 2*k] << 8 for k in range(5)]      # 여백 주기 다섯 항목(mm): 위쪽 여백, 아래 여백, 머릿말 길이, 꼬릿말 길이, 왼쪽 띄기
    return paras, rem, cur, mg

class RPar(list):
    fmt = None

# ---------- HWP V2.10 (3.0 계열) ----------
# 서명 30 + 문서 정보 128 (0x66부터 덧붙이는 말, 0x20/0x22 마지막 커서) + 문서 요약 1008 + 글꼴 이름 7벌(개수 u16 + 40바이트씩)
# + 스타일(개수 u16 + 238바이트씩) + 문단들. 문단 = 머리 43바이트 + [문단 모양 187바이트 (머리 첫 바이트가 0일 때)] + 줄 정보 14바이트 x 줄 수
# + [글자 모양: 글자마다 플래그 1바이트, 0이면 새 글자 모양 31바이트] + 글자(2바이트씩, 글자 수만큼). 글자 수 0인 43바이트 머리 = 목록의 끝.
# 제어 문자: 탭(9)/선(14)/그림(11)/각주(17)/자동번호(18)/표(10)은 4낱말 틀(코드 u16 u16 코드) 뒤에 덧붙은 덩어리가 있고, 개요(28)는 32낱말이 모두 글자 수에 든다.
V210_EXTRA = {14: 84, 11: 156}                    # 틀 뒤에 붙는 덩어리의 길이 (바이트): 선, 그림 (글자 수에는 들지 않는다)
V210_SKIP = {10: '표', 11: '그림', 14: '선', 17: '각주'}       # 각주는 본문 밑에서 읽어 오고, 중첩된 각주(각주 안의 각주)만 여기 센다
FN_MARK0, FN_NO = 0xF700, '\uF374'                # retroWP89의 각주 표식 글자(번호 128부터)와 각주 번호 글자
class RList(list):
    info = None
    notes = ()                                                 # 각주 본문들: [[RPar, ...], ...] (본문의 각주 표식 글자 U+F700 + 순번과 짝)
def v210_char(c):
    if c >= 0x8000: return c
    if 0x20 <= c <= 0x7E: return chr(c)
    if c == 0x3062: return chr(0xF402)               # 홑따옴표 한 쌍으로 쓰인 글자 - 앞뒤 따옴표(“ ”)로 짐작
    if c == 0x3063: return chr(0xF403)
    if 0x3400 <= c < 0x3400 + 855: i = c - 0x3400; return '\u3000' if i == 0 else chr(0xFF00 + i) if i < 95 else chr(0xF000 + i)       # 전각 특수 글자 - 추정
    return None
def read_hwp_v210(d):
    u16 = lambda p: d[p] | d[p+1] << 8
    rem = d[0x66:0x7E].split(b'\0')[0]
    rem = rem.decode('johab', 'replace')
    pos = 0x9E + 1008
    for _ in range(7): pos += 2 + 40 * u16(pos)               # 글꼴 이름 7벌
    pos += 2 + 238 * u16(pos)                                  # 스타일
    cp, ci = u16(0x20), u16(0x22)
    skipped = {}; stop = [None]; top_out = None; notes = []; depth = [0]
    def lst(p, top=False):
        out = top_out if top else []
        while True:
            H = p
            if H + 43 > len(d): raise IndexError
            fl, nch, nl, cs = d[H], u16(H+1), u16(H+3), d[H+5]
            if nch == 0 and nl == 0: return out, H + 43
            p = H + 43 + (187 if fl == 0 else 0) + 14 * nl
            if cs:
                for _i in range(nch):
                    f = d[p]; p += 1
                    if f == 0: p += 31
            par = RPar(); marks = []; i = 0; late = []; shown = len(out) == cp and top
            while i < nch:
                marks.append(len(par)); w = u16(p); p += 2; i += 1
                if w == 13 or w == 0: continue
                if w < 32:
                    if w in (9, 10, 11, 14, 17, 18):
                        if w == 18: par.extend(FN_NO if depth[0] else str(u16(p + 2)))      # 자동 번호: 각주 안이면 각주 번호 글자, 아니면(표 번호 등) 틀의 둘째 값이 번호
                        for _k in range(3): p += 2; i += 1; marks.append(len(par))
                        if w == 9: par.append('\t')
                        if w in V210_SKIP and w != 17: skipped[w] = skipped.get(w, 0) + 1
                        if w in V210_EXTRA: p += V210_EXTRA[w]
                        if w == 11: _s, p = lst(p); late.extend(_s)                         # 그림: 덩어리 156바이트 뒤에 캡션 문단 목록 (끝 표시 43바이트)
                        if w == 10:
                            n = u16(p + 80); p += 84 + 27 * n
                            for _c in range(n): _s, p = lst(p)
                            _s, p = lst(p); late.extend(_s)               # 표 캡션 문단 목록 (칸 목록 다음)
                        if w == 17:
                            p += 14; depth[0] += 1; _s, p = lst(p); depth[0] -= 1
                            if depth[0] == 0 and len(notes) < 256: notes.append(_s); par.append(chr(FN_MARK0 + len(notes) - 1))      # 각주: 본문에 표식을 남기고 내용은 따로 모은다
                            else: skipped[w] = skipped.get(w, 0) + 1
                    elif w == 28:
                        for _k in range(31): p += 2; i += 1; marks.append(len(par))
                    else: raise ValueError('알 수 없는 제어 문자 %d (%#x)' % (w, p - 2))
                    continue
                it = v210_char(w)
                if it is not None: par.append(it)
            if top and len(out) == cp: par.cur = marks[ci] if ci < len(marks) else len(par)
            out.append(par); out.extend(late)                          # 그림·표의 캡션 문단은 그 문단 바로 뒤에 둔다
    paras = RList(); cur = (0, 0); top_out = paras
    try:
        lst(pos, True)
    except (IndexError, ValueError) as e:
        stop[0] = str(e) or '파일이 중간에 끝납니다'
    # 2.1은 문서를 맨 앞에서 연다 (문서 정보의 0x20/0x22는 V1.20과 달리 커서 위치가 아니다) - 커서는 되살리지 않는다
    paras.info = {'skipped': {V210_SKIP[k]: v for k, v in skipped.items()}, 'stop': stop[0]}; paras.notes = notes
    return paras, rem, cur, None

def read_hwp(path): return read_hwp_ex(path)[0]
def read_hwp_ex(path):
    d = open(path, 'rb').read()
    assert d.startswith(b'HWP Document File'), 'HWP 1.x 문서가 아닙니다'
    if d[:24].rstrip() == b'HWP Document File V1.20': return read_hwp_v120(d)
    if d[:24].rstrip() in (b'HWP Document File V2.10', b'HWP Document File V3.00'): return read_hwp_v210(d)
    return read_hwp_v110(d), '', (0, 0), None
def read_hwp_v110(d):
    # 본문 시작 위치: 4바이트 단위로 읽어 한글이 자연스럽게 이어지는 첫 위치를 찾는다
    start = None
    for p in range(0x80, 0x200, 2):
        ok = 0
        for k in range(8):
            c = int.from_bytes(d[p+4*k:p+4*k+2], 'little')
            if c >= 0x8000 and johab_to_unicode(c): ok += 1
            elif c in (0x20, 0x27, 0x2e, 0x2c): ok += 1
        if ok >= 7: start = p; break
    paras, cur, pos, n = [], [], start, 0
    while pos + 4 <= len(d) and n < 6000:
        c = int.from_bytes(d[pos:pos+2], 'little'); pos += 4; n += 1
        if c == 0x0d:
            paras.append(cur); cur = []; pos += 20      # 문단 머리 20바이트
        elif c >= 0x8000: cur.append(c)
        elif c >= 0x20:   cur.append(chr(c))
        # 그 밖의 제어 코드는 무시
    if cur: paras.append(cur)
    return paras

# ---------- 화면 ----------
BG, FG = (0, 85, 167), (255, 255, 255)        # DOSBox-X 캡처에서 잰 값
W, H = 640, 480

class Screen:
    def __init__(self, fonts):
        self.f = fonts
        self.im = Image.new('RGB', (W, H), BG)
        self.px = self.im.load()
    def blit(self, x, y, bits, w, h, inv=False):
        fg, bg = (BG, FG) if inv else (FG, BG)
        for r in range(h):
            for c in range(w):
                on = (bits >> (w*h - 1 - (r*w + c))) & 1
                if x+c < W and y+r < H: self.px[x+c, y+r] = fg if on else bg
    def text(self, x, y, items, inv=False):
        """items: 문자열 또는 조합형 코드(int)의 목록. 반환: 끝 x"""
        for it in items:
            if isinstance(it, int):
                g = self.f.syllable(it)
                if g is None: g = 0
                self.blit(x, y, g, 16, 16, inv); x += 16
            elif ord(it) < 0x80:
                self.blit(x, y, self.f.ascii(it), 8, 16, inv); x += 8
            else:
                self.blit(x, y, 0, 16, 16, inv); x += 16
        return x

def u2items(s):
    """유니코드 한글 문자열 -> 조합형 코드 목록(메뉴용)"""
    out = []
    for ch in s:
        o = ord(ch)
        if 0xAC00 <= o <= 0xD7A3:
            o -= 0xAC00; f = o % 28; m = (o // 28) % 21; i = o // 588
            fc = 1 if f == 0 else (f + 1 if f <= 16 else f + 2)
            out.append(0x8000 | ((i+2) << 10) | (MID_CODE[m] << 5) | fc)
        else: out.append(ch)
    return out

def wrap(par, cols=78):
    lines, cur, w, last_sp = [], [], 0, -1
    for it in par:
        iw = 2 if isinstance(it, int) else 1
        if w + iw > cols:
            if last_sp > 0:
                lines.append(cur[:last_sp]); cur = cur[last_sp+1:]; w = sum(2 if isinstance(t, int) else 1 for t in cur)
            else:
                lines.append(cur); cur = []; w = 0
            last_sp = -1
        if it == ' ': last_sp = len(cur)
        cur.append(it); w += iw
    lines.append(cur)
    return lines

def render(fonts, paras, path_shown, title_row_menu=True):
    s = Screen(fonts)
    # 메뉴줄 (첫 항목 반전)
    s.text(0, 0, u2items('한'), inv=True)
    s.text(24, 0, u2items('서류철  편집  입력  찾기  조판  출력  화면  특수기능  선택사항'))
    # 본문: 줄 간격 32px
    y = 32
    for par in paras:
        for ln in wrap(par):
            if y > H - 48: break
            s.text(0, y, ln); y += 32
        if y > H - 48: break
    # 상태줄
    now = time.strftime('%H:%M:%S')
    sx = s.text(0, H-16, u2items('영문 미국'))
    s.text(160, H-16, u2items('1  1장  1열  삽입'))
    s.text(300, H-16, list(path_shown))
    s.text(W - 8*len(now) - 8, H-16, list(now))
    return s.im

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--dir', required=True); ap.add_argument('--file', default='SAMPLE.HWP')
    ap.add_argument('--out', default='hwp1_sample.png'); ap.add_argument('--scale', type=int, default=1)
    a = ap.parse_args()
    fonts = Fonts(a.dir)
    paras = read_hwp(os.path.join(a.dir, a.file))
    im = render(fonts, paras, 'C:\\HWP\\' + a.file.upper())
    if a.scale > 1: im = im.resize((W*a.scale, H*a.scale), Image.NEAREST)
    im.save(a.out); print('saved', a.out, im.size)
