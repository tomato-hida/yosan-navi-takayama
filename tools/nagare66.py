"""事業のページの「どう決まった？」の、年度ごとの流れ。課の要求 → 財務部の査定 → 市長の査定 → 議会（当初予算）→ 最終予算 → 決算 → 議会（決算の認定）。この年度と、前の2つの年度。
要求と査定は、その年度の事業シート。最終予算と決算は、2つあとの年度のシート（まだ無いときは、手元のいちばん新しいシート）。額は並べるだけで、計算しない。空の欄は None のまま。
年度をつなぐのは、番号と名前の両方が合うとき。名前が違うときは、番号と、市が次の年度のシートに印刷した前の年度の当初予算の額（計と財源の4つの行）が、市長査定額と全部同じときだけ。ほかは、つながない。
特別会計と企業会計（yomikomi68）も、同じ決まり。違うのは、番号が会計ごとに付いているので「会計の番号と事業番号」で引くことと、議会の問いの数に区切りが無く、議案（会計）の全部の数であることだけ。
同じ年度の額が2つのシートで違うときは、新しいほうを出し、両方の額を注に書く"""
import csv, html, json, re, unicodedata
from markupsafe import Markup
from nendo import DATA, NEN, ROOT, n
NEN3 = (n, n - 1, n - 2); KEI = '歳出事業費'; BAN, GAKU, NAI = '番号と名前', '番号と、前の年度の当初予算の額', 'つながない'; KARA = '－'
soro = lambda s: re.sub(r'\s', '', unicodedata.normalize('NFKC', s or '')); W = lambda m: f'令和{m}年度'
def kuno(u): q = re.search(r'#committee-review-part-(\d+)$', u); return q and q[1]  # 区切りの番号は、リンクから取る（手で書かない。同じ費目でも、年度と、予算か決算かで違う）。無ければ None
def oru66(t): return Markup(re.sub(r'令和\d+年度の?|新しいほうの', r'<span class="or">\g<0></span>', html.escape(t)))  # 注の文。年度の途中で折らない。字は変えない
def ga(r, m, d, k=KEI): return next(v['数'] for v in r['金額'][k]['額'] if (v['年度'], v['段階']) == (f'R{m}', d))
def gyo(*R): assert len({tuple(r['金額']) for r in R}) == 1, [r['事業番号'] for r in R]; return tuple(R[0]['金額'])  # 金額の行の名前。下水道のシートだけは、財源の行が「起債」「その他財源」
def yomu(m):
    """1つの年度のシート。同じ番号が2枚あるときは、紙の下に「(旧)」とあるほうを外す"""
    R = [r for r in json.loads((ROOT / f'data/r{m}/jigyou_sheet_ippan.json').read_text(encoding='utf-8')) if '金額' in r]; kz = [r['事業番号'] for r in R]
    B = {r['事業番号']: r for r in R if not (kz.count(r['事業番号']) > 1 and '旧' in (r.get('ページ下の字') or ''))}; assert len(B) == len(set(kz)); return B
def tsunagi(a, b, m):
    """a：m 年度のシート、b：次の年度のシート（番号は同じ）"""
    if soro(a['事業名']) == soro(b['事業名']): return BAN
    A = [(ga(a, m, '市長査定額', k), ga(b, m, '当初予算', k)) for k in gyo(a, b)]; return GAKU if A[0][0] and all(x == y for x, y in A) else NAI
def yomu68(m):
    """特別会計と企業会計の、1つの年度のシート。{(会計の番号, 事業番号): シート}"""
    R = [r for r in json.loads((ROOT / f'data/r{m}_hoka/jigyou_sheet_hoka.json').read_text(encoding='utf-8')) if '金額' in r]; B = {(r['会計']['番号'], r['事業番号']): r for r in R}; assert len(B) == len(R)
    for r in R:  # 1枚にいくつかの事業が入っているシートの名前は、「、」でつなぐ（いまのページの名前と同じ）。番号や「～」だけの行は、名前ではないので外す
        L = [x['名前'] for x in r.get('1枚に入っている事業') or [] if not re.fullmatch(r'[～\d]*', x['名前'])]
        if L: assert soro(''.join(L)) == re.sub(r'～\d+|\d{5}', '', soro(r['事業名'])).replace('~', ''), (L, r['事業名']); r['事業名'] = '、'.join(L); r['名前の並び'] = L
    return B
