#!/usr/bin/env python3
"""retroWP89 1.0 - HWP 1.x(도스 한글) 복각 - 편집 창 (PySide6)   [화면·메뉴·대화상자는 DOSBox-X 캡처에서 잰 값을 따름]

사용:  python3 retrowp89.py [--res <자원 폴더>] [--dir <문서 폴더>] [--file 문서] [--scale 2] [--picture gray|dither]
       (같은 옵션을 retrowp89.cfg 에 `scale = 1` 처럼 적어 둘 수도 있다. 명령줄이 우선)
필요:  pip install pillow PySide6     (retrowp89_render.py가 같은 폴더에 있어야 함)
자원 폴더: --res를 주지 않으면 retrowp89.py가 있는 폴더의 hwpres/ 를 쓴다.
  HANGUL.SFT, ASCII.SFT가 필요하고, JAPAN.SFT·SPECIAL1.SFT·SPECIAL2.SFT·HANJA.SFT가 있으면 일어·특수 문자·한자도 쓴다. direct.ttf(직결 글꼴)가 있으면 직결 한글을 그것으로 그린다. (도움말(F1)은 프로그램에 들어 있다: retrowp89_help.py)
  한자 변환(F9)은 'hanja_ko.txt'(한 줄에 "읽기 한자한자한자...")가 자원 폴더에 있어야 동작한다.
문서의 불러오기·저장·PDF 출력은 --dir로 준 문서 폴더를 기준으로 한다 (주지 않으면 프로그램을 실행한 폴더, 처음에 연 문서가 있으면 그 문서의 폴더).

키 (HWP.HLP의 키 표를 따름)
  Ctrl-F10 테트리스, F10 주메뉴, F1 도움말, F2 또는 Shift-Space 한/영, Ins 삽입/수정, F3 블록 시작(다시 누르면 해제)
  이동: 방향키, Home/End, PgUp/PgDn, Ctrl-방향키(단어), Ctrl-Home/End(화면), Ctrl-PgUp/PgDn(문서)
  지우기: BS(자모), Del, Ctrl-T(단어), Ctrl-Y(줄), Alt-Y(줄 끝까지), Ctrl-Z(지운 내용 복구)
  블록: Ctrl-X 오려두기, Ctrl-C 복사, Ctrl-V 붙이기, Ctrl-E 지우기
  Alt-L 글자 모양, Alt-T 문단 모양, F9 한자, Alt-O 불러오기, Alt-S 저장하기, Alt-N 새 글, Alt-P 인쇄 (출력 방향이 '화면'이면 미리보기), Alt-F2 문자
  상용구(새로 만든 기능, 10칸): Ctrl-F3 블록을 상용구로 등록, Alt-I 상용구 실행(목록에서 고름, 숫자 키로 바로)
  Alt-F5/F6 왼쪽 끝 -/+, Alt-F7/F8 오른 끝 -/+, Ctrl-F5/F6 내어쓰기/들여쓰기
  Ctrl-Q F 찾기, Ctrl-Q A 바꾸기
  화면 나누기: Ctrl-W V 수직, Ctrl-W H 수평, Alt-W 다른 화면, Ctrl-W C 닫기, Ctrl-W X 모양 바꾸기, Ctrl-W S 크기 조절, Ctrl-W Z 확대
  머릿말·꼬릿말: Ctrl-N H / Ctrl-N F (조판 메뉴). 커서 자리에 표식(머리·꼬리, 1칸)이 들어가고, 쪽마다 그 쪽까지 나온 같은 종류 표식 중 마지막(면이 맞는 것)이 쓰인다.
    표식 위에서 같은 메뉴를 다시 고르면 그 글을 고치고, 편집창 안에서 다시 고르면 끝난다. 편집창 안의 Ctrl-N S 로 '페이지 번호' 표식.
  각주: Ctrl-N N. 커서 자리에 '주)' 표식(1칸, 표식 보이기와 상관없이 늘 보임)이 들어가고, 표식 위에서 다시 고르면 그 글을 고친다. 편집창 안의 Ctrl-N S > '각주 번호'는 ?로 보이며
    인쇄할 때 인쇄 > 번호 매김 > 각주의 시작 번호부터 일련번호로 바뀐다 ('각주 번호'를 쓴 각주만 번호를 올리고, 안 쓴 각주는 본문 표식을 별표로 찍는다). 각주는 그 줄이 있는 쪽 아래에 붙고, 모자라면 첫 줄만 두고 나머지는 다음 쪽 아래로 이어진다. 인쇄 미리보기: PgUp/PgDn 쪽 넘김
  마우스: 메뉴·대화상자 누르기, 끌어서 블록 잡기, 바퀴·오른쪽 막대로 스크롤, 눈금자의 [ ] { 끌기·탭 누르기, 나눈 화면은 창을 눌러 옮기고 경계를 끌어 크기 조절
  (macOS에서는 Option이 Alt, Cmd/Ctrl이 둘 다 Ctrl로 인식됨)
"""
import sys, os, time, argparse, datetime, calendar, json
from PIL import Image, ImageChops
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QImage, QPainter
from PySide6.QtWidgets import QApplication, QWidget, QFileDialog
from PySide6.QtGui import QIcon
import retrowp89_render as R
import retrowp89_zen as Z
import retrowp89_line as LN
import retrowp89_pft as PFTF
import retrowp89_dj as DJF
import retrowp89_oes as OESM
import retrowp89_kbd as K
EXT_U2C = {c: 127 + i for i, c in enumerate(K.EXT_LATIN)}     # 영문 확장 글자 -> 글자 코드 (반각, ASCII.SFT 글리프)
def islat(ch): return ord(ch) < 0x80 or ch in EXT_U2C           # 영문 낱말을 이루는 글자

W, H, BG, FG = R.W, R.H, R.BG, R.FG
TOP_Y = 18         # 본문 첫 줄 (눈금자 아래). 스크롤되면 줄이 16의 배수 위치에 놓인다(맨 윗줄은 눈금자에 2픽셀 가려짐)
SCROLLED_Y = 16
STATUS_Y = 464     # 상태줄
FULL_G = dict(x0=0, wc=80, ry=0, ty=TOP_Y, by=STATUS_Y, part=False)      # 창 하나가 화면 전체를 쓸 때의 자리 (x0: 왼쪽 점, wc: 칸 수, ry: 눈금자 맨 윗줄, ty: 본문 첫 줄, by: 본문이 끝나는 줄)
WSTATE = ('paras', 'cur', 'want', 'top', 'path', 'anchor', 'comp', 'cur_attr', 'cur_font', 'last_op', 'last_del', 'remarks', 'paper', 'margin', 'custom', 'tabs', 'page_no', 'hs', 'clean_sig', 'md_ok', 'lines', 'xtra', 'hf', 'picinfo')      # 창마다 따로 가지는 문서 상태
WPOS_V, WPOS_H = 40, 231          # 처음 나눌 때 경계: 수직은 40칸 뒤, 수평은 231행 (원본 화면)
RSZ_HELP = ('<-', 2, 3, '->', ' 크기조절  <Enter> 선택  <ESC> 취소')
VIS = 27           # PgUp/PgDn 한 번에 움직이는 줄 수
DEF_FMT = {'left': 1, 'right': 70, 'indent': 0, 'spacing': 0, 'align': '혼합'}
def ind_of(f):
    """들여쓰기(+) / 내어쓰기(-) 양. 첫 줄은 화면 왼쪽 끝보다 더 나갈 수 없으므로 왼쪽 끝 값으로 제한한다"""
    return max(1 - f['left'], f['indent'])

RULER_HEX = [
    'ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff',
    '0000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000',
    '0000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000',
    '7e000000000000007e000000000000007e000000000000007e000000000000007e000000000000007e000000000000007e000000000000007e000000000000007e000000000000007e00000000000000',
    '3c000000000000003c000000000000003c000000000000003c000000000000003c000000000000003c000000000000003c000000000000003c000000000000003c000000000000003c00000000000000',
    '1800000000000000180000000000000018000000000000001800000000000000180000000000000018000000000000001800000000000000180000000000000018000000000000001800000000000000',
    '0000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000',
    '0000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000',
    '780000000000000000000000000000000000000000000000000000007e0000000000000000000000000000000000000000000000000000183c0000000000000000000000007800000000000000000000',
    '6000000000100000000001000000000020000000000200000000004060000000040000000000400000000008000000000080000000001038660000010000000000200000001802000000000020000000',
    '600000000010000000000100000000002000000000020000000000407c000000040000000000400000000008000000000080000000001018660000010000000000200000001802000000000020000000',
    '6000000000100000000001000000000020000000000200000000004066000000040000000000400000000008000000000080000000001018660000010000000000200000001802000000000020000000',
    '6000000000100000000001000000000020000000000200000000004006000000040000000000400000000008000000000080000000001018660000010000000000200000001802000000000020000000',
    '6000000000100000000001000000000020000000000200000000004066000000040000000000400000000008000000000080000000001018660000010000000000200000001802000000000020000000',
    '788040202010080404020101008040202010080804020101008040403c10080804020201008040402010100804020201008080402010103c3c0402010080804020201008047802010080804020201008',
    '0080402020100804040201010080402020100808040201010080404020100808040202010080404020101008040202010080804020101008040402010080804020201008040002010080804020201008',
    '0080402020100804040201010080402020100808040201010080404020100808040202010080404020101008040202010080804020101008040402010080804020201008040002010080804020201008',
    'ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff',
]

# 글자 속성 비트
A_OUT, A_SHADOW, A_SHADE, A_INV, A_UL, A_BOLD, A_TALL, A_WIDE = 1, 2, 4, 8, 16, 32, 64, 128

# 메뉴: 제목 상자 [x0,x1], 드롭다운 오른쪽 경계 x1  (DOSBox-X 캡처에서 측정)
TITLE_BOX = [(8,31),(32,95),(96,143),(144,191),(192,239),(240,287),(288,335),(336,383),(384,463),(464,543)]
DROP_X1 = [117,157,253,269,301,373,413,469,477,581]
SEP = None
# (이름, 단축키, 동작, 사용 가능: 1=항상, 0=없음, 'B'=블록이 있을 때)
MENUS = [
    ('한', [('@HONG글 이란','','about',1), ('도움말','F1','help',1), ('자판배열','@F1','kbd',1), ('달력','','cal',1),
            ('계산기','','calc',1), ('전화번호부','','phone',1), ('TETRIS','^F0','tetris',1)]),
    ('서류철', [('새  글','@N','new',1), ('불러오기','@O','open',1), ('저장하기','@S','save',1), ('새이름으로','','saveas',1),
              ('경로바꾸기','','nyi',0), ('도스명령어','@F0','nyi',0), ('끝','@X','quit',1)]),
    ('편집', [('원상복구','^Z','undo',1), ('오려두기','^X','cut','B'), ('복사','^C','copy','B'), ('붙이기','^V','paste',1),
            ('지우기','^E','delblock','B'), ('블록 읽기','^KR','bread',1), ('블록 쓰기','^KW','bwrite','B'), SEP,
            ('전체 선택','^A','selall',1), ('문단모양 복사','^K1','pfcopy',1), ('문단모양 적용','^K2','pfapply','F'), ('글자모양 복사','^K3','cfcopy',1), ('글자모양 적용','^K4','cfapply','G')]),      # 아래 다섯은 원본에 없는 기능
    ('입력', [('문자','@F2','chars',1), ('글자모양','@L','font',1), ('문단모양','@T','para',1), ('선그리기','@D','draw',1),
            ('상용구등록','^F3','phr_reg','B'), ('상용구실행','@I','phr_run',1), SEP, ('매크로정의','@B','nyi',0), ('여러번실행','@Z','nyi',0)]),
    ('찾기', [('찾기','^QF','find',1), ('바꾸기','^QA','repl',1), ('행으로','^G','goline',1), ('페이지','@G','gopage',1),
            ('조판문자','^QG','gomark','M')]),
    ('조판', [('머릿말','^NH','hdr',1), ('꼬릿말','^NF','ftr',1), ('각주','^NN','fn',1), ('특수 문자','^NS','special',1), SEP,
            ('페이지정돈','^NP','repag',1), ('페이지나누기','^J','pgbrk',1)]),
    ('출력', [('인쇄','@P','print',1), ('프린터 설정','^P','nyi',0)]),
    ('화면', [('수직 나누기','^WV','wv','N'), ('수평 나누기','^WH','wh','N'), ('화면 닫기','^WC','wc','Y'), ('다른 화면','@W','wo','Y'),
            ('모양 바꾸기','^WX','wx','V'), ('크기 조절','^WS','ws','V'), ('화면 확대','^WZ','wz','Y')]),
    ('특수기능', [('목차만들기','','toc',1), ('그림넣기','','pic',1), ('그림설명','','pcap',1), ('메일 머지','','mail',1), ('소  트','','sort',1)]),
    ('선택사항', [('표식 보이기','','marks',1), ('눈금 감추기','','ruler',1), ('저장 간격   0','','nyi',1), ('탭설정','','tabs',1),
              ('배경색','','bg',1), ('시  계','','clock',1)]),
]
FONT_ITEMS = [('외곽선','O',A_OUT),('그림자','S',A_SHADOW),('음  영','A',A_SHADE),('역  상','R',A_INV),('밑  줄','U',A_UL),
              ('진하게','B',A_BOLD),('세로확대','V',A_TALL),('가로확대','H',A_WIDE),('한글  :','K',0),('영문  :','E',0),
              ('일어  :','J',0),('보통모양','N',-1),('- 완료 -','D',-2)]
FIND_ITEM = ('- 찾기 -', 'F', -3)
def font_items(d):
    """글자 모양 상자의 항목: 블록이 있을 때(새 글자 모양)에는 '- 찾기 -'가 하나 더 붙는다"""
    return FONT_ITEMS + ([FIND_ITEM] if d.get('blk') and not d.get('find') else [])
PARA_ITEMS = [('왼쪽  끝','L','left',(1,79),'왼쪽 끝은? (1 - 79)'), ('오른  끝','R','right',(2,80),'오른 끝은? (2 - 80)'),
              ('들여쓰기','I','indent',(-78,64),'들여/내어쓰기의 양은? (-78 - 64)'),
              ('줄  간격','S','spacing',(-14,32),'줄 사이의 간격은? (-14 - 32)'), ('정렬방식','A','align',None,None), ('- 완료 -','D','done',None,None)]
ALIGN_POP = [('보통','N'),('왼쪽','L'),('오른쪽','R'),('가운데','C'),('영문','B'),('한글','K'),('혼합','M')]
FONT_POP = {'K': [('', 'X'), ('명조', 'M'), ('고딕', 'G'), ('샘물', 'S')],
            'E': [('', 'X'), ('명조', 'M'), ('고딕', 'G'), ('윗첨자', 'P'), ('아래첨자', 'B'), ('이탤릭', 'I'), ('필기체', 'S')],
            'J': [('', 'X'), ('명조', 'M'), ('고딕', 'G')]}
CAL_Y = {'title': 96, 'week': 121, 'day': 146}
CALC_Y = {'title': 69, 'expr': 100, 'res': 120, 'keys': 152}
PHONE_MSG = ['전화번호부의 내용을 고치려면', 'HWP.DIR을 읽어서 고치고', "'서류철'의 '새이름으로' 명령을 이용해서", '상용 조합형으로 저장하십시오.']
PHONE_BOOK = [('러브리 (종로)', '(02) 272-1337'), ('러브리 (종로:팩스)', '(02) 271-3661')]
def calc_eval(s):
    """+ - * / ( ) 와 소수만 계산"""
    import ast, operator
    ops = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}
    def ev(n):
        if isinstance(n, ast.Expression): return ev(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and not isinstance(n.value, bool): return n.value
        if isinstance(n, ast.BinOp) and type(n.op) in ops: return ops[type(n.op)](ev(n.left), ev(n.right))
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.USub, ast.UAdd)): return -ev(n.operand) if isinstance(n.op, ast.USub) else ev(n.operand)
        raise ValueError
    try: v = ev(ast.parse(s.strip(), mode='eval'))
    except (ValueError, SyntaxError, ZeroDivisionError, OverflowError): return '계산 오류'
    if isinstance(v, float) and v == int(v) and abs(v) < 1e15: v = int(v)
    return str(v) if isinstance(v, int) else ('%.10g' % v)
JA_POP = [('Hiragana', ''), ('Katakana', '')]      # 원본에는 한글 자판으로 쓰는 '일어 히라가나/카타카나'도 있으나 생략
CHARS_ITEMS = ['한글', '영문', '일어', '전각문자', '반각문자']
HKB = ['2벌식', '3벌식', '고어', '3벌식 #2', '로마자', '직결', '최현배풀어쓰기']          # [문자]-[한글]에 있는 자판 (원본 화면). 쓸 수 있는 것만 진하게 (나머지는 흐리게)
HKB_ON = (0, 1, 2, 5)        # 6(최현배풀어쓰기)은 글꼴(CMUOSerif*.otf)이 자원 폴더에 있을 때만 켠다
#                                             # 고어는 자판배열 화면만 볼 수 있고 글자는 아직 칠 수 없다
EKB = ['미국', '드보락', '프랑스', '독일', '영국', '덴마크', '스웨덴', '이탈리아', '스페인', '노르웨이', '덴마크2', '스페인2', '라틴']
EKB_ON = (0, 1, 2, 3, 8)
HKB_POP = [('한글 ' + n, '') for n in HKB]
GJ_MODES = ['390', '2to3']                                      # 직결 자판의 하위 메뉴: 390 = 직결 글쇠를 그대로 침, 2to3 = 2벌식으로 치면 3벌식 글쇠열로 바꿔서 입력
EKB_POP = [('영문 ' + n, '') for n in EKB]
EN_TABS = {1: K.DV_TAB, 2: K.FR_TAB, 3: K.DE_TAB, 8: K.ES_TAB}      # 영문 자판 번호 -> 글쇠 표
MMENU_ITEMS = ['데이터 화일 만들기', '메일 머지 하기']
TOC_ITEMS = [('목   차', 248), ('표  목차', 248), ('그림 목차', 240)]      # (글자, x) 원본 화면 대조
ZEN_POP = [('전각 ' + n, '') for n in Z.ZEN_NAMES]
HALF_POP = [('반각 ' + n, '') for n in Z.HALF_NAMES]
ALL_TAB = {**{'전각 ' + k: v for k, v in Z.ZEN_TAB.items()}, **{'반각 ' + k: v for k, v in Z.HALF_TAB.items()}}
KBD_TAB = {**ALL_TAB, '영문 미국': Z.US_TAB, '한글 2벌식': Z.KO_TAB, '한글 3벌식': K.S3_TAB, '한글 직결 390': K.GJ_TAB, '한글 직결 2to3': Z.KO_TAB, '한글 최현배풀어쓰기': Z.KO_TAB, '한글 고어': K.GO_TAB, '영문 드보락': K.DV_TAB, '영문 프랑스': K.FR_TAB, '영문 독일': K.DE_TAB, '영문 스페인': K.ES_TAB}      # [자판배열] 화면에 그릴 수 있는 자판      # 자판 이름 -> 글쇠별 (Shift, 보통)
def _dj_rev():
    sh = dict(zip("`1234567890-=\\[];',./", '~!@#$%^&*()_+|{}:"<>?'))
    rev = {}
    for k, (a, b) in K._GJ.items():
        ks = k.upper() if k.isalpha() else sh.get(k, k)
        for spec, kc in ((b, k), (a, ks)):
            if isinstance(spec, str) and len(spec) == 3 and spec[1] == ':': rev.setdefault(spec, kc)
    rev['v:ㅜ'] = 'b'; rev['v:ㅗ'] = 'v'            # 홀로 쓰는 ㅗ ㅜ
    rev['w:ㅜ'] = '9'; rev['w:ㅗ'] = '/'            # 이중모음 결합용 ㅗ ㅜ (과 = k / f)
    return rev
DJ_REV = _dj_rev()
DJ_VV = {'ㅘ': 'ㅗㅏ', 'ㅙ': 'ㅗㅐ', 'ㅚ': 'ㅗㅣ', 'ㅝ': 'ㅜㅓ', 'ㅞ': 'ㅜㅔ', 'ㅟ': 'ㅜㅣ'}      # 3벌식에서는 두 모음 글쇠를 이어 치는 것
def dj_text(ch):
    """직결 글자(한글) 하나를 직결 글쇠열(ASCII)로. 쌍자음 초성은 같은 글쇠 두 번"""
    c = str(ch)
    if len(c) != 1: return c
    o = ord(c)
    if 0xAC00 <= o <= 0xD7A3:
        o -= 0xAC00; cho, jung, jong = CHO_L[o // 588], JUNG_L[o % 588 // 28], JONG_L[o % 28] if o % 28 else None
    elif 0x3131 <= o <= 0x3163:
        cho = jung = jong = None
        if c in JUNG_L: jung = c
        else: cho = c
    else: return c
    out = ''
    if cho:
        b = K.DOUBLE_C.get(cho); k = DJ_REV.get('c:' + (b or cho))
        if k is None and not b: k = DJ_REV.get('j:' + cho)           # 초성 글쇠가 없는 낱자(ㄳ 등)는 받침 글쇠
        if k is None: return c
        out += k * (2 if b else 1)
    if jung:
        vv = DJ_VV.get(jung, jung)
        for n, v in enumerate(vv):
            k = DJ_REV.get(('w:' if len(vv) > 1 and n == 0 else 'v:') + v)
            if k is None: return c
            out += k
    if jong:
        k = DJ_REV.get('j:' + jong)
        if k is None: return c
        out += k
    return out
def oes_pre(par):
    """풀어쓰기로 친 낱자 이어짐을 한글 음절로 합친 문단 (내보내기용). 글자 모양은 첫 낱자를 따른다"""
    if not any(fo(c) & OES for c in par): return par
    out = []; i = 0; n = len(par)
    while i < n:
        if not fo(par[i]) & OES: out.append(par[i]); i += 1; continue
        j = i
        while j < n and fo(par[j]) & OES: j += 1
        k = i
        for t, cnt in OESM.compose(''.join(str(c) for c in par[i:j])):
            out.append(ac(t, at(par[k]), fo(par[k]) & ~MODEF)); k += cnt
        i = j
    return out
def ctext(ch): return dj_text(ch) if fo(ch) & DJ else str(ch)
SHIFT_OF = dict(zip('~!@#$%^&*()_+{}|:"<>?', '`1234567890-=[]\\;\'' + ',./'))
PRINT_ITEMS = ['인쇄 시작', '인쇄 매수', '인쇄 범위', '번호 매김', '여백 주기', '용지 설정', '연결 인쇄', '인쇄 옵션', '출력 방향']
OUT_POP = [('화면', ''), ('PDF 파일', '')]
PAPERS = {'프린트 80': (241.3, 279.4), '프린트132': (377.8, 279.4), 'A4': (210, 297), 'A5': (148, 210), 'B5': (182, 257), 'Letter': (215.9, 279.4), 'Legal': (215.9, 355.6), '사용자 정의': (203, 297)}      # mm (프린트 80/132는 연속 용지 크기를 짐작한 값)
PAPER_MENU = ['프린트 80', '프린트132', 'A4', 'B5', 'Letter', 'Legal', '사용자 정의']          # [용지 종류] 목록 (원본 화면 순서)
PAPER_DISP = {'A4': 'A4 용지', 'B5': 'B5 용지', 'A5': 'A5 용지'}
PAPER_LEAD = {'A4': ' ', 'B5': ' ', 'Letter': ' ', 'Legal': ' '}                              # 목록에서 앞에 공백이 한 칸 붙는 항목
CUSTOM_MM = [203, 297]                                                                    # 사용자 정의 용지 폭, 길이 (mm) 기본값
DPI = 300
MARGIN_KEYS = ['위쪽 여백', '아래 여백', '머릿말 길이', '꼬릿말 길이', '왼쪽 띄기']                    # 원본 '여백 주기' 상자의 다섯 항목 (mm로 해석)
MARGIN_LAB = ['위쪽   여백', '아래   여백', '머릿말 길이', '꼬릿말 길이', '왼쪽   띄기']
DEF_PAPER, DEF_MARGIN = 'A4', dict(zip(MARGIN_KEYS, (5, 15, 15, 15, 0)))
SIDE_MM = 15                                                                              # PDF 좌우 기본 여백 (왼쪽 띄기는 여기에 더함)
RANGE_POP = [('문서 전체', ''), ('일부분', ''), ('현재 면', '')]
NUM_LAB = [('페이지', ''), ('각  주', '')]
LINK_LAB = [('다음 화일', ''), ('번호 연결', ''), ('각주 연결', '')]
PAPER_LAB = [('용지 종류', ''), ('용지 공급', '')]
OPT_LAB = [('자간', ''), ('줄간 확대', ''), ('인쇄 방향', ''), ('자형 대치', '')]
SUPPLY = ['연 속', '낱 장']; PDIR = ['가로', '세로']
DEF_POPT = {'copies': 1, 'range': 0, 'from': 1, 'to': 1, 'pageno': 1, 'noteno': 1, 'supply': 0, 'link_no': True, 'link_note': False, 'gap': 1, 'lead': 1, 'dir': 0, 'hg': 1}
# 대화상자: (상자 x0,y0,x1,y1, 제목, 제목y, 구분선y)
DLG = {
    'font':   ((232,19,397,247), '글자 모양',  20, 36),
    'para':   ((216,51,389,167), '문단 모양',  52, 68),
    'chars':  ((272,49,357,149), '문자',     50, 66),
    'print':  ((232,49,405,213), '인 쇄',    50, 66),
    'hanja':  ((272,61,397,210), '한자사전',   62, 78),
    'cal':    ((200,84,437,247), '', 0, 0),
    'calc':   ((176,62,461,170), '', 0, 0),
    'phone':  ((128,51,501,248), '', 0, 0),
    'find':   ((80,50,501,85),   '찾는 문자열', 52, 68),
    'repl':   ((80,50,501,85),   '바꿀 문자열', 52, 68),
    'tocm':   ((232,49,325,117), '목차만들기', 50, 66),
    'special': ((232,49,341,117), '특수 문자', 50, 66),
    'hf_sel': ((232,49,317,117), '머릿말', 50, 66),         # 조판 > 머릿말/꼬릿말: 어느 쪽에 넣을지 고르는 상자 (원본 화면과 대조)
    'hf_spec': ((232,49,341,101), '특수 문자', 50, 66),        # 머릿말·꼬릿말 편집창 안의 조판 > 특수 문자
    'phr_reg': ((200,49,441,229), '상용구 등록', 50, 66),      # 원본에 없는 기능이라 상자 모양은 다른 목록 상자를 본떠 새로 만든 것 (10칸)
    'phr_run': ((200,49,441,229), '상용구 실행', 50, 66),
    'line':   ((280,49,365,181), '괘선 종류', 50, 66),
    'goline': ((80,50,501,85),   '이동할 행 번호는?', 52, 68),
    'gopage': ((80,50,501,85),   '이동할 페이지 번호는?', 52, 68),
    'toc':    ((80,50,501,85),   '목차를 저장할 화일의 이름은?', 52, 68),
    'mmenu':  ((200,49,357,101), '메일 머지', 50, 66),         # 특수기능 > 메일 머지: 원본 화면을 못 봐서 상자 모양은 다른 목록 상자를 본뜬 것
    'mdata':  ((80,50,501,85),   '데이터 화일 이름은?', 52, 68),
    'mrun':   ((80,50,501,85),   '데이터 화일 이름은?', 52, 68),
    'mout':   ((80,50,501,85),   '출력 화일 이름은?', 52, 68),
    'sortopt': ((80,50,501,85),  '소트 선택사항 < R +숫자 >', 52, 68),
    'rfind':  ((80,50,501,85),   '찾는 문자열', 52, 68),
    'fopt':   ((80,50,501,85),   '선택사항 < G B W U N 숫자 A ? >', 52, 68),
    'ropt':   ((80,50,501,85),   '선택사항 < G B W U N 숫자 A ? >', 52, 68),
    'open':   ((80,50,501,85),   '읽을 화일이름은?', 51, 68),
    'bread':  ((80,50,501,85),   '읽을 화일이름은?', 51, 68),
    'bwrite': ((80,50,501,85),   '쓸 화일이름은?', 51, 68),
    'pic':    ((80,50,501,85),   '넣을 그림 화일은? (PNG, JPG)', 51, 68),
    'picw':   ((80,50,501,85),   '그림 폭은? (1 - 80칸, 빈칸은 자동)', 51, 68),
    'saveas': ((80,50,541,131),  '새이름으로 저장', 51, 70),
}
DEF_TABS = list(range(0, 80, 8))                  # 눈금의 ▼ 표시: 기본 탭 위치 (0부터 센 칸)
TAB_HELP = '<--> 이동  <SP> 지정/해제   <Enter> 선택  <ESC> 취소'
TITLE_DX = {'print': -3, 'find': 1, 'repl': 1, 'rfind': 1, 'fopt': 1, 'ropt': 1, 'tocm': 1, 'toc': -3, 'line': 1, 'special': -3, 'hf_spec': -3, 'hf_sel': -3}                      # 인쇄 상자의 제목은 가운데보다 3점 왼쪽 (원본 화면과 대조)
FIELD_KINDS = ('find', 'repl', 'rfind', 'fopt', 'ropt', 'open', 'bread', 'bwrite', 'saveas', 'toc', 'goline', 'gopage', 'pic', 'picw', 'mdata', 'mrun', 'mout', 'sortopt')
SEARCH_KINDS = ('find', 'repl', 'rfind', 'fopt', 'ropt', 'open', 'bread', 'bwrite', 'toc', 'goline', 'gopage', 'pic', 'picw', 'mdata', 'mrun', 'mout', 'sortopt')      # 한 줄 입력 상자
# '×' 글자 (8x16 비트맵)
O_GLYPH = 0
for r, row in zip(range(4, 11), ['00111100','01000010','10000001','10000001','10000001','01000010','00111100']):
    O_GLYPH |= int(row, 2) << (8 * (15 - r))
X_GLYPH = 0
for r, row in zip(range(4, 12), ['10000001','01000010','00100100','00011000','00011000','00100100','01000010','10000001']):
    X_GLYPH |= int(row, 2) << (8 * (15 - r))

# ---------- 한글 자모 표 ----------
CHO_L = 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'
JUNG_L = 'ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'
JONG_L = ' ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ'
C_OF = {c: i for i, c in enumerate(CHO_L)}
V_OF = {c: i for i, c in enumerate(JUNG_L)}
V_OF['ㆍ'] = 21        # 아래아: 조합형 중성 코드 30 (한글 2벌식에서 Shift+K)
V_OF['ㆎ'] = 22        # 아래아+ㅣ: 조합형 중성 코드 31 (아래아 다음에 ㅣ(L)를 치면 이어진다)
ARAEA = 30
J_OF = {JONG_L[i]: i for i in range(1, 28) if JONG_L[i] in C_OF}
COMP_J = {(1,19):3,(4,22):5,(4,27):6,(8,1):9,(8,16):10,(8,17):11,(8,19):12,(8,25):13,(8,26):14,(8,27):15,(17,19):18}
SPLIT_J = {v: k for k, v in COMP_J.items()}
COMP_V = {(21,20):22, (8,0):9,(8,1):10,(8,20):11,(13,4):14,(13,5):15,(13,20):16,(18,20):19}
COMP_V_GO = {**COMP_V, (12,2):23,(12,3):24,(12,20):25,(17,6):26,(17,7):27,(17,20):28}      # 한글 고어: ㅛ+ㅑ ㅛ+ㅒ ㅛ+ㅣ ㅠ+ㅕ ㅠ+ㅖ ㅠ+ㅣ (옛 중성 6자)
SPLIT_V = {v: k for k, v in COMP_V_GO.items()}
OLDM = {21: 30, 22: 31, 23: 8, 24: 9, 25: 16, 26: 17, 27: 24, 28: 25}      # 중성 번호 21~28 -> 옛 중성 조합형 코드
KEY2 = dict(zip('QWERTYUIOPASDFGHJKLZXCVBNM', 'ㅂㅈㄷㄱㅅㅛㅕㅑㅐㅔㅁㄴㅇㄹㅎㅗㅓㅏㅣㅋㅌㅊㅍㅠㅜㅡ'))   # 물리 키 기준(Caps Lock 무관)
KEY2_SHIFT = {'Q':'ㅃ','W':'ㅉ','E':'ㄸ','R':'ㄲ','T':'ㅆ','O':'ㅒ','P':'ㅖ','K':'ㆍ'}

JAMO_REV = {v: (k, False) for k, v in KEY2.items()}
JAMO_REV.update({v: (k, True) for k, v in KEY2_SHIFT.items()})
class KeyShim:
    """OS 한글 입력기가 보낸 자모를 물리 키(영문자)로 되돌려 만든 키 이벤트"""
    def __init__(self, k, mod, text): self._k, self._m, self._t = k, mod, text
    def key(self): return self._k
    def modifiers(self): return self._m
    def text(self): return self._t

def make_syl(cho, jung, jong): return chr(0xAC00 + (cho*21 + jung)*28 + jong)
def u2code(ch):
    o = ord(ch) - 0xAC00; f = o % 28; m = (o // 28) % 21; i = o // 588
    fc = 1 if f == 0 else (f + 1 if f <= 16 else f + 2)
    return 0x8000 | ((i+2) << 10) | (R.MID_CODE[m] << 5) | fc
OLD_BASE = 0xF0000                                   # 옛한글 조합형 글자(아래아 등)는 조합형 코드(15비트)를 그대로 사설 영역 글자로 삼는다: 저장해도 번호가 바뀌지 않는다
class _OldRev:
    def __contains__(self, ch): return isinstance(ch, str) and len(ch) == 1 and OLD_BASE <= ord(ch) < OLD_BASE + 0x8000
    def __getitem__(self, ch):
        if ch not in self: raise KeyError(ch)
        return 0x8000 | (ord(ch) - OLD_BASE)
REV = _OldRev()
def code_to_char(code):
    u = R.johab_to_unicode(code)
    if u: return u
    return chr(OLD_BASE + (code & 0x7FFF))
def old_nfd(ch):
    """옛한글 글자(아래아, 옛 초성·중성이 낀 글자) -> 한글 자모(U+1100~11FF) NFD: 초성 + 중성 + 종성. 풀 수 없으면 None"""
    if ch not in REV: return None
    code = REV[ch]; i, m, f = (code >> 10) & 31, (code >> 5) & 31, code & 31
    if not (2 <= i <= 31 and (f == 1 or 2 <= f <= 17 or 19 <= f <= 29 or f in (0, 31))): return None      # 종성 코드 0, 31 = ㆁ, ㆆ (18, 30은 무엇인지 몰라 풀지 않는다)
    if m in R.MID_CODE: j = chr(0x1161 + R.MID_CODE.index(m))
    elif m in R.MID_OLD: j = chr(R.OLD_JUNG_U[21 + R.MID_OLD.index(m)])
    else: return None
    fi = 0 if f == 1 else (f - 1 if f <= 17 else f - 2)
    tail = chr(0x11F0) if f == 0 else chr(0x11F9) if f == 31 else (chr(0x11A7 + fi) if fi else '')
    return (chr(0x1100 + i - 2) if i <= 20 else chr(R.OLD_CHO_U[i - 2])) + j + tail

HONG = code_to_char(0x8000 | (20 << 10) | (30 << 5) | 5)      # 'ㅎ + 아래아 + ㄴ' (아래아 흔)
HONG_BITS = 0x3c000000ff003c00660066003c00000018000000600060007f000000000      # 16x16 (원본 화면의 첫 메뉴 제목에서 옮긴 것)
MENUS[0] = (HONG, [(l.replace('@HONG', HONG),) + tuple(rest) for (l, *rest) in MENUS[0][1]])

def zchar(idx):
    """SPECIAL1.SFT 글리프 번호 -> 문서 글자 (0~94는 전각 ASCII 모양이라 유니코드 전각 문자, 나머지는 고정 사설 영역)"""
    return '\u3000' if idx == 0 else chr(0xFF00 + idx) if idx < 95 else chr(0xF000 + idx)
def hchar(idx): return chr(0xF400 + idx)         # SPECIAL2.SFT 반각 글리프 번호 -> 고정 사설 영역 글자 (폭 1칸)
def hidx(ch):
    o = ord(ch); return o - 0xF400 if 0xF400 <= o < 0xF400 + 760 else None
def zidx(ch):
    o = ord(ch)
    if o == 0x3000: return 0
    if 0xFF01 <= o <= 0xFF5E: return o - 0xFF00
    if 0xF05F <= o < 0xF000 + 855: return o - 0xF000
    return None

# ---------- 문서 모델: 글자(속성 포함)와 문단(서식 포함) ----------
class AC(str):
    """속성 비트를 가진 글자 한 개 (str처럼 비교·출력된다)"""
    a = 0
def ac(ch, a=0, f=0):
    c = AC(ch); c.a = a; c.f = f; return c
def at(ch): return getattr(ch, 'a', 0)
def shape_fx(m, a, px=1, py=1):
    """외곽선·그림자 글자 모양. DOSBox 화면(보통/외곽선/그림자 같은 글)과 대조해 읽은 것: 외곽선은 글자 둘레 바깥 4방향 한 점 띠(글자 자리는 비움),
    그림자는 글자를 아래로 한 점, 오른쪽 아래로 한 점 옮긴 것을 합쳐 글자 자리를 뺀 것. 둘을 함께 지정하면 두 띠의 합집합(글자 자리는 비움, 외곽선+그림자 캡처와 대조). 글자 칸 가로 밖으로 번진 점은 그리지 않고,
    위아래로 번진 점은 이웃 줄에 그린다. 위아래로 py점씩 넓힌 그림을 돌려준다 (그릴 때 y - py에 둔다)"""
    W, H = m.size
    base = Image.new('L', (W, H + 2 * py), 0); base.paste(m, (0, py))
    def sh(img, dx, dy): o = Image.new('L', img.size, 0); o.paste(img, (dx, dy)); return o
    g = base; r = Image.new('L', base.size, 0)
    if a & A_OUT:
        dil = ImageChops.lighter(ImageChops.lighter(sh(g, px, 0), sh(g, -px, 0)), ImageChops.lighter(sh(g, 0, py), sh(g, 0, -py)))
        r = ImageChops.lighter(r, ImageChops.subtract(dil, g))
    if a & A_SHADOW:
        r = ImageChops.lighter(r, ImageChops.subtract(ImageChops.lighter(sh(g, 0, py), sh(g, px, py)), g))
    base = r
    return base
OES = 0x200; OESC = 0x400; OESS = 0x2000; OESD = 0x1000; OESI = 0x800     # OESI: 모음 앞의 ㅇ(초성 ㅇ)은 입력은 받되 그리지 않는다 (자리를 차지하지 않음. 배치 때 앞뒤 글자를 보고 정한다)
#     # 글꼴 값의 '최현배 풀어쓰기' 표지(자모 낱자 한 칸)와 그 가운데 대문자 표지. 화면 글꼴은 CMUOSerif, 내보낼 때는 음절로 합친다
DJ = 0x100        # 글꼴 값의 '직결' 표지: 한글 직결 자판으로 친 한글 글자. 화면과 문서에는 한글로 있고 내보낼 때만 직결 글쇠(ASCII)가 된다
MODEF = DJ | OES | OESC | OESI | OESD | OESS
def fo(ch): return getattr(ch, 'f', 0)      # 글꼴: 아래 4비트 = 한글 글꼴(0 명조, 1 고딕, 2 샘물), 윗 비트 = 영문 벌(0 고딕, 1 윗첨자, 2 아래첨자, 3 이탤릭, 4 필기체)
def _mk_roma():
    R = {}
    V = 'aiueo'
    rows = {'': 'あいうえお', 'k': 'かきくけこ', 's': 'さしすせそ', 't': 'たちつてと', 'n': 'なにぬねの', 'h': 'はひふへほ',
            'm': 'まみむめも', 'r': 'らりるれろ', 'g': 'がぎぐげご', 'z': 'ざじずぜぞ', 'd': 'だぢづでど', 'b': 'ばびぶべぼ', 'p': 'ぱぴぷぺぽ'}
    for c, kk in rows.items():
        for v, k in zip(V, kk): R[c + v] = k
    R.update({'ya': 'や', 'yu': 'ゆ', 'yo': 'よ', 'wa': 'わ', 'wo': 'を', 'n\'': 'ん',
              'shi': 'し', 'chi': 'ち', 'tsu': 'つ', 'fu': 'ふ', 'ji': 'じ', 'si': 'し', 'ti': 'ち', 'tu': 'つ', 'hu': 'ふ', 'zi': 'じ', 'di': 'ぢ', 'du': 'づ'})
    small = dict(zip(V, 'ぁぃぅぇぉ'))
    for p in 'xl':
        for v, k in small.items(): R[p + v] = k
        R[p + 'tu'] = R[p + 'tsu'] = 'っ'
        R[p + 'ya'], R[p + 'yu'], R[p + 'yo'], R[p + 'wa'] = 'ゃ', 'ゅ', 'ょ', 'ゎ'
    dig = {'k': 'き', 'g': 'ぎ', 's': 'し', 'z': 'じ', 't': 'ち', 'd': 'ぢ', 'n': 'に', 'h': 'ひ', 'b': 'び', 'p': 'ぴ', 'm': 'み', 'r': 'り'}
    for c, k in dig.items():
        for v, s in zip('auo', 'ゃゅょ'): R[c + 'y' + v] = k + s
    for v, s in zip('auo', 'ゃゅょ'):
        R['sh' + v] = 'し' + s; R['ch' + v] = 'ち' + s; R['j' + v] = 'じ' + s
    for v, s in zip('aieo', 'ぁぃぇぉ'): R['f' + v] = 'ふ' + s
    return R
ROMA = _mk_roma()
ROMA_PREFIX = {k[:i] for k in ROMA for i in range(1, len(k))}
def to_kata(s): return ''.join(chr(ord(c) + 0x60) if 0x3041 <= ord(c) <= 0x3096 else c for c in s)
def roma_feed(buf, c):
    """로마자 버퍼에 글자 c를 더하고 (나올 글자들, 남은 버퍼)를 돌려준다."""
    out = ''
    if buf == 'N': buf = 'n' if c in 'aiueoy' else ''      # 'nn'으로 ん을 낸 뒤 남은 n: 모음이 오면 な행(konnichiha), 아니면 버림
    buf += c
    while buf:
        if buf == 'N': break
        if buf in ROMA: out += ROMA[buf]; buf = ''; break
        if buf in ROMA_PREFIX and buf != 'n\'': break
        if buf[0] == 'n' and len(buf) >= 2 and buf[1] != 'y':           # 'n' 다음이 모음이 아니면 ん (nn, n+자음)
            out += 'ん'; buf = 'N' if buf == 'nn' else buf[1:]; continue
        if len(buf) >= 2 and buf[0] == buf[1] and buf[0] not in 'aiueon': out += 'っ'; buf = buf[1:]; continue
        buf = buf[1:]                                                  # 모르는 조합은 앞 글자를 버림
    return out, buf
KNAMES = ['명조', '고딕', '샘물']; ENAMES = ['명조', '윗첨자', '아래첨자', '이탤릭', '필기체', '고딕']   # 영문 벌: 0 명조(굵은 글꼴, 기본), 5 고딕(가는 글꼴)
def font_idx(names): return (KNAMES.index(names['K']) if names['K'] in KNAMES else 0) | (ENAMES.index(names['E']) << 4 if names['E'] in ENAMES else 0)
# ---------- 자체 문서 포맷 .r89wp (zip: doc.jsonl = UTF-8 글, 한 줄에 JSON 하나 + pics/ 그림 파일. 1판은 zip 없는 JSON 줄 파일이며 지금도 읽는다) ----------
#   1줄째: {"retroWP89": 1}            포맷 버전
#   그다음 문단마다 한 줄: {"fmt": {기본값과 다른 문단 모양만}, "runs": [["글", 속성, 글꼴], ...]}   (속성·글꼴이 같은 글자끼리 묶음)
EXT = '.r89wp'
R89_VERSION = 2                                    # 문서 파일(.r89wp)의 형식 번호 (프로그램 버전과는 별개)
VERSION = '1.0.2'
import re
MD_ESC = re.compile(r'([\\`*_<&])')
import unicodedata, urllib.parse
MD_COMPAT = re.compile('[\u2e80-\u2fdf\uf900-\ufaff\ufe10-\ufe1f\ufe30-\ufe6f\U0002f800-\U0002fa1f'
                       '\uff01-\uff0f\uff1a-\uff20\uff3b-\uff40\uff5b-\uff5e\uffe0-\uffe6]')      # 부수, 호환 한자, 세로쓰기 문장부호, 호환 형태, 전각 문장부호
MD_SP2 = {0xF402: '\u201c', 0xF403: '\u201d', 0xF407: '\u2018', 0xF408: '\u2019', 0xF43B: '\u300c', 0xF43D: '\u300d', 0xF45B: '\u300e', 0xF45D: '\u300f'}   # SPECIAL2.SFT 반각 글자 가운데 문장부호 (번호 2, 3, 59, 61, 91, 93)
PUL_MAP = {}      # 반각 '풀어쓰기' 글자(SPECIAL2 번호 476~565) -> 같은 글쇠 자리의 2벌식 한글 자모 (md/txt로 내보낼 때)
for _k, _t in Z.HALF_TAB['풀어쓰기'].items():
    if _k.upper() in KEY2:
        for _g, _j in zip(_t, (KEY2_SHIFT.get(_k.upper(), KEY2[_k.upper()]), KEY2[_k.upper()])):
            if _g is not None: PUL_MAP[0xF400 + _g] = _j
MD_SP2.update(PUL_MAP)
def md_norm(s):
    """호환 한자와 호환 문장부호(세로쓰기 형태, 작은 형태, 부수, 전각 문장부호 ！？（） 등)를 보통 글자로 바꾸고,
    특수 문자표의 반각 따옴표와 낫표(사설 영역 글자)는 같은 모양의 유니코드 글자로 바꾼다. 전각 영문과 숫자, 동그라미 숫자 등은 그대로 둔다."""
    return MD_COMPAT.sub(lambda m: unicodedata.normalize('NFKC', m.group()), s.translate(MD_SP2))
def md_text(s):
    s = ''.join(old_nfd(c) or c for c in md_norm(s).translate(LN.MD_MAP))         # 아래아가 낀 글자는 자모 NFD로 (ㅎ+ㆍ+ㄴ)
    s = MD_ESC.sub(r'\\\1', s)
    return re.sub(r'^(\s*)([#>+\-]|\d+\.)', lambda m: m.group(1) + '\\' + m.group(2), s)     # 줄머리의 # > - + 1. 은 마크다운 기호로 읽히지 않게
def md_style(ch):
    """글자 하나의 마크다운 대응 속성: (굵게, 밑줄, 영문 벌 1 윗첨자/2 아래첨자/3 이탤릭)"""
    es = ((fo(ch) >> 4) & 15) if islat(str(ch)[0]) else 0
    return (bool(at(ch) & A_BOLD), bool(at(ch) & A_UL), es if es in (1, 2, 3) else 0)
def md_par(par, fn=None):
    """fn: 각주 표식 글자 -> 각주 이름(1, 2, ...). 있으면 그 자리에 [^이름]을 넣는다"""
    runs = []
    for ch in oes_pre(par):
        if fn is not None and 0xF700 <= ord(ch) < 0xF800 and ch in fn:
            runs.append([None, '[^%s]' % fn[ch]]); continue      # 정의형 마크다운 각주의 참조
        if ch in MARK_IDX or ch == FNNO or pic_id(ch) is not None: continue        # 표식은 내보내지 않는다 (각주 안의 '각주 번호'도 마크다운이 매기므로 버린다)
        st = md_style(ch)
        if runs and runs[-1][0] == st: runs[-1][1] += ctext(ch)
        else: runs.append([st, ctext(ch)])
    out = []
    for st, t in runs:
        if st is None: out.append(t); continue
        b, u, es = st
        core = t.strip(' ')
        if not core: out.append(t); continue
        lead, tail = t[:len(t) - len(t.lstrip(' '))], t[len(t.rstrip(' ')):]
        x = md_text(core)
        if es == 1: x = '<sup>' + x + '</sup>'
        elif es == 2: x = '<sub>' + x + '</sub>'
        if u: x = '<u>' + x + '</u>'
        if es == 3: x = '*' + x + '*'
        if b: x = '**' + x + '**'
        out.append(lead + x + tail)
    return ''.join(out)
MD_NUM = re.compile(r'^(\d+(?:\.\d+)*)\.?(?=\s|$)')
def md_heading_levels(paras):
    """목차 표식('\uF370')이 붙은 문단 -> 표제 단계. 번호가 하나도 없으면 모두 1단계(#). 1. 2. 처럼 한 겹이면 모두 1단계,
    1.1. 처럼 겹친 번호가 있으면 번호의 겹 수가 단계(## ...), 번호 없는 표제는 1단계"""
    heads = {}
    for pi, par in enumerate(paras):
        if '\uF370' in par:
            m = MD_NUM.match(''.join(str(c) for c in par if c not in MARK_IDX).strip())
            heads[pi] = m.group(1).count('.') + 1 if m else 1
    return {pi: min(6, lv) for pi, lv in heads.items()}
def write_md(path, paras, remarks='', hf=None):
    """마크다운으로 내보내기 (읽기 전용 사본): 문단 사이 빈 줄, 빈 문단은 ***, 쪽 나누기는 ---, 덧붙이는 말은 주석"""
    blocks = []
    if remarks: blocks.append('<!-- 덧붙이는 말: ' + remarks.replace('--', '- -') + ' -->')
    levels = md_heading_levels(paras); fn = {}; hf = hf or {}
    for par in paras:                                    # 각주: 문서에 나온 차례대로 1, 2, ... (인쇄 번호 매김과는 상관없다)
        for ch in par:
            if 0xF700 <= ord(ch) < 0xF800 and hf_kind(ch)[1] in hf and ch not in fn: fn[ch] = len(fn) + 1
    stem = os.path.splitext(os.path.basename(path))[0]; pics = {}
    def pic_block(par):
        """그림 박스 문단 -> ![설명](그림 파일). 그림은 md 옆에 '문서이름_pic1.png' 처럼 따로 쓴다 (같은 그림은 한 번만)"""
        k = pic_id(par[0]) if len(par) == 1 else None; d = hf.get(k) if k is not None else None
        if not d or not getattr(d[1], 'pic', None): return None
        pic = d[1].pic
        if k not in pics:
            fn_ = '%s_pic%d.%s' % (stem, len(pics) + 1, 'jpg' if pic['fmt'] == 'JPEG' else 'png'); pics[k] = fn_
            t_ = os.path.join(os.path.dirname(path), fn_) + '.tmp'
            with open(t_, 'wb') as fh: fh.write(pic['data'])
            os.replace(t_, os.path.join(os.path.dirname(path), fn_))
        alt = ' '.join(t for t in (md_norm(''.join(str(c) for c in q if c not in MARK_IDX and c != FNNO)).strip() for q in d[1]) if t)
        return '![%s](%s)' % (re.sub(r'([\\\[\]])', r'\\\1', alt), urllib.parse.quote(pics[k]))
    for pi, par in enumerate(paras):
        pb_ = pic_block(par)
        if pb_ is not None: blocks.append(pb_); continue
        if len(par) == 1 and str(par[0]) == PB: blocks.append('---')
        elif pi in levels and md_par(par, fn).strip(): blocks.append('#' * levels[pi] + ' ' + re.sub(r'^\\(\d+\.)', r'\1', md_par(par, fn).strip()))      # 목차 표식이 붙은 문단은 표제 (표·그림 표식은 뜻이 없어 버린다)
        else: blocks.append(md_par(par, fn) if len(par) else '***')
    for ch, k in sorted(fn.items(), key=lambda t: t[1]):   # 각주 정의: [^1]: 글 (문단이 여럿이면 뒤 문단은 네 칸 들여쓴다)
        ps = [t for t in (md_par(q).strip() for q in hf[hf_kind(ch)[1]][1]) if t]
        blocks.append('[^%d]: ' % k + '\n\n    '.join(ps))
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8', newline='\n') as fh: fh.write('\n\n'.join(blocks) + '\n')
    os.replace(tmp, path)
def par_json(par):
    runs = []
    for ch in par:
        a, f = at(ch), fo(ch)
        if runs and runs[-1][1] == a and runs[-1][2] == f: runs[-1][0] += str(ch)
        else: runs.append([str(ch), a, f])
    fmt = {k: v for k, v in (pfmt(par) or {}).items() if DEF_FMT.get(k) != v}
    return {'fmt': fmt, 'runs': runs}
def par_from_json(d):
    par = Para()
    for s_, a, f in d.get('runs', []): par.extend(ac(c, a, f) for c in s_)
    if d.get('fmt'): par.fmt = dict(DEF_FMT, **d['fmt'])
    return par
def hf_to_json(hf, used=None):
    """머릿말·꼬릿말 (표식 번호 -> (면, 문단들)) -> 저장용. 본문에 표식이 남은 것(used)만. 하나도 없으면 None"""
    import base64
    out = {}
    for i, (side, ps) in (hf or {}).items():
        if used is not None and i not in used: continue
        e = {'s': side, 'p': [par_json(q) for q in ps]}
        pic = getattr(ps, 'pic', None)
        if pic: e['pic'] = {'f': pic['fmt'], 'w': pic['w'], 'h': pic['h'], 'n': pic.get('name', ''), **({'c': pic['cols']} if pic.get('cols') else {}), 'd': base64.b64encode(pic['data']).decode('ascii')}
        out[str(i)] = e
    return out or None
def hf_used(paras):
    """본문에 표식이 남아 있는 머릿말·꼬릿말·각주·그림 번호들"""
    u = set()
    for par in paras:
        for c in par:
            k = hf_kind(c)
            if k: u.add(k[1])
            elif pic_id(c) is not None: u.add(pic_id(c))
    return u
def hf_from_json(d):
    hf = {}
    try:
        import base64
        for k, v in (d or {}).items():
            ps = PicParas(par_from_json(q) for q in v['p']); pj = v.get('pic')
            if pj:
                data = base64.b64decode(pj['d']); ps.pic = {'fmt': pj['f'], 'w': int(pj['w']), 'h': int(pj['h']), 'name': pj.get('n', ''), 'data': data, 'cols': min(80, max(1, int(pj['c']))) if pj.get('c') else None}
                try: Image.open(__import__('io').BytesIO(data)).verify()
                except Exception: ps.pic = None                  # 깨진 그림은 빼고 나머지 문서는 읽는다
            hf[int(k)] = (int(v['s']), ps)
    except Exception: return {}
    return hf
def write_r89wp(path, paras, remarks='', paper=None, margin=None, tabs=None, custom=None, hf=None):
    head = {'retroWP89': R89_VERSION}
    if remarks: head['remarks'] = remarks                  # 덧붙이는 말 (문서 메타 정보)
    if paper and paper != DEF_PAPER: head['paper'] = paper  # 용지·여백(mm): 기본값과 다를 때만 문서 속성으로 저장
    if paper == '사용자 정의' and custom: head['paper_mm'] = list(custom)
    if margin and margin != DEF_MARGIN: head['margin'] = margin
    if tabs and list(tabs) != DEF_TABS: head['tabs'] = list(tabs)      # 탭 위치도 기본값과 다를 때만
    hj = hf_to_json(hf, hf_used(paras))
    if hj: head['hf'] = hj                                  # 머릿말·꼬릿말 (있을 때만)
    import zipfile, base64
    files = []                                              # 그림은 base64 대신 이진 파일로 zip 안에 따로 넣는다
    for i, e in (head.get('hf') or {}).items():
        pj = e.get('pic')
        if pj:
            name = 'pics/%s.%s' % (i, 'jpg' if str(pj.get('f')).upper() == 'JPEG' else 'png')
            files.append((name, base64.b64decode(pj.pop('d')))); pj['z'] = name
    lines = [json.dumps(head, ensure_ascii=False)]
    for par in paras: lines.append(json.dumps(par_json(par), ensure_ascii=False, separators=(',', ':')))
    tmp = path + '.tmp'
    with zipfile.ZipFile(tmp, 'w') as z:                    # 시각을 고정해 같은 문서는 같은 파일이 되게 한다
        zi = zipfile.ZipInfo('doc.jsonl', (1980, 1, 1, 0, 0, 0)); zi.compress_type = zipfile.ZIP_DEFLATED; zi.external_attr = 0o644 << 16
        z.writestr(zi, ('\n'.join(lines) + '\n').encode('utf-8'), compresslevel=9)
        for name, data in files:
            zi = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0)); zi.compress_type = zipfile.ZIP_STORED; zi.external_attr = 0o644 << 16
            z.writestr(zi, data)                            # 그림은 이미 압축된 JPEG/PNG이므로 그대로
    os.replace(tmp, path)
