"""お金の流れの図（収入 → お金の種類 → 使い道）の、四角と帯の場所を決める。

四角の積み方と帯の形は、次のものを元に、d3 を使わない形で Python に書き直した。
https://github.com/thunder-19900512/komoro-budget （コミット 39dbe4f の index.html）

MIT License

Copyright (c) 2026 Yuji Yamada

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE."""

def oru(s, n):
    """名前を n 字くらいで折る。「・」のうしろを先に選ぶ"""
    o = []
    while len(s) > n:
        i = s.rfind('・', 0, n) + 1; i = i if i > n / 2 else n
        if len(s) - i == 1: i -= 1
        o.append(s[:i]); s = s[i:]
    return o + [s]

def zu(retsu, links, haba, takasa, hidari, migi, ji, kugiri, node=14, pad=9, tate=7):
    """retsu: [左, 中, 右] それぞれ [(id, 名前, 額)]。links: [(元, 先, 額, お金の種類の番号)]。場所を計算して返す。tate: 四角が低いとき、名前がこの字数までなら額も同じ行に書く"""
    gyou = ji * 1.25; tot = max(sum(v for *_, v in r) for r in retsu); k = (takasa - pad * (max(map(len, retsu)) - 1) - 8) / tot
    xs = [hidari, (hidari + haba - migi - node) / 2, haba - migi - node]; N = {}
    TK = {}
    for c, r in enumerate(retsu):
        y = 0
        for i, (id_, nm, v) in enumerate(r):
            h = max(v * k, 1.5); ls = oru(nm, kugiri[c]); N[id_] = dict(id=id_, 名前=nm, 額=v, 列=c, 順=i, x=xs[c], y=y, h=h, 出=y, 入=y, 行=ls, 一行=(ichi := len(ls) == 1 and h < gyou * 2 and len(nm) <= tate and c != 1), 高=gyou * (1 if ichi else len(ls) + 1))
        L = [N[i] for i, *_ in r]
        for a, b in zip([None] + L, L): b['y'] = a['y'] + a['h'] + max(pad, (a['高'] + b['高'] - a['h'] - b['h']) / 2 + 5) if a else max(0, (b['高'] - b['h']) / 2)  # 名前は、いつも四角の真ん中の高さ
        TK[c] = max(n['y'] + max(n['h'], (n['h'] + n['高']) / 2) for n in L)
    takasa = max(takasa, max(TK.values()) + 8)
    for c, r in enumerate(retsu):
        L = [N[i] for i, *_ in r]
        for n in L: n['y'] += (takasa - TK[c]) / 2; n['出'] = n['入'] = n['y']; n['中心'] = n['y'] + n['h'] / 2
        for n in L:
            n['字x'] = n['x'] - 6 if c == 0 else n['x'] + node + 6; n['字y'] = [n['中心'] - n['高'] / 2 + gyou * (j + .8) for j in range(len(n['行']) + (not n['一行']))]
    P = [dict(元=s, 先=t, 額=v, 種=f) for s, t, v, f in links]; ju = lambda i: (N[i]['列'], N[i]['順'])
    for l in sorted(P, key=lambda l: (ju(l['元']), ju(l['先']))): n = N[l['元']]; l['y0'] = n['出']; n['出'] += l['額'] * k
    for l in sorted(P, key=lambda l: (ju(l['先']), ju(l['元']))): n = N[l['先']]; l['y1'] = n['入']; n['入'] += l['額'] * k
    for l in P:
        x0, x1, h = N[l['元']]['x'] + node, N[l['先']]['x'], l['額'] * k; xm = (x0 + x1) / 2; a, b = l['y0'], l['y1']; f = lambda *q: ' '.join(f'{v:.1f}' for v in q)
        l['d'] = f"M{f(x0, a)}C{f(xm, a, xm, b, x1, b)}L{f(x1, b + h)}C{f(xm, b + h, xm, a + h, x0, a + h)}Z"
    return dict(haba=haba, takasa=takasa, node=node, ji=ji, N=list(N.values()), P=P)