def hirou(yomu=yomu):
    """→ ({年度: {番号: シート}}, {(番号, 年度): つなぎ方})。名前がこの年度と同じなら「番号と名前」。違えば、1年ずつさかのぼって、どの間もつながるときだけ"""
    B = {m: yomu(m) for m in NEN3}; T = {}
    for i, ima in B[n].items():
        T[i, n] = 'この年度のシート'
        for m in NEN3[1:]:
            r = B[m].get(i)
            if r is None: T[i, m] = NAI; continue
            if soro(r['事業名']) == soro(ima['事業名']): T[i, m] = BAN; continue
            q = [tsunagi(B[x][i], B[x + 1][i], x) if i in B[x] and i in B[x + 1] else NAI for x in range(m, n)]; T[i, m] = NAI if NAI in q else GAKU
    return B, T
def chigai(B, T, i, m, sen):
    """m 年度の額のうち、2つのシートにあって、同じでないもの → 注の文。片方だけが空のものも書く"""
    o = []; ji = lambda v: f'「{KARA}」' if v is None else sen(v)
    for d, L in (('当初予算', ((m, '市長査定額'), (m + 1, '当初予算'))), ('最終予算', ((m + 1, '最終予算'), (m + 2, '最終予算'))), ('決算', ((m + 1, '決算'), (m + 2, '決算')))):
        if any(y not in B or i not in B[y] or y != n and T[i, y] == NAI for y, _ in L): continue
        (a, da), (b, db) = L; V = [(k, ga(B[a][i], m, da, k), ga(B[b][i], m, db, k)) for k in gyo(B[a][i], B[b][i])]
        if d != '当初予算' and all(x is None for _, x, _ in V): continue  # 1年あとのシートは、欄だけがあって空なのがふつう
        V = [v for v in V if v[1] != v[2]]
        if not V: continue
        kei = V[0][0] == KEI
        o.append(f'{W(m)}の{d}は、{"2つの事業シートで額が" if kei else "財源の行の額が、2つの事業シートで"}違います。' + ''.join(f'{k}：{W(a)}のシートは{ji(x)}、{W(b)}のシートは{ji(y)}。' for k, x, y in V) + ('ここには、新しいほうのシートの額を出しています。' if kei else '箱の額（歳出事業費）は、どちらのシートも同じです。'))
    return o
def kugiri(g, kan):
    """事業シートの款 → 議会の区切り。款の名前で引き、無ければ番号で引く（令和6年度のシートは、公債費の番号と、農務課の4枚の款の名前が、予算書と違う）"""
    for f in (lambda q: soro(kan['名前']) in map(soro, q['款の名前']), lambda q: kan['番号'] in q['款']):
        L = [q for q in g['区切り'] if f(q)]
        if L: assert len(L) == 1, (g['件名'], kan); return L[0]
    raise AssertionError((g['件名'], kan))
def yomikomi(GI, sen, kan_na):
    """GI：この年度の gikai.json、kan_na：この年度の款の番号 → 名前。→ {番号: [年度ごとの流れ]}（新しい年度から）"""
    G = {(g['年度'], g['何']): g for g in json.loads((DATA / 'gikai66.json').read_text(encoding='utf-8'))['議案']}
    G[W(n), '当初予算'] = {**GI, '年度': W(n), '何': '当初予算', '委員会の質疑': True, '区切り': [{**q, '款の名前': [kan_na[k] for k in q['款']]} for q in GI['区切り'] if q['款']]}
    def hako(m, nani, r):
        g = G.get((W(m), nani)); q = kugiri(g, r['款']) if g and g['委員会の質疑'] else None; return g and {**g, 'url': q['url'] if q else g['url'], '問い': q and q['問い'], '区切り': q and q['短い名前']}
    return narabe(*hirou(), hako, lambda m, r: f'data/r{m}/genpon_ichiran.csv', sen)
def yomikomi68(P, sen):
    """P：この年度の特別会計と企業会計の事業。→ {ページの id: [年度ごとの流れ]}"""
    G = {(g['年度'], g['何'], g['会計']): g for g in json.loads((DATA.parent / (DATA.name + '_hoka') / 'gikai68.json').read_text(encoding='utf-8'))['議案']}; KA = {p['生']['会計']['番号']: next(k for _, _, k in G if p['会計']['会計名'].startswith(k)) for p in P}
    def hako(m, nani, r):
        g = G.get((W(m), nani, KA[r['会計']['番号']])); return g and {**g, '問い': g['問いの計'], '区切り': None, '全部': f"（{g['勘定の数']}つの勘定で1つの議案）" if g['勘定の数'] > 1 else '（この会計の全部の数）' if g['委員会の質疑'] else None}
    B, T = hirou(yomu68); I = {p['id']: (p['生']['会計']['番号'], p['生']['事業番号']) for p in P}; B[n] = {i: B[n][i] for i in I.values()}  # 廃止になる学校給食費の会計のシートは、ページが無いので入れない
    N = narabe(B, T, hako, lambda m, r: f'data/r{m}/genpon_ichiran.csv' if m == n else f'data/r{m}_hoka/genpon_ichiran.csv', sen); return {k: N[i] for k, i in I.items()}