def read_r89wp(path):
    import zipfile, base64
    zf = None
    with open(path, 'rb') as fh: magic = fh.read(2)
    if magic == b'PK':                                      # 2판: zip (doc.jsonl + 그림 파일)
        try:
            zf = zipfile.ZipFile(path); text = zf.read('doc.jsonl').decode('utf-8')
        except (zipfile.BadZipFile, KeyError): raise ValueError('retroWP89 문서가 아닙니다')
    else:                                                   # 1판: zip 없는 JSON 줄 파일
        with open(path, encoding='utf-8') as fh: text = fh.read()
    rows = [l for l in text.split('\n') if l.strip()]
    head = json.loads(rows[0])
    if 'retroWP89' not in head: raise ValueError('retroWP89 문서가 아닙니다')
    if head['retroWP89'] > R89_VERSION: raise ValueError('더 새로운 버전의 문서입니다')
    if zf:
        for e in (head.get('hf') or {}).values():
            pj = e.get('pic')
            if pj and 'z' in pj:
                try: pj['d'] = base64.b64encode(zf.read(pj.pop('z'))).decode('ascii')
                except KeyError: e.pop('pic')                # 그림 파일이 빠진 문서는 그림만 뺀다
        zf.close()
    paras = []
    for l in rows[1:]: paras.append(par_from_json(json.loads(l)))
    return paras, head
class Para(list):
    fmt = None
    auto = False      # 페이지 정돈이 넣은 자동 쪽 나눔 표시 줄
    cont = False      # 쪽 나눔 때문에 잘린 문단의 앞부분(다음 쪽으로 이어짐)
def pfmt(par):
    f = getattr(par, 'fmt', None)
    return f if f else DEF_FMT
PB = '\f'                                          # 쪽 나눔 표시(그 줄 전체가 점선)
HALF = '「」『』'                                   # 반각 특수 글자 (SPECIAL2.SFT)
PGNO = '\uF373'                                    # 머릿말·꼬릿말 안의 '페이지 번호' 표식 (인쇄할 때 그 쪽의 번호로 바뀐다)
def hf_kind(ch):
    """머릿말·꼬릿말 표식이면 ('H'|'F', 번호), 아니면 None (표식 글자: U+F380~F3BF = 머릿말, U+F3C0~F3FF = 꼬릿말, 번호는 U+F380에서의 차례. 다른 글자 영역과 겹치지 않는 빈 자리)"""
    o = ord(str(ch)[0]) if len(str(ch)) else 0
    return ('H', o - 0xF380) if 0xF380 <= o < 0xF3C0 else ('F', o - 0xF380) if 0xF3C0 <= o < 0xF400 else ('N', 128 + o - 0xF700) if 0xF700 <= o < 0xF800 else None      # 각주 표식: U+F700~F7FF (번호 128~383)
def hf_char(i): return chr(0xF380 + i) if i < 128 else chr(0xF700 + i - 128)
def hf_range(w): return range(0, 64) if w == 'H' else range(64, 128) if w == 'F' else range(128, 384) if w == 'N' else range(384, 512)
# ----- 그림 박스 (원본에 없는 확장): 문단 하나에 그림 표식 글자 하나. U+F880~F8FF (번호 384~511), 그림 자료와 설명은 self.hf[번호]에 둔다 -----
PIC0 = 0xF880
PIC_MAX = 1280                                     # 문서에 넣을 때 긴 쪽을 이만큼(점)까지 줄인다
PIC_JPEG_Q = 75                                    # 문서에 넣는 JPEG 품질 (PNG 사진도 이 품질의 JPEG로 바꿔 넣는다)
PIC_ROWS = 26                                      # 그림 박스(설명 포함) 한 개의 최대 행 수: 화면 한 쪽(27행 남짓)에 들어가게
PFT_MODE = 'auto'                                   # PDF 출력에 24핀 글꼴(*.PFT)을 쓸지: auto(HANGUL1), 1, 2, off
PIC_DITHER = False                                 # 화면에서 그림을 2톤 점 찍기로 보일지 (False면 회색조). 인쇄 미리보기와 인쇄 비트맵은 늘 점 찍기
def pic_id(ch):
    s = str(ch); o = ord(s[0]) if s else 0
    return 384 + o - PIC0 if PIC0 <= o < PIC0 + 128 else None
def pic_char(i): return chr(PIC0 + i - 384)
class PicParas(list):
    """그림 박스의 설명(문단 목록) + 그림 자료 pic = {'fmt': 'PNG'|'JPEG', 'data': 바이트, 'w', 'h', 'name'}"""
    pic = None
def pic_load(path):
    """PNG, JPG 그림 파일을 읽어 문서에 넣을 자료로 만든다 (알파는 흰 바탕에 얹고, 긴 쪽이 PIC_MAX를 넘으면 줄인다)"""
    import io
    from PIL import ImageOps
    with Image.open(path) as im:
        fmt = im.format
        if fmt not in ('PNG', 'JPEG'): raise ValueError('PNG, JPG 그림만 넣을 수 있습니다')
        im = ImageOps.exif_transpose(im); im.load()
    if im.mode in ('RGBA', 'LA', 'P', 'PA'):
        im = im.convert('RGBA'); bg = Image.new('RGB', im.size, (255, 255, 255)); bg.paste(im, mask=im.split()[3]); im = bg
    elif im.mode not in ('RGB', 'L'): im = im.convert('RGB')
    if max(im.size) > PIC_MAX: im.thumbnail((PIC_MAX, PIC_MAX), Image.LANCZOS)
    jb = io.BytesIO(); im.save(jb, 'JPEG', quality=PIC_JPEG_Q)
    if fmt == 'PNG':                                    # PNG는 JPEG의 1.5배보다 크면 (사진, 그림 따위) JPEG로 바꿔 넣고, 작으면 (선화, 화면 캡처) 그대로 둔다
        pb = io.BytesIO(); im.save(pb, 'PNG', optimize=True)
        if len(pb.getvalue()) <= len(jb.getvalue()) * 1.5: return {'fmt': 'PNG', 'data': pb.getvalue(), 'w': im.width, 'h': im.height, 'name': os.path.basename(path)}
    return {'fmt': 'JPEG', 'data': jb.getvalue(), 'w': im.width, 'h': im.height, 'name': os.path.basename(path)}
