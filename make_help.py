#!/usr/bin/env python3
"""README.md -> retrowp89_help.py (F1 도움말 화면용 글). 화면은 80칸(한글 2칸)이라 78칸으로 줄바꿈한다.
사용: python3 make_help.py   (README.md를 고친 뒤 한 번 돌리면 retrowp89_help.py가 새로 만들어진다)"""
import os, re, sys
W = 78
def dw(s): return sum(1 if ord(c) < 0x80 else 2 for c in s)
def wrap(text, first, rest):
    """text를 W칸 안으로 (낱말 단위, 한글은 글자 단위로도 자름). first/rest: 첫 줄/둘째 줄 앞 들여쓰기"""
    out, cur, ind = [], '', first
    def flush():
        nonlocal cur, ind
        out.append(ind + cur.rstrip()); cur = ''; ind = rest
    for word in text.split(' '):
        w = word
        while True:
            room = W - dw(ind) - dw(cur)
            if dw(w) <= room - (1 if cur else 0):
                cur += (' ' if cur else '') + w; break
            if cur: flush(); continue
            k = 0
            while k < len(w) and dw(w[:k + 1]) <= W - dw(ind): k += 1
            cur = w[:k]; w = w[k:]; flush()
            if not w: break
    if cur: flush()
    return out
def clean(s): return s.replace('`', '')
def table(rows):
    rows = [[clean(c.strip()) for c in r.strip().strip('|').split('|')] for r in rows]
    head, body = rows[0], [r for r in rows[2:]]
    out = []
    if len(head) == 2:
        w1 = min(30, max(dw(r[0]) for r in rows[:1] + body)) + 2
        out.append('  ' + head[0] + ' ' * (w1 - dw(head[0])) + head[1]); out.append('  ' + '-' * (W - 4))
        for a, b in body:
            w2 = W - 2 - w1
            sub = wrap_cell(b, w2)                         # 둘째 칸을 남는 폭에 맞춰 줄바꿈
            if dw(a) > w1 - 1:
                out.append('  ' + a); out += ['  ' + ' ' * w1 + x for x in sub]
            else:
                out.append('  ' + a + ' ' * (w1 - dw(a)) + sub[0]); out += ['  ' + ' ' * w1 + x for x in sub[1:]]
    else:
        for r in body:
            out.append('- ' + r[0])
            for h, c in zip(head[1:], r[1:]): out += wrap(h + ': ' + c, '    ', '      ')
    return out
def wrap_cell(text, w):
    out, cur = [], ''
    for word in text.split(' '):
        while dw(word) > w:
            k = 0
            while dw(word[:k + 1]) <= w - (dw(cur) + 1 if cur else 0): k += 1
            if k == 0 and cur: out.append(cur); cur = ''; continue
            if cur: cur += ' '
            cur += word[:k]; word = word[k:]; out.append(cur); cur = ''
        if not word: continue
        if cur and dw(cur) + 1 + dw(word) > w: out.append(cur); cur = word
        else: cur = (cur + ' ' + word) if cur else word
    if cur: out.append(cur)
    return out or ['']
def convert(md):
    out = []; lines = md.split('\n'); i = 0; first_h1 = True
    while i < len(lines):
        ln = lines[i]
        if ln.strip() == '## 화면 모습':                      # 스크린샷 표는 도움말 화면에 넣지 않는다
            i += 1
            while i < len(lines) and not lines[i].startswith('## '): i += 1
            continue
        if ln.startswith('# '):
            t = clean(ln[2:]); out += ['', ' ' * ((W - dw(t)) // 2) + t, '=' * W, '']
        elif ln.startswith('## '):
            t = clean(ln[3:]); out += ['', '[ ' + t + ' ]', '=' * min(W, dw(t) + 4), '']
        elif ln.startswith('### '):
            t = clean(ln[4:]); out += ['', '* ' + t, '-' * min(W, dw(t) + 2)]
        elif ln.startswith('|'):
            j = i
            while j < len(lines) and lines[j].startswith('|'): j += 1
            out += table(lines[i:j]) + ['']; i = j; continue
        elif ln.startswith('    '):
            out.append('  ' + ln[4:])
        elif ln.startswith('- '):
            out += wrap(clean(ln[2:]), '- ', '  ')
        elif ln.strip():
            out += wrap(clean(ln), '', '')
        else: out.append('')
        i += 1
    # 겹친 빈 줄 정리
    res = []
    for l in out:
        if not l.strip() and res and not res[-1].strip(): continue
        res.append(l.rstrip())
    while res and not res[0].strip(): res.pop(0)
    return res
if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    md = open(os.path.join(here, 'README.md'), encoding='utf-8').read()
    lines = convert(md)
    bad = sorted({c for l in lines for c in l if ord(c) >= 0x80 and not (0xAC00 <= ord(c) <= 0xD7A3)})
    if bad: print('한글 밖의 글자(화면 글꼴에 없을 수 있음):', ''.join(bad))
    with open(os.path.join(here, 'retrowp89_help.py'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('# README.md에서 make_help.py가 만든 파일입니다. 고치지 마세요 (README.md를 고치고 make_help.py를 다시 돌리세요).\n')
        f.write('HELP_LINES = [\n' + ''.join('    %r,\n' % l for l in lines) + ']\n')
    print(len(lines), '줄', max(dw(l) for l in lines), '칸')