def narabe(B, T, hako, kiroku, sen):
    """B・T：hirou の2つ。hako(年度, 何, シート) → 議会の箱の中身。kiroku(年度, シート) → 原本の記録のファイル。→ {番号: [年度ごとの流れ]}"""
    U = {f: {r['ファイル名']: r['URL'] for r in csv.DictReader(open(ROOT / f, encoding='utf-8-sig'))} for f in {kiroku(m, r) for m in NEN3 for r in B[m].values()}}
    hi = lambda d: d and '令和{}年{}月{}日'.format(int(d[:4]) - 2018, int(d[5:7]), int(d[8:]))
    def giin(m, nani, r):
        g = hako(m, nani, r)
        if g is None: return {'名': f'議会（{nani}）', 'まだ': True}
        assert g['問い'] is None or g['議決の日']
        return {'名': f'議会（{nani}）', 'まだ': False, '議案': '予算の議案' if nani == '当初予算' else '決算の認定', '議案番号': g['議案番号'], '結果': g['結果'], '日': hi(g['議決の日']), '日付': g['議決の日'], '問い': g['問い'], '区切り': g['区切り'], '全部': g.get('全部'), 'url': g['url'], '区切りの番号': kuno(g['url'])}
    def moto(m, r, w): return {'年度': W(m), 'p': r['ページ'][0], 'url': U[kiroku(m, r)][r['原本']], '何': w}
    def nen(i, m):
        o = {'n': m, 'W': W(m), 'つなぎ方': T[i, m]}
        if T[i, m] == NAI: return {**o, 'ある': False, '名前': None, '注': [], 'もと': [], '額': dict.fromkeys(('要求額', '財務部査定額', '市長査定額', '最終予算', '決算')), '予算': None, '認定': None, 'あと': None}
        r = B[m][i]; ato = next((y for y in (m + 2, m + 1) if y in B), None); s = ato and B[ato][i]  # この年度の最終予算と決算は、欄のあるシートがまだ無い
        c = chigai(B, T, i, m, sen); na = r['事業名'] if T[i, m] == GAKU else None
        if na: c = [f'{W(m)}の名前：{na}', f'事業番号は同じです。{W(m + 1)}の事業シートに印刷された{W(m)}の当初予算の額は、{W(m)}の市長査定額と同じです。' if soro(na) != soro(B[m + 1][i]['事業名']) else f'{W(m + 1)}の名前も同じです。'] + c
        c += [f'{W(m)}の事業シートでは、市長査定額の欄の見出しも「{t}」と印刷されています。' for t in {soro(v['原本の見出し']) for v in r['金額'][KEI]['額'] if v['段階'] == '市長査定額'} if '市長' not in t]
        return {**o, 'ある': True, '名前': r['事業名'], '名前の並び': r.get('名前の並び'), '注': c, '額': {**{d: ga(r, m, d) for d in ('要求額', '財務部査定額', '市長査定額')}, **{d: ga(s, m, d) if s else None for d in ('最終予算', '決算')}}, 'あと': W(ato) if ato else None,
                '予算': giin(m, '当初予算', r), '認定': giin(m, '決算の認定', r), 'もと': [moto(m, r, '要求と査定')] + ([moto(ato, s, '最終予算と決算')] if s else [])}
    return {i: [nen(i, m) for m in NEN3] for i in B[n]}
def retsu(P, N, kn=lambda p: ('一般会計', p['id'])):
    """配るデータの nagare。1行＝事業×年度。P：この年度の事業（id、名前）。kn(p) → (会計, 事業番号)"""
    o = []
    for p in P:
        for y in N[p['id']]:
            q = {k: y[k] or {} for k in ('予算', '認定')}; mo = {x['何']: x for x in y['もと']}
            o.append({'年度': f"R{y['n']}", **dict(zip(('会計', '事業番号'), kn(p))), '事業名': p['名前'], 'その年度の事業名': y['名前'], 'つなぎ方': y['つなぎ方'], **y['額'], '最終予算と決算のシートの年度': y['あと'] and 'R' + y['あと'][2:-2],
                      **{f'{a}の{c}': q[k].get(v) for a, k in (('当初予算', '予算'), ('決算の認定', '認定')) for c, v in (('議案番号', '議案番号'), ('結果', '結果'), ('議決の日', '日付'), ('区切り', '区切り'), ('問いの数', '問い'), ('リンク', 'url'))},
                      **{f'{a}の{c}': mo.get(a, {}).get(v) for a in ('要求と査定', '最終予算と決算') for c, v in (('原本', 'url'), ('原本のページ', 'p'))}, '注': '　'.join(y['注']) or None})
    return o