def pic_scaled(pic, w, h, dither, fit=True):
    """그림을 w x h 점 상자 안에 비율을 지켜 맞춰 돌려준다: (그림, 왼쪽 여백, 위 여백). 그림은 회색조 'L' 또는 점 찍기 '1'.
    자주 쓰므로 그림 자료에 몇 개 기억해 둔다"""
    import io
    c = pic.setdefault('_c', {}); key = (w, h, dither, fit)
    if key in c: return c[key]
    g = pic.get('_g')
    if g is None: g = pic['_g'] = Image.open(io.BytesIO(pic['data'])).convert('L')
    w, h = max(1, w), max(1, h); k = min(w / g.width, h / g.height)
    fw, fh = (max(1, min(w, round(g.width * k))), max(1, min(h, round(g.height * k)))) if fit else (w, h)      # fit가 거짓이면 상자를 꽉 채운다 (비율이 다른 미리보기용)
    r = g.resize((fw, fh), Image.LANCZOS)
    if dither: r = r.convert('1')
    if len(c) > 8: c.clear()
    c[key] = res = (r, (w - fw) // 2, (h - fh) // 2); return res
def pic_tint(im, ink, paper):
    """회색조나 점 찍기 그림을 화면 색으로: 어두운 곳은 ink, 밝은 곳은 paper"""
    from PIL import ImageOps
    return ImageOps.colorize(im.convert('L'), black=ink, white=paper)
FNNO = '\uF374'                                    # 각주 편집창 안의 '각주 번호' 표식 (화면에는 ?, 인쇄할 때 일련번호)
FN_W = 1                                           # 각주 표식이 차지하는 칸: 편집할 때 1칸, 인쇄 때는 번호 자릿수
FN_SEP = 1                                         # 각주와 다음 각주 사이에 더 두는 간격 (원본 점, 약 1포인트). 각주도 본문처럼 문단 모양의 줄 간격만 따른다
FN_GAP = 20                                        # 본문과 각주 사이 (원본 점): 위 띄움 12 + 구분선 1 + 아래 띄움 7 (구분선은 원본에 없는 현대식 모양)
FN_RULE = 7                                        # 구분선은 각주 첫 줄 위 이만큼 (원본 점)
class MarkIdx(dict):
    def __contains__(self, ch): return dict.__contains__(self, ch) or hf_kind(ch) is not None
    def __getitem__(self, ch): k = hf_kind(ch); return {'H': 16, 'F': 19, 'N': 20}[k[0]] if k else dict.__getitem__(self, ch)      # 머리 16번, 꼬리 19번, 주) 20번 글리프
MARK_IDX = MarkIdx({'\uF370': 23, '\uF371': 24, '\uF372': 25, PGNO: 21})      # 목차·표·그림 표식: ASCII.SFT 23~25번 글리프, 쪽 번호 표식은 21번 (원본 화면과 픽셀이 같음), 폭 1칸
MARK_CH = ['\uF370', '\uF371', '\uF372']             # 조판 > 특수 문자 상자에서 고르는 표식 (목차·표·그림)
HF_Y = 351                                         # 머릿말·꼬릿말 편집창을 본문과 가르는 줄 (이 줄 아래가 편집창)
HFE_G = dict(x0=0, wc=80, ry=HF_Y + 1, ty=HF_Y + 1, by=STATUS_Y, part=True)      # 편집창 자리 (눈금자는 맨 위 것 하나뿐)
HF_NAMES = {'H': '머릿말', 'F': '꼬릿말', 'N': '각주', 'P': '그림 설명'}
HF_SIDES = ['양 쪽  면', '짝 수  면', '홀 수  면']      # 0: 모든 쪽, 1: 짝수 쪽, 2: 홀수 쪽
HF_SPECIAL = ['페이지 번호', '각  주 번호']
HF_KEEP = ('selall', 'pfcopy', 'pfapply', 'cfcopy', 'cfapply', 'hdr', 'ftr', 'para', 'font', 'special', 'cut', 'copy', 'paste', 'delblock', 'undo', 'marks', 'ruler', 'bg', 'clock', 'phr_reg', 'phr_run', 'tabs', 'help', 'about', 'chars',
           'cal', 'calc', 'phone', 'kbd', 'tetris', 'find', 'repl', 'gomark', 'goline', 'gopage', 'bread', 'bwrite', 'draw', 'nyi', 'fn', 'pic', 'pcap')      # 편집창을 연 채로 할 수 있는 일
def hf_fresh(): return {}                          # 표식 번호 -> (면 0 양쪽/1 짝수/2 홀수, 문단 목록)
PHRASE_N = 10
PHRASE_FILE = os.path.join(os.path.expanduser('~'), '.retrowp89_phrases.json')      # 상용구 보관 화일 (원본에 없는 기능: 블록을 10칸에 등록해 두고 골라 넣는다)
SPECIAL_ITEMS = [('목 차', 240), ('표', 256), ('그 림', 240)]; SPECIAL_X = 296      # 조판 > 특수 문자 상자의 항목 (글자, x)
MARKS_ON = False                                   # 표식 보이기: 꺼져 있으면 조판 문자(머릿말·꼬릿말·목차·표·그림 표식)는 보이지 않고 자리도 차지하지 않는다
HIDE_TOC_MARKS = True       # False면 목차·표·그림 표식은 원본 캡처처럼 늘 보이고, 머릿말·꼬릿말 표식만 숨긴다
def is_ctl(ch):
    if ch == PGNO or ch not in MARK_IDX: return False
    k = hf_kind(ch)
    return False if (k and k[0] == 'N') else (HIDE_TOC_MARKS or k is not None)      # 각주 표식 '주)'는 표식 보이기와 상관없이 늘 보인다      # 조판 문자 (편집창 안의 쪽 번호 표식은 글의 일부라 해당 없음)
def cwidth(ch): return 0 if (not MARKS_ON and is_ctl(ch)) else FN_W if 0xF700 <= ord(ch) < 0xF800 else 1 if ord(ch) < 0x80 or ch in EXT_U2C or ch == FNNO or PIC0 <= ord(ch) < PIC0 + 128 or ch in HALF or ch in MARK_IDX or hidx(ch) is not None or LN.lidx(ch) is not None or 0xFA00 <= ord(ch) < 0xFE00 else 2
def cw_of(ch):
    f = fo(ch)
    return 0 if f & OESI else (1 if f & OES else cwidth(ch)) * (2 if at(ch) & A_WIDE else 1)
def oes_var(fnt): return 'd' if fnt & OESD else 's' if fnt & OESS else ''
OES_SHORT_NEXT = {'ㅗ': 'ㅏ', 'ㅜ': 'ㅓ', 'ㅡ': 'ㅣ'}      # 뒤 모음과 이어져 ㅘ(ㅙ) ㅝ(ㅞ) ㅢ가 되는 ㅗ ㅜ ㅡ는 짧은 모양으로 그린다
def oes_mark(par):
    """최현배 풀어쓰기에서 앞뒤 글자를 보고 정하는 표지를 단다: 모음 바로 앞의 ㅇ(초성 ㅇ)은 그리지 않고(OESI), ㅏㅑㅓㅕㅗㅜㅡ 바로 뒤의 ㅣ(ㅐ ㅒ ㅔ ㅖ ㅚ ㅟ ㅢ, ㅙ ㅞ)는 딴이(OESD),
    ㅗㅏ ㅜㅓ ㅡㅣ의 앞 글자는 짧은 모양(OESS)으로 그린다. 사이에 초성 ㅇ이 낀 것(고아 = ㄱㅗㅇㅏ)은 보통 모양이다. 아니게 되면 표지를 뗀다"""
    if not any(c in par for c in 'ㅇㅣㅗㅜㅡ'): return
    for i, ch in enumerate(par):
        f = fo(ch)
        if not f & OES: continue
        nx = str(par[i + 1]) if i + 1 < len(par) and fo(par[i + 1]) & OES else ''
        if ch == 'ㅇ': flag = OESI; h = nx in OESM.VOWS
        elif ch == 'ㅣ': flag = OESD; h = i > 0 and bool(fo(par[i - 1]) & OES) and str(par[i - 1]) in 'ㅏㅑㅓㅕㅗㅜㅡ'
        elif ch in OES_SHORT_NEXT: flag = OESS; h = nx == OES_SHORT_NEXT[ch]
        else: continue
        if bool(f & flag) != h: par[i] = ac(str(ch), at(ch), f ^ flag)

ALIGN_MODE = {'보통': ('mix', False), '왼쪽': ('word', False), '오른쪽': ('word', False), '가운데': ('word', False),
              '영문': ('word', True), '한글': ('char', True), '혼합': ('mix', True)}     # (줄 바꿈 단위, 양쪽 맞춤)
CLOSE_P = ',.?!:;)]}'
OPEN_P = '([{<「『《' + chr(0xF402) + chr(0xF407)         # 0xF402 = 여는 큰따옴표 “ (SPECIAL2 2번), 0xF407 = 여는 작은따옴표 ‘ (7번)
def split_units(par, mode):
    """줄 바꿈 단위로 나눈다: (시작, 끝, 공백인가).  word: 공백 사이 낱말 / char: 글자 하나 / mix: 한글 글자 하나, 영문 낱말"""
    units, i, n = [], 0, len(par)
    while i < n:
        ch = par[i]
        if ch == ' ':
            j = i
            while j < n and par[j] == ' ': j += 1
            units.append((i, j, True))
        elif mode == 'char': j = i + 1
        elif mode == 'word' or islat(ch):
            j = i
            while j < n and par[j] != ' ' and (mode == 'word' or islat(par[j])): j += 1
        else: j = i + 1
        if units and not units[-1][2] and units[-1][1] == i and ch in CLOSE_P and mode != 'word' and ch != ' ':
            units[-1] = (units[-1][0], j, False)               # 닫는 문장부호는 앞 글자에 붙여 줄 머리에 오지 않게 함
        elif ch != ' ' and mode != 'word' and units and not units[-1][2] and units[-1][1] == i and units[-1][1] - units[-1][0] == 1 and par[i-1] in OPEN_P:
            units[-1] = (units[-1][0], j, False)               # 여는 괄호는 줄 끝에 홀로 남지 않고 다음 글자와 함께 넘어간다 (원본 화면과 대조)
        elif ch != ' ': units.append((i, j, False))
        i = j
    return units
def wrap_ranges(par, avail, first_avail, mode='mix'):
    res, s, w, lim, has = [], 0, 0, first_avail, False
    for a, b, sp in split_units(par, mode):
        uw = sum(cw_of(par[k]) for k in range(a, b))
        if sp: w += uw; continue                               # 줄 끝의 공백은 칸을 넘어도 그대로 둔다
        if has and w + uw > lim: res.append((s, a)); s = a; w = 0; lim = avail; has = False
        if w + uw > lim:                                       # 낱말이 한 줄보다 길면 글자 단위로 자른다
            for k in range(a, b):
                c = cw_of(par[k])
                if w + c > lim and k > s: res.append((s, k)); s = k; w = 0; lim = avail
                w += c
        else: w += uw
        has = True
    res.append((s, len(par)))
    return res

# ---------- 그리기 ----------
def squeeze16(bits):
    """16 x 16 점 글자(비트 정수)를 가로 8점으로 줄인다"""
    rows = [[(bits >> (255 - r * 16 - c)) & 1 for c in range(16)] for r in range(16)]; v = 0
    for r in rows:
        for c in range(8): v = (v << 1) | (1 if r[2 * c] + r[2 * c + 1] else 0)
    return v
class Canvas:
    def __init__(self, fonts, hanja):
        self.f, self.hanja = fonts, hanja
        self.im = Image.new('RGB', (W, H), BG)
        self.masks, self.gcache, self.minis = {}, {}, {}
        self.ruler = Image.new('L', (W, 18))
        self.ruler.putdata([255 if (int(h, 16) >> (639 - x)) & 1 else 0 for h in RULER_HEX for x in range(640)])
        self.ruler.paste(0, (0, 3, W, 6))                  # 탭 표시(▼, 3~5줄)는 지우고 탭 목록으로 따로 그린다
        self.ruler.paste(0, (1, 8, 5, 15)); self.ruler.paste(0, (553, 8, 557, 15))
        self.ruler.paste(255, (557, 14, 558, 17))             # 오른쪽 끝을 옮기면 그 자리에 눈금 잔금이 남는다 (원본 화면)      # 왼쪽 끝 [ 과 오른 끝 ] 도 문단 값에 따라 따로 그린다
        self.ox = self.oy = 0                                  # 눈금자 표시(꺾쇠·탭)를 그릴 때 더하는 원점 (나눈 화면의 창 위치, 가로 스크롤)
        rw = self.ruler_w = Image.new('L', (W + 400, 18), 0); rw.paste(self.ruler, (0, 0))      # 가로 스크롤할 때 80칸 너머까지 이어지는 눈금자 (눈금 간격 8.7158점: 원본 화면에서 맞춘 값)
        rw.paste(255, (640, 0, W + 400, 1)); rw.paste(255, (640, 17, W + 400, 18))
        k = 73
        while True:
            k += 1; x = int(8.7158 * k + 0.05)
            if x >= W + 400: break
            if x >= 640:
                rw.paste(255, (x, 14, x + 1, 17))
                if k % 5 == 0: rw.paste(255, (x, 9, x + 1, 14))                  # 5칸마다 큰 눈금
        rw.paste(255, (658, 8), self.ruler.crop((442, 8, 447, 15))); rw.paste(255, (665, 8), self.ruler.crop((225, 8, 232, 15)))      # 큰 눈금 옆의 숫자 15
    BR_L = [(0, 1, 5)] + [(i, 1, 3) for i in range(1, 6)] + [(6, 1, 5)]               # (줄, 시작, 끝+1): 8번째 줄부터 7줄
    BR_R = [(0, 1, 5)] + [(i, 3, 5) for i in range(1, 6)] + [(6, 1, 5)]
    BR_I = [(0, 4, 6), (1, 3, 5), (2, 3, 5), (3, 1, 4), (4, 3, 5), (5, 3, 5), (6, 4, 6)]
    def bracket(self, col, shape):
        if not 0 <= col < 80: return
        x0, y0 = self.ox + col * 8, self.oy
        self.rect(x0, y0 + 14, x0 + 8, y0 + 17, BG)          # 표시가 앉는 칸의 눈금 잔금은 지운다 (원본 화면과 대조)
        for r, a, b in shape: self.rect(x0 + a, y0 + 8 + r, x0 + b, y0 + 9 + r, FG)
    def tab_mark(self, col, inv=False):
        x = self.ox + col * 8 + 1; y = self.oy; c = BG if inv else FG
        self.rect(x, y + 3, x + 6, y + 4, c); self.rect(x + 1, y + 4, x + 5, y + 5, c); self.rect(x + 2, y + 5, x + 4, y + 6, c)
    def mask(self, bits, w, h, par=-1, bold=False):
        k = (bits, w, h, par, bold)
        if k not in self.masks:
            m = Image.new('L', (w, h)); n = w*h
            m.putdata([255 if ((bits >> (n-1-i)) & 1) and (par < 0 or ((i % w) + (i // w) + par) % 2 == 0) else 0 for i in range(n)])
            if bold:
                m2 = Image.new('L', (w+1, h)); m2.paste(m, (0, 0))
                sh = Image.new('L', (w+1, h)); sh.paste(m, (1, 0))
                m = ImageChops.lighter(m2, sh)
            self.masks[k] = m
        return self.masks[k]
    def glyph(self, ch, fnt=0):
        key = (ch, fnt)
        if key in self.gcache: return self.gcache[key]
        if ch == HONG: return (HONG_BITS, 16)                  # '아래아 한' 글자는 원본 화면의 메뉴 줄 모양 그대로
        fk, fe = fnt & 15, (fnt >> 4) & 15
        f, o = self.f, ord(ch)
        if fnt & DJ and getattr(f, 'dj', None) and (0xAC00 <= o <= 0xD7A3 or 0x3131 <= o <= 0x3163):
            ks = dj_text(ch)
            if ks != ch: r = (f.dj.bits(ks), 16); self.gcache[key] = r; return r
        if fnt & OES and OESM.is_jamo(ch):                     # 최현배 풀어쓰기: 낱자 한 칸(반각). 글꼴이 없으면 한글 호환 자모를 반으로 찌그러뜨려 보인다
            if getattr(f, 'oes', None): r = (f.oes.bits(ch, bool(fnt & OESC), var=oes_var(fnt)), 8)
            else: r = (squeeze16(self.glyph(ch, fnt & 0xFF)[0]), 8)
            self.gcache[key] = r; return r
        if o < 0x80: r = (f.ascii(ch, fe) if o >= 0x20 else 0, 8)
        elif ch in EXT_U2C: r = (f.ascii(chr(EXT_U2C[ch]), fe), 8)
        elif ch == FNNO: r = (f.ascii('?', 0), 8)
        elif ch in HALF: r = (f.special(ch), 8)
        elif ch in MARK_IDX: r = (f.asc[MARK_IDX[ch]], 8)
        elif f.sp2 is not None and hidx(ch) is not None: r = (f.sp2[hidx(ch)], 8)
        elif LN.lidx(ch) is not None: st, kd = LN.lidx(ch); r = (LN.GLYPHS[st][kd], 8)
        elif f.sp1 is not None and zidx(ch) is not None: r = (f.sp1[zidx(ch)], 16)
        elif PIC0 <= o < PIC0 + 128: r = (0, 8)                  # 그림 표식: 글자 자리는 빈 칸 (그림은 줄 전체에 따로 그린다)
        elif 0xFA00 <= o < 0xFE00: r = (0, 8)                  # 반각 사용자 정의 글자 (USER SFT가 비어 있어 빈 칸)
        elif ch == '×': r = (X_GLYPH, 8)
        elif ch == '○': r = (O_GLYPH, 8)
        elif 0xAC00 <= o <= 0xD7A3: r = (f.syllable(u2code(ch), fk) or 0, 16)
        elif ch in REV: r = (f.syllable(REV[ch], fk) or 0, 16)
        elif 0x3131 <= o <= 0x3163 or o in (0x318D, 0x318E) or o in R.OLD_CHO_C or o in R.OLD_JUNG_V:
            r = (f.jamo(ch, fk), 16)
        elif 0x3041 <= o <= 0x3093 or 0x30A1 <= o <= 0x30F6: r = (f.kana(ch, fk), 16)
        else:
            r = (0, 16)
            if self.hanja:
                try:
                    b = ch.encode('euc_kr')
                    if len(b) == 2 and 0xCA <= b[0] <= 0xFD:
                        idx = (b[0]-0xCA)*94 + (b[1]-0xA1)
                        if idx < len(self.hanja): r = (self.hanja[idx], 16)
                except UnicodeEncodeError: pass
        r = (str(ch) and r)
        self.gcache[key] = r
        return r
    def raw(self, idx): return (self.f.asc[idx], 8)        # ASCII.SFT의 특수 글리프(0: 가운데 점, 13: 문단 끝 ¶)
    def clear(self): self.im.paste(BG, (0, 0, W, H))
    def rect(self, x0, y0, x1, y1, color):          # [x0,x1) x [y0,y1)
        if x1 > x0 and y1 > y0: self.im.paste(color, (x0, y0, x1, y1))
    def cell(self, x, y, ch, a=0, inv=False, dim=False, raw=None, fnt=0):
        """글자 하나를 그린다. 속성(진하게·밑줄·확대·음영·역상)을 반영. 폭(픽셀)을 돌려준다."""
        if fnt & OESI: return 0
        if not MARKS_ON and is_ctl(ch): return 0
        bits, w = raw or self.glyph(ch, fnt)
        sx = 2 if a & A_WIDE else 1; sy = 2 if a & A_TALL else 1
        cw, chh = w*sx, 16*sy
        inv = inv ^ bool(a & A_INV)
        if inv: self.rect(x, y, x+cw, y+chh, FG)
        if a & A_SHADE:                                       # 블록으로 고른 음영 글자는 칸 전체가 뒤집혀(DOSBox 캡처와 대조) 바탕 점무늬가 서로 바뀐다
            k = ('sh', cw, chh, (x+y) & 1)
            if k not in self.masks:
                m = Image.new('L', (cw, chh)); m.putdata([255 if (i % cw + i // cw + k[3]) % 2 == 0 else 0 for i in range(cw*chh)])
                self.masks[k] = m
            self.im.paste(BG if inv else FG, (x, y), self.masks[k])
        if bits:
            m = self.mask(bits, w, 16, (x + y) & 1 if dim else -1, bool(a & A_BOLD))
            if sx > 1 or sy > 1: m = m.resize((m.width*sx, m.height*sy), Image.NEAREST)
            if a & (A_OUT | A_SHADOW): self.im.paste(BG if inv else FG, (x, y - 1), shape_fx(m, a))
            else: self.im.paste(BG if inv else FG, (x, y), m)
        if a & A_UL: self.rect(x, y+chh-1, x+cw, y+chh, BG if inv else FG)
        return cw
    def draw_char(self, x, y, ch, inv=False, dim=False): return self.cell(x, y, ch, 0, inv, dim)
    def text(self, x, y, s, inv=False, dim=False):
        for ch in s: x += self.cell(x, y, ch, 0, inv, dim)
        return x
    def strw(self, s): return sum(self.glyph(c)[1] for c in s)
    def frame(self, x0, y0, x1, y1):
        """y1 = 아래 테두리 행.  오른쪽·아래에 2픽셀 그림자."""
        self.rect(x0, y0, x1+1, y1+1, BG)
        self.rect(x0, y0, x1+1, y0+1, FG); self.rect(x0, y0, x0+1, y1+1, FG)
        self.rect(x1, y0, x1+1, y1+2, FG); self.rect(x0, y1, x1+3, y1+1, FG)
        self.rect(x1+1, y0+2, x1+2, y1+2, FG); self.rect(x1+2, y0+3, x1+3, y1+2, FG); self.rect(x0+2, y1+1, x1+3, y1+2, FG)
    def center_x(self, x0, x1, s): return x0 + ((x1 - x0 + 1) - self.strw(s)) // 2
    def mini(self, x, y, ch, a, wcols, fnt=0):
        """인쇄 미리보기용 축소 글자 (칸당 3.3픽셀 x 줄당 5픽셀)"""
        bits, w = self.glyph(ch, fnt)
        if not bits: return
        wide = bool(a & A_WIDE); tall = bool(a & A_TALL)
        mw = max(1, round(wcols * 3.69) - 1); mh = 10 if tall else 5
        k = (bits, w, mw, mh)
        if k not in self.minis:
            m = self.mask(bits, w, 16).resize((mw, mh), Image.BOX).point(lambda v: 255 if v > 60 else 0)
            self.minis[k] = m
        self.im.paste(FG, (x, y), self.minis[k])


class PrintCanvas(Canvas):
    """PDF용 쪽 그림: 화면 한 칸(8 x 16)을 24핀 글꼴 한 칸(14 x 24점)으로 그린다. 좌표와 돌려주는 폭은 화면 칸 단위 그대로,
    그림은 가로 7/4배, 세로 3/2배 점으로 그려진다 (PDF에서 같은 쪽 크기로 맞춘다). PFT에 없는 글자는 화면 글꼴을 부드럽게 키워 쓴다."""
    SX, SY = 7 / 4, 3 / 2
    def __init__(self, fonts, hanja, pft, size):
        super().__init__(fonts, hanja)
        self.pft = pft; self.hm = {}; self.im = Image.new('RGB', (round(size[0] * self.SX), round(size[1] * self.SY)), BG)
    def X(self, x): return round(x * self.SX)
    def Y(self, y): return round(y * self.SY)
    def rect(self, x0, y0, x1, y1, color):
        if x1 > x0 and y1 > y0:
            X0, Y0 = self.X(x0), self.Y(y0)
            self.im.paste(color, (X0, Y0, max(X0 + 1, self.X(x1)), max(Y0 + 1, self.Y(y1))))
    def put_pic(self, pic, bx, y, bw, bh):
        im, dx, dy = pic_scaled(pic, round((bw - 2) * self.SX), round((bh - 2) * self.SY), True)
        self.im.paste(pic_tint(im, FG, BG), (self.X(bx + 1) + dx, self.Y(y + 1) + dy))
    def hmask(self, ch, fnt, w, bits, raw):
        """글자 하나의 점 그림(가로 w*7/4, 세로 24)"""
        key = (ch, fnt, w, bits) if raw else (ch, fnt)
        if key in self.hm: return self.hm[key]
        cw = w * 7 // 4; m = None; o = ord(ch)
        special = raw or ch in (HONG, '×', '○', FNNO) or ch in MARK_IDX or ch in REV or LN.lidx(ch) is not None or PIC0 <= o < PIC0 + 128 or 0xFA00 <= o < 0xFE00
        if fnt & DJ and getattr(self.f, 'dj', None) and (0xAC00 <= o <= 0xD7A3 or 0x3131 <= o <= 0x3163):
            ks = dj_text(ch)
            if ks != ch: m = self.f.dj.mask(ks, cw, 24)
        if fnt & OES and OESM.is_jamo(ch) and getattr(self.f, 'oes', None): m = self.f.oes.mask(ch, bool(fnt & OESC), cw, 24, var=oes_var(fnt))
        if self.pft and not special and m is None:
            pm = self.pft.mask(ch, fnt & 15, (fnt >> 4) & 15)
            if pm is not None:
                m = Image.new('L', (cw, 24), 0); m.paste(pm, ((cw - pm.width) // 2, 0))      # 24점 글자는 28점 칸 가운데에
        if m is None:
            if not bits: m = Image.new('L', (cw, 24), 0)
            else:
                src = self.mask(bits, w, 16)
                m = src.resize((cw, 24), Image.NEAREST if LN.lidx(ch) is not None or raw else Image.BILINEAR)
                if not (LN.lidx(ch) is not None or raw): m = m.point(lambda v: 255 if v > 150 else 0)
        self.hm[key] = m; return m
    def cell(self, x, y, ch, a=0, inv=False, dim=False, raw=None, fnt=0):
        if not MARKS_ON and is_ctl(ch): return 0
        if fnt & OESI: return 0
        bits, w = raw or self.glyph(ch, fnt)
        sx = 2 if a & A_WIDE else 1; sy = 2 if a & A_TALL else 1
        cw = w * sx; X, Y = self.X(x), self.Y(y); DW, DH = cw * 7 // 4, 24 * sy
        inv = inv ^ bool(a & A_INV)
        if inv: self.im.paste(FG, (X, Y, X + DW, Y + DH))
        elif a & A_SHADE:
            k = ('psh', DW, DH, (X + Y) & 1)
            if k not in self.masks:
                m = Image.new('L', (DW, DH)); m.putdata([255 if (i % DW + i // DW + k[3]) % 2 == 0 else 0 for i in range(DW * DH)]); self.masks[k] = m
            self.im.paste(FG, (X, Y), self.masks[k])
        m = self.hmask(ch, fnt, w, bits, raw)
        if bits or self.pft:
            if a & A_BOLD:
                m2 = Image.new('L', (m.width + 1, m.height)); m2.paste(m, (0, 0)); sh = Image.new('L', (m.width + 1, m.height)); sh.paste(m, (1, 0)); m = ImageChops.lighter(m2, sh)
            if sx > 1 or sy > 1: m = m.resize((m.width * sx, m.height * sy), Image.NEAREST)
            if a & (A_OUT | A_SHADOW): self.im.paste(BG if inv else FG, (X, Y - 2), shape_fx(m, a, 2, 2))
            else: self.im.paste(BG if inv else FG, (X, Y), m)
        if a & A_UL: self.im.paste(BG if inv else FG, (X, Y + DH - 2, X + DW, Y + DH))
        return cw


# ---------- 테트리스 (한 메뉴의 TETRIS 자리. 원본 TETRIS.EXE가 없어서 같은 화면 틀로 새로 만든 것) ----------
import random
PIECES = {   # 각 블록의 칸 좌표 (행렬 크기 n, 칸 목록)
    'I': (4, [(0,1),(1,1),(2,1),(3,1)]), 'O': (2, [(0,0),(1,0),(0,1),(1,1)]),
    'T': (3, [(1,0),(0,1),(1,1),(2,1)]), 'S': (3, [(1,0),(2,0),(0,1),(1,1)]),
    'Z': (3, [(0,0),(1,0),(1,1),(2,1)]), 'J': (3, [(0,0),(0,1),(1,1),(2,1)]),
    'L': (3, [(2,0),(0,1),(1,1),(2,1)]),
}
ORDER = 'IOTSZJL'
CELL, BW, BH, BX, BY = 20, 10, 20, 220, 40

class Tetris:
    def __init__(self):
        self.board = [[None] * BW for _ in range(BH)]
        self.bag = []; self.score = 0; self.lines = 0; self.level = 1; self.high = 0
        self.over = False; self.paused = False; self.acc = 0.0
        self.next = self.draw_piece(); self.spawn()
    def draw_piece(self):
        if not self.bag: self.bag = list(ORDER); random.shuffle(self.bag)
        return self.bag.pop()
    def cells(self, name, rot, x, y):
        n, base = PIECES[name]; out = base
        for _ in range(rot % 4): out = [(n - 1 - cy, cx) for cx, cy in out]
        return [(x + cx, y + cy) for cx, cy in out]
    def ok(self, name, rot, x, y):
        for cx, cy in self.cells(name, rot, x, y):
            if cx < 0 or cx >= BW or cy >= BH or (cy >= 0 and self.board[cy][cx] is not None): return False
        return True
    def spawn(self):
        self.cur = self.next; self.next = self.draw_piece(); self.rot = 0
        self.x = (BW - PIECES[self.cur][0]) // 2; self.y = -1 if self.cur != 'I' else -1
        if not self.ok(self.cur, self.rot, self.x, self.y): self.over = True; self.high = max(self.high, self.score)
    def move(self, dx):
        if self.ok(self.cur, self.rot, self.x + dx, self.y): self.x += dx; return True
        return False
    def rotate(self, d=1):
        for kick in (0, -1, 1, -2, 2):
            if self.ok(self.cur, self.rot + d, self.x + kick, self.y): self.rot = (self.rot + d) % 4; self.x += kick; return
    def click(self):
        """마우스: 쉬기 / 다시 시작 (게임이 끝났을 때)"""
        if self.over: hi = self.high; self.__init__(); self.high = hi
        else: self.paused = not self.paused
    def step(self):
        if self.ok(self.cur, self.rot, self.x, self.y + 1): self.y += 1; return True
        self.lock(); return False
    def lock(self):
        for cx, cy in self.cells(self.cur, self.rot, self.x, self.y):
            if cy >= 0: self.board[cy][cx] = ORDER.index(self.cur)
        full = [r for r in range(BH) if all(c is not None for c in self.board[r])]
        for r in full: del self.board[r]; self.board.insert(0, [None] * BW)
        self.score += [0, 100, 300, 500, 800][len(full)] * self.level; self.lines += len(full)
        self.level = 1 + self.lines // 10; self.spawn()
    def drop(self):
        n = 0
        while self.ok(self.cur, self.rot, self.x, self.y + 1): self.y += 1; n += 1
        self.score += n; self.lock()
    def interval(self): return max(0.07, 0.8 - 0.07 * (self.level - 1))
    def tick(self, dt):
        if self.over or self.paused: return
        self.acc += dt
        while self.acc >= self.interval() and not self.over:
            self.acc -= self.interval(); self.step()
    def key(self, k):
        """True면 게임 종료(편집기로 돌아감)"""
        if k == Qt.Key_Escape: return True
        if self.over:
            if k in (Qt.Key_Return, Qt.Key_Enter, Qt.Key_Space): hi = self.high; self.__init__(); self.high = hi
            return False
        if k == Qt.Key_P: self.paused = not self.paused; return False
        if self.paused: return False
        if k == Qt.Key_Left: self.move(-1)
        elif k == Qt.Key_Right: self.move(1)
        elif k in (Qt.Key_Up, Qt.Key_5): self.rotate()
        elif k == Qt.Key_Down: self.rotate(-1)                  # 아래 키: 거꾸로 돌리기
        elif k == Qt.Key_Space: self.drop()
        return False
    def draw_cell(self, cv, x, y, t):
        cv.rect(x, y, x + CELL - 1, y + CELL - 1, FG) if t in (0,) else None
        if t == 1: cv.rect(x, y, x+CELL-1, y+CELL-1, FG); cv.rect(x+3, y+3, x+CELL-4, y+CELL-4, BG)
        elif t == 2: cv.rect(x, y, x+CELL-1, y+CELL-1, FG); cv.rect(x+2, y+2, x+CELL-3, y+CELL-3, BG); cv.rect(x+6, y+6, x+CELL-7, y+CELL-7, FG)
        elif t in (3, 4, 5):
            for j in range(CELL - 1):
                for i in range(CELL - 1):
                    if (t == 3 and (i + j) % 2 == 0) or (t == 4 and j % 2 == 0) or (t == 5 and i % 2 == 0): cv.rect(x+i, y+j, x+i+1, y+j+1, FG)
            cv.rect(x, y, x+CELL-1, y+1, FG); cv.rect(x, y+CELL-2, x+CELL-1, y+CELL-1, FG)
        elif t == 6:
            cv.rect(x, y, x+CELL-1, y+CELL-1, FG); cv.rect(x+1, y+1, x+CELL-2, y+CELL-2, BG)
            for i in range(2, CELL - 3): cv.rect(x+i, y+i, x+i+2, y+i+1, FG); cv.rect(x+CELL-2-i, y+i, x+CELL-i, y+i+1, FG)
    def draw(self, cv):
        cv.clear()
        cv.rect(0, 0, W, 18, FG); cv.text(cv.center_x(0, W-1, '테트리스'), 0, '테트리스', inv=True)
        cv.frame(BX - 4, BY - 4, BX + BW*CELL + 3, BY + BH*CELL + 3)
        for r in range(BH):
            for c in range(BW):
                if self.board[r][c] is not None: self.draw_cell(cv, BX + c*CELL, BY + r*CELL, self.board[r][c])
        if not self.over:
            for cx, cy in self.cells(self.cur, self.rot, self.x, self.y):
                if cy >= 0: self.draw_cell(cv, BX + cx*CELL, BY + cy*CELL, ORDER.index(self.cur))
        lx = 30
        cv.text(lx, 60, '점  수'); cv.text(lx + 8, 80, '%d' % self.score)
        cv.text(lx, 112, '줄  수'); cv.text(lx + 8, 132, '%d' % self.lines)
        cv.text(lx, 164, '단  계'); cv.text(lx + 8, 184, '%d' % self.level)
        cv.text(lx, 216, '최고점수'); cv.text(lx + 8, 236, '%d' % self.high)
        nx = 470; cv.text(nx, 60, '다음 블록'); cv.frame(nx, 84, nx + 100, 84 + 80)
        n, cells = PIECES[self.next]
        for cx, cy in cells: self.draw_cell(cv, nx + 10 + (4 - n) * 10 + cx*20 - 0, 94 + cy*20 + (10 if n == 4 else 0), ORDER.index(self.next))
        help_ = ['좌우 키    옮기기', '위 키      돌리기', '아래 키    거꾸로 돌리기', '스페이스   한번에 내리기', 'P, 클릭    쉬기/다시', 'Esc       끝내기']
        for i, s in enumerate(help_): cv.text(20, 300 + i*18, s)
        if self.paused or self.over:
            msg = '쉬는 중 (P / 클릭)' if self.paused else '게임 끝  (Enter / 클릭: 다시)'
            w = cv.strw(msg) + 32; x0 = BX + (BW*CELL - w)//2
            cv.frame(x0, 210, x0 + w, 262); cv.text(x0 + 16, 228, msg)
        cv.rect(0, STATUS_Y, W, STATUS_Y + 1, FG)

# ---------- 편집기 ----------
ABOUT = ['@about']          # '아래아한글 이란' 상자: 본문은 아래 draw_msg가 원본 상자(340 x 164)와 같은 틀에 그린다
def about_lines():
    return [HONG + '글 1.20을 재현한 Python GUI 프로그램', '실무용이 아닌, 취미로 만든 것입니다', '', '더 나은 작품을 기대하면서...', 'retroWP89 ' + VERSION + '  (c) Nova de Hi, MIT']
def app_icon():
    """앱 아이콘: retrowp89.ico (이 파일 옆 또는 자원 폴더). 없으면 None"""
    here = os.path.dirname(os.path.abspath(__file__))
    for d in (here, os.path.join(here, 'hwpres')):
        p = os.path.join(d, 'retrowp89.ico')
        if os.path.exists(p): return QIcon(p)
    return None
class Editor(QWidget):
    def __init__(self, hwpdir, path=None, scale=2, docdir=None):
        """hwpdir: 글꼴·도움말 등 자원 폴더, docdir: 문서를 읽고 쓰는 폴더 (기본은 실행한 폴더)"""
        super().__init__()
        self.res, self.dir, self.scale = hwpdir, docdir or os.getcwd(), scale
        fonts = R.Fonts(hwpdir); fonts.dj = DJF.find_dj(hwpdir); fonts.oes = OESM.find_oes(hwpdir)      # 직결 글꼴(direct.ttf): 있으면 직결 한글을 이것으로 그린다
        hp = os.path.join(hwpdir, 'HANJA.SFT')
        hanja = R.load_sft(hp)[0] if os.path.exists(hp) else None
        self.cv = Canvas(fonts, hanja)
        self.pfts = {}                                       # 24핀 프린터 글꼴 (HANGUL1/2 따로): 있으면 PDF 출력에 쓴다. 인쇄 > 인쇄옵션 > 자형 대치에서 고른다
        self.paras = [Para()]; self.cur = (0, 0); self.want = 0
        self.mail_file = ''; self.sort_opt = ''
        self.hkb = 0; self.ekb = 0; self.gjm = 0; self.t23 = []; self.t23_n = 0; self.go_warned = False            # 한글 자판(HKB 번호), 영문 자판(EKB 번호)
        self.hangul = False; self.ja = None; self.zen = None; self.kbd = None; self.rbuf = ''; self.insert = True; self.comp = None; self.cur_attr = 0; self.cur_font = 0
        self.top = 0; self.path = None; self.last_del = None; self.last_op = None; self._op_set = False; self.last_menu = 1      # F10은 마지막으로 열었던 메뉴에서 열린다 (처음에는 서류철)
        self.menu = None; self.msg = None; self.help = None; self.help_top = 0
        self.paper = DEF_PAPER; self.margin = dict(DEF_MARGIN); self.custom = list(CUSTOM_MM)      # 용지 종류, 여백(mm), 사용자 정의 용지(폭, 길이)
        self.md_ok = False; self.inverted = False; self.clock = True; self.ruler_on = True                     # 화면 설정: 배경색 바꿈(흰 바탕에 파란 글자), 시계 표시
        self.tabs = list(DEF_TABS); self.tabmode = None              # 탭 위치(문서 속성), 탭설정 중 상태
        self.pf_clip = None; self.cf_clip = None                      # 복사해 둔 문단 모양, 글자 모양(속성, 글꼴)
        self.popt = dict(DEF_POPT)                                   # 인쇄 상자의 나머지 설정 (문서에는 저장하지 않음)
        if PFT_MODE in ('1', '2'): self.popt['hg'] = int(PFT_MODE)   # --pft 1|2: 처음 고른 자형 (auto는 HANGUL1)
        self.xtra = {}; self.remarks = ''; self.dialog = None; self.saved = None; self.prefix = None; self.find_text = ''; self.find_opt = ''; self.repl_text = ''; self.repl_opt = ''; self.confirm = None; self.rep = None; self.drw = None; self.line_style = 0; self.quit_ask = False; self.quit_after = False; self.clean_sig = None
        self.anchor = None; self.clip = None; self.clip_text = ''; self._marks = False; self.preview = False
        self.game = None; self.gtimer = QTimer(self); self.gtimer.timeout.connect(self.game_tick); self.gtime = 0.0
        self.hdic = None; self.fonts = {'K': '명조', 'E': '', 'J': ''}; self.out_dir = '화면'
        self.blink = True
        self.phrases = self.load_phrases(); self.hs = 0; self.wins = None; self.hfe = None; self.rsz = None; self._g = None; self.after = 'quit'      # 가로 스크롤(칸), 나눈 화면, 크기 조절 중 상태
        self.sbw = 7 * scale; self.mdrag = None                  # 오른쪽 스크롤바 폭(화면 점), 마우스 끌기 상태
        self.setFixedSize(W*scale + self.sbw, H*scale); self.setFocusPolicy(Qt.StrongFocus)
        self.setAttribute(Qt.WA_InputMethodEnabled, False)   # OS 한글 입력기를 거치지 않고 키를 직접 받는다
        self.setWindowTitle('retroWP89 ' + VERSION)
        ic = app_icon()
        if ic: self.setWindowIcon(ic)
        t = QTimer(self); t.timeout.connect(self.tick); t.start(500)
        self.paras = [Para()]; self.cur = (0, 0); self.lines = []; self.top = 0; self.path = None; self.page_no = 1; self.hf = hf_fresh(); self.pv = 0
        if path: self.load(path)
        self.relayout(); self.redraw(); self.clean_sig = self.doc_sig()

    # ----- 파일 -----
    def load(self, path):
        rp = None; hcur = (0, 0); self.hf = hf_fresh()
        try:
            if path.lower().endswith('.hwp'):
                paras = []; self.remarks = ''; self.paper = DEF_PAPER; self.margin = dict(DEF_MARGIN); self.tabs = list(DEF_TABS)
                rp, self.remarks, hcur, hmg = R.read_hwp_ex(path)
                if hmg and all(0 <= v <= 100 for v in hmg): self.margin = dict(zip(MARGIN_KEYS, hmg))
                def conv(p):
                    q = Para(ac(code_to_char(it) if isinstance(it, int) else it) for it in p)
                    f = getattr(p, 'fmt', None)
                    if f: q.fmt = dict(DEF_FMT, **f) if any(DEF_FMT.get(k) != v for k, v in f.items()) else None
                    return q
                paras = [conv(p) for p in rp]
                for k, ns in enumerate(getattr(rp, 'notes', ())): self.hf[128 + k] = (0, [conv(p) for p in ns])      # 2.10의 각주 본문
            elif path.lower().endswith(EXT):
                paras, head = read_r89wp(path); self.remarks = head.get('remarks', '')
                self.paper = head.get('paper') if head.get('paper') in PAPERS else DEF_PAPER
                pm = head.get('paper_mm'); self.custom = [int(v) for v in pm] if isinstance(pm, list) and len(pm) == 2 and all(isinstance(v, (int, float)) and 30 <= v <= 600 for v in pm) else list(CUSTOM_MM)
                m = head.get('margin') if isinstance(head.get('margin'), dict) else {}
                self.margin = {k: (m[k] if isinstance(m.get(k), (int, float)) and 0 <= m[k] <= 100 else v) for k, v in DEF_MARGIN.items()}
                t = head.get('tabs'); self.tabs = sorted(set(t)) if isinstance(t, list) and all(isinstance(c, int) and 0 <= c < 80 for c in t) else list(DEF_TABS)
                self.hf = hf_from_json(head.get('hf'))
            else:
                self.remarks = ''; self.paper = DEF_PAPER; self.margin = dict(DEF_MARGIN); self.tabs = list(DEF_TABS)
                raw = open(path, 'rb').read()
                try: txt = raw.decode('utf-8')
                except UnicodeDecodeError: txt = raw.decode('cp949', 'replace')
                paras = [Para(ac(c) for c in l) for l in txt.replace('\r', '').split('\n')]
            self.paras = paras or [Para()]; self.cur = (0, 0); self.top = 0; self.hs = 0; self.path = path; self.comp = None; self.anchor = None; self.page_no = 1
            if path.lower().endswith('.hwp') and hcur != (0, 0):
                self.cur = (min(hcur[0], len(self.paras) - 1), min(hcur[1], len(self.paras[min(hcur[0], len(self.paras) - 1)])))      # 문서에 저장된 마지막 커서 위치를 되살린다
                self.relayout(); self.want = self.col_of(self.cur_line(), self.cur[1]); self.scroll_to_cursor()
            self.relayout()                                      # 새 문단으로 배치를 다시 만든 뒤에야 안내창을 그릴 수 있다
            info = getattr(rp, 'info', None)                     # V2.10: 재현 대상이 아닌 개체는 건너뛰고 알려 준다
            if info and (info['skipped'] or info['stop']):
                ls = [', '.join('%s %d개' % kv for kv in info['skipped'].items()) + '는 건너뛰었습니다'] if info['skipped'] else []
                if info['stop']: ls += ['여기서부터는 읽지 못했습니다', info['stop'][:50]]
                self.show_msg(ls)
        except Exception as e:
            if self.cur[0] >= len(self.paras) or self.cur[1] > len(self.paras[self.cur[0]]): self.cur = (0, 0)
            try: self.relayout()
            except Exception: self.paras = [Para()]; self.cur = (0, 0); self.relayout()
            self.show_msg(['파일을 읽을 수 없습니다', str(e)[:50]])
        else: self.dir = os.path.dirname(os.path.abspath(path))      # 불러온 파일의 폴더가 작업 폴더가 된다 (저장·새이름으로 저장·불러오기 모두)
        self.clean_sig = self.doc_sig()
    def doc_sig(self):
        """저장해야 할 문서 내용의 지문: 글자(속성·글꼴), 문단 모양, 덧붙이는 말, 용지, 여백, 탭"""
        paras = self.saved['doc'][0] if self.dialog and self.saved else self.paras
        body = tuple((tuple((str(c), at(c), fo(c)) for c in p), repr(sorted((pfmt(p) or {}).items()))) for p in paras if not getattr(p, 'auto', False))
        sg = lambda ps: None if ps is None else tuple((tuple((str(c), at(c), fo(c)) for c in q), repr(sorted((pfmt(q) or {}).items()))) for q in ps)
        used = hf_used(paras)
        hf = tuple((i, self.hf[i][0], sg(self.hf[i][1]), (hash(self.hf[i][1].pic['data']), self.hf[i][1].pic.get('cols')) if getattr(self.hf[i][1], 'pic', None) else None) for i in sorted(used) if i in self.hf)
        return (body, self.remarks, self.paper, tuple(self.custom), tuple(sorted(self.margin.items())), tuple(self.tabs), hf)
    def is_dirty(self):
        self.commit(); return self.doc_sig() != self.clean_sig
    def any_dirty(self):
        """나눈 화면이면 숨은 창의 문서까지 본다"""
        if self.is_dirty(): return True
        if not self.wins: return False
        self.swap_state()
        try: return self.is_dirty()
        finally: self.swap_state()
    def request_quit(self):
        """끝내기: 저장 안 한 내용이 있으면 먼저 저장할지 묻는다"""
        if self.hfe: self.hf_close()
        if self.wins: self.wins['qdone'] = False
        if self.any_dirty():
            self.after = 'quit'
            if not self.is_dirty(): self.wins['qdone'] = True; self.other_win()      # 이 창은 깨끗하고 다른 창만 바뀌었으면 그 창부터 묻는다
            self.quit_ask = True; self.redraw()
        else: self.do_quit()
    def do_quit(self):
        w = self.wins
        if w and not w.get('qdone'):                                 # 두 창 중 아직 묻지 않은 창이 바뀌었으면 그 창도 묻는다
            w['qdone'] = True
            if self.dirty_other():
                self.other_win(); self.after = 'quit'; self.quit_ask = True; return self.redraw()
        self.quit_ok = True; QApplication.quit()
    def dirty_other(self):
        self.swap_state()
        try: return self.is_dirty()
        finally: self.swap_state()
    def do_new(self):
        self.paras = [Para()]
        self.cur = (0, 0)
        self.hs = 0
        self.path = None
        self.remarks = ''
        self.paper = DEF_PAPER
        self.custom = list(CUSTOM_MM)
        self.margin = dict(DEF_MARGIN)
        self.tabs = list(DEF_TABS)
        self.top = 0
        self.anchor = None
        self.page_no = 1
        self.hf = hf_fresh()
        self.relayout()
        self.redraw()
        self.clean_sig = self.doc_sig()
    def finish(self):
        """질문(저장할까요?)이 끝난 뒤: 끝내기였으면 끝내고, 화면 닫기였으면 이 창을 닫는다"""
        m, self.after = self.after, 'quit'; self.quit_after = False
        if m == 'close': self.do_close()
        elif m == 'new': self.do_new()
        elif m == 'toc': self.open_dialog('tocm')                    # 저장 질문 뒤에 목차 만들기를 이어 한다
        else: self.do_quit()
    def quit_key(self, k):
        if k == Qt.Key_Escape:
            self.quit_ask = False; self.after = 'quit'
            if self.wins: self.wins['qdone'] = False
            return self.redraw()
        if k == Qt.Key_N: self.quit_ask = False; return self.finish()
        if k == Qt.Key_Y:
            self.quit_ask = False
            if self.dialog: self.close_dialog(False)
            if self.path and self.path.lower().endswith(('.txt', EXT)):
                try: self.write(self.path)
                except OSError as e: return self.show_msg(['저장할 수 없습니다', str(e)[:40]])
                return self.finish()
            self.quit_after = True; self.run('save')
    def closeEvent(self, ev):
        if self.hfe: self.hf_close()
        if getattr(self, 'quit_ok', False) or not self.any_dirty(): return ev.accept()
        ev.ignore(); self.request_quit()
    def write(self, path):
        if path.lower().endswith(EXT):
            write_r89wp(path, self.clean_paras(), self.remarks, self.paper, self.margin, self.tabs, self.custom, self.hf); self.path = path; self.dir = os.path.dirname(os.path.abspath(path))
            try: write_md(os.path.splitext(path)[0] + '.md', self.clean_paras(), self.remarks, self.hf); self.md_ok = True      # 저장할 때마다 같은 이름의 .md도 함께 만든다
            except OSError: self.md_ok = False
            self.clean_sig = self.doc_sig(); return
        txt = '\n'.join(''.join('' if (c in MARK_IDX or pic_id(c) is not None) else (old_nfd(c) or '?') if c in REV else ctext(c).translate(PUL_MAP) for c in oes_pre(p)) for p in self.clean_paras())
        open(path, 'w', encoding='utf-8').write(txt); self.path = path; self.dir = os.path.dirname(os.path.abspath(path)); self.clean_sig = self.doc_sig()

    # ----- 배치 -----
    def relayout(self): self.lines, self.xtra = self.layout_of(self.paras)
    def pic_key(self, par, hf):
        """문단이 그림 박스(그림 표식 글자 하나뿐이고 그림 자료가 있음)면 (번호, 설명 문단 목록), 아니면 None"""
        if len(par) != 1 or not hf: return None
        k = pic_id(par[0]); d = hf.get(k) if k is not None else None
        return (k, d[1]) if d and getattr(d[1], 'pic', None) else None
    def pic_layout(self, pi, pk, f):
        """그림 박스 한 개의 줄: 폭은 그림의 본디 크기(문단 폭까지), 높이는 16점 행 수. 설명은 그림 밑에 그림 폭에 맞춰 줄바꿈한다"""
        k, ps = pk; pic = ps.pic; left, right = f['left'], f['right']; avail = max(2, right - left + 1)
        al = f.get('align', '혼합'); sp = f.get('spacing', 0); iw, ih = max(1, pic['w']), max(1, pic['h'])
        pcap = self.geom()['cap']
        def caption(cols):
            x0 = left - 1 + ((avail - cols) if al == '오른쪽' else (avail - cols) // 2 if al == '가운데' else 0)
            lo, hi = (x0 + 1, x0 + cols) if cols >= 16 else (left, right)
            cps = []
            for q in ps:
                r = self.copy_par(q); ff = dict(pfmt(q)); ff['left'], ff['right'] = lo, hi; r.fmt = ff; cps.append(r)
            cl, cx = self.layout_of(cps, {})
            return x0, cps, cl, cx, sum(t[4] for t in cl), sum(t[5] for t in cl)
        cols = min(avail, pic['cols']) if pic.get('cols') else min(avail, max(2, -(-iw // 8)))      # 폭을 고른 그림은 본디 크기보다 커도 된다
        x0, cps, cl, cx, caph, capsp = caption(cols)
        rows = max(1, -(-(cols * 8 * ih) // (iw * 16)))
        mx = max(1, min(PIC_ROWS - caph // 16, (pcap - caph - sp - capsp) // 16))
        if rows > mx:
            rows = mx; cols = max(2, min(cols, (rows * 16 * iw) // (ih * 8)))
            x0, cps, cl, cx, caph, capsp = caption(cols)
        info = dict(k=k, pic=pic, cols=cols, rows=rows, x0=x0, cap=(cps, cl, cx), caph=caph)
        return (pi, 0, 1, x0, rows * 16 + caph, sp + capsp), info
    def layout_of(self, paras, hf=None):
        """문단 목록을 줄로 나눈다 -> (줄 목록, 공백에 나눠 줄 칸). 본문이면 그림 박스의 자리(self.picinfo)도 정한다"""
        for _p in paras: oes_mark(_p)
        lines = []; xtra = {}; mine = paras is self.paras; pics = {}
        if hf is None and mine: hf = self.hf
        for pi, par in enumerate(paras):
            f = pfmt(par); left, right, ind = f['left'], f['right'], ind_of(f)
            avail = max(2, right - left + 1)
            pk = self.pic_key(par, hf)
            if pk:
                ln, info = self.pic_layout(pi, pk, f); lines.append(ln); pics[pi] = info; continue
            al = f.get('align', '혼합'); sp = f.get('spacing', 0)
            mode, just = ALIGN_MODE.get(al, ('mix', True))
            rngs = wrap_ranges(par, avail, max(2, avail - ind), mode)
            for k, (s, e) in enumerate(rngs):
                x0 = left - 1 + (ind if k == 0 else 0)
                room = avail - (ind if k == 0 else 0)
                ee = e
                while ee > s and par[ee-1] == ' ': ee -= 1
                nat = sum(cw_of(c) for c in par[s:ee])
                if al in ('오른쪽', '가운데'):
                    free = max(0, room - nat)
                    x0 += free if al == '오른쪽' else free // 2
                elif just and (k < len(rngs) - 1 or par.cont):               # 양쪽 맞춤: 남는 칸을 공백에 나눠 주되 나머지는 줄 끝쪽 공백부터
                    lead = s
                    while lead < ee and par[lead] == ' ': lead += 1
                    gaps = [i for i in range(lead, ee) if par[i] == ' ']
                    if room > nat and gaps:
                        q, r = divmod(room - nat, len(gaps))
                        for gi, i in enumerate(gaps): xtra[(pi, i)] = q + (1 if gi >= len(gaps) - r else 0)
                h = 32 if any(at(c) & A_TALL for c in par[s:e]) else 16
                lines.append((pi, s, e, x0, h, sp))
        if mine: self.picinfo = pics
        return lines, xtra
    def cur_idx(self):
        p, c = self.cur
        return (p, c-1) if self.comp else (p, c)
    def cur_line(self, pos=None):
        p, c = pos or self.cur
        for li, (pi, s, e, x0, h, sp) in enumerate(self.lines):
            if pi == p and (s <= c < e or (c == e and (li+1 == len(self.lines) or self.lines[li+1][0] != pi))): return li
        return len(self.lines) - 1
    def col_of(self, li, c):
        pi, s, e, x0, h, sp = self.lines[li]
        return x0 + sum(cw_of(ch) + self.xtra.get((pi, i), 0) for i, ch in zip(range(s, c), self.paras[pi][s:c]))
    def idx_at(self, li, want):
        pi, s, e, x0, h, sp = self.lines[li]; w = x0; i = s
        while i < e and w + cw_of(self.paras[pi][i]) <= want: w += cw_of(self.paras[pi][i]) + self.xtra.get((pi, i), 0); i += 1
        if i == e and e < len(self.paras[pi]) and e > s: i = e - 1
        return i
    def geo(self, i=None):
        """창의 자리. 나누지 않았거나 확대한 상태면 화면 전체, 나눈 상태면 i번 창(0: 왼쪽/위, 1: 오른쪽/아래; 생략하면 지금 창)"""
        w = self.wins
        if self.hfe: return HFE_G
        if not w or w['zoom']: return FULL_G
        if i is None: i = w['act']
        pos = w['pos']
        if w['mode'] == 'v':
            return dict(x0=0, wc=pos, ry=0, ty=TOP_Y, by=STATUS_Y, part=True) if i == 0 else dict(x0=(pos + 1) * 8, wc=79 - pos, ry=0, ty=TOP_Y, by=STATUS_Y, part=True)
        return dict(x0=0, wc=80, ry=0, ty=TOP_Y, by=pos, part=True) if i == 0 else dict(x0=0, wc=80, ry=pos + 2, ty=pos + 20, by=STATUS_Y, part=True)
    def view(self, strict=False):
        """화면에 보이는 (줄 번호, y) 목록. 맨 위에서는 눈금자 바로 아래부터, 스크롤되면 마지막 줄이 상태줄에 닿도록 아래에 맞춘다 (줄 간격이 있어도 같은 규칙).
        나눈 화면의 창은 맨 아래 줄이 반쯤 잘려 보인다 (strict면 온전히 들어오는 줄만)"""
        g = self._g or self.geo(); ty, by = g['ty'], g['by']; off = 0 if (self.ruler_on or g['part']) else 18
        res = []
        if self.top == 0:
            y = ty - off
            for li in range(self.top, len(self.lines)):
                h = max(2, self.lines[li][4] + self.lines[li][5])
                if y + h > by and (strict or y >= by): break
                res.append((li, y)); y += h
            return res
        room = by - (ty - 2 - off); used = 0; hs = []
        for li in range(self.top, len(self.lines)):
            h = max(2, self.lines[li][4] + self.lines[li][5])
            if used + h > room and hs: break
            hs.append((li, h)); used += h
        y = by - used
        for li, h in hs: res.append((li, y)); y += h
        return res
    def scroll_to_cursor(self):
        li = self.cur_line()
        if li < self.top: self.top = li
        while li not in [v[0] for v in self.view(True)] and self.top < li: self.top += 1
    def fix_hs(self, g):
        """가로 스크롤: 커서가 창 밖으로 나가면 커서가 보일 만큼만 민다 (오른쪽으로는 한 칸 더 여유를 둔다). 창이 화면 전체 폭이면 왼쪽 끝만 본다"""
        if not self.lines: return
        p, c = self.cur_idx(); col = self.col_of(self.cur_line((p, c)), c)
        cw = cw_of(self.paras[p][c]) if c < len(self.paras[p]) else 1
        if col < self.hs: self.hs = col
        elif g['wc'] < 80 and col + cw + 1 > self.hs + g['wc']: self.hs = col + cw + 1 - g['wc']
    # ----- 화면 나누기: 창은 둘뿐이고, 지금 창의 문서 상태는 편집기에 있고 다른 창의 상태는 self.wins['other']에 보관한다 -----
    def swap_state(self):
        w = self.wins; mine = {k: getattr(self, k) for k in WSTATE}
        for k, v in w['other'].items(): setattr(self, k, v)
        w['other'] = mine
    # ----- 머릿말·꼬릿말 편집창: 본문의 문서 상태를 self.hfe['main']에 맡기고, 편집창 글을 지금 문서 상태로 둔다 (편집창 자리는 HFE_G) -----
    @property
    def marks(self): return self._marks
    @marks.setter
    def marks(self, v):
        global MARKS_ON
        self._marks = v; MARKS_ON = v
    def plain(self):
        """미리보기·인쇄용: 표식 보이기 상태여도 조판 문자가 자리를 차지하지 않은 줄 나눔으로 한다"""
        from contextlib import contextmanager
        @contextmanager
        def cm():
            global MARKS_ON, FN_W
            old, oldw = MARKS_ON, FN_W; nw = self.fn_width()
            if not old and nw == oldw: yield; return
            MARKS_ON = False; FN_W = nw; self.relayout()
            try: yield
            finally: MARKS_ON = old; FN_W = oldw; self.relayout()
        return cm()
    def relayout_all(self):
        """표식 보이기를 바꾸면 조판 문자의 폭이 달라지므로, 숨은 창의 문서까지 줄 나눔을 다시 한다"""
        self.relayout()
        for holder in ((self.wins or {}).get('other'), (self.hfe or {}).get('main')):
            if holder: holder['lines'], holder['xtra'] = self.layout_of(holder['paras'], holder['hf'])
    def hfe_swap(self):
        h = self.hfe; mine = {k: getattr(self, k) for k in WSTATE}
        for k, v in h['main'].items(): setattr(self, k, v)
        h['main'] = mine
    def mark_at(self, which):
        """커서가 얹힌 글자가 which(H/F) 표식이면 그 번호"""
        p, c = self.cur
        if c < len(self.paras[p]):
            k = hf_kind(self.paras[p][c])
            if k and k[0] == which and k[1] in self.hf: return k[1]
        return None
    def hf_open(self, which, sel, mid=None):
        """편집창 열기. mid가 있으면 그 표식의 글을, 없으면 새 표식(닫을 때 커서 자리에 들어간다)"""
        if self.wins: return self.show_msg(['화면을 나눈 상태에서는 쓸 수 없습니다'])
        self.commit(); self.anchor = None
        main = {k: getattr(self, k) for k in WSTATE}; src = main['hf'][mid][1] if mid is not None else None
        self.hfe = dict(which=which, sel=sel, mid=mid, main=main)
        for k, v in self.blank_state().items(): setattr(self, k, v)
        if src: self.paras = [self.copy_par(q) for q in src]
        elif which == 'P': q = Para(); q.fmt = dict(DEF_FMT, align='가운데'); self.paras = [q]      # 그림 설명은 가운데 맞춤으로 시작
        self.relayout(); self.blink = True; self.redraw()
    def copy_par(self, q):
        n = Para(q); n.fmt = dict(q.fmt) if getattr(q, 'fmt', None) else None; return n
    def hf_close(self):
        """편집창을 닫는다: 새 글이면 커서 자리에 표식을 넣고, 고친 글이면 그 표식을 바꾼다 (글이 하나도 없으면 표식을 없앤다)"""
        h = self.hfe
        if not h: return
        self.commit(); self.anchor = None
        paras = self.paras; blank = len(paras) == 1 and not len(paras[0])
        val = None if blank else [self.copy_par(q) for q in paras]
        for k, v in h['main'].items(): setattr(self, k, v)
        self.hfe = None; mid = h['mid']
        if h['which'] == 'P':                                         # 그림 설명: 비워도 그림은 남는다
            ps = PicParas(val or []); ps.pic = self.hf[mid][1].pic; self.hf[mid] = (0, ps)
        elif mid is None:
            if val:
                mid = next((i for i in hf_range(h['which']) if i not in self.hf and not any(hf_kind(c) and hf_kind(c)[1] == i for q in self.paras for c in q)), None)
                if mid is None: self.show_msg(['각주는 256개까지입니다'] if h['which'] == 'N' else ['머릿말·꼬릿말은 종류마다 64개까지입니다'])
                else:
                    self.hf[mid] = (h['sel'], val); self.snap_op(); self.put(hf_char(mid))
        elif val: self.hf[mid] = (self.hf[mid][0], val)
        else:
            p, c = self.cur
            if c < len(self.paras[p]) and hf_kind(self.paras[p][c]) and hf_kind(self.paras[p][c])[1] == mid: self.snap_op(); del self.paras[p][c]
            self.hf.pop(mid, None)
        self.relayout(); self.scroll_to_cursor(); self.blink = True; self.redraw()
    def fn_occ(self):
        """본문의 각주 표식 -> {(문단, 자리): (각주 번호표, 일련번호 또는 None)}. '각주 번호'(FNNO)를 쓴 각주만 번호를 이어 가고, 안 쓴 각주는 번호를 올리지 않는다"""
        occ = {}; n = self.popt['noteno']
        for pi, par in enumerate(self.paras):
            for i, c in enumerate(par):
                if 0xF700 <= ord(c) < 0xF800:
                    mid = hf_kind(c)[1]; d = self.hf.get(mid)
                    if not d: continue
                    if any(FNNO in q for q in d[1]): occ[(pi, i)] = (mid, n); n += 1
                    else: occ[(pi, i)] = (mid, None)
        return occ
    @staticmethod
    def fn_label(num): return '%d)' % num if num else '*'      # 인쇄할 때 본문 각주 표식 자리에 윗첨자로 찍는 것: 1) 2) ... (번호 없는 각주는 별표)
    def fn_width(self):
        occ = self.fn_occ()
        return max([len(self.fn_label(v[1])) for v in occ.values()] or [1])
    def has_fn(self): return any(0xF700 <= ord(c) < 0xF800 for par in self.paras for c in par)
    def fn_block(self, mid, num):
        """각주 하나의 글: {'ps': 번호를 넣은 문단들, 'lines', 'xtra', 'hs': 줄마다 높이}"""
        paras = self.hf[mid][1]
        key = (mid, num, tuple((str(c), at(c), fo(c)) for q in paras for c in q), tuple(tuple(sorted(pfmt(q).items())) for q in paras), MARKS_ON, self.popt['lead'])
        cache = self.__dict__.setdefault('_fnc', {})
        if key in cache: return cache[key]
        ps = []
        for q in paras:
            r = Para()
            for ch in q:
                if ch == FNNO: r.extend(ac(d, at(ch), fo(ch)) for d in str(num or ''))
                else: r.append(ch)
            r.fmt = dict(q.fmt) if getattr(q, 'fmt', None) else None; ps.append(r)
        lines, xtra = self.layout_of(ps)
        blk = dict(ps=ps, lines=lines, xtra=xtra, hs=[self.hh_of(h, sp) for (_pi, _s, _e, _x, h, sp) in lines],
                   gap=FN_SEP)                                                       # gap: 다음 각주와의 사이 (원본에 없는 기능)
        if len(cache) > 300: cache.clear()
        cache[key] = blk; return blk
    def hf_marks(self):
        """본문의 머릿말·꼬릿말 표식을 쪽 순서로: [(쪽, 'H'|'F', 번호)]"""
        out = []
        for n, pg in enumerate(self.paginate(), 1):
            for li in pg:
                pi, s_, e, *_ = self.lines[li]; par = self.paras[pi]
                for i in range(s_, e):
                    k = hf_kind(par[i])
                    if k: out.append((n, k[0], k[1]))
        return out
    def hf_for(self, which, n, marks=None, num=None):
        """n쪽(1부터)에 찍을 머릿말·꼬릿말 문단들: n쪽 끝까지 나온 같은 종류 표식 중, 이 쪽에 맞는 면(양쪽, 짝수, 홀수)의 마지막 것"""
        best = None
        for pg, w, i in (self.hf_marks() if marks is None else marks):
            if pg > n: break
            d = self.hf.get(i)
            if w == which and d and (d[0] == 0 or (d[0] == 1 and (num or n) % 2 == 0) or (d[0] == 2 and (num or n) % 2 == 1)): best = d[1]      # 짝수·홀수 면은 찍히는 쪽 번호(인쇄 > 번호 매김 > 페이지의 시작 번호 반영)로 가른다
        return best
    def blank_state(self):
        return dict(paras=[Para()], cur=(0, 0), want=0, top=0, path=None, anchor=None, comp=None, cur_attr=0, cur_font=0, last_op=None, last_del=None, remarks='', paper=DEF_PAPER,
                    margin=dict(DEF_MARGIN), custom=list(CUSTOM_MM), tabs=list(DEF_TABS), page_no=1, hs=0, clean_sig=None, md_ok=False, lines=[], xtra={}, hf=hf_fresh(), picinfo={})
    def split(self, mode):
        if self.wins: return
        self.commit(); self.anchor = None
        self.wins = dict(mode=mode, pos=WPOS_V if mode == 'v' else WPOS_H, zoom=False, act=1, other={k: getattr(self, k) for k in WSTATE})      # 새 창(1번)은 비어 있고 커서도 그리로 간다
        for k, v in self.blank_state().items(): setattr(self, k, v)
        self.relayout(); self.clean_sig = self.doc_sig(); self.blink = True; self.redraw()
    def other_win(self):
        if not self.wins: return
        self.commit(); self.swap_state(); self.wins['act'] ^= 1; self.mdrag = None; self.blink = True; self.redraw()
    def close_win(self):
        """지금 창을 닫고 다른 창을 앞으로 가져온다"""
        if not self.wins: return
        if self.is_dirty(): self.after = 'close'; self.quit_ask = True; return self.redraw()
        self.do_close()
    def do_close(self):
        self.swap_state(); self.wins = None; self.relayout(); self.blink = True; self.redraw()
    def zoom_win(self):
        if self.wins: self.commit(); self.wins['zoom'] = not self.wins['zoom']; self.blink = True; self.redraw()
    def flip_win(self):
        w = self.wins
        if w and not w['zoom']: self.commit(); w['mode'] = 'h' if w['mode'] == 'v' else 'v'; w['pos'] = WPOS_H if w['mode'] == 'h' else WPOS_V; self.redraw()
    def start_rsz(self):
        w = self.wins
        if w and not w['zoom']: self.commit(); self.rsz = {'pos': w['pos']}; self.redraw()
    def rsz_range(self):
        return (4, 75) if self.wins['mode'] == 'v' else (TOP_Y + 20, STATUS_Y - 40)
    def rsz_key(self, k):
        w = self.wins; lo, hi = self.rsz_range(); st = 1 if w['mode'] == 'v' else 16
        if k == Qt.Key_Escape: self.rsz = None
        elif k in (Qt.Key_Return, Qt.Key_Enter): w['pos'] = self.rsz['pos']; self.rsz = None
        elif k in (Qt.Key_Left, Qt.Key_Up): self.rsz['pos'] = max(lo, self.rsz['pos'] - st)
        elif k in (Qt.Key_Right, Qt.Key_Down): self.rsz['pos'] = min(hi, self.rsz['pos'] + st)
        self.redraw()
    def win_at(self, x, y):
        """캔버스 점이 어느 창 위인가: 0/1, 경계선이면 'b', 상태줄이면 None"""
        w = self.wins
        if not w or w['zoom'] or y >= STATUS_Y: return None
        pos = w['pos']
        if w['mode'] == 'v': return 0 if x < pos * 8 else 1 if x >= (pos + 1) * 8 else 'b'
        return 0 if y < pos else 1 if y >= pos + 3 else 'b'

    # ----- 블록 -----
    def sel_range(self):
        if self.anchor is None: return None
        a, b = self.anchor, self.cur_idx()
        a, b = (a, b) if a <= b else (b, a)
        return None if a == b else (a, b)
    def extract(self, a, b):
        (p0, i0), (p1, i1) = a, b
        if p0 == p1: return [list(self.paras[p0][i0:i1])]
        return [list(self.paras[p0][i0:])] + [list(self.paras[k]) for k in range(p0+1, p1)] + [list(self.paras[p1][:i1])]
    def remove(self, a, b):
        (p0, i0), (p1, i1) = a, b
        if p0 == p1: del self.paras[p0][i0:i1]
        else:
            tail = list(self.paras[p1][i1:]); del self.paras[p0][i0:]; self.paras[p0].extend(tail); del self.paras[p0+1:p1+1]
        self.cur = (p0, i0)
    def insert_pieces(self, pcs, fmts=None):
        """fmts: 조각마다 딸린 문단 모양 (화일에서 읽을 때). 끼워 넣는 자리가 빈 문단이면 첫 조각의 모양도 따른다"""
        p, c = self.cur; par = self.paras[p]; tail = list(par[c:]); empty = not par
        del par[c:]; par.extend(pcs[0])
        if fmts and empty and not tail: par.fmt = dict(fmts[0]) if fmts[0] else None
        if len(pcs) == 1: self.cur = (p, len(par)); par.extend(tail); return
        new = [Para(x) for x in pcs[1:]]; n = len(new[-1])
        if fmts:
            for q, f in zip(new, fmts[1:]): q.fmt = dict(f) if f else None
            if tail: new[-1].fmt = dict(pfmt(par)) if getattr(par, 'fmt', None) else None       # 뒷부분이 붙는 줄은 원래 문단의 모양을 따른다
        new[-1].extend(tail)
        self.paras[p+1:p+1] = new; self.cur = (p + len(pcs) - 1, n)
    def text_pieces(self, txt):
        """바깥에서 온 글자를 문단 조각으로: 탭은 현재 칸에서 다음 탭 위치까지의 공백으로, 제어 문자는 버림"""
        out = []; col = self.col_of(self.cur_line(), self.cur[1]) if self.lines else 0
        for ln in txt.replace('\r\n', '\n').replace('\r', '\n').split('\n'):
            pc = []
            for ch in ln:
                if ch == '\t':
                    for _ in range(self.tab_gap(col)): pc.append(ac(' ', self.cur_attr, self.cur_font)); col += 1
                elif ch == '\u00a0': pc.append(ac(' ', self.cur_attr, self.cur_font)); col += 1
                elif ch.isprintable() or 0xF400 <= ord(ch) < 0xF400 + 760: pc.append(ac(ch, self.cur_attr, self.cur_font)); col += cwidth(ch)
            out.append(pc); col = 0
        return out
    # ----- 상용구: 블록(글자 속성·문단 모양 포함)을 10칸 중 한 곳에 등록하고, 실행하면 목록에서 골라 커서 자리에 넣는다 -----
    def load_phrases(self):
        out = [None] * PHRASE_N
        try:
            for i, ph in enumerate(json.load(open(PHRASE_FILE, encoding='utf-8'))[:PHRASE_N]):
                if not ph: continue
                pcs, fmts = [], []
                for d in ph:
                    pcs.append([ac(c, a, f) for s, a, f in d['runs'] for c in s]); fmts.append(dict(DEF_FMT, **d['fmt']) if d.get('fmt') else None)
                out[i] = (pcs, fmts)
        except (OSError, ValueError, KeyError, TypeError): pass
        return out
    def save_phrases(self):
        data = []
        for ph in self.phrases:
            if not ph: data.append(None); continue
            rows = []
            for pc, f in zip(*ph):
                runs = []
                for ch in pc:
                    a, fo_ = at(ch), fo(ch)
                    if runs and runs[-1][1] == a and runs[-1][2] == fo_: runs[-1][0] += str(ch)
                    else: runs.append([str(ch), a, fo_])
                rows.append({'fmt': {k: v for k, v in (f or {}).items() if DEF_FMT.get(k) != v}, 'runs': runs})
            data.append(rows)
        try: json.dump(data, open(PHRASE_FILE, 'w', encoding='utf-8'), ensure_ascii=False)
        except OSError: pass
    def phrase_label(self, i):
        ph = self.phrases[i]
        if not ph: return '', True
        txt = ''.join(str(c) for c in ph[0][0]); more = len(ph[0]) > 1; out = ''; w = 0
        for c in txt:
            if w + cwidth(c) > 24: more = True; break
            out += c; w += cwidth(c)
        return out + ('..' if more else ''), False
    def sel_all(self):
        """전체 선택: 문서 처음부터 끝까지를 블록으로 한다"""
        self.commit(); self.unpaginate()
        p = len(self.paras) - 1
        self.anchor = (0, 0); self.cur = (p, len(self.paras[p]))
        self.scroll_to_cursor(); self.redraw()
    def pf_copy(self):
        """문단 모양 복사: 블록이 있으면 첫 문단, 없으면 커서가 있는 문단의 모양"""
        self.commit(); self.pf_clip = dict(pfmt(self.paras[self.fmt_paras()[0]])); self.redraw()
    def pf_apply(self):
        if self.pf_clip is None: return self.show_msg(['복사해 둔 문단 모양이 없습니다'])
        self.commit(); self.unpaginate(); self.snap_op()
        for p in self.fmt_paras():
            if not isinstance(self.paras[p], Para): self.paras[p] = Para(self.paras[p])
            f = dict(self.pf_clip); self.paras[p].fmt = f if any(DEF_FMT.get(k) != v for k, v in f.items()) else None
        self.relayout(); self.scroll_to_cursor(); self.redraw()
    def cf_copy(self):
        """글자 모양 복사: 블록이 있으면 첫 글자, 없으면 커서 앞 글자(줄 처음이면 커서 위치 글자)의 속성과 글꼴"""
        self.commit(); r = self.sel_range(); p, c = r[0] if r else self.cur; par = self.paras[p]
        if r or c < len(par) and c == 0: ch = par[c]
        elif c > 0: ch = par[c - 1]
        else: ch = None
        self.cf_clip = (at(ch), fo(ch) & ~MODEF) if ch is not None else (self.cur_attr, self.cur_font); self.redraw()
    def cf_apply(self):
        """글자 모양 적용: 블록이 있으면 블록의 글자에, 없으면 이어서 칠 글자에"""
        if self.cf_clip is None: return self.show_msg(['복사해 둔 글자 모양이 없습니다'])
        self.commit(); a, f = self.cf_clip; r = self.sel_range()
        if r:
            self.unpaginate(); self.snap_op()
            for p in range(r[0][0], r[1][0] + 1):
                par = self.paras[p]
                for i in range(r[0][1] if p == r[0][0] else 0, r[1][1] if p == r[1][0] else len(par)): par[i] = ac(str(par[i]), a, f)
            self.anchor = None; self.sync_attr()
        else: self.cur_attr = a; self.cur_font = f
        self.relayout(); self.scroll_to_cursor(); self.redraw()
    def block_op(self, op):
        r = self.sel_range(); self.commit()
        cb = QApplication.clipboard()
        if op == 'paste':
            txt = cb.text()
            if (self.clip and (not txt or txt == self.clip_text)) or txt: self.snap_op()
            if self.clip and (not txt or txt == self.clip_text): self.insert_pieces(self.clip)       # 앱 안에서 복사한 것은 글자 속성까지 그대로
            elif txt: self.insert_pieces(self.text_pieces(txt))
        elif r:
            if op in ('cut', 'copy'):
                self.clip = self.extract(*r); self.clip_text = '\n'.join(''.join(ctext(c) for c in oes_pre(pc)) for pc in self.clip).translate(LN.MD_MAP)
                cb.setText(self.clip_text)                                                      # 시스템 클립보드에는 글자만
            if op in ('cut', 'delblock'): self.snap_op(); self.remove(*r)
        self.anchor = None
        self.relayout(); self.scroll_to_cursor(); self.redraw()

    # ----- 그리기 -----
    def tick(self): self.blink = not self.blink; self.redraw()
    def redraw(self):
        if self.menu is not None: self.last_menu = self.menu[0]
        cv = self.cv; cv.clear()
        if self.game: self.game.draw(cv)
        elif self.preview: self.draw_preview()
        elif self.help is not None: self.draw_help()
        else:
            d = self.dialog
            if d and d['kind'] in FIELD_KINDS:       # 입력줄 대화상자는 본문 자리에 입력 내용을 임시로 두므로 원래 본문을 그린다
                st = (self.paras, self.cur, self.comp, self.lines)
                self.paras, self.cur, self.comp, self.lines = self.saved['doc']
                self.draw_body(False)
                self.paras, self.cur, self.comp, self.lines = st
            else:
                self.draw_body(self.menu is None and not self.msg and not d and not self.tabmode and not self.rsz)
            self.draw_top()
            if self.rsz: self.draw_rsz()
            self.draw_status()
            if self.menu is not None: self.draw_dropdown()
            if d: self.draw_dialog()
            if self.msg: self.draw_msg()
            if self.kbd: self.draw_kbd()
        self.update()
    def draw_top(self):
        cv = self.cv
        if self.menu is None and self.wins and not self.wins['zoom']: return           # 나눈 화면은 창마다 눈금자를 따로 그린다 (draw_split)
        if self.menu is None and not self.ruler_on and not self.tabmode: return         # 눈금을 감추면 그 자리에 본문이 올라온다
        cv.rect(0, 0, W, 18, BG)
        if self.menu is None:
            if not self.hfe: return self.draw_ruler(FULL_G, True)
            self.hfe_swap()                                                              # 편집창이 열려 있어도 눈금자는 본문의 커서 문단을 보인다 (원본 화면)
            try: return self.draw_ruler(FULL_G, False)
            finally: self.hfe_swap()
        for i, (t, _) in enumerate(MENUS):
            x0, x1 = TITLE_BOX[i]; sel = (i == self.menu[0])
            if sel: cv.rect(x0, 0, x1+1, 16, FG)
            cv.text(x0 + (4 if i == 0 else 8), 0, t, inv=sel)
        cv.rect(0, 16, W, 18, FG)
        w = self.wins
        if w and not w['zoom'] and w['mode'] == 'v':                                   # 나눈 화면의 경계는 메뉴 줄 아래 17행까지 이어진다 (원본 화면)
            cv.rect(w['pos'] * 8, 17, w['pos'] * 8 + 8, 18, BG)
            for x in (2, 5): cv.rect(w['pos'] * 8 + x, 17, w['pos'] * 8 + x + 1, 18, FG)
    def draw_ruler(self, g, active):
        """눈금자 한 벌: 창 g의 자리에, 가로 스크롤한 만큼 밀어서 그린다"""
        cv = self.cv; cv.ox, cv.oy = g['x0'] - self.hs * 8, g['ry']
        if g['part']: cv.rect(g['x0'], g['ry'], g['x0'] + g['wc'] * 8, g['ry'] + 18, BG)
        cv.im.paste(FG, (cv.ox, cv.oy), cv.ruler_w)
        paras, cur = (self.saved['doc'][0], self.saved['doc'][1]) if active and self.dialog and self.saved else (self.paras, self.cur)
        f = pfmt(paras[cur[0]])                      # 커서가 있는 문단의 왼쪽 끝 [ , 오른 끝 ] , 들여쓰기 {
        cv.bracket(f['left'] - 1, cv.BR_L); cv.bracket(f['right'] - 1, cv.BR_R)
        if ind_of(f): cv.bracket(f['left'] - 1 + ind_of(f), cv.BR_I)
        tm = self.tabmode if active else None; tabs = tm['tabs'] if tm else self.tabs
        for c in sorted(set(tabs) | {c + 80 for c in tabs}): cv.tab_mark(c)      # 80칸 너머의 눈금에도 탭이 같은 간격으로 이어진다
        if tm and self.blink:                          # 움직이는 자리: 깜박이는 흰 칸 (탭이 있으면 ▼는 어둡게 반전)
            cv.rect(cv.ox + tm['col'] * 8, cv.oy + 1, cv.ox + tm['col'] * 8 + 8, cv.oy + 8, FG)
            if tm['col'] in tabs: cv.tab_mark(tm['col'], True)
        cv.ox = cv.oy = 0
    def draw_hfe(self, show_cursor):
        """머릿말·꼬릿말 편집: 위에는 본문(커서 없이, 가름선 위까지만), 아래 가름선 밑이 편집창"""
        cv = self.cv; acc = Image.new('RGB', (W, H), BG)
        self.hfe_swap()
        try: self._g = dict(FULL_G, by=HF_Y); cv.clear(); self.draw_doc(False)
        finally: self._g = None; self.hfe_swap()
        acc.paste(cv.im.crop((0, 0, W, HF_Y)), (0, 0))
        cv.clear(); self.draw_doc(show_cursor)
        acc.paste(cv.im.crop((0, HF_Y + 1, W, STATUS_Y)), (0, HF_Y + 1))
        cv.im.paste(acc, (0, 0)); cv.rect(0, HF_Y, W, HF_Y + 1, FG)
    def draw_body(self, show_cursor):
        if self.hfe: return self.draw_hfe(show_cursor)
        if self.wins and not self.wins['zoom']: return self.draw_split(show_cursor)
        self._g = None; self.draw_doc(show_cursor)
        self.cv.rect(0, STATUS_Y, W, H, BG)                          # 맨 아래 줄은 반쯤 잘려 보이므로 상태줄 자리로 넘친 부분은 지운다
    def draw_split(self, show_cursor):
        """나눈 화면: 창마다 (문서 상태를 바꿔 끼워 가며) 따로 그려 제 자리만 잘라 붙인다. 창 밖으로 넘치는 글자는 이때 잘린다"""
        cv = self.cv; w = self.wins; act = w['act']; acc = Image.new('RGB', (W, H), BG)
        for i in (0, 1):
            g = self.geo(i)
            if i != act: self.swap_state()
            try:
                self._g = g; cv.clear()
                self.draw_doc(show_cursor and i == act); self.draw_ruler(g, i == act)
            finally:
                self._g = None
                if i != act: self.swap_state()
            box = (g['x0'], g['ry'], g['x0'] + g['wc'] * 8, g['by'])
            acc.paste(cv.im.crop(box), box[:2])
        cv.im.paste(acc, (0, 0)); pos = w['pos']
        if w['mode'] == 'v':
            for x in (2, 5): cv.rect(pos * 8 + x, 1, pos * 8 + x + 1, STATUS_Y, FG)      # 경계: 이중 세로선
        else: cv.rect(0, pos, W, pos + 3, FG)                                           # 경계: 굵은 가로줄
    def draw_rsz(self):
        """크기 조절 중: 화면은 그대로 두고 새 경계 자리만 겹쳐 그린다"""
        cv = self.cv; w = self.wins; pos = self.rsz['pos']
        if w['mode'] == 'v':
            cv.rect(pos * 8, 0, pos * 8 + 8, STATUS_Y, BG)                  # 경계 한 칸은 바탕으로 비우고 이중선만 긋는다
            for x in (2, 5): cv.rect(pos * 8 + x, 1, pos * 8 + x + 1, STATUS_Y, FG)
        else: cv.rect(0, pos, W, pos + 3, FG)
    def draw_status(self):
        cv = self.cv; y = STATUS_Y
        cv.rect(0, y, W, y+1, FG)
        if self.rsz:
            x = 8
            for it in RSZ_HELP: x = cv.text(x, y + 1, it) if isinstance(it, str) else x + cv.cell(x, y + 1, '', 0, False, False, cv.raw(it))
            return
        if self.tabmode: cv.text(8, y + 1, TAB_HELP); return
        zy = 1 if (self.kbd or self.confirm or self.quit_ask or self.drw is not None or self.wins or self.hfe) else 0      # 자판배열 화면이나 [Y / N] 질문이 떠 있는 동안 상태줄 글자는 한 줄 아래에 찍힌다 (원본 화면)
        if self.quit_ask: cv.text(8, y + zy, '문서를 저장할까요? [Y / N]  (ESC: 취소)', inv=True)
        elif self.confirm: cv.text(8, y + zy, '바꿀까요? [Y / N]', inv=True)
        elif self.drw is not None:
            cv.text(8, y + zy, '[그리기 : @D ESC'); cv.text(136, y + zy, ']')
        else:
            cv.text(8, y + zy, '[' + (((self.rbuf.upper() + '_').ljust(2) + ' : ' + ('Hiragana' if self.ja == 'hira' else 'Katakana')) if self.ja else self.zen if self.zen else self.kb_label())); cv.text(136, y + zy, ']')
        if self.lines:
            li = self.cur_line(self.cur_idx()); col = self.col_of(li, self.cur_idx()[1]) + 1
        else: col = 1
        cv.text(208 - 8 * len(str(self.page_no)), y + zy, '%d' % self.page_no); cv.text(216, y + zy, '장'); cv.text(264 - 8 * len(str(col)), y + zy, '%d' % col); cv.text(272, y + zy, '열')      # 숫자는 오른쪽 끝을 맞춘다 (66 열처럼 두 자리가 되면 왼쪽으로 늘어난다)
        if self.drw is not None:
            for sub, lx, lab in (('draw', 312, 'F1 그리기'), ('move', 400, 'F2 이 동'), ('erase', 480, 'F3 지우기')):
                cv.text(lx, y + zy, lab, inv=(self.drw['sub'] == sub and sub != 'draw'))     # 원본 화면은 어느 것도 반전하지 않았다 (처음 상태=그리기). 이동·지우기일 때만 알아보도록 반전 (추정)
        else:
            cv.text(312, y + zy, '삽입' if self.insert else '수정')
            cv.text(360, y + zy, os.path.basename(self.path).upper() if self.path else 'UNTITLED.HWP')
        if self.clock and self.drw is None: cv.text(W - 72, y + zy, time.strftime('%H:%M:%S'))      # 그리기 상태의 상태줄에는 시계가 없다 (원본 화면)
    def draw_doc(self, show_cursor=True):
        cv = self.cv; p, c = self.cur_idx(); sel = self.sel_range()
        cl = self.cur_line((p, c)); g = self._g or self.geo(); self.fix_hs(g)
        for li, y in self.view():
            pi, s, e, x0, h, sp = self.lines[li]; par = self.paras[pi]; x = g['x0'] + (x0 - self.hs) * 8
            last = (e == len(par)) and (li + 1 == len(self.lines) or self.lines[li+1][0] != pi)
            pinfo = self.picinfo.get(pi) if len(par) == 1 else None
            if pinfo: self.draw_pic(cv, x, y, pinfo, g['x0'] - self.hs * 8, p == pi)
            for i in range(s, e):
                ch = par[i]; a = at(ch)
                inv = bool(sel and sel[0] <= (pi, i) < sel[1])
                if fo(ch) & OESI: continue                      # 초성 ㅇ은 그리지 않는다
                cur = show_cursor and self.blink and (pi, i) == (p, c)
                if ch == PB:
                    for xx in range(g['x0'], g['x0'] + g['wc'] * 8, 2): cv.rect(xx, y + h - 1, xx + 1, y + h, FG)
                raw = cv.raw(0) if (self.marks and ch == ' ') else None
                cy = y if (a & A_TALL or pinfo) else y + h - 16
                if cur and not self.insert and not inv:
                    w = cv.cell(x, cy, ch, a, False, False, raw, fo(ch)); cv.rect(x, cy+14, x+w, cy+16, FG)
                else:
                    w = cv.cell(x, cy, ch, a, inv or cur, False, raw, fo(ch))
                xt = self.xtra.get((pi, i), 0)
                if xt and inv: cv.rect(x + w, cy, x + w + 8 * xt, cy + 16, FG)          # 좌우정렬로 늘어난 빈 칸도 블록이면 뒤집힌다 (캡처)
                x += w + 8 * xt
            if last:
                cur_end = show_cursor and self.blink and (pi, len(par)) == (p, c)
                cy = y if pinfo else y + h - 16
                if self.marks and not par.cont:
                    cv.cell(x, cy, '', 0, cur_end and self.insert, False, cv.raw(13))
                    if cur_end and not self.insert: cv.rect(x, cy+14, x+8, cy+16, FG)
                elif cur_end:
                    if self.insert: cv.rect(x, cy, x+8, cy+16, FG)
                    else: cv.rect(x, cy+14, x+8, cy+16, FG)
    def draw_pic(self, cv, x, y, info, ox, active):
        """그림 박스: 테두리(커서가 있으면 두 겹)와 그림, 밑에 설명. x, y는 박스의 왼쪽 위 (화면 점), ox는 줄 시작 칸 0의 x"""
        w, h = info['cols'] * 8, info['rows'] * 16
        im, dx, dy = pic_scaled(info['pic'], w - 2, h - 2, PIC_DITHER)
        cv.im.paste(pic_tint(im, BG, FG), (x + 1 + dx, y + 1 + dy))
        for t in range(2 if active else 1):
            cv.rect(x + t, y + t, x + w - t, y + t + 1, FG); cv.rect(x + t, y + h - t - 1, x + w - t, y + h - t, FG)
            cv.rect(x + t, y + t, x + t + 1, y + h - t, FG); cv.rect(x + w - t - 1, y + t, x + w - t, y + h - t, FG)
        cps, cl, cx = info['cap']; yy = y + h
        for (pi, s_, e, x0, hh, sp) in cl:
            xx = ox + x0 * 8
            for i in range(s_, e):
                ch = cps[pi][i]; xx += cv.cell(xx, yy if at(ch) & A_TALL else yy + hh - 16, ch, at(ch), False, False, None, fo(ch)) + 8 * cx.get((pi, i), 0)
            yy += max(2, hh + sp)
    def en_of(self, it):
        v = it[3]; w = self.wins
        if v == 'N': return not w                                     # 화면 나누기: 아직 나누지 않았을 때만
        if v == 'Y': return bool(w)                                   # 나눈 뒤에 쓰는 항목
        if v == 'M': return self.marks                                # 조판 문자 찾기: 표식 보이기 상태에서만
        if v == 'V': return bool(w) and not w['zoom']                 # 두 창이 다 보일 때만
        if v == 'F': return self.pf_clip is not None                  # 복사해 둔 문단 모양이 있을 때
        if v == 'G': return self.cf_clip is not None                  # 복사해 둔 글자 모양이 있을 때
        return (self.sel_range() is not None) if v == 'B' else bool(v)
    def label_of(self, it):
        if it[2] == 'marks' and self.marks: return '표식 감추기'
        if it[2] == 'ruler' and not self.ruler_on: return '눈금 보이기'
        return it[0]
    def draw_dropdown(self):
        cv = self.cv; mi, si = self.menu
        items = MENUS[mi][1]
        x0 = TITLE_BOX[mi][0]; x1 = DROP_X1[mi]
        yb = 18 + 16*len(items) + 1
        cv.frame(x0, 16, x1, yb)
        if self.wins and not self.wins['zoom']: cv.rect(x1 + 1, 17, x1 + 3, 18, BG)         # 나눈 화면에서는 상자 그림자 자리의 17행이 비어 있다 (원본 화면)
        for idx, it in enumerate(items):
            y = 18 + 16*idx
            if it is None:
                for x in range(x0+2, x1-1, 2): cv.rect(x, y+8, x+1, y+9, FG)
                continue
            sc, en = it[1], self.en_of(it); sel = (idx == si)
            if sel: cv.rect(x0+2, y, x1-1, y+16, FG)
            cv.text(x0+8, y, self.label_of(it), inv=sel, dim=not en)
            if sc: cv.text(x1 - 6 - cv.strw(sc) + (1 if mi == 7 else 0), y, sc, inv=sel, dim=not en)      # 화면 메뉴의 단축키는 1점 오른쪽에 찍힌다 (원본 화면)
    def draw_pop(self, pop, hl=True):
        """작은 선택 상자 (글꼴 목록, 정렬방식, 출력 방향 등)"""
        cv = self.cv; x0, x1, top = pop['x0'], pop['x1'], pop['top']; n = len(pop['items'])
        cv.frame(x0, top, x1, top + 16*n + 3)
        off = pop.get('off') or ()
        for i, (lab, key) in enumerate(pop['items']):
            y = top + 2 + 16*i; sel = hl and (i == pop['sel'])
            if sel: cv.rect(x0+2, y, x1-1, y+16, FG)
            cv.text(x0 + 8, y, lab, inv=sel, dim=i in off)
            if key: cv.text(x1 - 14, y, key, inv=sel)
            if pop.get('vals'):
                vx = pop['vx'][i] if isinstance(pop['vx'], list) else pop['vx']
                cv.text(vx, y, pop['vals']()[i], inv=sel)
    def draw_cal(self, d):
        cv = self.cv; (x0, y0, x1, y1) = DLG['cal'][0]; cv.frame(x0, y0, x1, y1)
        y, m = d['ym']; s = '%d년 %d월' % (y, m)
        cv.text(316 - cv.strw(s) // 2, CAL_Y['title'], s)
        cv.rect(208, 118, 432, 119, FG); cv.rect(208, 139, 432, 140, FG)
        for c, n in enumerate('일월화수목금토'): cv.text(216 + 32*c, CAL_Y['week'], n)
        today = datetime.date.today()
        for r, wk in enumerate(calendar.Calendar(6).monthdayscalendar(y, m)):
            for c, dd in enumerate(wk):
                if not dd: continue
                s = str(dd).rjust(2); hl = (y, m, dd) == (today.year, today.month, today.day)
                x = 216 + 32*c
                for ch in s: x += cv.cell(x, CAL_Y['day'] + 16*r, ch, A_BOLD if c == 0 else 0, inv=hl)
    def draw_calc(self, d):
        cv = self.cv; (x0, y0, x1, y1) = DLG['calc'][0]; cv.frame(x0, y0, x1, y1)
        ty = CALC_Y['title']                      # 제목: 80x16 바둑판 무늬 위에 흰 글자
        for yy in range(ty, ty + 16):
            for xx in range(280 + (1 - (280 + yy) % 2), 360, 2): cv.rect(xx, yy, xx + 1, yy + 1, FG)
        cv.text(296, ty, '계산기')
        cv.rect(187, 93, 449, 94, FG); cv.rect(187, 144, 449, 145, FG); cv.rect(187, 93, 188, 145, FG); cv.rect(448, 93, 449, 145, FG)
        cv.text(192, CALC_Y['expr'], d['expr'][-30:])
        if d['res']: cv.text(448 - 4 - cv.strw(d['res']), CALC_Y['res'], d['res'])
        cv.text(280, CALC_Y['keys'], '+ - * / ()')
    def draw_phone(self, d):
        cv = self.cv; (x0, y0, x1, y1) = DLG['phone'][0]; cv.frame(x0, y0, x1, y1)
        cv.text(x0 + (376 - cv.strw('전화 번호부')) // 2, 52, '전화 번호부')
        cv.rect(x0, 68, x1+1, 69, FG); cv.rect(x0, 231, x1+1, 232, FG)
        cv.rect(x0+2, 70, x1-1, 86, FG)
        for i, s in enumerate(PHONE_MSG):
            cv.text(x0 + 8 * (8, 11, 2, 8)[i], 70 + 16*i, s, inv=(i == 0))
        for i, (a, b) in enumerate(PHONE_BOOK): cv.text(136, 166 + 16*i, a); cv.text(384, 166 + 16*i, b)
        s = '포트 : COM1   방식 : 톤'; cv.text(x0 + (376 - cv.strw(s)) // 2, 232, s)
    def draw_dialog(self):
        cv = self.cv; d = self.dialog; kind = d['kind']
        if kind in ('cal', 'calc', 'phone'): return getattr(self, 'draw_' + kind)(d)
        (x0, y0, x1, y1), title, ty, ly = DLG[kind]
        if kind == 'font' and d.get('blk') and not d.get('find'): y1 += 16
        cv.frame(x0, y0, x1, y1)
        title = d.get('title', title)
        cv.text(cv.center_x(x0, x1, title) + TITLE_DX.get(kind, 0), ty, title)
        cv.rect(x0, ly, x1+1, ly+1, FG)
        def row(i, y, lab, val='', vx=328, key=None):
            sel = (i == d['sel']) and not d.get('pop') and not d.get('sub')
            if sel: cv.rect(x0+2, y, x1-1, y+16, FG)
            cv.text(x0+8, y, lab, inv=sel)
            if val != '': cv.text(vx, y, val, inv=sel)
            if key: cv.text(x1 - 14, y, key, inv=sel)
        if kind == 'font':
            S = d['fd'] if d.get('find') else d
            for i, (lab, key, bit) in enumerate(font_items(d)):
                y = 38 + 16*i
                if 0 < bit < 256: row(i, y, lab, ({None: '?', True: '○', False: '×'}[S['tri'][bit]]) if d.get('blk') else ('○' if d['attr'] & bit else '×'), 328, key)
                elif key in FONT_POP: row(i, y, lab, S['fonts'][key], 312, key)
                else: row(i, y, lab, '', 328, key)
        elif kind == 'para':
            f = d['fmt']
            for i, (lab, key, fld, rng, prm) in enumerate(PARA_ITEMS):
                y = 70 + 16*i
                if fld == 'align': row(i, y, lab, f['align'] or '', 320, key)
                elif fld in ('left', 'right', 'indent', 'spacing'): row(i, y, lab, '' if f[fld] is None else str(f[fld]), 328, key)
                else: row(i, y, lab, '', 328, key)
        elif kind == 'tocm':
            for i, (lab, lx) in enumerate(TOC_ITEMS):
                sel = (i == d['sel']); y = 68 + 16*i
                if sel: cv.rect(x0+2, y, x1-1, y+16, FG)
                cv.text(lx, y, lab, inv=sel)
        elif kind == 'special':
            for i, (lab, lx) in enumerate(SPECIAL_ITEMS):
                sel = (i == d['sel']); y = 68 + 16*i
                if sel: cv.rect(x0+2, y, x1-1, y+16, FG)
                cv.text(lx, y, lab, inv=sel); cv.text(SPECIAL_X, y, '표식', inv=sel)
        elif kind in ('hf_sel', 'hf_spec', 'mmenu'):
            for i, lab in enumerate(HF_SIDES if kind == 'hf_sel' else MMENU_ITEMS if kind == 'mmenu' else HF_SPECIAL):
                sel = (i == d['sel']); y = 68 + 16*i
                if sel: cv.rect(x0+2, y, x1-1, y+16, FG)
                cv.text(x0+8, y, lab, inv=sel)
        elif kind in ('phr_reg', 'phr_run'):
            for i in range(PHRASE_N):
                sel = (i == d['sel']); y = 68 + 16*i; lab, empty = self.phrase_label(i)
                if sel: cv.rect(x0+2, y, x1-1, y+16, FG)
                cv.text(x0+8, y, str((i + 1) % 10), inv=sel, dim=empty and not sel); cv.text(x0+32, y, lab if not empty else '(비어 있음)', inv=sel, dim=empty and not sel)
        elif kind == 'line':
            for i in range(LN.STYLES):
                sel = (i == d['sel']); y = 68 + 16*i
                if sel: cv.rect(x0+2, y, x1-1, y+16, FG)
                for j, kd in enumerate((2, 0, 0, 8, 0, 0, 3)): cv.cell(296 + 8*j, y, LN.lchar(i, kd), 0, sel)       # ┌──┬──┐ 모양 견본
        elif kind == 'chars':
            for i, lab in enumerate(CHARS_ITEMS):
                sel = (i == d['sel']); y = 68 + 16*i
                if sel: cv.rect(x0+2, y, x1-1, y+16, FG)
                cv.text(x0+8, y, lab, inv=sel)
        elif kind == 'print':
            po = self.popt; vals = {1: str(po['copies']), 2: RANGE_POP[po['range']][0], 8: d['out']}
            for i, lab in enumerate(PRINT_ITEMS): row(i, 68 + 16*i, lab, vals.get(i, ''))
        elif kind == 'hanja':
            cv.rect(x0, 193, x1+1, 194, FG)
            items = d['items']
            for k in range(d['row0']*5, min(len(items), (d['row0'] + 7)*5)):
                col, rw = k % 5, k // 5 - d['row0']; gx = 280 + 24*col; gy = 80 + 16*rw
                sel = (k == d['sel'])
                if sel: cv.rect(gx-6, gy, gx+20, gy+16, FG)
                cv.cell(gx, gy, items[k], 0, sel)
            if len(items) > 35: cv.text(x1 - 6 - cv.strw('%d/%d' % (d['sel'] + 1, len(items))), 194, '%d/%d' % (d['sel'] + 1, len(items)))
        elif kind in SEARCH_KINDS:
            f = ''.join(self.paras[0]); y = 69
            if d.get('selected'):
                cv.rect(88, y, 88 + cv.strw(f), y+16, FG); cv.text(88, y, f, inv=True)
                if self.blink: cv.rect(88 + cv.strw(f), y, 88 + cv.strw(f) + 8, y+16, FG)
            else:
                x = cv.text(88, y, f)
                if self.blink: cv.rect(x, y, x+8, y+16, FG)
        elif kind == 'saveas':
            for lab, lx, y in [('화일 이름은', 88, 74), ('덧붙이는 말', 88, 92), ('암호는', 128, 110)]:
                dis = lab == '암호는'                     # 암호 기능은 쓰지 않음
                cv.text(lx, y, lab, dim=dis); cv.text(184, y, ':', dim=dis)
            f = ''.join(self.paras[0])
            texts = [f if d['fi'] == 0 else d['name'], f if d['fi'] == 1 else d['rem']]
            for i, s in enumerate(texts):
                if i == d['fi'] and d.get('selected'):
                    x = 200 + cv.strw(s); cv.rect(200, 74 + 18*i, x, 90 + 18*i, FG); cv.text(200, 74 + 18*i, s, inv=True)
                else: x = cv.text(200, 74 + 18*i, s)
                if i == d['fi'] and self.blink: cv.rect(x, 74 + 18*i, x+8, 90 + 18*i, FG)
        if d.get('pop'):
            if d['pop'].get('under'): self.draw_pop(d['pop']['under'], False)        # 겹쳐 열린 상자 밑의 상자는 선택 표시를 끈다
            self.draw_pop(d['pop'], not d.get('sub'))
        if d.get('sub'): self.draw_num(d['sub'])
    def draw_num(self, sub):
        cv = self.cv; y0 = sub['top']; x0 = sub.get('x0', 272); x1 = x0 + sub.get('w', 285)
        cv.frame(x0, y0, x1, y0 + 35)
        cv.text(cv.center_x(x0 + 1, x1 + 1, sub['title']), y0 + 2, sub['title'])
        cv.rect(x0, y0 + 18, x1+1, y0 + 19, FG)
        if sub['fresh']:                                  # 처음 나타난 값은 반전해서 보여 주고, 글자를 치면 바뀐다
            cv.rect(x0 + 8, y0 + 19, x0 + 8 + cv.strw(sub['text']) + 8, y0 + 35, FG); cv.text(x0 + 8, y0 + 19, sub['text'], inv=True)
        else:
            x = cv.text(x0 + 8, y0 + 19, sub['text'])
            if self.blink: cv.rect(x, y0 + 19, x+8, y0 + 35, FG)
    def draw_msg(self):
        cv = self.cv; lines = self.msg
        if lines is ABOUT:
            cv.frame(144, 110, 485, 273); t = '레트로WP89'
            cv.text(cv.center_x(144, 485, t), 125, t)
            for i, l in enumerate(about_lines()): cv.text(cv.center_x(144, 485, l), 151 + 22*i, l)
            return
        w = max(cv.strw(l) for l in lines) + 32; h = len(lines)*16 + 32
        x0 = (W - w)//2; y0 = (H - h)//2
        cv.frame(x0, y0, x0+w, y0+h)
        for i, l in enumerate(lines): cv.text(x0 + 16, y0 + 16 + i*16, l)
    def zen_key(self, ev, k, shift):
        """전각·반각문자 입력: 물리 키(영문 자판 위치)로 Shift/보통 글리프를 고른다. 처리했으면 True"""
        t = ev.text(); self.commit(); full = self.zen.startswith('전각')
        if not t or not (0x21 <= ord(t[0]) <= 0x7E): return False
        if self.zen.endswith('사용자정의'): return True      # 사용자 글꼴(USER*.SFT)이 비어 있어 아무 글자도 나오지 않는다
        tab = ALL_TAB.get(self.zen)
        if tab is None: return False
        base = SHIFT_OF.get(t[0], t[0].lower())
        if base not in tab: return False
        g = tab[base][0 if (shift or t[0] in SHIFT_OF or t[0].isupper()) else 1]
        if g is None:                      # 자판에 빈 칸이면 보통 글자 그대로 (전각 상태에서는 전각 모양으로)
            self.put(zchar(ord(t[0]) - 0x20) if full else t[0]); return True
        self.put(g if isinstance(g, str) else zchar(g) if full else hchar(g)); return True
    def kb_label(self): return '한글 ' + ('풀어쓰기' if self.hkb == 6 else HKB[self.hkb]) + (' ' + GJ_MODES[self.gjm] if self.hkb == 5 else '') if self.hangul else '영문 ' + EKB[self.ekb]
    def draw_kbd(self):
        """[한]-[자판배열]: 지금 자판의 글쇠 배치 (칸마다 윗줄 = Shift, 아랫줄 = 보통 글자)"""
        cv = self.cv; tab = KBD_TAB[self.kbd]; f = cv.f; full = self.kbd.startswith('전각'); ko = self.kbd in ('한글 2벌식', '한글 3벌식', '한글 고어', '한글 직결 390', '한글 직결 2to3')
        cv.frame(64, 82, 557, 282)
        title = self.kbd + ' 자판'; w = cv.strw(title); x0 = 304 - ((w + 16) // 2 // 8) * 8      # 제목 상자는 8픽셀 칸 단위로 맞춘다
        for yy in range(93, 109):
            for xx in range(x0, x0 + w + 16):
                if (xx + yy) & 1: cv.rect(xx, yy, xx+1, yy+1, FG)
        cv.text(x0 + 8, 93, title)
        for ry, (y, sx) in enumerate(((117, 85), (156, 125), (195, 141), (234, 157))):
            for ci, key in enumerate(Z.ZEN_KEYS[ry]):
                x = sx + 32*ci
                cv.rect(x, y, x+31, y+1, FG); cv.rect(x, y+36, x+31, y+37, FG); cv.rect(x, y, x+1, y+37, FG); cv.rect(x+30, y, x+31, y+37, FG)
                cv.cell(x + 19, y + 3, '', 0, False, False, (f.ascii(key, 1), 8))
                for g, oy in zip(tab[key], (3, 19)):
                    if g is None: continue
                    if isinstance(g, str): raw = (f.ascii(chr(EXT_U2C.get(g, ord(g))), 0), 8)
                    elif isinstance(g, tuple): raw = (f.sp2[g[1]], 8) if g[0] == 'h' else (f.sp1[g[1]], 16)
                    else: raw = (f.sp1[g], 16) if full else (f.han[g], 16) if ko else (f.sp2[g], 8)
                    cv.cell(x + 3, y + oy, '', 0, False, False, raw)
    def show_msg(self, lines): self.msg = lines; self.redraw()
    def with_pageno(self, paras, n):
        """머릿말·꼬릿말 문단들에서 쪽 번호 표식을 n쪽의 번호 글자로 바꾼 사본"""
        out = []
        for q in paras:
            r = Para()
            for ch in q:
                if ch == PGNO: r.extend(ac(d, at(ch), fo(ch)) for d in str(n))
                else: r.append(ch)
            r.fmt = dict(q.fmt) if getattr(q, 'fmt', None) else None; out.append(r)
        return out
    def hf_lines(self, paras, n, step):
        """머릿말·꼬릿말 블록: (문단들, 줄 목록, 공백에 나눠 줄 칸, 줄마다의 높이)"""
        ps = self.with_pageno(paras, n); lines, xtra = self.layout_of(ps)
        return ps, lines, xtra, [step(h, sp) for (_pi, _s, _e, _x, h, sp) in lines]
    def draw_preview(self):
        with self.plain(): self._draw_preview()
    def _draw_preview(self):
        cv = self.cv
        cv.frame(5, 2, 425, 477)
        pages = self.paginate(); self.pv = max(0, min(self.pv, len(pages) - 1)); n = self.pv + 1
        step = lambda h, sp: max(1, 6 * (h // 16) + sp * self.popt['lead'] * 6 // 16)
        occ = self.fn_occ() if self.has_fn() else {}
        def put(ps, lines, xtra, y, occ=None):
            for pi, s_, e, x0, h, sp in lines:
                par = ps[pi]; col = x0
                for k, ch in enumerate(par[s_:e]):
                    w = cw_of(ch)
                    if ch != ' ' and ch not in MARK_IDX and ch != PB and not fo(ch) & OESI: cv.mini(11 + int(col * 3.69), y, ch, at(ch), w, fo(ch))
                    elif occ and (pi, s_ + k) in occ:                  # 본문의 각주 표식 자리: 번호(없으면 별표)를 윗첨자로
                        lab = self.fn_label(occ[(pi, s_ + k)][1])
                        for j, d in enumerate(lab): cv.mini(11 + int((col + j) * 3.69), y, ac(d, 0, 0x10), 0, 1, 0x10)
                    col += w + xtra.get((pi, s_ + k), 0)
                y += step(h, sp)
        y = 36
        for li in pages[self.pv]:
            pi, s_, e, x0, h, sp = self.lines[li]
            if self.is_pb(pi): continue
            info = self.picinfo.get(pi) if len(self.paras[pi]) == 1 else None
            if info:
                bx, bw, bh = 11 + int(info['x0'] * 3.69), max(3, int(info['cols'] * 3.69)), max(3, info['rows'] * 6)
                im, dx, dy = pic_scaled(info['pic'], bw - 2, bh - 2, True, False); cv.im.paste(pic_tint(im, BG, FG), (bx + 1 + dx, y + 1 + dy))
                for xx0, yy0, xx1, yy1 in ((bx, y, bx + bw, y + 1), (bx, y + bh - 1, bx + bw, y + bh), (bx, y, bx + 1, y + bh), (bx + bw - 1, y, bx + bw, y + bh)): cv.rect(xx0, yy0, xx1, yy1, FG)
                cps, cl, cx = info['cap']; put(cps, cl, cx, y + bh)
            else: put(self.paras, [(pi, s_, e, x0, h, sp)], self.xtra, y, occ)
            y += step(h, sp)
        fl = [(b, a, z) for b, a, z in self.fnpages[self.pv]]
        if fl:                                                          # 각주: 본문 아래 칸 맨 아래에 붙인다 (원본 화면의 위치와 대조)
            g = self.geom()
            y = 36 + (g['cap'] + g['fe']) * 6 // 16 - sum(step(*b['lines'][j][4:6]) for b, a, z in fl for j in range(a, z)) - sum(b['gap'] * 6 // 16 for b, a, z in fl[:-1])
            cv.rect(11, y - 3, 11 + int(80 * 3.69 / 3), y - 2, FG)      # 구분선: 글 너비의 1/3
            for b, a, z in fl:
                put(b['ps'], b['lines'][a:z], b['xtra'], y); y += sum(step(*b['lines'][j][4:6]) for j in range(a, z)) + b['gap'] * 6 // 16
        marks = self.hf_marks(); num = n + self.popt['pageno'] - 1
        hd, ft = self.hf_for('H', n, marks, num), self.hf_for('F', n, marks, num)
        if hd:
            ps, lines, xtra, hs = self.hf_lines(hd, num, step); put(ps, lines, xtra, 10)              # 머릿말은 위쪽 여백 바로 아래부터 (추정)
        if ft:
            ps, lines, xtra, hs = self.hf_lines(ft, num, step); put(ps, lines, xtra, 449 - sum(hs[:-1]))      # 꼬릿말은 마지막 줄이 아래 여백 위에 닿는다 (한 줄짜리는 원본 화면과 대조)
        cv.text(456, 50, '%d 장' % n)
        if self.clock: cv.text(W - 72, STATUS_Y, time.strftime('%H:%M:%S'))
    def draw_help(self):
        cv = self.cv
        n = len(self.help); pg = self.help_top // 28 + 1; tot = max(1, (n + 27) // 28)
        cv.rect(0, 0, W, 16, FG); cv.text(0, 0, 'retroWP89 %s 도움말  (%d/%d)   Up/Down 줄, PgUp/PgDn 쪽, Home/End, Esc 닫기' % (VERSION, pg, tot), inv=True)
        for k in range(28):
            li = self.help_top + k
            if li >= len(self.help): break
            cv.text(0, 18 + k*16, self.help[li])
    def load_help(self):
        """F1 도움말: 원본 HWP.HLP 대신 retrowp89_help.py에 든 글(README.md와 같은 글)을 쓴다"""
        try: import retrowp89_help as H
        except ImportError: return ['retrowp89_help.py 가 프로그램 옆에 없습니다.']
        return list(H.HELP_LINES)
    def paintEvent(self, ev):
        im = self.cv.im
        if self.inverted:                                   # 파란 바탕/흰 글자 <-> 흰 바탕/파란 글자
            m = im.convert('L').point(lambda v: 255 if v > 128 else 0)
            im = Image.composite(Image.new('RGB', (W, H), BG), Image.new('RGB', (W, H), FG), m)
        q = QImage(im.tobytes(), W, H, W*3, QImage.Format_RGB888)
        if self.scale != 1: q = q.scaled(W*self.scale, H*self.scale, Qt.IgnoreAspectRatio, Qt.FastTransformation)
        qp = QPainter(self); qp.drawImage(0, 0, q)
        self.paint_scrollbar(qp)

    # ----- 편집 연산 -----
    def put(self, ch, extra=0):
        p, c = self.cur; par = self.paras[p]
        ch = ac(ch, self.cur_attr, (self.cur_font & ~MODEF) | (DJ if (self.hangul and self.hkb == 5 and (0xAC00 <= ord(ch[0]) <= 0xD7A3 or 0x3131 <= ord(ch[0]) <= 0x3163)) else 0) | ((OES | extra) if (self.hangul and self.hkb == 6 and OESM.is_jamo(ch[0])) else 0))
        old = par[c] if (not self.insert and c < len(par)) else None
        ents = self.last_op[1] if self.last_op and self.last_op[0] == 'type' else []
        self.set_op(('type', ents + [(p, c, old)]))                  # 원상복구가 한 글자씩 되돌릴 수 있게 기록
        if not self.insert and c < len(par): par[c] = ch
        else: par.insert(c, ch)
        self.cur = (p, c+1)
    def oes_key(self, L, cap):
        """최현배 풀어쓰기: 2벌식 글쇠 자리의 자모를 낱자 하나씩 쓴다 (ㅐ -> ㅏㅣ). 영어처럼 문장 첫머리·고유명사 첫 글자를 대문자로 쓰는 표기라서
        Shift는 대문자다 (원래 풀어쓰기에 없는 쌍자음·ㅒㅖ 글쇠는 없다. ㄲ은 ㄱㄱ, ㅒ는 ㅑㅣ로 친다)"""
        self.commit()
        for i, jm in enumerate(OESM.SEQ.get(KEY2[L], KEY2[L])): self.put(jm, OESC if cap and i == 0 else 0)
    def commit(self):
        self.comp = None; self.flush_roma()
        if not getattr(self, '_t23_feed', False): self.t23 = []; self.t23_n = 0
    def flush_roma(self):
        if self.rbuf == 'n': self.rbuf = ''; self.put('ん' if self.ja == 'hira' else 'ン')
        self.rbuf = ''
    def comp_char(self):
        cho, jung, jong = self.comp
        if cho is not None and jung is not None and (jung >= 21 or cho >= 19 or jong >= 28):      # 아래아, 옛 중성, 옛 초성이 낀 글자는 옛한글 코드로
            return code_to_char(0x8000 | ((cho+2) << 10) | ((OLDM[jung] if jung >= 21 else R.MID_CODE[jung]) << 5) | self.fcode(jong))
        if cho is not None and jung is not None: return make_syl(cho, jung, jong)
        if cho is not None: return chr(R.OLD_CHO_U[cho]) if cho >= 19 else CHO_L[cho]
        return 'ㆍ' if jung == 21 else 'ㆎ' if jung == 22 else chr(R.OLD_JUNG_U[jung - 2]) if jung > 22 else JUNG_L[jung]
    @staticmethod
    def fcode(jong): return 1 if jong == 0 else jong + 1 if jong <= 16 else jong + 2 if jong <= 27 else {28: 18, 29: 30, 30: 31, 31: 0}[jong]      # 종성 번호 -> 조합형 종성 코드 (28~31: 옛 종성)
    def comp_start(self, cho, jung): self.comp = [cho, jung, 0]; self.put(self.comp_char())
    def comp_update(self): self._op_set = True; p, c = self.cur; self.paras[p][c-1] = ac(self.comp_char(), at(self.paras[p][c-1]), fo(self.paras[p][c-1]))
    def t23_key(self, j):
        """직결 2to3: 2벌식으로 친 자모를 모아 두었다가 3벌식 글쇠열로 바꿔 직결 입력에 넣는다.
        바뀔 수 있는 것은 마지막 모음 음절과 그 뒤 자음뿐이라, 그 부분만 지우고 다시 입력한다."""
        self.t23.append(j); self.t23_render()
    def t23_erase(self, n):
        for _ in range(n):
            ops = self.last_op[1] if self.last_op and self.last_op[0] == 'type' else None
            p, c = self.cur
            if ops:
                p, c, old = ops[-1]; par = self.paras[p]
                if old is None:
                    if c < len(par): del par[c]
                elif c < len(par): par[c] = old
                self.cur = (p, c); self.set_op(('type', ops[:-1]) if len(ops) > 1 else None)
            elif c > 0: del self.paras[p][c-1]; self.cur = (p, c-1)
    def t23_render(self):
        self._t23_feed = True
        try:
            self.t23_erase(self.t23_n); self.comp = None
            syls = K.to3(self.t23)
            iv = max((i for i, sy in enumerate(syls) if sy['vs']), default=0)      # 마지막 모음 음절부터 앞으로는 더 바뀔 수 없다
            start = self.cur[1]; fin = 0
            for i, sy in enumerate(syls):
                if i == iv: fin = self.cur[1] - start
                for kind, ch in K.keys3(sy):
                    if kind == 'c': self.s3_jamo('c', C_OF[ch])
                    elif kind == 'v': self.s3_jamo('v', V_OF[ch])
                    else: self.s3_jamo('j', JONG_L.index(ch))
                if i < len(syls) - 1: self.comp = None
            if not syls: iv = 0
            self.t23_n = self.cur[1] - start - fin
            self.t23 = self.t23[sum(sy['src'] for sy in syls[:iv]):]
        finally: self._t23_feed = False
    def hangul_key(self, j):
        if self.comp is None:
            return self.comp_start(C_OF[j], None) if j in C_OF else self.comp_start(None, V_OF[j])
        cho, jung, jong = self.comp
        if j in C_OF:
            if cho is None or jung is None: self.commit(); return self.comp_start(C_OF[j], None)
            if jong == 0:
                if j in J_OF: self.comp[2] = J_OF[j]; return self.comp_update()
            else:
                n = COMP_J.get((jong, J_OF.get(j)))
                if n: self.comp[2] = n; return self.comp_update()
            self.commit(); return self.comp_start(C_OF[j], None)
        v = V_OF[j]
        if cho is None or jong == 0:
            if jung is None: self.comp[1] = v; return self.comp_update()
            n = (COMP_V_GO if self.hkb == 2 else COMP_V).get((jung, v))
            if n: self.comp[1] = n; return self.comp_update()
            self.commit(); return self.comp_start(None, v)
        if jong >= 30:                                      # 고어: 모음 사이의 마지막 자음은 다음 글자의 초성 (ㆁ만 초성이 될 수 있고 ㆆ은 낱자)
            self.comp[2] = 0; self.comp_update(); self.commit()
            if jong == 31: return self.comp_start(27, v)
            self.put(chr(R.OLD_CHO_U[30])); return self.comp_start(None, v)
        first, second = SPLIT_J[jong] if jong in SPLIT_J else (0, jong)
        self.comp[2] = first; self.comp_update(); self.commit()
        self.comp_start(C_OF[JONG_L[second]], v)
    def backspace(self):
        if self.hangul and self.hkb == 5 and self.gjm == 1 and self.t23: self.t23.pop(); return self.t23_render()
        p, c = self.cur
        if self.comp:
            cho, jung, jong = self.comp
            if jong: self.comp[2] = SPLIT_J[jong][0] if jong in SPLIT_J else 0
            elif jung is not None: self.comp[1] = SPLIT_V[jung][0] if jung in SPLIT_V else None
            else: self.comp[0] = None
            if self.comp[0] is None and self.comp[1] is None:
                del self.paras[p][c-1]; self.cur = (p, c-1); self.comp = None
            else: self.comp_update()
            return
        if c > 0: del self.paras[p][c-1]; self.cur = (p, c-1)
        elif p > 0 and self.is_pb(p-1) and not self.dialog: del self.paras[p-1]; self.cur = (p-1, 0)
        elif p > 0 and not self.dialog:
            n = len(self.paras[p-1]); self.paras[p-1].extend(self.paras[p]); del self.paras[p]; self.cur = (p-1, n)
    def is_pb(self, p): return 0 <= p < len(self.paras) and len(self.paras[p]) == 1 and self.paras[p][0] == PB
    # ----- 페이지 정돈 (자동 쪽 나눔 표시) -----
    def has_auto(self): return any(par.auto for par in self.paras)
    @staticmethod
    def join_auto(paras, poss):
        """자동 쪽 나눔 표시를 모두 없애고 잘렸던 문단을 다시 이은 새 목록과, poss의 (문단, 칸) 위치를 옮긴 값을 돌려준다"""
        out, mp, pend, i = [], {}, [], 0
        while i < len(paras):
            par = paras[i]
            if par.auto:
                prev = out[-1] if out else None
                if prev is not None and prev.cont and i + 1 < len(paras):
                    nxt = paras[i+1]; n = len(prev); prev.extend(nxt); prev.cont = nxt.cont
                    mp[i] = (len(out)-1, n); mp[i+1] = (len(out)-1, n)
                    i += 2; continue
                pend.append(i); i += 1; continue
            for q in pend: mp[q] = (len(out), 0)
            pend = []; mp[i] = (len(out), 0); out.append(par); i += 1
        for q in pend: mp[q] = (max(0, len(out)-1), len(out[-1]) if out else 0)
        res = []
        for pos in poss:
            if pos is None: res.append(None); continue
            p, c = pos; np_, off = mp.get(p, (0, 0))
            res.append((np_, off + (0 if paras[p].auto else c)))
        return out, res
    def unpaginate(self):
        if not self.has_auto(): return
        self.paras, (self.cur, self.anchor) = self.join_auto(self.paras, [self.cur, self.anchor])
        self.relayout()
    def clean_paras(self):
        """저장용: 자동 쪽 나눔 표시를 뺀 문단 목록 (원래 문서 그대로)"""
        if not self.has_auto(): return self.paras
        import copy
        tmp = []
        for par in self.paras:
            q = Para(par); q.fmt = par.fmt; q.auto = par.auto; q.cont = par.cont; tmp.append(q)
        return self.join_auto(tmp, [])[0]
    def repaginate(self):
        """페이지 정돈: 쪽 분량을 다시 계산해 쪽이 넘어가는 자리마다 쪽 나눔 표시 줄을 넣는다"""
        self.unpaginate(); self.relayout()
        brk = {}; pgs = self.paginate()
        for k in range(1, len(pgs)):
            pg, prev = pgs[k], pgs[k - 1]
            if not pg or (prev and self.is_pb(self.lines[prev[-1]][0])): continue      # 지은이가 넣은 쪽 나눔 뒤는 이미 나뉘어 있다
            pi, s0 = self.lines[pg[0]][:2]; brk.setdefault(pi, []).append(s0)
        if not brk: self.page_no = self.page_of(self.cur[0]); return self.redraw()
        cp, cc = self.cur; an = self.anchor; starts = {}; out = []
        for pi, par in enumerate(self.paras):
            offs = brk.get(pi)
            if not offs: starts[pi] = [(0, len(out))]; out.append(par); continue
            base = pfmt(par); cuts = sorted(set(offs) | {0}) + [len(par)]; starts[pi] = []
            if 0 in offs: out.append(self._auto_pb())             # 문단 맨 앞에서 쪽이 넘어가면 문단은 그대로 두고 표시 줄만
            for j in range(len(cuts) - 1):
                piece = Para(par[cuts[j]:cuts[j+1]]); piece.cont = j < len(cuts) - 2
                if cuts[j] == 0: piece.fmt = par.fmt
                else: f = dict(base); f['indent'] = 0; piece.fmt = f
                if j and cuts[j] != 0: out.append(self._auto_pb())
                starts[pi].append((cuts[j], len(out))); out.append(piece)
        def mapc(pos):
            if pos is None: return None
            p, c = pos; st = [t for t in starts[p] if t[0] <= c][-1]
            return (st[1], c - st[0])
        self.cur = mapc((cp, cc)); self.anchor = mapc(an)
        self.paras = out; self.relayout(); self.page_no = self.page_of(self.cur[0]); self.scroll_to_cursor(); self.redraw()
    def _auto_pb(self):
        q = Para([ac(PB)]); q.auto = True; return q
    def page_break(self):
        """쪽 나누기 (Ctrl-Enter): 커서 자리에서 문단을 나누고 그 사이에 쪽 나눔 표시 한 줄을 넣는다"""
        p, c = self.cur; par = self.paras[p]
        rest = Para(par[c:]); rest.fmt = dict(pfmt(par)) if getattr(par, 'fmt', None) else None
        del par[c:]
        self.paras[p+1:p+1] = [Para([ac(PB)]), rest]; self.cur = (p+2, 0)
    def paper_mm(self):
        return tuple(self.custom) if self.paper == '사용자 정의' else PAPERS[self.paper]
    def geom(self):
        """용지와 여백에서 쪽 모양을 계산: 원본 한 점을 s 점(300dpi)으로 찍고, 한 쪽에 들어가는 높이(원본 점 단위)를 구한다"""
        mm = lambda v: int(round(v * DPI / 25.4))
        w, h = self.paper_mm(); pw, ph = mm(w), mm(h)
        m = self.margin; L, R = mm(SIDE_MM + m['왼쪽 띄기']), mm(SIDE_MM)
        T, B = mm(m['위쪽 여백'] + m['머릿말 길이']), mm(m['아래 여백'] + m['꼬릿말 길이'])      # 머릿말·꼬릿말 자리는 본문 밖
        s = max(1, (pw - L - R) // 640)
        return {'pw': pw, 'ph': ph, 'L': L, 'T': T, 's': s, 'cap': max(16, (ph - T - B) // s), 'hp': mm(m['머릿말 길이']) // s, 'fp': mm(m['꼬릿말 길이']) // s, 'fe': (mm(m['꼬릿말 길이']) // s) * 3 // 2, 'bot': mm(m['꼬릿말 길이']) // s + (((mm(m['꼬릿말 길이']) // s) * 3 // 2) if self.has_fn() else 0)}      # hp, fp: 머릿말·꼬릿말 자리의 높이 (원본 점)
    def cur_pft(self):
        """지금 고른 24핀 글꼴(없거나 --pft off면 None)"""
        if PFT_MODE == 'off': return None
        w = self.popt['hg']
        if w not in self.pfts: self.pfts[w] = PFTF.find_pft(self.res, str(w))
        return self.pfts[w]
    def hh_of(self, h, sp):
        """출력과 페이지 정돈에서 한 줄이 차지하는 높이: 문단 모양의 줄 간격에 인쇄옵션의 줄간 확대를 곱한다 (편집 화면에는 영향 없음)"""
        return max(2, h + sp * self.popt['lead'])
    def paginate(self):
        """쪽 나누기: 각 쪽에 들어갈 줄 번호 목록 (쪽 나눔 표시나 칸이 차면 다음 쪽). 각주는 그 표식이 있는 줄과 같은 쪽 아래에 붙이고,
        자리가 모자라면 각주의 첫 줄만 이 쪽에 두고 나머지는 다음 쪽 아래로 넘긴다 (self.fnpages: 쪽마다 [(각주, 시작 줄, 끝 줄)])"""
        g = self.geom(); cap = g['cap']; fe = g['fe']; occ = self.fn_occ() if self.has_fn() else {}
        pages, fnp, cur, y, pend = [], [], [], 0, []
        def place(pend, y):
            if not pend: return [], []
            avail = cap + fe - y - FN_GAP
            take = [[b, a, a + 1] for b, a in pend]; used = sum(b['hs'][a] for b, a in pend) + sum(b['gap'] for b, a in pend[:-1])
            for t in take:
                b = t[0]
                while t[2] < len(b['hs']) and used + b['hs'][t[2]] <= avail: used += b['hs'][t[2]]; t[2] += 1
                if t[2] < len(b['hs']): break
            return [tuple(t) for t in take], [(t[0], t[2]) for t in take if t[2] < len(t[0]['hs'])]
        for li, (pi, s, e, x0, h, sp) in enumerate(self.lines):
            if self.paras[pi].auto: continue                 # 자동 쪽 나눔 줄은 쪽 계산에 넣지 않는다 (쪽은 칸 수로 다시 계산)
            if self.is_pb(pi):
                cur.append(li); t, pend = place(pend, y); pages.append(cur); fnp.append(t); cur, y = [], 0; continue
            hh = self.hh_of(h, sp)
            new = [(self.fn_block(*occ[(pi, i)]), 0) for i in range(s, e) if (pi, i) in occ] if occ else []
            if cur:
                need = sum(b['hs'][a] for b, a in pend + new) + sum(b['gap'] for b, a in (pend + new)[:-1])
                if y + hh > cap or (need and y + hh + FN_GAP + need > cap + fe):
                    t, pend = place(pend, y); pages.append(cur); fnp.append(t); cur, y = [], 0
            pend = pend + new; cur.append(li); y += hh
        if cur or not pages or pend:
            t, pend = place(pend, y); pages.append(cur); fnp.append(t)
        while pend: t, pend = place(pend, 0); pages.append([]); fnp.append(t)
        self.fnpages = fnp
        return pages
    def page_of(self, p):
        li = self.cur_line((p, self.cur[1])) if self.lines else 0
        for n, pg in enumerate(self.paginate()):
            if li in pg: return n + 1
        return 1
    def page_move(self, d):
        pages = [pg for pg in self.paginate() if pg]; li = self.cur_line()
        n = next((i for i, pg in enumerate(pages) if li in pg), 0)
        if d > 0:
            if n + 1 < len(pages): L = self.lines[pages[n+1][0]]; self.cur = (L[0], L[1])
            else: self.cur = (len(self.paras) - 1, len(self.paras[-1]))
        else:
            first = self.lines[pages[n][0]]
            if (self.cur == (first[0], first[1]) or li == pages[n][0] and self.cur[1] == first[1]) and n > 0: first = self.lines[pages[n-1][0]]
            self.cur = (first[0], first[1])
    def render_pages(self, sel=None):
        with self.plain(): return self._render_pages(sel)
    def _render_pages(self, sel=None):
        """쪽마다 원본 크기(640 x (머릿말 자리 + 쪽 높이 + 꼬릿말 자리)) 1비트 그림 (검은 글자, 흰 종이)"""
        g = self.geom(); pages = []; hp, fp = g['hp'], g['fp']
        allp = self.paginate(); marks = self.hf_marks(); fnp = self.fnpages; occ = self.fn_occ() if self.has_fn() else {}; bot = g['bot']
        self.pplaces = {}; pft = self.cur_pft()
        for n in (range(len(allp)) if sel is None else [n for n in sel if n < len(allp)]):
            pg = allp[n]; self.pplaces[n] = []
            if pft: pcv = PrintCanvas(self.cv.f, self.cv.hanja, pft, (640, hp + g['cap'] + bot))
            else: pcv = Canvas(self.cv.f, self.cv.hanja); pcv.im = Image.new('RGB', (640, hp + g['cap'] + bot), BG)
            def put(ps, lines, xtra, y, occ=None):
                for pi, s_, e, x0, h, sp in lines:
                    x = x0 * 8
                    for i in range(s_, e):
                        ch = ps[pi][i]
                        if ch != PB and ch not in MARK_IDX: x += pcv.cell(x, y if at(ch) & A_TALL else y + h - 16, ch, at(ch), False, False, None, fo(ch))
                        elif occ and (pi, i) in occ:                  # 본문의 각주 표식 자리: 번호(없으면 별표)를 윗첨자로
                            for d in self.fn_label(occ[(pi, i)][1]): pcv.cell(x, y + h - 16, d, 0, False, False, None, 0x10); x += 8
                            x += 8 * (FN_W - len(self.fn_label(occ[(pi, i)][1])))
                        x += 8 * xtra.get((pi, i), 0)
                    y += self.hh_of(h, sp)
            y = hp
            for li in pg:
                pi, s_, e, x0, h, sp = self.lines[li]
                if self.is_pb(pi): continue
                info = self.picinfo.get(pi) if len(self.paras[pi]) == 1 else None
                if info:
                    bw, bh = info['cols'] * 8, info['rows'] * 16; bx = info['x0'] * 8
                    if PIC_DITHER and pft: pcv.put_pic(info['pic'], bx, y, bw, bh)
                    elif PIC_DITHER: im, dx, dy = pic_scaled(info['pic'], bw - 2, bh - 2, True); pcv.im.paste(pic_tint(im, FG, BG), (bx + 1 + dx, y + 1 + dy))
                    else: self.pplaces[n].append((info['pic'], bx + 1, y + 1, bw - 2, bh - 2))      # 회색조 그림은 PDF에 따로 얹는다 (쪽 비트맵에는 빈 칸)
                    for xx0, yy0, xx1, yy1 in ((bx, y, bx + bw, y + 1), (bx, y + bh - 1, bx + bw, y + bh), (bx, y, bx + 1, y + bh), (bx + bw - 1, y, bx + bw, y + bh)): pcv.rect(xx0, yy0, xx1, yy1, FG)
                    cps, cl, cx = info['cap']; put(cps, cl, cx, y + bh)
                else: put(self.paras, [(pi, s_, e, x0, h, sp)], self.xtra, y, occ)
                y += self.hh_of(h, sp)
            fl = fnp[n]
            if fl:
                y = hp + g['cap'] + g['fe'] - sum(b['hs'][j] for b, a, z in fl for j in range(a, z)) - sum(b['gap'] for b, a, z in fl[:-1])
                pcv.rect(0, y - FN_RULE, 640 // 3, y - FN_RULE + 1, FG)      # 구분선: 글 너비의 1/3
                for b, a, z in fl:
                    put(b['ps'], b['lines'][a:z], b['xtra'], y); y += sum(b['hs'][j] for j in range(a, z)) + b['gap']
            for which, bottom in (('H', False), ('F', True)):
                num = n + self.popt['pageno']
                ps_ = self.hf_for(which, n + 1, marks, num)
                if not ps_: continue
                ps, lines, xtra, hs = self.hf_lines(ps_, num, self.hh_of)
                put(ps, lines, xtra, (hp + g['cap'] + bot - sum(hs)) if bottom else 0)      # 꼬릿말은 자리 맨 아래에 맞추고, 머릿말은 맨 위에서 시작
            pages.append(pcv.im.convert('L').point(lambda v: 0 if v > 200 else 255).convert('1'))
        return pages
    def write_pdf(self, path, sel=None):
        """가벼운 PDF: 쪽마다 원본 크기의 1비트 그림을 압축해 넣고 PDF의 확대 변환으로 용지에 맞춘다 (점 그대로 확대, 보간 없음)"""
        import zlib
        g = self.geom(); w_mm, h_mm = self.paper_mm(); pt = 72 / 25.4
        PW, PH = w_mm * pt, h_mm * pt; k = g['s'] * 72 / DPI
        iw, ih = 640 * k, (g['hp'] + g['cap'] + g['bot']) * k; ix, iy = g['L'] * 72 / DPI, PH - (g['T'] - g['hp'] * g['s']) * 72 / DPI - ih      # 그림은 머릿말 자리부터 꼬릿말 자리까지
        pages = self.render_pages(sel); objs = []; order = list(self.pplaces); pl = self.pplaces
        def add(b): objs.append(b); return len(objs)
        add(None); add(None)                                    # 1: 카탈로그, 2: 쪽 목록 (나중에 채움)
        kids = []
        for pn, im in enumerate(pages):
            data = zlib.compress(im.tobytes(), 9)
            img = add(('<< /Type /XObject /Subtype /Image /Width %d /Height %d /ColorSpace /DeviceGray /BitsPerComponent 1 '
                       '/Interpolate false /Filter /FlateDecode /Length %d >>\nstream\n' % (im.width, im.height, len(data))).encode() + data + b'\nendstream')
            cs = ('q %.3f 0 0 %.3f %.3f %.3f cm /Im Do Q' % (iw, ih, ix, iy)).encode(); xo = '/Im %d 0 R' % img
            for j, (pic, bx, by, bw, bh) in enumerate(pl.get(order[pn], [])):      # 회색조 그림: 쪽 비트맵의 상자 안에 원래 해상도 가까이로 얹는다
                gi, dx, dy = pic_scaled(pic, bw, bh, False)
                k2 = min(g['s'], max(1, pic['w'] // max(1, bw)))                  # 점당 화소 수 (원본이 작으면 그만큼만)
                big = Image.open(__import__('io').BytesIO(pic['data'])).convert('L'); fw, fh = max(1, gi.width * k2), max(1, gi.height * k2)
                big = big.resize((fw, fh), Image.LANCZOS); gd = zlib.compress(big.tobytes(), 9)
                gn = add(('<< /Type /XObject /Subtype /Image /Width %d /Height %d /ColorSpace /DeviceGray /BitsPerComponent 8 /Filter /FlateDecode /Length %d >>\nstream\n'
                          % (fw, fh, len(gd))).encode() + gd + b'\nendstream')
                xo += ' /P%d %d 0 R' % (j, gn)
                cs += (' q %.3f 0 0 %.3f %.3f %.3f cm /P%d Do Q' % (gi.width * k, gi.height * k, ix + (bx + dx) * k, iy + ih - (by + dy + gi.height) * k, j)).encode()
            cont = add(('<< /Length %d >>\nstream\n' % len(cs)).encode() + cs + b'\nendstream')
            kids.append(add(('<< /Type /Page /Parent 2 0 R /MediaBox [0 0 %.2f %.2f] /Resources << /XObject << %s >> >> /Contents %d 0 R >>'
                             % (PW, PH, xo, cont)).encode()))
        objs[0] = b'<< /Type /Catalog /Pages 2 0 R >>'
        objs[1] = ('<< /Type /Pages /Count %d /Kids [%s] >>' % (len(kids), ' '.join('%d 0 R' % n for n in kids))).encode()
        out = bytearray(b'%PDF-1.4\n'); offs = []
        for n, b in enumerate(objs, 1):
            offs.append(len(out)); out += b'%d 0 obj\n' % n + b + b'\nendobj\n'
        xr = len(out); out += b'xref\n0 %d\n0000000000 65535 f \n' % (len(objs) + 1)
        for o in offs: out += b'%010d 00000 n \n' % o
        out += b'trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n' % (len(objs) + 1, xr)
        open(path, 'wb').write(bytes(out))
        return len(pages)
    def delete(self):
        p, c = self.cur
        if c == len(self.paras[p]) and self.is_pb(p+1) and not self.dialog: del self.paras[p+1]; return
        if c < len(self.paras[p]): del self.paras[p][c]
        elif p+1 < len(self.paras) and not self.dialog: self.paras[p].extend(self.paras[p+1]); del self.paras[p+1]
    def newline(self):
        p, c = self.cur; par = self.paras[p]
        new = Para(par[c:]); new.fmt = dict(pfmt(par)) if getattr(par, 'fmt', None) else None
        del par[c:]; self.paras.insert(p+1, new); self.cur = (p+1, 0)
    def del_line(self):
        p, _ = self.cur; self.last_del = list(self.paras[p])
        if len(self.paras) > 1: del self.paras[p]
        else: self.paras[0] = Para()
        self.cur = (min(p, len(self.paras)-1), 0)
    def del_word(self):
        p, c = self.cur; par = self.paras[p]; e = c
        while e < len(par) and par[e] != ' ': e += 1
        while e < len(par) and par[e] == ' ': e += 1
        if e > c: self.last_del = list(par[c:e]); del par[c:e]
    def del_to_end(self):
        p, c = self.cur; par = self.paras[p]
        if c < len(par): self.last_del = list(par[c:]); del par[c:]
    def undelete(self):
        if self.last_del is None: return
        p, c = self.cur; self.paras[p][c:c] = self.last_del
    def move_line(self, d):
        li = self.cur_line() + d
        li = max(0, min(len(self.lines) - 1, li))
        pi, s, e, x0, h, sp = self.lines[li]; self.cur = (pi, self.idx_at(li, self.want))
    def move_word(self, d):
        p, c = self.cur; par = self.paras[p]
        if d > 0:
            while c < len(par) and par[c] != ' ': c += 1
            while c < len(par) and par[c] == ' ': c += 1
        else:
            while c > 0 and par[c-1] == ' ': c -= 1
            while c > 0 and par[c-1] != ' ': c -= 1
        self.cur = (p, c)
    def fmt_paras(self):
        """문단 모양의 대상: 블록이 있으면 블록에 걸친 모든 문단, 없으면 커서가 있는 문단"""
        r = self.sel_range()
        return range(r[0][0], r[1][0] + 1) if r else [self.cur[0]]
    def set_fmt(self, key, val):
        for p in self.fmt_paras():
            if not isinstance(self.paras[p], Para): self.paras[p] = Para(self.paras[p])
            f = dict(pfmt(self.paras[p])); f[key] = val; self.paras[p].fmt = f

    # ----- 찾기/바꾸기 -----
    @staticmethod
    def parse_opts(o):
        """선택사항 글자: G 처음부터, B 거꾸로, W 낱말만, U 대소문자 무시, N 묻지 않음, A 글자모양, ? 와일드카드, 숫자 횟수"""
        o = o.upper(); n = ''.join(c for c in o if c.isdigit())
        return {'G': 'G' in o, 'B': 'B' in o, 'W': 'W' in o, 'U': 'U' in o, 'N': 'N' in o, 'A': 'A' in o, 'Q': '?' in o, 'n': int(n) if n else 0}
    def match_at(self, par, i, pat, o):
        for k, pc in enumerate(pat):
            ch = par[i+k]
            if o['Q'] and pc == '?':
                if ch == PB: return False
            else:
                a, b = str(ch), str(pc)
                if o['U']: a, b = a.lower(), b.lower()
                if a != b: return False
            if o['A'] and (at(ch) != self.cur_attr or fo(ch) != self.cur_font): return False
        if o['W']:
            if i > 0 and str(par[i-1]).isalnum(): return False
            e = i + len(pat)
            if e < len(par) and str(par[e]).isalnum(): return False
        return True
    def find_from(self, text, o, pos, back):
        """pos부터 찾는다 (앞으로는 pos 포함, 거꾸로는 pos 앞쪽). 찾으면 (문단, 칸), 없으면 None"""
        pat = list(text)
        if not pat: return None
        p, c = pos
        if not back:
            for pi in range(p, len(self.paras)):
                par = self.paras[pi]
                for i in range(c if pi == p else 0, len(par) - len(pat) + 1):
                    if self.match_at(par, i, pat, o): return (pi, i)
        else:
            for pi in range(p, -1, -1):
                par = self.paras[pi]
                hi = min(c - 1, len(par) - len(pat)) if pi == p else len(par) - len(pat)
                for i in range(hi, -1, -1):
                    if self.match_at(par, i, pat, o): return (pi, i)
        return None
    def start_pos(self, o):
        if o['G']: return (len(self.paras) - 1, len(self.paras[-1])) if o['B'] else (0, 0)
        return self.cur
    def do_find(self, text, opts):
        """찾기: 선택사항에 따라 (숫자만큼 되풀이해서) 찾아 커서를 그 자리에 둔다"""
        o = self.parse_opts(opts); back = o['B']; pos = self.start_pos(o)
        if not o['G'] and not back:        # 이미 찾은 자리에서 다시 찾으면 다음 것으로
            pos = (pos[0], pos[1] + (1 if pos[1] < len(self.paras[pos[0]]) else 0))
        hit = None
        for _ in range(max(1, o['n'])):
            h = self.find_from(text, o, pos, back)
            if h is None: break
            hit = h; pos = (h[0], h[1] + (0 if back else 1))
        if hit is None: return self.show_msg(['찾는 문자열이 없습니다'])
        self.cur = hit
    def start_replace(self, a, b, opts):
        o = self.parse_opts(opts); self.snap_op()
        self.rep = {'a': a, 'b': b, 'o': o, 'pos': self.start_pos(o), 'done': 0}
        self.rep_step()
    def do_replace_at(self, pi, i):
        r = self.rep; par = self.paras[pi]; n = len(r['a']); first = par[i]
        new = [ac(x, at(first), fo(first)) for x in r['b']]
        par[i:i+n] = new
        r['done'] += 1; r['pos'] = (pi, i) if r['o']['B'] else (pi, i + len(new))
    def rep_step(self):
        """바꾸기를 이어 간다: 묻지 않으면(N) 끝까지, 묻는 경우 찾을 때마다 [Y / N]을 기다린다"""
        r = self.rep; o = r['o']; self.confirm = None
        while True:
            if o['n'] and r['done'] >= o['n']: break
            h = self.find_from(r['a'], o, r['pos'], o['B'])
            if h is None: break
            if o['N']: self.do_replace_at(*h); continue
            self.cur = h; self.confirm = True; self.relayout(); self.scroll_to_cursor(); return self.redraw()
        n = r['done']; self.rep = None; self.relayout(); self.scroll_to_cursor()
        self.show_msg(['%d 군데를 바꾸었습니다' % n] if n else ['찾는 문자열이 없습니다'])
    def confirm_key(self, k):
        r = self.rep; h = self.cur
        if k == Qt.Key_Y: self.do_replace_at(*h)
        elif k == Qt.Key_N: r['pos'] = (h[0], h[1]) if r['o']['B'] else (h[0], h[1] + 1)
        elif k == Qt.Key_Escape: self.confirm = None; self.rep = None; self.relayout(); return self.redraw()
        else: return
        self.relayout(); self.rep_step()

    # ----- 한자 -----
    def load_hdic(self):
        if self.hdic is not None: return self.hdic
        self.hdic = {}
        for base in (self.res, os.path.dirname(os.path.abspath(__file__))):
            p = os.path.join(base, 'hanja_ko.txt')
            if os.path.exists(p):
                for l in open(p, encoding='utf-8'):
                    parts = l.split()
                    if len(parts) >= 2: self.hdic[parts[0]] = ''.join(parts[1:])
                break
        return self.hdic
    def hanja_key(self):
        self.commit(); p, c = self.cur
        if c == 0: return
        ch = str(self.paras[p][c-1]); d = self.load_hdic()
        if not d: return self.show_msg(['한자 사전(hanja_ko.txt)이 없습니다'])
        if ch not in d: return self.show_msg(['이 글자에 해당하는 한자가 없습니다'])
        self.saved = {'doc': (self.paras, self.cur, None, self.lines), 'top': self.top, 'insert': self.insert}
        self.dialog = {'kind': 'hanja', 'items': [ch] + list(d[ch]), 'sel': 1 if len(d[ch]) else 0, 'pos': (p, c-1), 'row0': 0}
        self.redraw()

    # ----- 대화상자 -----
    def open_dialog(self, kind, text=''):
        self.commit()
        self.saved = {'doc': (self.paras, self.cur, None, self.lines), 'top': self.top, 'insert': self.insert}
        self.dialog = {'kind': kind, 'sel': 0, 'selected': kind == 'open' or (kind in SEARCH_KINDS and bool(text))}      # 앞서 쓴 내용이 있으면 반전으로 보이고 바로 쓰면 지워진다
        d = self.dialog
        if kind in ('font', 'para'): d['prev_op'] = self.last_op; d['sig0'] = self.doc_sig(); self.snap_op()
        if kind == 'font':
            r = self.sel_range()
            d['attr'] = at(self.paras[r[0][0]][r[0][1]]) if r else self.cur_attr
            cf = at_f = (fo(self.paras[r[0][0]][r[0][1]]) if r else self.cur_font)
            d['fonts'] = {'K': KNAMES[cf & 15], 'E': ENAMES[(cf >> 4) & 15], 'J': self.fonts.get('J', '')}
            if r:                      # 블록이 있으면 '새 글자 모양': 값은 ?(그대로 둠)에서 시작하고, 찾기로 '찾는 글자 모양'을 정할 수 있다
                d['blk'] = True; d['find'] = False; d['title'] = '새 글자 모양'
                d['tri'] = {it[2]: None for it in FONT_ITEMS if 0 < it[2] < 256}; d['fonts'] = {'K': '', 'E': '', 'J': ''}
                d['fd'] = {'tri': dict(d['tri']), 'fonts': {'K': '', 'E': '', 'J': ''}}
        elif kind == 'para':
            fs = [pfmt(self.paras[p]) for p in self.fmt_paras()]       # 블록 안의 문단들이 서로 다르면 그 항목은 비운다
            d['fmt'] = {k: (fs[0][k] if all(f[k] == fs[0][k] for f in fs) else None) for k in DEF_FMT}
        elif kind == 'cal': td = datetime.date.today(); d['ym'] = [td.year, td.month]
        elif kind == 'calc': d['expr'] = ''; d['res'] = ''
        elif kind == 'print': d['out'] = self.out_dir; d['sel'] = 0
        elif kind == 'line': d['sel'] = self.line_style
        elif kind == 'hf_sel': d['which'] = text; d['title'] = HF_NAMES[text]
        elif kind in ('phr_reg', 'phr_run'):
            want = (lambda ph: ph is None) if kind == 'phr_reg' else (lambda ph: ph is not None)      # 등록은 첫 빈칸, 실행은 첫 등록된 칸에서 시작
            d['sel'] = next((i for i, ph in enumerate(self.phrases) if want(ph)), 0)
        elif kind == 'goline': d['title'] = '찾아갈 행은? (1 - %d)' % sum(1 for l in self.lines if not self.paras[l[0]].auto)
        elif kind == 'gopage': d['title'] = '찾아갈 페이지는? (1-%d)' % len([pg for pg in self.paginate() if pg])
        elif kind in FIELD_KINDS:
            if kind == 'saveas': d['rem'] = self.remarks; d['name'] = text; d['fi'] = 0; d['selected'] = bool(text)      # 화일 이름은 반전으로 보이고, 바로 치면 새로 쓰고 Enter만 치면 그대로 둔다
            self.paras = [Para(ac(x) for x in text)]; self.cur = (0, len(text)); self.comp = None; self.lines = [(0, 0, len(text), 0, 16, 0)]
            self.insert = True
        self.redraw()
    def close_dialog(self, accept):
        d = self.dialog; kind = d['kind']
        if kind == 'saveas' and not accept: self.quit_after = False
        field = ''.join(self.paras[0]) if kind in FIELD_KINDS else ''
        if kind == 'saveas':
            if d['fi'] == 1: d['rem'], field = field, d['name']
        if kind in FIELD_KINDS: self.commit()
        self.paras, self.cur, _c, self.lines = self.saved['doc']; self.top = self.saved['top']; self.insert = self.saved['insert']
        self.comp = None; self.dialog = None; self.saved = None
        if accept: self.dialog_done(kind, field, d)
        if kind in ('font', 'para') and 'sig0' in d and self.doc_sig() == d['sig0']: self.last_op = d['prev_op']          # 바꾼 것이 없으면 앞의 작업이 그대로 되돌릴 대상
        self.relayout(); self.scroll_to_cursor(); self.redraw()
    def shape_ok(self, ch, tri, fonts):
        a = at(ch); f = fo(ch)
        for bit, v in tri.items():
            if v is not None and bool(a & bit) != v: return False
        ks = KNAMES.index(fonts['K']) if fonts['K'] in KNAMES else None
        es = ENAMES.index(fonts['E']) if fonts['E'] in ENAMES else None
        if ks is None and es is None: return True
        if islat(str(ch)[0]): return es is not None and (f >> 4) & 15 == es
        return ks is not None and f & 15 == ks
    def find_shape(self, d):
        """찾는 글자 모양: 커서에서 뒤로 그 모양인 글자를 찾아, 그 글자들이 끝난 바로 다음으로 커서를 옮긴다"""
        S = d['fd']; p0, c0 = self.cur; hit = None
        for p in range(p0, len(self.paras)):
            par = self.paras[p]
            for i in range(c0 if p == p0 else 0, len(par)):
                if self.shape_ok(par[i], S['tri'], S['fonts']):
                    e = i
                    while e < len(par) and self.shape_ok(par[e], S['tri'], S['fonts']): e += 1
                    hit = (p, e); break
            if hit: break
        self.close_dialog(False)
        if hit: self.cur = hit; self.anchor = None; self.comp = None; self.sync_attr(); self.scroll_to_cursor(); self.redraw()
        else: self.show_msg(['찾는 글자 모양이 없습니다'])
    def dialog_done(self, kind, field, d):
        if kind == 'font' and d.get('blk'):
            r = self.sel_range()
            if r:
                tri = d['tri']; K = KNAMES.index(d['fonts']['K']) if d['fonts']['K'] in KNAMES else None; E = ENAMES.index(d['fonts']['E']) if d['fonts']['E'] in ENAMES else None
                for p in range(r[0][0], r[1][0] + 1):
                    par = self.paras[p]
                    for i in range(r[0][1] if p == r[0][0] else 0, r[1][1] if p == r[1][0] else len(par)):
                        a = at(par[i]); f = fo(par[i])
                        for bit, v in tri.items():
                            if v is True: a |= bit
                            elif v is False: a &= ~bit
                        if K is not None: f = (f & ~15) | K
                        if E is not None: f = (f & ~0xF0) | (E << 4)
                        par[i] = ac(str(par[i]), a, f)
                self.anchor = None; self.sync_attr()
            return
        if kind == 'font':
            self.cur_attr = d['attr']; self.fonts = d['fonts']; self.cur_font = font_idx(d['fonts'])
            r = self.sel_range()
            if r:
                for p in range(r[0][0], r[1][0] + 1):
                    par = self.paras[p]
                    for i in range(r[0][1] if p == r[0][0] else 0, r[1][1] if p == r[1][0] else len(par)): par[i] = ac(str(par[i]), d['attr'], self.cur_font)
                self.anchor = None; self.sync_attr()                  # 블록에 입힌 모양은 이어서 칠 글자에 번지지 않는다
        elif kind == 'chars':
            if d['sel'] == 0: self.hangul = True; self.ja = None; self.zen = None
            elif d['sel'] == 1: self.hangul = False; self.ja = None; self.zen = None
            else: self.show_msg(['아직 구현되지 않았습니다'])
        elif kind == 'print':
            self.out_dir = d['out']
            if d['sel'] == 0:
                if d['out'] == '화면': self.preview = True; self.pv = 0
                else:
                    base = os.path.splitext(os.path.basename(self.path))[0] if self.path else 'UNTITLED'
                    out = os.path.join(self.dir, base + '.pdf')
                    po = self.popt; tot = len(self.paginate())
                    sel = None if po['range'] == 0 else (range(po['from'] - 1, min(po['to'], tot)) if po['range'] == 1 else [self.page_of(self.cur[0]) - 1])
                    try: n = self.write_pdf(out, sel); self.show_msg(['PDF로 출력했습니다 (%d 장)' % n, os.path.basename(out)])
                    except OSError as e: self.show_msg(['출력할 수 없습니다', str(e)[:40]])
        elif kind == 'hanja':
            if d['sel'] > 0:
                p, i = d['pos']; self.paras[p][i] = ac(d['items'][d['sel']], at(self.paras[p][i]), fo(self.paras[p][i]))
        elif kind in ('find', 'rfind'):
            self.find_text = field; self.open_dialog('fopt' if kind == 'find' else 'repl', self.find_opt if kind == 'find' else self.repl_text)
        elif kind == 'line': self.line_style = d['sel']
        elif kind in ('goline', 'gopage'):
            f = field.strip()
            if f.isdigit(): (self.goto_line if kind == 'goline' else self.goto_page)(int(f))
        elif kind == 'bread': self.block_read(field.strip())
        elif kind == 'bwrite': self.block_write(field.strip())
        elif kind == 'pic': self.pic_insert(field.strip())
        elif kind == 'picw': self.pic_width(field.strip())
        elif kind == 'special': self.put(MARK_CH[d['sel']])
        elif kind == 'hf_sel': self.hf_open(d['which'], d['sel'])
        elif kind == 'hf_spec':
            self.put(PGNO if d['sel'] == 0 else FNNO)
        elif kind == 'phr_reg':
            r = self.sel_range()
            if r:
                pcs = self.extract(*r); fmts = [dict(self.paras[q].fmt) if getattr(self.paras[q], 'fmt', None) else None for q in range(r[0][0], r[1][0] + 1)]
                self.phrases[d['sel']] = ([list(pc) for pc in pcs], fmts); self.save_phrases(); self.show_msg(['%d번 상용구로 등록했습니다' % ((d['sel'] + 1) % 10 or 10)])
        elif kind == 'phr_run':
            ph = self.phrases[d['sel']]
            if ph: self.snap_op(); self.anchor = None; self.insert_pieces([list(pc) for pc in ph[0]], [dict(f) if f else None for f in ph[1]])
        elif kind == 'tocm': self.toc_kind = d['sel']; self.open_dialog('toc', '')
        elif kind == 'mmenu': self.open_dialog('mdata' if d['sel'] == 0 else 'mrun', self.mail_file)
        elif kind == 'mdata': self.mail_file = field.strip(); self.mail_data(self.mail_file)
        elif kind == 'mrun': self.mail_file = field.strip(); self.open_dialog('mout', '')
        elif kind == 'mout': self.mail_merge(self.mail_file, field.strip())
        elif kind == 'sortopt': self.sort_opt = field.strip(); self.sort_lines(self.sort_opt)
        elif kind == 'toc':
            f = field.strip()      # 원본은 목차를 모을 곳(저장할 화일)만 만들고 아무 일도 없다 (표시한 항목이 없으면 빈 화일)
            if f:
                if '.' not in os.path.basename(f): f += EXT
                path = f if os.path.isabs(f) else os.path.join(os.path.dirname(os.path.abspath(self.path)) if self.path else self.dir, f)      # 목록 파일은 지금 문서가 있는 폴더에
                tp = self.toc_paras(MARK_CH[getattr(self, 'toc_kind', 0)]) or [Para()]
                try: write_r89wp(path, tp, '', self.paper, self.margin, self.tabs, self.custom); write_md(os.path.splitext(path)[0] + '.md', tp, '', self.hf)
                except OSError as e: self.show_msg(['만들 수 없습니다', str(e)[:40]])
        elif kind == 'repl': self.repl_text = field; self.open_dialog('ropt', self.repl_opt)
        elif kind == 'fopt': self.find_opt = field; self.relayout(); self.do_find(self.find_text, field)
        elif kind == 'ropt': self.repl_opt = field; self.start_replace(self.find_text, self.repl_text, field)
        elif kind == 'open':
            f = field.strip()
            if not f or '*' in f or '?' in f:
                p, _ = QFileDialog.getOpenFileName(self, '불러오기', self.dir, '문서 (*.hwp *.HWP *.r89wp *.txt)')
                if p: self.load(p); self.relayout()
            else:
                ok = self.find_file(f)
                if ok: self.load(ok); self.relayout()
                else: self.show_msg(['화일을 찾을 수 없습니다', f])
        elif kind == 'saveas':
            if field.strip():
                self.remarks = d['rem']
                name = field.strip()
                if '.' not in os.path.basename(name): name += '.R89WP'        # 확장자를 안 붙이면 R89WP
                if not os.path.isabs(name): name = os.path.join(self.dir, name)
                try: self.write(name); self.quit_after and self.finish(); self.show_msg(['저장했습니다' + ('' if name.lower().endswith(EXT) else ' (글자만 UTF-8 텍스트)'), os.path.basename(name)] + ([os.path.splitext(os.path.basename(name))[0] + '.md 도 만들었습니다'] if name.lower().endswith(EXT) and self.md_ok else []))
                except OSError as e: self.quit_after = False; self.show_msg(['저장할 수 없습니다', str(e)[:40]])
            else: self.quit_after = False
    def open_pop(self, items, top, x0, x1, cb, cur=None, vals=None, vx=400, keep=False, on=None):
        """vals: 항목마다 오른쪽에 보일 값을 돌려주는 함수, keep: 고르고 나서도 상자가 남는 설정 상자"""
        d = self.dialog
        sel = next((i for i, (lab, _) in enumerate(items) if lab == cur), 0) if cur is not None else 0   # 인쇄 방향 상자만 현재 값에서 시작, 나머지는 첫 항목
        d['pop'] = {'items': items, 'top': top, 'x0': x0, 'x1': x1, 'sel': sel, 'cb': cb, 'vals': vals, 'vx': vx, 'keep': keep,
                    'off': None if on is None else tuple(i for i in range(len(items)) if i not in on)}      # on: 고를 수 있는 항목 (나머지는 흐리게)
    def pop_key(self, ev, k):
        d = self.dialog; pop = d['pop']; n = len(pop['items']); off = pop.get('off') or ()
        def step(dd):
            i = pop['sel']
            for _ in range(n):
                i = (i + dd) % n
                if i not in off: return i
            return pop['sel']
        if k == Qt.Key_Escape: d['pop'] = pop.get('under')
        elif k == Qt.Key_Up: pop['sel'] = step(-1)
        elif k == Qt.Key_Down: pop['sel'] = step(1)
        elif k in (Qt.Key_Return, Qt.Key_Enter):
            if pop['sel'] in off: return self.redraw()
            if not pop['keep']: d['pop'] = None
            pop['cb'](pop['sel'])
        else:
            t = ev.text().upper()
            for i, (lab, key) in enumerate(pop['items']):
                if key and t == key: d['pop'] = None; pop['cb'](i); break
        self.redraw()
    def dialog_key(self, ev, k, mod):
        d = self.dialog; kind = d['kind']
        ret = k in (Qt.Key_Return, Qt.Key_Enter)
        if d.get('sub'): return self.num_key(ev, k)
        if d.get('pop'): return self.pop_key(ev, k)
        if k == Qt.Key_Escape and kind == 'font' and d.get('find'):
            d['find'] = False; d['title'] = '새 글자 모양'; d['sel'] = len(FONT_ITEMS); return self.redraw()      # 찾는 글자 모양에서 물러나면 새 글자 모양으로
        if k == Qt.Key_Escape: return self.close_dialog(False)
        if kind == 'cal':
            y, m = d['ym']
            if k == Qt.Key_Left: m -= 1
            elif k == Qt.Key_Right: m += 1
            elif k == Qt.Key_Up: y -= 1
            elif k == Qt.Key_Down: y += 1
            elif ret: return self.close_dialog(False)
            if m < 1: y, m = y - 1, 12
            if m > 12: y, m = y + 1, 1
            if 1 <= y <= 9999: d['ym'] = [y, m]
            return self.redraw()
        if kind == 'phone':
            if ret: return self.close_dialog(False)
            return
        if kind == 'calc':
            if ret:
                if d['expr'].strip(): d['res'] = '= ' + calc_eval(d['expr'])
            elif k == Qt.Key_Backspace: d['expr'] = d['expr'][:-1]; d['res'] = ''
            else:
                t = ev.text()
                if (not t or ord(t[0]) >= 0x80 or not t.isprintable()) and 0x20 <= k < 0x7f:
                    t = {'8': '*', '9': '(', '0': ')', '=': '+'}.get(chr(k), chr(k)) if mod & Qt.ShiftModifier else chr(k)
                if t and t in '0123456789+-*/(). ' and len(d['expr']) < 60:
                    if d['res']: d['expr'] = ''; d['res'] = ''
                    d['expr'] += t
            return self.redraw()
        if kind == 'font':
            items = font_items(d); n = len(items); S = d['fd'] if d.get('find') else d
            def pick(i):
                d['sel'] = i; lab, key, bit = items[i]
                if bit > 0:
                    if d.get('blk'): S['tri'][bit] = {None: True, True: False, False: None}[S['tri'][bit]]      # ? -> ○ -> × -> ?
                    else: d['attr'] ^= bit
                elif bit == -1:
                    if d.get('blk'): S['tri'] = {b: False for b in S['tri']}; S['fonts'].update(K=KNAMES[0], E=ENAMES[0])
                    else: d['attr'] = 0
                elif bit == -2:
                    if d.get('find'): return self.find_shape(d)
                    return self.close_dialog(True)
                elif bit == -3: d['find'] = True; d['title'] = '찾는 글자 모양'; d['sel'] = 0
                elif key in FONT_POP:
                    def cb(j, key=key): S['fonts'][key] = FONT_POP[key][j][0]
                    self.open_pop(FONT_POP[key], 38 + 16*i + 9, 304, 397, cb)
            if k == Qt.Key_Up: d['sel'] = (d['sel'] - 1) % n
            elif k == Qt.Key_Down: d['sel'] = (d['sel'] + 1) % n
            elif ret or k == Qt.Key_Space: pick(d['sel'])
            else:
                t = ev.text().upper()
                for i, it in enumerate(items):
                    if t == it[1]: pick(i); break
            return self.redraw() if self.dialog else None
        if kind == 'para':
            n = len(PARA_ITEMS)
            def pick(i):
                d['sel'] = i; lab, key, fld, rng, prm = PARA_ITEMS[i]; y = 70 + 16*i
                if fld == 'done': return self.close_dialog(True)
                if fld == 'align':
                    def cb(j): d['fmt']['align'] = ALIGN_POP[j][0]; self.set_fmt('align', ALIGN_POP[j][0]); self.relayout()
                    self.open_pop(ALIGN_POP, y + 12, 312, 389, cb)
                elif fld:
                    if fld == 'indent':           # 내어쓰기(음수)는 왼쪽 끝 앞으로 나갈 수 없다
                        lo = 1 - (d['fmt']['left'] or 1); rng = (lo, 64); prm = '들여/내어쓰기의 양은? (%d - 64)' % lo
                    d['sub'] = {'title': prm, 'text': '' if d['fmt'][fld] is None else str(d['fmt'][fld]), 'fld': fld, 'rng': rng, 'fresh': True, 'top': y + 13}
            if k == Qt.Key_Up: d['sel'] = (d['sel'] - 1) % n
            elif k == Qt.Key_Down: d['sel'] = (d['sel'] + 1) % n
            elif ret: pick(d['sel'])
            else:
                t = ev.text().upper()
                for i, it in enumerate(PARA_ITEMS):
                    if t == it[1]: pick(i); break
            return self.redraw() if self.dialog else None
        if kind == 'line':
            if k == Qt.Key_Up: d['sel'] = (d['sel'] - 1) % LN.STYLES
            elif k == Qt.Key_Down: d['sel'] = (d['sel'] + 1) % LN.STYLES
            elif ret: return self.close_dialog(True)
            return self.redraw()
        if kind in ('phr_reg', 'phr_run'):
            if k == Qt.Key_Up: d['sel'] = (d['sel'] - 1) % PHRASE_N
            elif k == Qt.Key_Down: d['sel'] = (d['sel'] + 1) % PHRASE_N
            elif k == Qt.Key_Delete and kind == 'phr_reg': self.phrases[d['sel']] = None; self.save_phrases()
            elif ret:
                if kind == 'phr_run' and not self.phrases[d['sel']]: return
                return self.close_dialog(True)
            else:
                t = ev.text()
                if t.isdigit() and len(t) == 1:                      # 숫자 키로 칸을 바로 고른다 (실행은 고르자마자 넣는다)
                    d['sel'] = (int(t) - 1) % PHRASE_N
                    if kind == 'phr_run' and self.phrases[d['sel']]: return self.close_dialog(True)
            return self.redraw()
        if kind in ('tocm', 'special', 'hf_sel', 'hf_spec', 'mmenu'):
            n = 2 if kind in ('hf_spec', 'mmenu') else 3
            if k == Qt.Key_Up: d['sel'] = (d['sel'] - 1) % n
            elif k == Qt.Key_Down: d['sel'] = (d['sel'] + 1) % n
            elif ret: return self.close_dialog(True)
            return self.redraw()
        if kind == 'chars':
            if k == Qt.Key_Up: d['sel'] = (d['sel'] - 1) % 5
            elif k == Qt.Key_Down: d['sel'] = (d['sel'] + 1) % 5
            elif ret:
                if d['sel'] == 0:
                    def cb(j):
                        if j == 5:
                            def cb2(m): self.hkb = 5; self.gjm = m; self.hangul = True; self.ja = None; self.zen = None; self.go_warned = False; self.commit(); self.close_dialog(False)
                            self.open_pop([(n, '') for n in GJ_MODES], 80 + 2 + 16 * 5, 400, 480, cb2, cur=GJ_MODES[self.gjm])
                            d['pop']['under'] = parent; return
                        self.hkb = j; self.hangul = True; self.ja = None; self.zen = None; self.go_warned = False; self.commit(); self.close_dialog(False)
                    self.open_pop(HKB_POP, 80, 273, 438, cb, cur='한글 ' + HKB[self.hkb], on=HKB_ON + ((6,) if getattr(self.cv.f, 'oes', None) else ()))
                    parent = d['pop']
                elif d['sel'] == 1:
                    def cb(j): self.ekb = j; self.hangul = False; self.ja = None; self.zen = None; self.close_dialog(False)
                    self.open_pop(EKB_POP, 96, 305, 438, cb, cur='영문 ' + EKB[self.ekb], on=EKB_ON)
                elif d['sel'] == 2:
                    def cb(j): self.ja = ('hira', 'kata')[j]; self.hangul = False; self.zen = None; self.close_dialog(False)
                    self.open_pop(JA_POP, 112, 305, 399, cb)
                elif d['sel'] == 3:
                    def cb(j): self.zen = ZEN_POP[j][0]; self.hangul = False; self.ja = None; self.close_dialog(False)
                    self.open_pop(ZEN_POP, 128, 304, 437, cb)
                elif d['sel'] == 4:
                    def cb(j): self.zen = HALF_POP[j][0]; self.hangul = False; self.ja = None; self.close_dialog(False)
                    self.open_pop(HALF_POP, 144, 304, 437, cb)
                else: return self.close_dialog(True)
            return self.redraw()
        if kind == 'print':
            n = len(PRINT_ITEMS)
            if k == Qt.Key_Up: d['sel'] = (d['sel'] - 1) % n
            elif k == Qt.Key_Down: d['sel'] = (d['sel'] + 1) % n
            elif ret: self.print_pick(d)
            return self.redraw() if self.dialog else None
        if kind == 'hanja':
            n = len(d['items'])
            if k == Qt.Key_Left: d['sel'] = max(0, d['sel'] - 1)
            elif k == Qt.Key_Right: d['sel'] = min(n - 1, d['sel'] + 1)
            elif k == Qt.Key_Up: d['sel'] = max(0, d['sel'] - 5)
            elif k == Qt.Key_Down: d['sel'] = min(n - 1, d['sel'] + 5)
            elif k == Qt.Key_PageUp: d['sel'] = max(0, d['sel'] - 35)
            elif k == Qt.Key_PageDown: d['sel'] = min(n - 1, d['sel'] + 35)
            elif ret: return self.close_dialog(True)
            r = d['sel'] // 5
            if r < d['row0']: d['row0'] = r
            elif r >= d['row0'] + 7: d['row0'] = r - 6
            return self.redraw()
        if kind == 'saveas' and (ret or k in (Qt.Key_Up, Qt.Key_Down, Qt.Key_Tab)):
            if ret and d['fi'] == 1: return self.close_dialog(True)
            cur = ''.join(self.paras[0])
            if d['fi'] == 0: d['name'] = cur; nxt = d['rem']
            else: d['rem'] = cur; nxt = d['name']
            d['fi'] ^= 1; d['selected'] = False
            self.paras[0] = Para(ac(x) for x in nxt); self.cur = (0, len(nxt)); self.comp = None
            self.lines = [(0, 0, len(nxt), 0, 16, 0)]; self.blink = True
            return self.redraw()
        if ret: return self.close_dialog(True)
        if d.get('selected') and (ev.text() or k == Qt.Key_Backspace) and k not in (Qt.Key_Left, Qt.Key_Right, Qt.Key_Home, Qt.Key_End):
            self.paras[0] = Para(); self.cur = (0, 0); d['selected'] = False
        self.edit_key(ev, field_only=True)
        self.lines = [(0, 0, len(self.paras[0]), 0, 16, 0)]
        self.blink = True; self.redraw()
    def ask_num(self, d, title, val, rng, cb, top, x0=280):
        """숫자 묻는 한 줄 상자 (인쇄 상자 위에 겹쳐 나타남). cb(값)은 Enter로 확정할 때 불림"""
        d['sub'] = {'title': title, 'text': str(val), 'rng': rng, 'fresh': True, 'top': top, 'x0': x0, 'cb': cb}
    def print_pick(self, d):
        """인쇄 상자에서 Enter: 항목마다 작은 상자를 연다"""
        i = d['sel']; po = self.popt
        def setp(key, lo, hi, title, top):
            def go(): self.ask_num(d, title, po[key], (lo, hi), lambda v: po.__setitem__(key, v), top)
            return go
        if i == 0: return self.close_dialog(True)
        if i == 1: return setp('copies', 1, 200, '인쇄 매수? (1 - 200)', 96)()
        if i == 2:
            def cb(j):
                po['range'] = j
                if j == 1:
                    last = len(self.paginate())
                    po['from'], po['to'] = 1, last
                    self.ask_num(d, '시작 면? (1 - %d)' % last, 1, (1, last),
                                 lambda v: (po.__setitem__('from', v), self.ask_num(d, '끝 면? (1 - %d)' % last, last, (1, last), lambda w: po.__setitem__('to', max(v, w)), 96)), 96)
            return self.open_pop(RANGE_POP, 112, 320, 405, cb, RANGE_POP[po['range']][0])
        if i == 3:
            def cb(j):
                key = ('pageno', 'noteno')[j]
                self.ask_num(d, ('페이지 번호? (1 - 9999)', '각주 번호? (1 - 9999)')[j], po[key], (1, 9999), lambda v: po.__setitem__(key, v), 96)
            return self.open_pop(NUM_LAB, 125, 320, 437, cb, vals=lambda: [str(po['pageno']), str(po['noteno'])], vx=392, keep=True)
        if i == 4:
            def cb(j):
                k = MARGIN_KEYS[j]
                self.ask_num(d, '%s? (0 - 100 mm)' % k, self.margin[k], (0, 100), lambda v: self.margin.__setitem__(k, v), 96)
            return self.open_pop([(l, '') for l in MARGIN_LAB], 141, 304, 453, cb, vals=lambda: [str(self.margin[k]) for k in MARGIN_KEYS], vx=416, keep=True)
        if i == 5:
            def cb(j):
                if j == 0:
                    parent = d['pop']
                    def pick(n):
                        d['pop'] = parent                  # 용지 설정 상자는 그대로 남는다
                        def done():
                            self.paper = PAPER_MENU[n]
                        if PAPER_MENU[n] != '사용자 정의': return done()
                        self.ask_num(d, '폭 (단위 mm)? (100 - 400) ', self.custom[0], (100, 400),
                                     lambda v: self.ask_num(d, '길이(단위 mm)? (30 - 600) ', self.custom[1], (30, 600),
                                                            lambda w: (self.custom.__setitem__(0, v), self.custom.__setitem__(1, w), done()), 179, 336), 179, 336)
                    self.open_pop([(PAPER_LEAD.get(n, '') + PAPER_DISP.get(n, n), '') for n in PAPER_MENU], 174, 392, 493, pick)
                    d['pop']['under'] = parent
                else: po['supply'] ^= 1
            return self.open_pop(PAPER_LAB, 161, 304, 477, cb, vals=lambda: [PAPER_DISP.get(self.paper, self.paper), SUPPLY[po['supply']]], vx=[408, 400], keep=True)
        if i == 6:
            def cb(j):
                if j == 0: self.show_msg(['아직 구현되지 않았습니다'])
                else: key = ('link_no', 'link_note')[j - 1]; po[key] = not po[key]
            return self.open_pop(LINK_LAB, 174, 304, 469, cb, vals=lambda: ['', '○' if po['link_no'] else '×', '○' if po['link_note'] else '×'], vx=400, keep=True)
        if i == 7:
            def cb(j):
                if j == 0: setp('gap', 0, 9, '자간? (0 - 9)', 96)()
                elif j == 1: setp('lead', 1, 9, '줄간 확대? (1 - 9)', 96)()
                elif j == 2: po['dir'] ^= 1
                else:
                    po['hg'] = 3 - po['hg']                 # 자형 대치: HANGUL1 <-> HANGUL2 (PDF에 쓰는 24핀 글꼴)
                    if not self.cur_pft(): self.show_msg(['24핀 글꼴(PFT)을 쓸 수 없습니다', '(자원 폴더의 ASCII.PFT, HANGUL%d.PFT 또는 --pft off)' % po['hg']])
            return self.open_pop(OPT_LAB, 193, 304, 461, cb, vals=lambda: [str(po['gap']), str(po['lead']), PDIR[po['dir']], 'HANGUL%d' % po['hg']], vx=400, keep=True)
        if i == 8:
            def cb(j): d['out'] = OUT_POP[j][0]
            return self.open_pop(OUT_POP, 210, 320, 405, cb, d['out'])
    def num_key(self, ev, k):
        d = self.dialog; sub = d['sub']
        if k == Qt.Key_Escape: d['sub'] = None
        elif k in (Qt.Key_Return, Qt.Key_Enter):
            try: v = int(sub['text'])
            except ValueError: v = None
            if v is not None:
                lo, hi = sub['rng']; v = max(lo, min(hi, v))
                if 'cb' in sub: d['sub'] = None; sub['cb'](v); return self.redraw()
                d['fmt'][sub['fld']] = v; self.set_fmt(sub['fld'], v); self.relayout()
            d['sub'] = None
        elif k == Qt.Key_Backspace: sub['text'] = sub['text'][:-1]; sub['fresh'] = False
        else:
            t = ev.text()
            if t.isdigit() or (t == '-' and (sub['fresh'] or not sub['text'])):
                sub['text'] = t if sub['fresh'] else sub['text'] + t; sub['fresh'] = False
        self.redraw()

    # ----- 키 입력 -----
    def keyPressEvent(self, ev):
        k = ev.key()
        normal = not (self.game or self.preview or self.kbd or self.msg or self.quit_ask or self.confirm or self.rsz or self.tabmode or self.dialog or self.help is not None or self.menu is not None or self.drw is not None)
        self._op_set = False
        self.key_event(ev)
        if normal and not self._op_set and k not in (Qt.Key_Shift, Qt.Key_Control, Qt.Key_Alt, Qt.Key_Meta, Qt.Key_CapsLock, Qt.Key_AltGr): self.last_op = None      # 기록하지 않는 키(커서 이동, 줄 나누기 등)는 이어 치기를 끊는다
    def key_event(self, ev):
        k, mod = ev.key(), ev.modifiers()
        if k in (Qt.Key_Shift, Qt.Key_Control, Qt.Key_Alt, Qt.Key_Meta, Qt.Key_CapsLock, Qt.Key_AltGr): return
        tx = ev.text()
        if tx and tx[0] in JAMO_REV and not (mod & (Qt.ControlModifier | Qt.AltModifier | Qt.MetaModifier)):
            L, sh = JAMO_REV[tx[0]]                      # 맥 한글 입력기가 켜져 있어도 같은 물리 키로 취급
            mod = mod | Qt.ShiftModifier if sh else mod
            k = getattr(Qt, 'Key_' + L); ev = KeyShim(k, mod, L if sh else L.lower())
        if self.game:
            if self.game.key(k): self.stop_game()
            return self.redraw()
        if self.preview:
            if k in (Qt.Key_PageDown, Qt.Key_Down, Qt.Key_Right, Qt.Key_Space): self.pv += 1; return self.redraw()      # 쪽 넘기는 키는 추정
            if k in (Qt.Key_PageUp, Qt.Key_Up, Qt.Key_Left): self.pv = max(0, self.pv - 1); return self.redraw()
            self.preview = False; return self.redraw()
        if self.kbd: self.kbd = None; return self.redraw()
        if self.msg: self.msg = None; return self.redraw()
        if self.quit_ask: return self.quit_key(k)
        if self.confirm: return self.confirm_key(k)
        if self.rsz: return self.rsz_key(k)
        if self.tabmode: return self.tab_key(k)
        if self.dialog: return self.dialog_key(ev, k, mod)
        if self.help is not None:
            if k == Qt.Key_Escape: self.help = None
            elif k in (Qt.Key_PageDown, Qt.Key_Space): self.help_top = min(self.help_top + 28, max(0, len(self.help) - 28))
            elif k == Qt.Key_PageUp: self.help_top = max(0, self.help_top - 28)
            elif k == Qt.Key_Down: self.help_top = min(self.help_top + 1, max(0, len(self.help) - 28))
            elif k == Qt.Key_Up: self.help_top = max(0, self.help_top - 1)
            elif k == Qt.Key_Home: self.help_top = 0
            elif k == Qt.Key_End: self.help_top = max(0, len(self.help) - 28)
            return self.redraw()
        if self.menu is not None: return self.menu_key(k)
        ctrl = bool(mod & (Qt.ControlModifier | Qt.MetaModifier)); alt = bool(mod & Qt.AltModifier)
        if self.drw is not None: return self.draw_key(ev, k, alt)
        if self.has_auto():              # 자동 쪽 나눔 줄 근처를 고치는 키면 먼저 표시 줄을 걷어낸다 (다시 [페이지정돈]하면 생김)
            p, c = self.cur
            if (self.paras[p].auto or k in (Qt.Key_Return, Qt.Key_Enter, Qt.Key_Tab) or (ctrl and k in (Qt.Key_Y, Qt.Key_T, Qt.Key_V, Qt.Key_X, Qt.Key_E)) or (alt and k == Qt.Key_Y)
                    or (k == Qt.Key_Backspace and c == 0) or (k == Qt.Key_Delete and c >= len(self.paras[p]))): self.unpaginate()
        if self.prefix:
            pre, self.prefix = self.prefix, None
            if pre == 'Q' and k == Qt.Key_F: return self.open_dialog('find', self.find_text)
            if pre == 'Q' and k == Qt.Key_A: return self.open_dialog('rfind', self.find_text)
            if pre == 'Q' and k == Qt.Key_G: return self.run('gomark') if self.marks else None
            if pre == 'N':
                a = {Qt.Key_H: 'hdr', Qt.Key_F: 'ftr', Qt.Key_N: 'fn', Qt.Key_S: 'special', Qt.Key_P: 'repag', Qt.Key_G: 'pic', Qt.Key_C: 'pcap'}.get(k)
                if a: return self.run(a)
            if pre == 'K':
                a = {Qt.Key_1: 'pfcopy', Qt.Key_2: 'pfapply', Qt.Key_3: 'cfcopy', Qt.Key_4: 'cfapply'}.get(k)
                if a: return self.run(a)
            if pre == 'W':
                a = {Qt.Key_V: 'wv', Qt.Key_H: 'wh', Qt.Key_C: 'wc', Qt.Key_X: 'wx', Qt.Key_S: 'ws', Qt.Key_Z: 'wz'}.get(k)
                if a and self.en_of(next(it for it in MENUS[7][1] if it and it[2] == a)): return self.run(a)
            return
        if ctrl and k == Qt.Key_Q: self.commit(); self.prefix = 'Q'; return
        if ctrl and k == Qt.Key_W: self.commit(); self.prefix = 'W'; return
        if ctrl and k == Qt.Key_N: self.commit(); self.prefix = 'N'; return
        if ctrl and k == Qt.Key_K: self.commit(); self.prefix = 'K'; return
        if ctrl and k == Qt.Key_A: return self.run('selall')
        if alt and k == Qt.Key_W: return self.run('wo')
        if ctrl and k == Qt.Key_F3: return self.run('phr_reg')
        if alt and k == Qt.Key_I: return self.run('phr_run')
        if k == Qt.Key_F1: return self.open_help()
        if ctrl and k == Qt.Key_F10: return self.run('tetris')
        if k == Qt.Key_F10: self.commit(); self.menu = [self.last_menu, 0]; return self.redraw()          # 직전에 열었던 메뉴에서 연다
        if k == Qt.Key_F3:
            self.commit(); self.anchor = None if self.anchor is not None else self.cur; return self.redraw()
        if k == Qt.Key_F9: return self.hanja_key()
        if k == Qt.Key_Escape and self.anchor is not None: self.anchor = None; return self.redraw()
        fk = {Qt.Key_F5: ('left', -1), Qt.Key_F6: ('left', 1), Qt.Key_F7: ('right', -1), Qt.Key_F8: ('right', 1)}
        if k in fk and alt:
            f, dv = fk[k]; cur = pfmt(self.paras[self.cur[0]])[f]; lo, hi = (1, 79) if f == 'left' else (2, 80)
            self.set_fmt(f, max(lo, min(hi, cur + dv))); self.relayout(); self.scroll_to_cursor(); return self.redraw()
        if k in (Qt.Key_F5, Qt.Key_F6) and ctrl:
            f = pfmt(self.paras[self.cur[0]]); cur = ind_of(f)
            self.set_fmt('indent', max(1 - f['left'], min(64, cur + (1 if k == Qt.Key_F6 else -1)))); self.relayout(); return self.redraw()
        if alt and k == Qt.Key_D: return self.run('draw')
        if alt and k == Qt.Key_G: return self.run('gopage')
        if ctrl and k == Qt.Key_G: return self.run('goline')
        if alt and k == Qt.Key_L: return self.open_dialog('font')
        if alt and k == Qt.Key_T: return self.open_dialog('para')
        if alt and k == Qt.Key_O: return self.open_dialog('open', '*.HWP')
        if alt and k == Qt.Key_S: return self.run('save')
        if alt and k == Qt.Key_N: return self.run('new')
        if alt and k == Qt.Key_X: return self.run('quit')
        if alt and k == Qt.Key_P: return self.run('print')
        if alt and k == Qt.Key_F2: return self.run('chars')
        if alt and k == Qt.Key_F1: return self.run('kbd')
        if ctrl and k in (Qt.Key_X, Qt.Key_C, Qt.Key_V, Qt.Key_E):
            return self.block_op({Qt.Key_X: 'cut', Qt.Key_C: 'copy', Qt.Key_V: 'paste', Qt.Key_E: 'delblock'}[k])
        if self.anchor is not None and not self.is_nav(k): self.anchor = None
        self.edit_key(ev)
        if not self.marks and k in (Qt.Key_Left, Qt.Key_Right):              # 안 보이는 조판 문자 앞뒤는 같은 자리이므로 한 번에 건너뛴다
            p, c = self.cur; par = self.paras[p]
            if k == Qt.Key_Right:
                while c < len(par) and is_ctl(par[c]): c += 1
            else:
                while c > 0 and c <= len(par) and c < len(par) and is_ctl(par[c]): c -= 1
            self.cur = (p, c)
        self.relayout(); self.scroll_to_cursor(); self.blink = True; self.redraw()
    # ----- 선그리기 -----
    def draw_key(self, ev, k, alt):
        d = self.drw
        if k == Qt.Key_Escape: self.drw = None; self.relayout(); return self.redraw()
        if alt and k == Qt.Key_D: return self.open_dialog('line')
        if k in (Qt.Key_F1, Qt.Key_F2, Qt.Key_F3): d['sub'] = {Qt.Key_F1: 'draw', Qt.Key_F2: 'move', Qt.Key_F3: 'erase'}[k]; return self.redraw()
        dirs = {Qt.Key_Up: 'U', Qt.Key_Down: 'D', Qt.Key_Left: 'L', Qt.Key_Right: 'R'}
        if k in dirs:
            if d['sub'] == 'move':
                self.edit_key(ev); self.relayout(); self.scroll_to_cursor()
            else: self.draw_step(dirs[k])
            self.blink = True; return self.redraw()
        if d['sub'] == 'move' and k in (Qt.Key_Home, Qt.Key_End, Qt.Key_PageUp, Qt.Key_PageDown):
            self.edit_key(ev); self.relayout(); self.scroll_to_cursor(); self.blink = True; return self.redraw()
    def cell_at(self, li, col, pad=False):
        """줄 li의 col 칸을 덮는 글자의 (문단 번호, 글자 번호, 두 칸 글자의 몇 번째 칸). pad면 줄 끝 뒤쪽은 공백으로 채운다."""
        pi, s, e, x0, h, sp = self.lines[li]; par = self.paras[pi]
        if col < x0: return None
        w = x0
        for i in range(s, e):
            cw = cw_of(par[i]); span = cw + self.xtra.get((pi, i), 0)
            if col < w + span: return pi, i, min(col - w, cw - 1)
            w += span
        if not pad: return None
        n = col - w + 1
        for _ in range(n): par.insert(e, ac(' ', 0, 0))
        return pi, e + n - 1, 0
    def line_mask(self, li, col):
        c = self.cell_at(li, col)
        if not c: return 0
        v = LN.lidx(str(self.paras[c[0]][c[1]]))
        return LN.MASK_OF[v[1]] if v else 0
    def set_line_cell(self, li, col, mask):
        c = self.cell_at(li, col, pad=bool(mask))
        if not c: return
        pi, i, off = c; par = self.paras[pi]; old = str(par[i])
        new = ac(LN.lchar(self.line_style, LN.KIND_OF[mask]), 0, 0) if mask else ac(' ', 0, 0)
        if not mask and LN.lidx(old) is None: return
        if cw_of(par[i]) == 2: par[i:i+1] = [ac(' ', 0, 0), new] if off else [new, ac(' ', 0, 0)]       # 두 칸 글자는 선 한 칸과 빈칸 한 칸으로 바뀐다
        else: par[i] = new
        self.relayout()
    def draw_step(self, dr):
        if self.has_auto(): self.unpaginate()
        li = self.cur_line(); col = self.col_of(li, self.cur[1])
        nli, ncol = li + (1 if dr == 'D' else -1 if dr == 'U' else 0), col + (1 if dr == 'R' else -1 if dr == 'L' else 0)
        if nli < 0: return
        if nli >= len(self.lines):
            self.paras.append(Para()); self.relayout()
        f = pfmt(self.paras[self.lines[nli][0]])
        if not (f['left'] - 1 <= ncol < f['right']): return
        opp = {'U': LN.D, 'D': LN.U, 'L': LN.R, 'R': LN.L}[dr]; bit = {'U': LN.U, 'D': LN.D, 'L': LN.L, 'R': LN.R}[dr]
        if self.drw['sub'] == 'draw':
            self.set_line_cell(li, col, self.line_mask(li, col) | bit)
            self.set_line_cell(nli, ncol, self.line_mask(nli, ncol) | opp)
        else:
            self.set_line_cell(li, col, self.line_mask(li, col) & ~bit)
            self.set_line_cell(nli, ncol, self.line_mask(nli, ncol) & ~opp)
        c = self.cell_at(nli, ncol, pad=True)
        if c: self.cur = (c[0], c[1])
        self.relayout(); self.want = ncol; self.scroll_to_cursor()
    def goto_line(self, n):
        ids = [li for li, l in enumerate(self.lines) if not self.paras[l[0]].auto]
        if ids: self.goto_li(ids[max(1, min(n, len(ids))) - 1])
    def goto_page(self, n):
        pages = [pg for pg in self.paginate() if pg]
        if pages: self.goto_li(pages[max(1, min(n, len(pages))) - 1][0])
    def goto_li(self, li):
        pi, s, e, x0, h, sp = self.lines[li]; self.cur = (pi, s); self.want = x0; self.anchor = None
        if li not in [v[0] for v in self.view()]: self.top = li
    def tab_key(self, k):
        """탭설정: 좌우 화살표로 눈금을 움직이고, 스페이스로 탭을 넣고 빼며, Enter로 적용, Esc로 취소"""
        tm = self.tabmode
        if k == Qt.Key_Left: tm['col'] = max(0, tm['col'] - 1)
        elif k == Qt.Key_Right: tm['col'] = min(79, tm['col'] + 1)
        elif k == Qt.Key_Space: tm['tabs'] ^= {tm['col']}
        elif k in (Qt.Key_Return, Qt.Key_Enter): self.tabs = sorted(tm['tabs']); self.tabmode = None
        elif k == Qt.Key_Escape: self.tabmode = None
        self.blink = True; self.redraw()

    # ----- 마우스 (원본에는 없던 기능: 메뉴 열기, 대화상자 항목 누르기, 블록 지정, 스크롤, 눈금자 끌기) -----
    def mpos(self, ev):
        p = ev.position(); return int(p.x()), int(p.y())
    def scroll_range(self):
        """(전체 줄 수, 한 화면에 보이는 줄 수, 맨 위 줄의 최댓값)"""
        n = len(self.lines); top = self.top; self.top = 0
        vis = max(1, len(self.view(True))); self.top = top
        return n, vis, max(0, n - vis)
    def thumb(self):
        n, vis, mx = self.scroll_range(); T = H * self.scale
        if mx == 0: return 0, T, mx
        th = max(24, T * vis // n); return (T - th) * min(self.top, mx) // mx, th, mx
    def paint_scrollbar(self, qp):
        from PySide6.QtGui import QColor
        bg, fg = QColor(*BG), QColor(*FG)
        if self.inverted: bg, fg = fg, bg
        x = W * self.scale; qp.fillRect(x, 0, self.sbw, H * self.scale, bg)
        qp.fillRect(x, 0, 1, H * self.scale, fg)                       # 본문과의 경계선
        ty, th, mx = self.thumb()
        qp.fillRect(x + 3, ty + 2, self.sbw - 5, max(1, th - 4), fg if mx else bg)
    def sb_active(self): return not (self.game or self.preview or self.help is not None or self.dialog or self.menu is not None or self.tabmode or self.msg or self.kbd or self.drw is not None or self.rsz)
    def set_top(self, t):
        n, vis, mx = self.scroll_range(); t = max(0, min(mx, t))
        if t != self.top: self.top = t; self.redraw()
    def pos_at(self, x, y):
        """화면 점 (캔버스 좌표) -> (문단, 글자 번호), 줄 번호"""
        v = self.view()
        if not v: return None
        li = v[-1][0]
        for l, yy in v:
            if y < yy + max(2, self.lines[l][4] + self.lines[l][5]): li = l; break
        return (self.lines[li][0], self.idx_at(li, max(0, min(79, self.mcol(x))))), li
    def mcol(self, x):
        """캔버스 x점 -> 본문 칸 (창의 왼쪽 끝과 가로 스크롤을 반영)"""
        return (x - (self._g or self.geo())['x0']) // 8 + self.hs
    def mousePressEvent(self, ev):
        if ev.button() != Qt.LeftButton: return
        px, py = self.mpos(ev); self.mdrag = None
        if px >= W * self.scale:                                        # 스크롤바
            if not self.sb_active(): return
            ty, th, mx = self.thumb()
            if ty <= py < ty + th: self.mdrag = ('sb', py - ty)
            else:
                n, vis, mx = self.scroll_range(); self.set_top(self.top + (vis - 1) * (1 if py > ty else -1))
            return
        x, y = px // self.scale, py // self.scale
        if self.game: self.game.click(); return self.redraw()
        if self.preview: self.preview = False; return self.redraw()
        if self.kbd: self.kbd = None; return self.redraw()
        if self.msg: self.msg = None; return self.redraw()
        if self.quit_ask or self.confirm or self.rsz: return
        if self.wins and not self.wins['zoom'] and not (self.tabmode or self.dialog or self.help is not None or self.drw is not None or self.menu is not None):
            wi = self.win_at(x, y)                                      # 나눈 화면: 누른 창이 지금 창이 된다. 경계를 누르면 끌어서 크기를 바꾼다
            if wi == 'b': self.mdrag = ('border',); return
            if wi is not None and wi != self.wins['act']: self.other_win()
        if self.tabmode:
            if y < 18:                                                  # 눈금자를 눌러 탭을 넣고 뺀다
                col = max(0, min(79, self.mcol(x))); self.tabmode['col'] = col; self.tabmode['tabs'] ^= {col}; self.blink = True; self.redraw()
            return
        if self.dialog: return self.dialog_click(x, y)
        if self.help is not None or self.drw is not None: return
        if self.menu is not None: return self.menu_click(x, y)
        if self.hfe and y <= HF_Y:                                      # 편집 중에는 본문을 누를 수 없다 (맨 위 눈금자 자리는 메뉴 줄)
            if y < 18:
                self.commit(); t = next((i for i, (a, b) in enumerate(TITLE_BOX) if a <= x <= b), None)
                if t is None: t = min(range(len(TITLE_BOX)), key=lambda i: min(abs(x - TITLE_BOX[i][0]), abs(x - TITLE_BOX[i][1])))
                self.menu = [t, 0]; return self.redraw()
            return
        g = self.geo(); part = g['part']
        if not self.hfe and (self.ruler_on or part) and g['ry'] <= y < g['ry'] + 18 and g['x0'] <= x < g['x0'] + g['wc'] * 8:
            f = pfmt(self.paras[self.cur[0]]); col = self.mcol(x); y -= g['ry']
            marks = [('indent', f['left'] - 1 + ind_of(f))] if ind_of(f) else []
            marks += [('left', f['left'] - 1), ('right', f['right'] - 1)]
            hit = next((k for k, c in marks if c == col and 6 <= y < 17), None)
            if hit:
                self.commit(); self.mdrag = (hit,); return
            if g['ry'] > 0: return                                      # 아래 창의 눈금자는 메뉴 줄 자리가 아니다
            self.commit(); t = next((i for i, (a, b) in enumerate(TITLE_BOX) if a <= x <= b), None)             # 눈금자 자리는 메뉴 줄과 같다: 빈 곳을 누르면 메뉴가 열린다
            if t is None: t = min(range(len(TITLE_BOX)), key=lambda i: min(abs(x - TITLE_BOX[i][0]), abs(x - TITLE_BOX[i][1])))
            self.menu = [t, 0]; return self.redraw()
        r = self.pos_at(x, y)
        if r is None: return
        self.commit(); self.cur = r[0]; self.want = self.col_of(r[1], r[0][1]); self.anchor = None; self.blink = True; self.sync_attr()
        if self.last_op and self.last_op[0] == 'type': self.last_op = None
        self.mdrag = ('sel', r[0]); self.redraw()
    def mouseMoveEvent(self, ev):
        if not self.mdrag or not (ev.buttons() & Qt.LeftButton): return
        px, py = self.mpos(ev); x, y = px // self.scale, py // self.scale; k = self.mdrag[0]
        if k == 'border':
            w = self.wins; lo, hi = self.rsz_range()
            w['pos'] = max(lo, min(hi, x // 8 if w['mode'] == 'v' else y - 1)); return self.redraw()
        if k == 'sb':
            n, vis, mx = self.scroll_range(); ty, th, mx = self.thumb(); T = H * self.scale
            if T > th: self.set_top(round((py - self.mdrag[1]) * mx / (T - th)))
        elif k == 'sel':
            v = self.view()
            gg = self.geo()
            if y >= gg['by'] and v and v[-1][0] < len(self.lines) - 1: self.top += 1
            elif y < gg['ty'] and self.top > 0: self.top -= 1
            r = self.pos_at(x, y)
            if r is None: return
            if r[0] != self.mdrag[1] or self.anchor is not None:
                self.anchor = self.mdrag[1]; self.cur = r[0]; self.want = self.col_of(r[1], r[0][1])
            self.redraw()
        else:                                                           # 눈금자의 [ ] { 끌기
            f = pfmt(self.paras[self.cur[0]]); col = max(0, min(79, self.mcol(x)))
            if k == 'left': val = max(1, min(79, col + 1))
            elif k == 'right': val = max(2, min(80, col + 1))
            else: val = max(1 - f['left'], min(64, col - (f['left'] - 1)))
            if val != f[{'indent': 'indent'}.get(k, k)]:
                self.set_fmt({'indent': 'indent'}.get(k, k), val); self.relayout(); self.redraw()
    def mouseReleaseEvent(self, ev):
        if self.mdrag and self.mdrag[0] == 'sel' and self.anchor == self.cur_idx(): self.anchor = None
        if self.mdrag and self.mdrag[0] == 'sel': self.sync_attr(); self.scroll_to_cursor(); self.redraw()
        self.mdrag = None
    def wheelEvent(self, ev):
        dy = ev.angleDelta().y()
        if not dy: return
        step = -3 if dy > 0 else 3
        if self.help is not None: self.help_top = max(0, min(max(0, len(self.help) - 28), self.help_top + step)); return self.redraw()
        if self.sb_active(): self.set_top(self.top + step)
    def menu_click(self, x, y):
        mi, si = self.menu
        if y < 16:
            t = next((i for i, (a, b) in enumerate(TITLE_BOX) if a <= x <= b), None)
            if t is None or t == mi: self.menu = None
            else: self.menu = [t, 0]
            return self.redraw()
        items = MENUS[mi][1]; x0, x1 = TITLE_BOX[mi][0], DROP_X1[mi]; idx = (y - 18) // 16
        if x0 <= x <= x1 and y >= 18 and 0 <= idx < len(items):
            it = items[idx]
            if it and self.en_of(it): self.menu = [mi, idx]; return self.menu_key(Qt.Key_Return)
            return
        self.menu = None; self.redraw()
    def dialog_click(self, x, y):
        d = self.dialog; kind = d['kind']
        if d.get('sub'): return
        ret = KeyShim(Qt.Key_Return, Qt.NoModifier, '')
        pop = d.get('pop')
        if pop:
            n = len(pop['items']); top = pop['top'] + 2
            if pop['x0'] <= x <= pop['x1'] and top <= y < top + 16 * n:
                pop['sel'] = (y - top) // 16; return self.pop_key(ret, Qt.Key_Return)
            if pop['x0'] <= x <= pop['x1'] and pop['top'] <= y <= pop['top'] + 16 * n + 3: return
            return self.pop_key(KeyShim(Qt.Key_Escape, Qt.NoModifier, ''), Qt.Key_Escape)        # 상자 바깥을 누르면 상자만 닫는다
        if kind not in DLG: return
        bx0, by0, bx1, by1 = DLG[kind][0]
        if kind == 'font' and d.get('blk') and not d.get('find'): by1 += 16
        if not (bx0 <= x <= bx1 and by0 <= y <= by1): return
        rows = {'phr_reg': (68, PHRASE_N), 'phr_run': (68, PHRASE_N), 'special': (68, 3), 'hf_sel': (68, 3), 'hf_spec': (68, 2), 'mmenu': (68, 2), 'font': (38, len(font_items(d))), 'para': (70, len(PARA_ITEMS)), 'tocm': (68, 3), 'line': (68, LN.STYLES), 'chars': (68, len(CHARS_ITEMS)), 'print': (68, len(PRINT_ITEMS))}
        if kind in rows:
            top, n = rows[kind]; i = (y - top) // 16
            if y >= top and 0 <= i < n: d['sel'] = i; return self.dialog_key(ret, Qt.Key_Return, Qt.NoModifier)
        elif kind == 'hanja':
            col, rw = (x - 274) // 24, (y - 80) // 16
            k = (d['row0'] + rw) * 5 + col
            if 0 <= col < 5 and 0 <= rw < 7 and 0 <= k < len(d['items']): d['sel'] = k; return self.dialog_key(ret, Qt.Key_Return, Qt.NoModifier)
        elif kind in ('cal', 'phone'): return self.dialog_key(ret, Qt.Key_Return, Qt.NoModifier)
    def toc_paras(self, mk):
        """목차 만들기: 표식 mk가 붙은 문단의 글을 모아 '제목 ........ 쪽' 줄로 만든다 (쪽은 지금 문서의 쪽 나눔 기준)"""
        self.commit(); pg = {}
        for n, page in enumerate(self.paginate()):
            for li in page: pg[li] = n + self.popt['pageno']          # 인쇄 > 번호 매김의 쪽 시작 번호를 따른다 (인쇄와 같은 번호)
        out = []
        for p, par in enumerate(self.paras):
            pk = self.pic_key(par, self.hf)
            if pk and any(mk in q for q in pk[1]):                    # 그림 박스: 설명에 그 표식이 있으면 설명 글이 제목이 된다 (쪽은 그림이 있는 쪽)
                title = ' '.join(t for t in (''.join(str(c) for c in q if c not in MARK_IDX and c != PB and c != FNNO).strip() for q in pk[1]) if t)
                col = 0
            elif par.auto or mk not in par: continue
            else:
                title = ''.join(str(c) for c in par if c not in MARK_IDX and c != PB and pic_id(c) is None).strip(); col = par.index(mk)
            num = str(pg.get(self.cur_line((p, col)), self.popt['pageno']))
            dots = max(1, 70 - sum(cwidth(c) for c in title) - len(num) - 3)           # 제목 + 빈칸 + 점들 + 빈칸 + 쪽 + 빈칸 = 70칸
            out.append(Para(ac(c) for c in title + ' ' + '.' * dots + ' ' + num + ' '))
        return out
    def find_file(self, f):
        """입력한 이름의 화일 찾기: 그대로, 작업 폴더 안, 확장자를 붙여서"""
        cand = [f, os.path.join(self.dir, f)] + ([x for e in ('.HWP', '.R89WP', '.hwp', '.r89wp') for x in (f + e, os.path.join(self.dir, f + e))] if '.' not in os.path.basename(f) else [])
        return next((c for c in cand if os.path.exists(c)), None)
    def file_paras(self, path):
        """화일을 문단 목록으로 읽는다 (현재 문서는 건드리지 않음). 돌려주는 값: (문단들, 건너뛴 개체 안내)"""
        low = path.lower(); info = None
        if low.endswith('.hwp'):
            rp = R.read_hwp_ex(path)[0]; info = getattr(rp, 'info', None)
            paras = []
            for p in rp:
                q = Para(ac(code_to_char(it) if isinstance(it, int) else it) for it in p); f = getattr(p, 'fmt', None)
                if f: q.fmt = dict(DEF_FMT, **f) if any(DEF_FMT.get(k) != v for k, v in f.items()) else None
                paras.append(q)
        elif low.endswith(EXT): paras = read_r89wp(path)[0]
        else:
            raw = open(path, 'rb').read()
            try: txt = raw.decode('utf-8')
            except UnicodeDecodeError: txt = raw.decode('cp949', 'replace')
            paras = [Para(ac(c) for c in l) for l in txt.replace('\r', '').split('\n')]
        return paras, info
    def pic_at(self):
        """커서가 그림 박스 위(그 문단)에 있으면 그림 번호"""
        p = self.cur[0]; pk = self.pic_key(self.paras[p], self.hf)
        return pk[0] if pk else None
    def pic_insert(self, f):
        """그림 넣기: PNG, JPG 화일을 읽어 커서 자리에 독립 문단(그림 박스)으로 끼운다"""
        if not f or '*' in f or '?' in f:
            f, _ = QFileDialog.getOpenFileName(self, '그림 넣기', self.dir, '그림 (*.png *.jpg *.jpeg *.PNG *.JPG *.JPEG)')
            if not f: return
            path = f
        else:
            path = next((c for c in (f, os.path.join(self.dir, f)) if os.path.isfile(c)), None)
            if not path: return self.show_msg(['화일을 찾을 수 없습니다', f])
        try: pic = pic_load(path)
        except Exception as e: return self.show_msg(['그림을 읽을 수 없습니다', str(e)[:44]])
        if next((i for i in hf_range('P') if i not in self.hf and i not in hf_used(self.paras)), None) is None: return self.show_msg(['그림은 128개까지입니다'])
        self.pic_pend = pic; self.open_dialog('picw', '')           # 다음 단계: 폭 묻기 (Esc로 그만두면 넣지 않는다)
    def pic_width(self, f):
        """그림 폭(칸) 입력을 받는다: 넣는 중이면 그 폭으로 넣고, 아니면 커서의 그림 폭을 고친다. 빈칸은 자동"""
        if f and not (f.isdigit() and 1 <= int(f) <= 80): return self.show_msg(['폭은 1 - 80 사이의 칸 수로 쓰세요'])
        cols = int(f) if f else None; pic = getattr(self, 'pic_pend', None); self.pic_pend = None
        if pic is not None: pic['cols'] = cols; return self.pic_place(pic)
        mid = self.pic_at()
        if mid is None: return
        self.hf[mid][1].pic['cols'] = cols; self.relayout(); self.scroll_to_cursor(); self.redraw()
    def pic_place(self, pic):
        used = hf_used(self.paras)
        mid = next((i for i in hf_range('P') if i not in self.hf and i not in used), None)
        if mid is None: return self.show_msg(['그림은 128개까지입니다'])
        self.commit(); self.anchor = None; self.snap_op()
        ps = PicParas(); ps.pic = pic; self.hf[mid] = (0, ps)
        p, c = self.cur; par = self.paras[p]
        pp = Para([ac(pic_char(mid))]); pp.fmt = dict(DEF_FMT, align='가운데')
        if not len(par): self.paras[p] = pp; q = p + 1
        elif c <= 0: self.paras.insert(p, pp); q = p + 1
        elif c >= len(par): self.paras.insert(p + 1, pp); q = p + 2
        else:
            rest = Para(par[c:]); rest.fmt = dict(pfmt(par)) if getattr(par, 'fmt', None) else None
            del par[c:]; self.paras[p+1:p+1] = [pp, rest]; q = p + 2
        if q >= len(self.paras): self.paras.append(Para())
        self.cur = (q, 0); self.relayout(); self.scroll_to_cursor(); self.blink = True; self.redraw()
    # ----- 메일 머지와 소트 (원본 화면과 설명을 못 구해, 쓰던 분의 기억에 맞춘 것) -----
    def mail_path(self, f, must_exist):
        if not f: return None
        if must_exist: return self.find_file(f)
        if '.' not in os.path.basename(f): f += EXT
        return f if os.path.isabs(f) else os.path.join(self.dir, f)
    def mail_data(self, f):
        """데이터 화일 만들기: 화면을 나누어 새 창에 데이터 화일을 읽어 오거나(없으면 빈 창) 쓰게 한다. 저장은 평소처럼"""
        if self.wins: return self.show_msg(['화면을 나눈 상태에서는 쓸 수 없습니다', '(Alt-W로 화면을 닫으세요)'])
        path = self.mail_path(f, True) or self.mail_path(f, False)
        paras = None
        if path and os.path.exists(path):
            try: paras = self.file_paras(path)[0]
            except Exception as e: return self.show_msg(['파일을 읽을 수 없습니다', str(e)[:50]])
        self.split('h')
        if path: self.path = path
        if paras: self.paras = [Para(p) for p in paras] or [Para()]; self.cur = (0, 0)
        self.relayout(); self.clean_sig = self.doc_sig(); self.redraw()
    def mail_records(self, path):
        """데이터 화일: 첫 줄은 필드 수, 그 뒤로 한 줄에 필드 하나씩. 돌려주는 값: (필드 수, 레코드들)"""
        paras = self.file_paras(path)[0]
        lines = [''.join(str(c) for c in p if c not in MARK_IDX and c != PB).rstrip() for p in paras if not p.auto]
        while lines and not lines[-1]: lines.pop()
        if not lines or not lines[0].strip().isdigit() or int(lines[0]) < 1: raise ValueError('첫 줄에 필드 수가 없습니다')
        n = int(lines[0]); body = lines[1:]
        if len(body) % n: raise ValueError('줄 수가 필드 수 %d로 나누어지지 않습니다' % n)
        return n, [body[i:i + n] for i in range(0, len(body), n)]
    def merge_para(self, p, rec):
        q = self.copy_para(p); s = ''.join(str(c) for c in q)
        if '{{' not in s or len(s) != len(q): return q
        out = []; i = 0
        for m in re.finditer(r'\{\{(\d+)\}\}', s):
            out += q[i:m.start()]; c0 = q[m.start()]; n = int(m.group(1))
            out += [ac(x, at(c0), fo(c0)) for x in (rec[n - 1] if 1 <= n <= len(rec) else m.group(0))]; i = m.end()
        out += q[i:]; q[:] = out
        return q
    def mail_merge(self, df, of):
        """메일 머지: 지금 문서(서식)의 {{1}}, {{2}} ... 자리에 데이터 화일의 필드를 넣어, 레코드마다 한 쪽씩 쪽 나눔을 끼워 한 화일로 만든다"""
        dpath = self.mail_path(df, True)
        if not dpath: return self.show_msg(['화일을 찾을 수 없습니다', df])
        opath = self.mail_path(of, False)
        if not opath: return
        try: n, recs = self.mail_records(dpath)
        except Exception as e: return self.show_msg(['데이터 화일을 읽을 수 없습니다', str(e)[:50]])
        form = self.clean_paras()
        if not re.search(r'\{\{\d+\}\}', '\n'.join(''.join(str(c) for c in p) for p in form)): return self.show_msg(['서식에 {{1}} 같은 표시가 없습니다'])
        if not recs: return self.show_msg(['데이터가 없습니다'])
        out = []
        for k, rec in enumerate(recs):
            if k and not (out and len(out[-1]) == 1 and out[-1][0] == PB): out.append(Para([ac(PB)]))
            out += [self.merge_para(p, rec) for p in form]
        try: write_r89wp(opath, out, self.remarks, self.paper, self.margin, self.tabs, self.custom, self.hf)
        except OSError as e: return self.show_msg(['만들 수 없습니다', str(e)[:40]])
        self.show_msg(['메일 머지를 마쳤습니다', '%d장을 %s에 담았습니다' % (len(recs), os.path.basename(opath))])
    def sort_lines(self, opt):
        """소트: 도스 SORT처럼 줄(문단) 단위로 정렬한다. 선택사항 R = 거꾸로, +n = n번째 글자부터 비교. 블록이 있으면 그 줄들만, 없으면 문서 전체"""
        rest = re.sub(r'[Rr]|\+\d+', '', opt.replace('/', ' ')).replace(',', ' ').strip()
        if rest: return self.show_msg(['알 수 없는 선택사항입니다', rest[:30]])
        rev = bool(re.search(r'[Rr]', opt)); m = re.search(r'\+(\d+)', opt); col = max(int(m.group(1)) - 1, 0) if m else 0
        self.commit(); self.unpaginate()
        r = self.sel_range(); lo, hi = (r[0][0], r[1][0] - (1 if r[1][1] == 0 and r[1][0] > r[0][0] else 0)) if r else (0, len(self.paras) - 1)
        key = lambda p: ''.join(str(c) for c in p if c not in MARK_IDX)[col:].upper()      # 도스 SORT는 대소문자를 가리지 않는다
        self.snap_op(); self.anchor = None
        self.paras[lo:hi + 1] = sorted(self.paras[lo:hi + 1], key=key, reverse=rev)
        self.cur = (lo, 0); self.want = 0; self.relayout(); self.scroll_to_cursor(); self.redraw()
    def block_read(self, f):
        """블록 읽기: 화일을 읽어 커서 자리에 끼워 넣는다 (목차 만들기로 만든 화일 등)"""
        if not f or '*' in f or '?' in f:
            f, _ = QFileDialog.getOpenFileName(self, '블록 읽기', self.dir, '문서 (*.hwp *.HWP *.r89wp *.txt)')
            if not f: return
            path = f
        else:
            path = self.find_file(f)
            if not path: return self.show_msg(['화일을 찾을 수 없습니다', f])
        try: paras, info = self.file_paras(path)
        except Exception as e: return self.show_msg(['파일을 읽을 수 없습니다', str(e)[:50]])
        if paras:
            self.anchor = None; self.snap_op(); self.insert_pieces([list(p) for p in paras], [getattr(p, 'fmt', None) for p in paras])
        if info and (info['skipped'] or info['stop']):
            ls = [', '.join('%s %d개' % kv for kv in info['skipped'].items()) + '는 건너뛰었습니다'] if info['skipped'] else []
            if info['stop']: ls += ['여기서부터는 읽지 못했습니다', info['stop'][:50]]
            self.show_msg(ls)
    def block_write(self, f):
        """블록 쓰기: 지정한 블록을 화일로 저장 (현재 문서의 이름과 저장 상태는 그대로)"""
        r = self.sel_range()
        if not f or not r: return
        if '.' not in os.path.basename(f): f += EXT
        path = f if os.path.isabs(f) else os.path.join(self.dir, f)
        paras = [Para(x) for x in self.extract(*r)]
        try:
            if path.lower().endswith('.txt'): open(path, 'w', encoding='utf-8').write('\n'.join(''.join('' if c in MARK_IDX else (old_nfd(c) or '?') if c in REV else ctext(c).translate(PUL_MAP) for c in oes_pre(p)) for p in paras))
            else: write_r89wp(path, paras, '', self.paper, self.margin, self.tabs, self.custom)
        except OSError as e: return self.show_msg(['만들 수 없습니다', str(e)[:40]])
        self.show_msg(['블록을 저장했습니다'])
    # ----- 원상복구 (Ctrl-Z): 바로 앞의 작업 하나를 되돌린다 -----
    def set_op(self, op): self.last_op = op; self._op_set = True
    @staticmethod
    def copy_para(p):
        q = Para(p); q.fmt = dict(p.fmt) if getattr(p, 'fmt', None) else None; q.auto = p.auto; q.cont = p.cont; return q
    def snap_op(self):
        """문서 전체를 되돌릴 수 있게 지금 모습을 기억한다 (블록 읽기·붙이기·오리기·바꾸기·글자/문단 모양)"""
        self.set_op(('snap', [self.copy_para(p) for p in self.paras], self.cur, self.doc_sig()))
    def undo(self):
        self.commit(); self._op_set = True; op = self.last_op; self.last_op = None
        if op and op[0] == 'snap' and op[3] != self.doc_sig():
            self.paras = [self.copy_para(p) for p in op[1]]; self.cur = op[2]; self.anchor = None
            self.cur = (min(self.cur[0], len(self.paras) - 1), self.cur[1]); self.cur = (self.cur[0], min(self.cur[1], len(self.paras[self.cur[0]])))
        elif op and op[0] == 'type' and op[1]:
            p, c, old = op[1][-1]
            if p < len(self.paras) and c <= len(self.paras[p]):
                par = self.paras[p]
                if old is None:
                    if c < len(par): del par[c]
                elif c < len(par): par[c] = old
                self.cur = (p, c)
            if len(op[1]) > 1: self.last_op = ('type', op[1][:-1])
        else:
            self.unpaginate(); self.undelete()                          # 그 밖에는 방금 지운 것을 되살린다 (지우기 계열)
        self.relayout(); self.scroll_to_cursor(); self.redraw()
    def sync_attr(self):
        """커서를 옮기면 이어서 칠 글자의 모양은 커서 바로 앞 글자를 따른다 (줄 맨 앞이면 보통 모양)"""
        p, c = self.cur; par = self.paras[p]
        self.cur_attr = at(par[c-1]) if c > 0 else 0; self.cur_font = fo(par[c-1]) & ~MODEF if c > 0 else 0
    def focusNextPrevChild(self, nxt): return False        # Tab 키를 초점 이동에 빼앗기지 않고 직접 받는다
    def tab_gap(self, col):
        """이 칸에서 다음 탭 위치까지 채울 칸 수 (다음 탭이 없으면 0)"""
        nx = next((t for t in self.tabs if t > col), None)
        return 0 if nx is None else nx - col
    def is_nav(self, k):
        return k in (Qt.Key_Left, Qt.Key_Right, Qt.Key_Up, Qt.Key_Down, Qt.Key_Home, Qt.Key_End, Qt.Key_PageUp, Qt.Key_PageDown)
    def edit_key(self, ev, field_only=False):
        k, mod = ev.key(), ev.modifiers()
        ctrl = bool(mod & (Qt.ControlModifier | Qt.MetaModifier)); alt = bool(mod & Qt.AltModifier); shift = bool(mod & Qt.ShiftModifier)
        if k == Qt.Key_F2 or (k == Qt.Key_Space and shift):
            self.commit()
            if self.ja or self.zen: self.ja = None; self.zen = None; self.hangul = True
            else: self.hangul = not self.hangul
            return
        if k == Qt.Key_Insert:
            if not field_only: self.insert = not self.insert
            return
        if field_only:
            if k in (Qt.Key_Up, Qt.Key_Down, Qt.Key_PageUp, Qt.Key_PageDown): return
            if k in (Qt.Key_Return, Qt.Key_Enter): return
        keep_want = False
        if self.is_nav(k):
            self.commit(); p, c = self.cur
            if field_only:
                if k == Qt.Key_Left and c > 0: self.cur = (p, c-1)
                elif k == Qt.Key_Right and c < len(self.paras[p]): self.cur = (p, c+1)
                elif k == Qt.Key_Home: self.cur = (p, 0)
                elif k == Qt.Key_End: self.cur = (p, len(self.paras[p]))
                return
            cl = self.cur_line(); pi, s, e, x0, h, sp = self.lines[cl]
            if k == Qt.Key_Left:
                if ctrl: self.move_word(-1)
                elif c > 0: self.cur = (p, c-1)
                elif p > 0: self.cur = (p-1, len(self.paras[p-1]))
            elif k == Qt.Key_Right:
                if ctrl: self.move_word(1)
                elif c < len(self.paras[p]): self.cur = (p, c+1)
                elif p+1 < len(self.paras): self.cur = (p+1, 0)
            elif k == Qt.Key_Up: self.move_line(-1); keep_want = True
            elif k == Qt.Key_Down: self.move_line(1); keep_want = True
            elif k == Qt.Key_Home:
                if ctrl: self.cur = (self.lines[self.top][0], self.lines[self.top][1])
                else: self.cur = (pi, s)
            elif k == Qt.Key_End:
                if ctrl:
                    vis = self.view(); L = self.lines[vis[-1][0]] if vis else self.lines[-1]
                    self.cur = (L[0], L[2] - (1 if L[2] < len(self.paras[L[0]]) else 0))
                else: self.cur = (pi, e - (1 if e < len(self.paras[pi]) else 0))
            elif k == Qt.Key_PageUp:
                if ctrl: self.cur = (0, 0)
                elif shift: self.page_move(-1)
                else: self.move_line(-VIS); keep_want = True
            elif k == Qt.Key_PageDown:
                if ctrl: self.cur = (len(self.paras)-1, len(self.paras[-1]))
                elif shift: self.page_move(1)
                else: self.move_line(VIS); keep_want = True
            p, c = self.cur; par = self.paras[p]                      # 그리지 않는 초성 ㅇ 위에는 커서를 두지 않는다
            if c < len(par) and fo(par[c]) & OESI:
                while 0 < c < len(par) and fo(par[c]) & OESI and k == Qt.Key_Left: c -= 1
                while c < len(par) and fo(par[c]) & OESI and k != Qt.Key_Left: c += 1
                self.cur = (p, c)
            if not keep_want: self.want = self.col_of(self.cur_line(), self.cur[1])
            self.sync_attr()
            return
        if k == Qt.Key_Backspace and self.rbuf: self.rbuf = self.rbuf[:-1]
        elif k == Qt.Key_Backspace: self.backspace()
        elif k == Qt.Key_Delete: self.commit(); self.delete()
        elif k == Qt.Key_Tab and not field_only:
            self.commit()
            for _ in range(self.tab_gap(self.col_of(self.cur_line(), self.cur[1]) if self.lines else 0)): self.put(' ')
        elif ctrl and k in (Qt.Key_Return, Qt.Key_Enter) and not field_only: self.commit(); self.page_break()
        elif k in (Qt.Key_Return, Qt.Key_Enter): self.commit(); self.newline()
        elif ctrl and k == Qt.Key_Y: self.commit(); self.del_line()
        elif ctrl and k == Qt.Key_T: self.commit(); self.del_word()
        elif ctrl and k == Qt.Key_Z and not field_only: self.undo(); return
        elif alt and k == Qt.Key_Y: self.commit(); self.del_to_end()
        elif alt and k == Qt.Key_A: self.cur_attr = 0; self.cur_font = 0
        elif ctrl or alt: return
        elif self.zen and self.zen_key(ev, k, shift): pass
        elif self.ja and Qt.Key_A <= k <= Qt.Key_Z:
            s, self.rbuf = roma_feed(self.rbuf, chr(k).lower())
            for ch in (s if self.ja == 'hira' else to_kata(s)): self.put(ch)
        elif self.hangul and (self.hkb == 1 or (self.hkb == 5 and self.gjm == 0)) and self.s3_key(ev, k, shift): pass
        elif self.hangul and self.hkb == 5 and self.gjm == 1 and Qt.Key_A <= k <= Qt.Key_Z:
            L = chr(k); self.t23_key(KEY2_SHIFT[L] if shift and L in KEY2_SHIFT else KEY2[L])
        elif self.hangul and self.hkb == 6 and Qt.Key_A <= k <= Qt.Key_Z: self.oes_key(chr(k), shift)
        elif self.hangul and self.hkb == 2 and self.go_key(ev, k): pass
        elif not self.hangul and self.ekb in EN_TABS and self.en_key(ev, k): pass
        elif self.hangul and self.hkb == 0 and Qt.Key_A <= k <= Qt.Key_Z:
            L = chr(k); self.hangul_key(KEY2_SHIFT[L] if shift and L in KEY2_SHIFT else KEY2[L])
        else:
            t = ev.text()
            if t and ord(t[0]) >= 0x80 and 0x20 <= k < 0x7f:      # 한글 입력기가 보낸 글자 대신 물리 키의 ASCII
                t = chr(k) if (shift or not (Qt.Key_A <= k <= Qt.Key_Z)) else chr(k).lower()
            if self.hangul and t in ('[', ']', '{', '}', "'", '"'):      # 한글 상태의 괄호 자판
                if t in ("'", '"'):          # 따옴표는 글 맨 앞, 공백, 여는 괄호 바로 뒤에서 여는 모양(“ ‘), 그 밖에는 닫는 모양(” ’)
                    self.commit(); pi, ci = self.cur
                    pv = self.paras[pi][ci-1] if ci > 0 else ''
                    op = pv == '' or pv in ' \t\u3000\u00a0' or pv in OPEN_P
                    t = hchar((2 if op else 3) if t == '"' else (7 if op else 8))      # SPECIAL2: 2 “, 3 ”, 7 ‘, 8 ’
                else: t = {'[': '「', ']': '」', '{': '『', '}': '』'}[t]
            if t and (t.isprintable() or all(0xF400 <= ord(c) < 0xF400 + 760 for c in t)):      # 반각 특수문자(사설 영역)는 isprintable이 거짓
                self.commit()
                for ch in t: self.put(ch)
            else: return
        if not field_only:
            self.relayout(); self.want = self.col_of(self.cur_line(self.cur_idx()), self.cur_idx()[1])
    def phys(self, ev, k):
        """눌린 글쇠 -> (영문 자판 위치의 글쇠 글자, Shift인가). 자판 표에 있는 글쇠가 아니면 None"""
        t = ev.text(); shift = bool(ev.modifiers() & Qt.ShiftModifier)
        if t and ord(t[0]) >= 0x80 and 0x20 <= k < 0x7f: t = chr(k) if (shift or not (Qt.Key_A <= k <= Qt.Key_Z)) else chr(k).lower()      # 한글 입력기가 보낸 글자 대신 물리 키
        if not t or not (0x21 <= ord(t[0]) <= 0x7E): return None
        return SHIFT_OF.get(t[0], t[0].lower()), (shift or t[0] in SHIFT_OF)      # 맥 한글 입력기가 글자 대신 보낸 글쇠는 소문자라서 Shift 상태는 수정 키로 본다
    def en_key(self, ev, k):
        """영문 드보락·프랑스·독일·스페인 자판: 글쇠 위치로 글자를 고른다"""
        p = self.phys(ev, k); tab = EN_TABS[self.ekb]
        if p is None or p[0] not in tab: return False
        self.commit(); self.put(tab[p[0]][0 if p[1] else 1]); return True
    def go_key(self, ev, k):
        """한글 고어: 2벌식 자리에 옛 초성(ㅸ ㅂㄱ ㅅㄱ ㅂㄷ ㅅㄷ ㅅㅂ ㅂㅅ ㅿ ㆁ ㅂㅈ ㅅㅈ ㆆ)과 아래아가 얹힌 자판"""
        p = self.phys(ev, k)
        if p is None or p[0] not in K.GO_TAB: return False
        g = K.GO_TAB[p[0]][0 if p[1] else 1]
        if g is None: return True
        if isinstance(g, str): self.commit(); self.put(g); return True
        if isinstance(g, tuple): self.commit(); self.put(hchar(g[1])); return True
        if g < 310: c = g % 31; kind = 'c'
        else: c = (g - 310) % 29; kind = 'v'
        if kind == 'v':
            if c == 27: self.hangul_key('ㆍ')
            elif c < 21: self.hangul_key(JUNG_L[c])
            return True
        if c < 19: self.hangul_key(CHO_L[c])
        elif c in (27, 30) and self.comp and self.comp[0] is not None and self.comp[1] is not None and self.comp[2] == 0:
            self.comp[2] = 31 if c == 27 else 30; self.comp_update()          # 모음 다음의 ㆁ, ㆆ은 종성 (ㆁ=종성 31, ㆆ=종성 30)
        elif c == 30: self.commit(); self.put(chr(R.OLD_CHO_U[30]))          # 초성 ㆆ은 글자 코드가 없어 낱자로만 칠 수 있다
        else:                                                              # 그 밖의 옛 초성은 받침이 될 수 없으니 새 글자를 시작한다
            self.commit(); self.comp_start(c, None)
        return True
    def s3_key(self, ev, k, shift):
        """한글 3벌식: 글쇠마다 초성, 중성, 종성이 따로 있다. 처리했으면 True"""
        p = self.phys(ev, k)
        tab = K.GJ_TAB if self.hkb == 5 else K.S3_TAB
        if p is None or p[0] not in tab: return False
        g = tab[p[0]][0 if p[1] else 1]
        if g is None: return True
        if isinstance(g, str): self.commit(); self.put(g); return True
        if isinstance(g, tuple): self.commit(); self.put({59: '\u300c', 61: '\u300d', 91: '\u300e', 93: '\u300f'}.get(g[1]) or hchar(g[1])); return True
        if g < 310: c, kind = g % 31, 'c'
        elif g < 426: c, kind = (g - 310) % 29, 'v'
        else: c, kind = (g - 426) % 31 + 1, 'j'
        if (kind == 'c' and c > 18) or (kind == 'v' and c > 20) or (kind == 'j' and c > 27): return True      # 옛한글 글쇠는 칠 수 없다
        self.s3_jamo(kind, c); return True
    def s3_jamo(self, kind, i):
        comp = self.comp
        if kind == 'c':
            if comp and comp[0] == i and comp[1] is None and i in (0, 3, 7, 9, 12):      # 같은 초성을 거듭 치면 쌍자음 (ㄱㄱ=ㄲ)
                comp[0] = i + 1; return self.comp_update()
            self.commit(); return self.comp_start(i, None)
        if kind == 'v':
            if comp and comp[2] == 0:
                if comp[1] is None: comp[1] = i; return self.comp_update()
                n = COMP_V.get((comp[1], i))
                if n: comp[1] = n; return self.comp_update()
            self.commit(); return self.comp_start(None, i)
        if comp and comp[0] is not None and comp[1] is not None and comp[2] == 0: comp[2] = i; return self.comp_update()
        self.commit(); self.put(JONG_L[i])
    def start_game(self):
        self.commit(); self.game = Tetris(); self.gtime = time.time(); self.gtimer.start(40); self.redraw()
    def stop_game(self):
        self.game = None; self.gtimer.stop()
    def game_tick(self):
        now = time.time(); dt, self.gtime = now - self.gtime, now
        if self.game: self.game.tick(dt); self.redraw()
    def open_help(self):
        self.commit(); self.help = self.load_help(); self.help_top = 0; self.redraw()
    def menu_key(self, k):
        mi, si = self.menu; items = MENUS[mi][1]; n = len(items)
        def step(i, d):
            for _ in range(n):
                i = (i + d) % n
                if items[i] is not None and self.en_of(items[i]): return i
            return i
        if k in (Qt.Key_Escape, Qt.Key_F10): self.menu = None
        elif k == Qt.Key_Left: self.menu = [(mi-1) % len(MENUS), 0]
        elif k == Qt.Key_Right: self.menu = [(mi+1) % len(MENUS), 0]
        elif k == Qt.Key_Up: self.menu[1] = step(si, -1)
        elif k == Qt.Key_Down: self.menu[1] = step(si, 1)
        elif k in (Qt.Key_Return, Qt.Key_Enter):
            it = items[si]
            if it and self.en_of(it): self.menu = None; self.run(it[2])
        self.redraw()
    def run(self, act):
        if self.hfe and act not in HF_KEEP: self.hf_close()           # 편집창 밖의 일은 먼저 편집창을 닫고(글을 문서에 넣고) 한다
        if act in ('pfapply', 'cfapply', 'para', 'font', 'cut', 'paste', 'delblock', 'repl', 'special', 'bread', 'phr_run', 'pic', 'pcap'): self.unpaginate()
        if act == 'help': self.open_help()
        elif act == 'about': self.show_msg(ABOUT)
        elif act == 'open': self.open_dialog('open', '*.HWP')
        elif act == 'save':
            if self.path and self.path.lower().endswith(('.txt', EXT)): self.write(self.path); self.show_msg(['저장했습니다'] + ([os.path.splitext(os.path.basename(self.path))[0] + '.md 도 만들었습니다'] if self.path.lower().endswith(EXT) and self.md_ok else []))
            else: self.open_dialog('saveas', os.path.splitext(os.path.basename(self.path))[0] + '.R89WP' if self.path else 'UNTITLED.R89WP')
        elif act == 'saveas': self.open_dialog('saveas', os.path.basename(self.path) if self.path and not self.path.lower().endswith('.hwp') else (os.path.splitext(os.path.basename(self.path))[0] + '.R89WP' if self.path else 'UNTITLED.R89WP'))
        elif act == 'new':
            if self.is_dirty(): self.after = 'new'; self.quit_ask = True; self.redraw()      # 저장 안 한 내용이 있으면 먼저 저장할지 묻는다 (ESC로 취소)
            else: self.do_new()
        elif act == 'repag': self.commit(); self.repaginate()
        elif act == 'pgbrk': self.commit(); self.unpaginate(); self.page_break(); self.relayout(); self.scroll_to_cursor(); self.redraw()
        elif act == 'toc':
            if self.is_dirty(): self.after = 'toc'; self.quit_ask = True; self.redraw()      # 목록 파일은 문서와 같은 폴더에 만드니, 저장 안 한 문서는 먼저 저장할지 묻는다
            else: self.open_dialog('tocm')
        elif act == 'mail': self.open_dialog('mmenu')
        elif act == 'sort': self.open_dialog('sortopt', self.sort_opt)
        elif act == 'special': self.open_dialog('hf_spec' if (self.hfe and self.hfe['which'] != 'P') else 'special')
        elif act in ('hdr', 'ftr', 'fn'):
            w = {'hdr': 'H', 'ftr': 'F', 'fn': 'N'}[act]; was = self.hfe and self.hfe['which']
            if self.hfe: self.hf_close()                              # 편집창 안에서 같은 메뉴를 다시 고르면 편집이 끝난다
            if was == w: return
            mid = self.mark_at(w) if (self.marks or w == 'N') else None      # 머릿말·꼬릿말은 표식 보이기 상태에서, 각주는 언제나 커서가 표식 위에 있으면 그 표식을 고친다
            if mid is not None: self.hf_open(w, self.hf[mid][0], mid)
            elif w == 'N': self.hf_open('N', 0)
            else: self.open_dialog('hf_sel', w)
        elif act == 'phr_reg':
            if self.sel_range(): self.open_dialog('phr_reg')
            else: self.show_msg(['블록(F3)을 잡은 뒤에 등록하세요'])
        elif act == 'phr_run': self.open_dialog('phr_run')
        elif act == 'bread': self.open_dialog('bread', '')
        elif act in ('pic', 'pcap'):
            was = self.hfe and self.hfe['which']
            if self.hfe: self.hf_close()                              # 설명 편집창 안에서 같은 메뉴를 다시 고르면 편집이 끝난다
            if was == 'P' and act == 'pcap': return
            mid = self.pic_at(); self.pic_pend = None
            if act == 'pcap':                                         # 그림설명: 커서가 그림 문단에 있어야 한다
                if mid is None: self.show_msg(['그림 위에 커서를 놓으세요'])
                else: self.hf_open('P', 0, mid)
            elif mid is not None:                                     # 그림넣기를 그림 위에서 고르면 그 그림의 폭을 고친다
                c_ = self.hf[mid][1].pic.get('cols'); self.open_dialog('picw', str(c_) if c_ else '')
            else: self.open_dialog('pic', '')
        elif act == 'goline': self.open_dialog('goline', '')
        elif act == 'gopage': self.open_dialog('gopage', '')
        elif act == 'draw':
            self.commit(); self.unpaginate(); self.anchor = None; self.drw = {'sub': 'draw'}; self.redraw()
        elif act == 'find': self.open_dialog('find', self.find_text)
        elif act == 'repl': self.open_dialog('rfind', self.find_text)
        elif act == 'font': self.open_dialog('font')
        elif act == 'para': self.open_dialog('para')
        elif act in ('cut', 'copy', 'paste', 'delblock'): self.block_op(act)
        elif act == 'selall': self.sel_all()
        elif act == 'pfcopy': self.pf_copy()
        elif act == 'pfapply': self.pf_apply()
        elif act == 'cfcopy': self.cf_copy()
        elif act == 'cfapply': self.cf_apply()
        elif act == 'marks': self.marks = not self.marks; self.relayout_all(); self.scroll_to_cursor(); self.redraw()
        elif act == 'gomark':                                           # 조판 문자 찾기: 커서 다음의 표식(머릿말·꼬릿말·목차·표·그림)으로, 끝까지 없으면 처음부터
            self.commit(); self.anchor = None
            pos = [(pi, i) for pi, par in enumerate(self.paras) for i, c in enumerate(par) if c in MARK_IDX]
            nxt = next((q for q in pos if q > self.cur), pos[0] if pos else None)
            if nxt is None: self.show_msg(['조판 문자가 없습니다'])
            else: self.cur = nxt; self.want = self.col_of(self.cur_line(), nxt[1]); self.scroll_to_cursor(); self.blink = True; self.redraw()
        elif act == 'ruler': self.ruler_on = not self.ruler_on; self.scroll_to_cursor(); self.redraw()
        elif act == 'bg': self.inverted = not self.inverted; self.redraw()
        elif act == 'clock': self.clock = not self.clock; self.redraw()
        elif act == 'tabs':
            self.commit(); col = self.col_of(self.cur_line(), self.cur[1]) if self.lines else 0
            self.tabmode = {'col': max(0, min(79, col)), 'tabs': set(self.tabs)}; self.anchor = None; self.redraw()
        elif act == 'tetris': self.start_game()
        elif act == 'print': self.open_dialog('print')
        elif act in ('cal', 'calc', 'phone'): self.open_dialog(act)
        elif act == 'chars': self.open_dialog('chars')
        elif act == 'kbd':
            lab = self.zen or self.kb_label() if not self.ja else None
            if lab and lab.endswith('사용자정의'): return          # 원본도 빈 사용자 글꼴이라 화면에 아무것도 나오지 않는다
            if lab in KBD_TAB: self.kbd = lab; self.redraw()
            else: self.show_msg(['아직 구현되지 않았습니다'])
        elif act == 'undo': self.undo()
        elif act == 'wv': self.split('v')
        elif act == 'wh': self.split('h')
        elif act == 'wo': self.other_win()
        elif act == 'wc': self.close_win()
        elif act == 'wx': self.flip_win()
        elif act == 'ws': self.start_rsz()
        elif act == 'wz': self.zoom_win()
        elif act == 'quit': self.request_quit()
        else: self.show_msg(['아직 구현되지 않았습니다'])

CFG_NAME = 'retrowp89.cfg'
def cfg_dirs():
    """설정 파일을 찾을 폴더들: 묶은 실행 파일은 그 옆(macOS는 .app 옆도), 소스는 retrowp89.py 옆"""
    here = os.path.dirname(os.path.abspath(__file__)); ds = []
    if getattr(sys, 'frozen', False):
        exe = os.path.dirname(os.path.abspath(sys.executable)); ds += [exe, os.path.normpath(os.path.join(exe, '..', '..', '..'))]
    return ds + [here]
def read_cfg():
    """retrowp89.cfg: 한 줄에 `이름 = 값` (# 또는 ; 로 시작하는 줄은 주석, [섹션] 줄은 무시). 이름은 scale, file, dir.
    반환: (값 사전, 설정 파일이 있는 폴더 또는 None, 경고 목록)"""
    for d in cfg_dirs():
        path = os.path.join(d, CFG_NAME)
        if not os.path.isfile(path): continue
        vals, warn = {}, []
        try:
            text = open(path, encoding='utf-8-sig').read()
        except (OSError, UnicodeDecodeError):
            try: text = open(path, encoding='cp949').read()
            except (OSError, UnicodeDecodeError): return {}, d, ['설정 파일을 읽을 수 없습니다: ' + path]
        for n, ln in enumerate(text.splitlines(), 1):
            ln = ln.strip()
            if not ln or ln[0] in '#;[': continue
            m = re.match(r'([A-Za-z_]+)\s*[=:]\s*(.*)$', ln)
            if not m: warn.append('%s %d째 줄을 알 수 없습니다: %s' % (CFG_NAME, n, ln)); continue
            k, v = m.group(1).lower(), m.group(2).strip().strip('"\'')
            if k not in ('scale', 'file', 'dir', 'res', 'picture', 'pft'): warn.append('%s %d째 줄: 모르는 이름 "%s" (scale, file, dir, res, picture, pft 만 씁니다)' % (CFG_NAME, n, k)); continue
            if v: vals[k] = v
        return vals, d, warn
    return {}, None, []
def auto_scale():
    """화면에 들어가는 가장 큰 정수 배율 (제목 줄과 작업 표시줄 몫으로 세로 90점을 비운다)"""
    g = QApplication.primaryScreen().availableGeometry()
    k = 1
    while k < 4 and (W + 7) * (k + 1) <= g.width() and H * (k + 1) + 90 <= g.height(): k += 1
    return k

if __name__ == '__main__':
    ap = argparse.ArgumentParser(epilog='같은 폴더의 %s 에 scale, file, dir, res, picture, pft 를 적어 둘 수도 있다 (명령줄이 우선).' % CFG_NAME)
    ap.add_argument('--res', help='글꼴 등 자원 폴더 (기본: retrowp89.py가 있는 폴더의 hwpres/, 묶은 실행 파일은 그 옆의 hwpres/)')
    ap.add_argument('--dir', help='문서를 읽고 쓰는 폴더 (기본: 실행한 폴더)')
    ap.add_argument('--file', help='처음에 열 문서 (--dir가 있으면 그 폴더 기준)'); ap.add_argument('--scale', help='화면 배율: 1, 2, 3, 4 또는 auto (화면에 들어가는 가장 큰 배율). 기본 2')
    ap.add_argument('--pft', choices=['auto', '1', '2', 'off'], help='PDF 출력에 쓸 24핀 글꼴(PFT): auto(HANGUL1.PFT가 있으면 사용, 기본), 1, 2(HANGUL2.PFT), off(화면 글꼴을 확대)')
    ap.add_argument('--picture', choices=['gray', 'dither'], help='화면에서 그림을 보이는 방식: gray 회색조(기본), dither 2톤 점 찍기')
    ap.add_argument('--version', action='version', version='retroWP89 ' + VERSION)
    a = ap.parse_args()
    cfg, cfgdir, warns = read_cfg()
    def cpath(v): return v if os.path.isabs(v) or not cfgdir else os.path.join(cfgdir, v)      # 설정 파일의 상대 경로는 설정 파일 폴더 기준
    def isres(d): return os.path.exists(os.path.join(d, 'HANGUL.SFT')) and os.path.exists(os.path.join(d, 'ASCII.SFT'))
    dir_cli = os.path.abspath(a.dir) if a.dir else None; dir_cfg = cpath(cfg['dir']) if 'dir' in cfg else None
    if not a.res and 'res' in cfg: a.res = cpath(cfg['res'])
    datadir = dir_cli or dir_cfg
    if datadir and isres(datadir) and not a.res:                  # 1.0 초판에서는 --dir와 설정 파일의 dir가 자원 폴더였다
        warns.append('dir는 이제 문서를 읽고 쓰는 폴더입니다. 글꼴 폴더는 res로 적으세요.\n(%s 를 글꼴 폴더로 쓰고, 문서 폴더는 지정하지 않은 것으로 합니다.)' % datadir)
        a.res, datadir, dir_cli, dir_cfg = datadir, None, None, None
    if datadir and not os.path.isdir(datadir): warns.append('문서 폴더를 찾을 수 없습니다: %s\n실행한 폴더를 씁니다.' % datadir); datadir = dir_cli = dir_cfg = None
    if a.file: a.file = a.file if os.path.isabs(a.file) else os.path.join(dir_cli, a.file) if dir_cli else a.file
    elif 'file' in cfg: a.file = cfg['file'] if os.path.isabs(cfg['file']) else os.path.join(dir_cfg or cfgdir or '', cfg['file'])
    scale = a.scale if a.scale is not None else cfg.get('scale', '2')
    PIC_DITHER = (a.picture or cfg.get('picture', 'gray')).lower() == 'dither'
    PFT_MODE = (a.pft or cfg.get('pft', 'auto')).lower()
    if PFT_MODE not in ('auto', '1', '2', 'off'): warns.append('pft 는 auto, 1, 2, off 여야 합니다 (받은 값: %s). auto를 씁니다.' % PFT_MODE); PFT_MODE = 'auto'
    here = os.path.dirname(os.path.abspath(__file__))
    cand = [a.res] if a.res else []
    if getattr(sys, 'frozen', False):                  # PyInstaller로 묶은 실행 파일: 실행 파일 옆(macOS는 .app 옆)과 현재 폴더의 hwpres/ 도 본다
        exe = os.path.dirname(os.path.abspath(sys.executable))
        cand += [os.path.join(exe, 'hwpres'), os.path.join(exe, '..', '..', '..', 'hwpres'), os.path.join(os.getcwd(), 'hwpres')]
    cand.append(os.path.join(here, 'hwpres'))          # 소스 옆, 또는 묶음 안에 넣어 둔 hwpres/
    ok = [d for d in cand if os.path.exists(os.path.join(d, 'HANGUL.SFT')) and os.path.exists(os.path.join(d, 'ASCII.SFT'))]
    res = os.path.normpath(ok[0]) if ok else cand[0]
    if not ok:
        msg = '글꼴 파일(HANGUL.SFT, ASCII.SFT)을 찾을 수 없습니다.\n찾아본 곳:\n  ' + '\n  '.join(os.path.normpath(d) for d in cand) + '\n이 폴더들 가운데 한 곳에 글꼴 파일을 넣거나 --res로 자원 폴더를 지정하세요.'
        if getattr(sys, 'frozen', False):              # 창 없는 실행 파일은 콘솔이 안 보이므로 상자로 알린다
            from PySide6.QtWidgets import QMessageBox
            _app = QApplication(sys.argv); QMessageBox.critical(None, 'retroWP89 ' + VERSION, msg)
        sys.exit(msg)
    app = QApplication(sys.argv)
    ic = app_icon()
    if ic: app.setWindowIcon(ic)
    if str(scale).lower() == 'auto': scale = auto_scale()
    else:
        try: scale = int(scale); assert 1 <= scale <= 4
        except (ValueError, AssertionError):
            warns.append('scale 은 1, 2, 3, 4 또는 auto 여야 합니다 (받은 값: %s). 2를 씁니다.' % scale); scale = 2
    if warns:
        from PySide6.QtWidgets import QMessageBox
        QMessageBox.warning(None, 'retroWP89 ' + VERSION, '\n'.join(warns))
    w = Editor(res, a.file, scale, datadir); w.show(); sys.exit(app.exec())
