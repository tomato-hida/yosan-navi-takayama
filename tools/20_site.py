"""データから、手元で見るための静的な画面を書き出す。使い方: python tools/20_site.py --nen r8
ふだんは site/ari（事業シートの文章を載せた版）だけを書き出す（tools/site_settei.json）。
公開の書き出し：site_settei.json の「公開」が「はい」のときか、--koukai を付けたときは、site/ari ではなく site/koukai に出す。noindex と「試作」を外し、正しい住所と sitemap.xml を付ける。
--nashi を付けると、市の文章を入れない版を site/nashi に書き出す（ふだんは使わない。照らしの道具は見ない）。はじめに文章を外したデータを作り、ページはそのデータだけから作る。"""
import csv, hashlib, html, json, os, re, shutil, sys, unicodedata
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, StrictUndefined
from markupsafe import Markup
sys.path.insert(0, str(Path(__file__).parent))
from moji import norm
from nagare import zu
from oranai34 import oru, oru39, oru40
from yosan38 import yosan38
from zu10 import tsunagu, zu10, zue
import nendo21
import jisseki67
import nagare66
import shitei19
import kigyou24
import tokubetsu23
from kubaru40 import kubaru40, retsu40
import ai40
from ai15 import SHITSUMON, SHITSU_ERABU, SHITSU_TATE, Ai15
from nendo import C as C7, C_ as C, D as D8, DATA, J, NEN, ROOT, ST, WA, Y0, Y1, Y2, YK, ZM, nm as nn
sys.stdout.reconfigure(encoding='utf-8')
MOTO = Path(__file__).parent / 'site_moto'
i0 = lambda s: int(s) if s not in ('', None) else None
Z = ['国庫支出金', '県支出金', '地方債', 'その他', '一般財源']; GYOU = ['歳出事業費', '国費', '県費', 'その他', '一般財源']
RETSU = [(c, c) for c in (nn(Y2, '最終予算'), nn(Y2, '決算'), C7, YK, ZM, D8)]  # 市のシートの「増減(d)-(c)」は出さない

# ---- 金額と割合の書き方（同じものが site_moto/app.js にもある） ----
def yomu(n):
    """千円の数 → 読める形。1万円未満は円、1万円以上は万円に四捨五入"""
    a = abs(n)
    if a < 10: t = '0円' if a == 0 else f'{a * 1000:,}円'
    else:
        m = (a + 5) // 10; o, w = divmod(m, 10000)
        t = (f'{o:,}億' if o else '') + (f'{w:,}万' if w else '') + '円'
    return ('−' if n < 0 else '') + t
tasu = lambda L: sum(q) if (q := [x for x in L if x is not None]) else None  # 全部が空なら、計も空
sen = lambda n: ('−' if n < 0 else '') + f'{abs(n):,}千円'
def yen(n, plus=False):
    if n is None: return Markup('<span class="kara">－</span>')
    p = '＋' if plus and n > 0 else ''
    return Markup(f'<span class="yen"><b>{p}{yomu(n)}</b> <small>{p}{sen(n)}</small></span>')
def wari(a, b):
    if not b: return '－'
    x = abs(a / b * 100); return '0%' if not a else ('−' if a < 0 else '') + ('0.1%未満' if x < .05 else f'{x:.1f}%')
def oku(n, plus=False):
    """図と文に使う短い形。1億円以上は、億円で小数1つ（.0 は書かない）。それより小さいものは yomu"""
    a = abs(n); p = '−' if n < 0 else '＋' if plus and n > 0 else ''
    if a < 100000: return p + yomu(a)
    t = f'{(a + 5000) // 10000 / 10:,.1f}'; return p + (t[:-2] if t.endswith('.0') else t) + '億円'

def en(n): return Markup(f'<span class="en">{n:,}円</span>')
def yomu_en(n):
    """契約の額（円）→ 読める形。万円に四捨五入"""
    m = (n + 5000) // 10000; o, w = divmod(m, 10000); return (f'{o:,}億' if o else '') + (f'{w:,}万' if w else '') + '円'
KD = ROOT / 'data/keiyaku_gian'
def keiyaku(ari):
    """議会で議決した契約（額の大きい順）と、議決を確かめられていない契約。市の文章を入れない版では、議案書・資料・みらい議会の文を取り除く"""
    L = json.loads((KD / 'keiyaku_gian.json').read_text(encoding='utf-8'))
    for k in L:
        for h in k['議案']:
            if 'ぎかいだより' in h: h['ぎかいだより']['数'] = len(h['ぎかいだより']['問い'])
            if not ari:
                h['変更の理由'] = None
                if h['問い']: h['問い']['見出し'] = []
                if 'ぎかいだより' in h: h['ぎかいだより']['問い'] = []
    return sorted((k for k in L if k['議決した']), key=lambda k: -k['いまの額']), [k for k in L if not k['議決した']]

# ---- データを読む ----
def yomikomi():
    url = {r['ファイル名']: r for r in C('genpon_ichiran.csv')}
    key = lambda m: tuple(m[k]['番号'] or 'n' for k in '款項目')
    def mk(m, zai):
        k = key(m); d = {'k': k, 'slug': '-'.join(k), '款': m['款'], '項': m['項'], '目': m['目'], '名前': m['目']['名前'], 'p': m['ページ'], **{c: m[c]['数'] for c in ['本年度', '前年度', '比較'] + (Z if zai else [])}}
        d['番号の字'] = ' '.join(f"{x}{m[x]['番号']}" if m[x]['番号'] else f'{x}（番号なし）' for x in '款項目')
        d['節'] = [{'番号': s['番号'], '名前': s['区分'], '額': s['金額']['数'], '説明': [{'字': e['字'], '右': None if e['金額'] is not None else e['右の字'], '額': e['金額']} for e in s['説明']]} for s in m['節']]; d['注'] = ST['目の注'].get(d['slug']); return d
    M = [mk(m, True) for m in J('yosansho_saishutsu.json')['目']]; I = [mk(m, False) for m in J('yosansho_sainyuu.json')['目']]
    for L in (M, I): assert len({m['slug'] for m in L}) == len(L)
    bm, bi = {m['k']: m for m in M}, {m['k']: m for m in I}
    for m in M: m.update(充当=[], 事業=[])
    for m in I: m.update(充当=[])
    for r in C('zaigen_juutou.csv'):
        m = bm[tuple(r['歳出の' + x] for x in '款項目')]; n = bi[tuple(r['歳入の' + x] for x in '款項目')]
        e = {'目': m, '歳入': n, '節': r['歳入の節'], '説明': r['説明'], '額': int(r['金額']), 'p': r['ページ']}; m['充当'].append(e); n['充当'].append(e)
    T = {r['事業番号']: r for r in C('jigyou_taiou.csv')}; YS = {r['まとまりの番号']: r for r in C('yosan_shiryou_matomari.csv')}; P = []
    for r in J('jigyou_sheet_ippan.json'):
        k = key(r); chigau = None
        if k not in bm:  # 目の番号が予算書と違う：款・項と目の名前が同じ目に入れる（1つだけ）
            to = [m for m in M if m['k'][:2] == k[:2] and norm(m['名前']) == norm(r['目']['名前'])]; assert len(to) == 1; chigau = r['目']['番号']; k = to[0]['k']
        g = r['金額']; t = T[r['事業番号']]; u = url[r['原本']]['URL']; m = bm[k]
        p = {'id': r['事業番号'], '名前': r['事業名'], '範囲': r['事業番号の範囲'], '目': m, 'シートの目': r['目'], '目の番号が違う': chigau, '担当課': re.sub(r'[\s　]+', ' ', r['担当課']),
             'p': r['ページ'], 'url': u, '原本': r['原本'], 'd': g['歳出事業費'][D8]['数'], 'd0': g['歳出事業費'][D8]['数'] or 0, 'c': g['歳出事業費'][C7]['数'],
             '行': [{'名前': y, '財源': g[y]['財源の名前'], '額': [g[y][c]['数'] for c, _ in RETSU]} for y in GYOU], 'つなぎ方': t['つなぎ方'], 'まとまり': t['まとまりの番号'] or None, '予算資料': None, '文章': None, '生': r,
             '分野': {x: {'番号': bangou(r['総合計画'][x + '分野']['番号']), '名前': (r['総合計画'][x + '分野']['名前'] or '').strip() or None} for x in ('政策', '施策')}}
        if t['予算資料の名前']:
            z = YS[t['まとまりの番号']]; y = {'名前': z['予算資料の名前'], 'p': z['予算資料のページ'], '本年度': i0(z['本年度']), '前年度': i0(z['前年度']), 'わけ': [], '仲間': z['事業番号'].split()}
            y['額が違う'] = (y['本年度'] or 0, y['前年度'] or 0) != (p['d'] or 0, p['c'] or 0); y['名前が違う'] = norm(y['名前']).lstrip('◎') != norm(p['名前']).lstrip('◎'); y['まとめて1つ'] = len(y['仲間']) > 1
            if y['額が違う']:
                x = (y['本年度'] or 0) - (p['d'] or 0); s = [(q['名前'], q['額']) for q in m['節'] if q['番号'] in '1234' and q['額']]
                for n in range(1, 5):
                    for q in combinations(s, n):
                        if x and sum(a for _, a in q) == x and not y['まとめて1つ']: y['わけ'].append(f"違いの {sen(x)} は、予算書のこの目の「{'＋'.join(a for a, _ in q)}」と同じ額です。")
                if y['本年度'] == m['本年度']: y['わけ'].append('予算資料の額は、予算書のこの目の全体の額と同じです。')
            p['予算資料'] = y
        p['文章'] = {'もと': r}; P.append(p); m['事業'].append(p)
    P.sort(key=lambda p: ([int(x) if x != 'n' else 999 for x in p['目']['k']], int(p['id'])))
    for m in M:
        m['事業'].sort(key=lambda p: int(p['id'])); m['事業の計'] = sum(p['d'] or 0 for p in m['事業']); m['事業の前年度計'] = tasu(p['c'] for p in m['事業']); m['載っていない分'] = m['本年度'] - m['事業の計']; m['sid'] = 'm' + m['slug'] if not m['事業'] and m['本年度'] else None; m['渡す'] = m['slug'] in ST['ほかの会計へ渡す目']
    def kans(L, cs):
        o = {}
        for m in L:
            a = o.setdefault(m['k'][0], {'番号': m['k'][0], '名前': m['款']['名前'], '項': {}, **{c: None for c in cs}}); b = a['項'].setdefault(m['k'][1], {'番号': m['項']['番号'], '名前': m['項']['名前'], 'slug': '-'.join(m['k'][:2]), '款': m['款'], '目': [], **{c: None for c in cs}})
            b['目'].append(m)
            for x in (a, b):
                for c in cs:  # 中が全部空なら、足した所も空のまま（0 と分ける）
                    if m[c] is not None: x[c] = (x[c] or 0) + m[c]
        return list(o.values())
    cs = ['本年度', '前年度', '比較', '事業の計']
    KS, KI = kans(M, cs + Z), kans(I, cs[:3])
    assert set(ST['ほかの会計へ渡す目']) <= {m['slug'] for m in M if not m['事業']}
    byn = defaultdict(list)
    for p in P: byn[norm(p['名前'])].append(p)
    SY = [{'No': r['No.'], '区分': r['区分'], '名前': r['事業名'], '概要': r['事業概要'], '額': int(r['充当額']), '課': r['担当課'], '事業': byn[norm(r['事業名'])][0] if len(byn[norm(r['事業名'])]) == 1 else None} for r in C('shukuhakuzei_juutou.csv') if '計' not in r['No.']]
    return dict(M=M, I=I, P=P, KS=KS, KI=KI, SY=SY, YS=list(YS.values()), NA=[m for m in M if m['sid']], BU=bunya(P), NG=nagare(M, I, KS, KI), url=url, G=list(url.values()))

# ---- 市の計画の分野（事業シートの「政策分野」「施策分野」）。番号が同じものを1つに並べ、名前の書き方が違うものは、書かれているとおりに添える ----
def bangou(s): return re.sub(r'[()\s]', '', unicodedata.normalize('NFKC', s or '')) or None
def bunya(P):
    G = {}
    for p in P:
        a, b = p['分野']['政策'], p['分野']['施策']; k = a['番号'] or a['名前'] or ''; G.setdefault(k, {}).setdefault(b['番号'] or b['名前'] or '', []).append(p)
    jun = lambda k: (k == '', not k[:1].isdigit(), '・' in k, [int(x) for x in re.findall(r'\d+', k)], k); o = []
    def na(L, x):
        c = Counter(p['分野'][x]['名前'] for p in L).most_common(); return {'名前': c[0][0], 'ほかの書き方': [f'{n}（{k}事業）' for n, k in c[1:] if n]}
    for i, k in enumerate(sorted(G, key=jun)):
        L = [p for q in G[k].values() for p in q]; slug = 'nashi' if not k else k.replace('・', '-') if k[0].isdigit() else 'k%d' % i
        S = [{'番号': q if q[:1].isdigit() else None, **na(G[k][q], '施策'), '事業': G[k][q], '計': sum(p['d'] or 0 for p in G[k][q]), 'id': f's{j}'} for j, q in enumerate(sorted(G[k], key=jun), 1)]
        o.append({'slug': slug, '番号': k if k[:1].isdigit() else None, **na(L, '政策'), '施策': S, '事業': L, '計': sum(p['d'] or 0 for p in L)})
    for g in o: g['またがる'] = [x for x in o if x is not g and g['番号'] and x['番号'] and '・' in x['番号'] and g['番号'] in x['番号'].split('・')]
    assert sum(len(g['事業']) for g in o) == len(P); return o

# ---- 説明文（setsumei.json）。額は書かない。図でまとめた款は、使い道なら1つずつの説明を並べ、収入なら「収入の款」の説明を使う ----
SET = json.loads((Path(__file__).parent / 'setsumei.json').read_text(encoding='utf-8'))
MATO = {n: a for a, ns in ST['図のまとめ']['収入'] for n in ns if len(ns) > 1}
KEI59 = '契約の会社と税'  # m.html の kumibun の説明
MADA59 = {'予備費', '寄附金', '契約の会社と税'}  # まだ「別の AI で確かめた」と書かない説明の名前（款、お金の種類、KEI59）。下の zumi59 が印の文を選ぶ
def zumi59(*L): return not MADA59 & set(L)
def setsu(kind, na):
    """→ [[見出し（要らなければ空）, 文]]"""
    d = SET[kind]
    if na in d: return [['', d[na]]]
    if kind == '収入': return [['', f'図では「{MATO[na]}」にまとめている収入です。' + SET['収入の款'][na]]]
    return [[n, d[n]] for n in dict(ST['図のまとめ'][kind])[na]]

# ---- お金の流れ。左 → 中は、歳入の款の額のうち財源充当表で充てられている額が特定財源、残りが一般財源。推計は使わない ----
SHU = ['一般財源', '国・県の補助金など', '市債', 'その他の特定財源']  # お金の種類。色も、この順
def nagare(M, I, KS, KI):
    sh = lambda na: 1 if na in ('国庫支出金', '県支出金') else 2 if na == '市債' else 3
    for k in KI:
        ju = sum(e['額'] for m in I if m['k'][0] == k['番号'] for e in m['充当']); k['種'] = [k['本年度'] - ju, 0, 0, 0]; k['種'][sh(k['名前'])] += ju; assert k['種'][0] >= 0, k['名前']
    for k in KS: k['種'] = [k['一般財源'] or 0, (k['国庫支出金'] or 0) + (k['県支出金'] or 0), k['地方債'] or 0, k['その他'] or 0]
    # 「くわしく調べる」の表に出す形。原本の欄が空なら「－」、0 と印刷してあれば「0円」。収入の総括表には、お金の種類の欄が無い
    for k in KI: k['種の欄'] = [v or None for v in k['種']]
    for k in KS: k['種の欄'] = [None if all(k[c] is None for c in q) else v for v, q in zip(k['種'], (['一般財源'], ['国庫支出金', '県支出金'], ['地方債'], ['その他']))]
    def mato(ks, wa, pre):
        o = []
        for na, ns in wa:
            L = [k for k in ks if k['名前'] in ns]; assert len(L) == len(ns), (na, ns); o.append({'id': pre + str(len(o)), '名前': na, '款': L, **{c: sum(k[c] or 0 for k in L) for c in ('本年度', '前年度', '比較')}, '種': [sum(x) for x in zip(*(k['種'] for k in L))]})
        assert sorted(k['番号'] for g in o for k in g['款']) == sorted(k['番号'] for k in ks); return o
    H = mato(KI, ST['図のまとめ']['収入'], 'h'); a = dict(ST['図のまとめ']['使い道']); used = {x for v in a.values() for x in v}
    U = mato(KS, [(k['名前'], [k['名前']]) for k in sorted(KS, key=lambda k: -k['本年度']) if k['名前'] not in used] + list(a.items()), 'm')
    N = [{'id': f's{i}', '名前': n, '本年度': sum(g['種'][i] for g in H)} for i, n in enumerate(SHU)]
    for i, n in enumerate(N): assert n['本年度'] == sum(g['種'][i] for g in U), (n, sum(g['種'][i] for g in U))
    links = [(g['id'], f's{i}', v, i) for g in H for i, v in enumerate(g['種']) if v] + [(f's{i}', g['id'], v, i) for g in U for i, v in enumerate(g['種']) if v]
    T = [[(g['id'], g['名前'], g['本年度']) for g in L] for L in (H, N, U)]
    return {'左': H, '中': N, '右': U, '帯': links, '広': zu(T, links, 680, 620, 152, 176, 14, (10, 9, 13)), '狭': zu(T, links, 343, 740, 84, 90, 12, (6, 6, 7), 10, 10, 0)}

# ---- 文章 ----
def bunshou(r):
    """事業シートの文章 → [(見出し, 字)]（検索用にも、ページにも使う）"""
    o = []; add = lambda h, t: o.append((h, t)) if t else None
    add('目的', r['目的']); add('概要', r['概要']); s = r['総合計画']
    add('総合計画', '\n'.join(f"{k}：{' '.join(x for x in (v['番号'], v['名前']) if x)}" for k, v in s.items() if v['名前'])); add('根拠計画', r['根拠計画']); add('市長公約', r['市長公約'])
    for h in r['実績評価(Check)']:
        y = h['年度']; add(y + 'の事業実績', h['事業実績']); add(y + 'の評価等', h['評価等']); add(y + 'の次年度以降の考え方', h['次年度以降の考え方'])
        add(y + 'のチェック欄', '\n'.join(c['字'] for c in h['チェック欄'] if c['印'] not in ('□', None) and c['字']))
    add('担当課の予算要求ポイント', r['担当課の予算要求ポイント']); add('財務部査定の考え方', r['財務部査定の考え方']); add('市長査定の考え方', r['市長査定の考え方']); return o
def kohyou(k):
    o = []
    for d in k['段']:
        kin = [(a, v['字']) for a, v in d.items() if isinstance(v, dict) and v.get('字') and not a.startswith('対前年度増減額')]  # 個票の増減の欄も出さない
        o.append({'見出し': d['見出し'], '額': kin, '経費': d.get('主な経費'), '考え方': d.get('次年度以降の考え方'), 'チェック': [c['字'] for c in d.get('チェック欄', []) if c['印'] not in ('□', None) and c['字']], '本文': d['本文']})
    return {'枝番': k['枝番'], '内容': k['内容'], '目的': k['目的'], '概要': k['概要'], '区分': [c['字'] for c in k['区分'] if c['印'] not in ('□', None) and c['字']], '段': o, 'p': k['ページ']}
def bun(r):
    return {'文': bunshou(r), '内容': [{**x, '額': [x[c]['数'] if x[c]['数'] is not None else x[c]['字'] for c in (nn(Y2, '最終予算'), nn(Y2, '決算'), C7, nn(Y0, '査定額'))]} for x in r['主な事業内容']], '見出し': r['主な事業内容の見出し'], '指標': r['指標'], '個票': [kohyou(k) for k in r['主要事業個票']]}
def sagasu(p):
    """検索の欄：[欄の名前, 字]。文章の欄は、市の文章を入れる版だけ"""
    y = p['予算資料']; o = [['事業名', p['名前']], ['目の名前', p['目']['名前']], ['担当課', p['担当課']]]
    if y and y['名前が違う']: o.append(['予算資料での名前', y['名前']])
    q = '、'.join(g['財源'] for g in p['行'] if g['財源'])
    if q: o.append(['財源の名前', q])
    q = ' '.join(filter(None, (p['分野'][x]['名前'] for x in ('政策', '施策'))))
    if q: o.append(['市の計画の分野', q])
    b = p['文章']
    if b:
        for h, t in b['文']:
            if h == '総合計画': t = '\n'.join(l for l in t.split('\n') if not l.startswith(('政策分野', '施策分野')))  # 分野は、上の欄でさがす
            if t: o.append([h, t])
        t = '\n'.join(' '.join(v for v in (x['内容'], x['説明']) if v) for x in b['内容']);  o += [['主な事業内容', t]] if t else []
        t = '\n'.join(x['名前'] for x in b['指標'] if x['名前']); o += [['指標', t]] if t else []
        t = '\n'.join('\n'.join(filter(None, [k['内容'], k['目的'], k['概要'], *[v for d in k['段'] for v in (d['経費'], d['考え方'], *d['本文'])]])) for k in b['個票']); o += [['主要事業個票', t]] if t else []
    return o

# ---- 配るデータ ----
ZOU30 = '増減（市のシートに印刷された数）'  # 増減は画面には出さず、配るデータにだけ、市の印刷の数のまま残す
def kubaru(W, ari):
    j = [{'年度': Y0, '事業番号': p['id'], '事業名': p['名前'], **{f'{x}{s}': p['目'][x][t] for x in '款項目' for s, t in (('', '番号'), ('の名前', '名前'))}, '担当課': p['担当課'],
          **{f'{x}分野{s}': p['生']['総合計画'][x + '分野'][t] for x in ('政策', '施策') for s, t in (('の番号', '番号'), ('', '名前'))}, 'つなぎ方': p['つなぎ方'], 'まとまりの番号': p['まとまり'], '原本': p['url'], '原本のページ': p['p'][0]} for p in W['P']]
    h = lambda m: {'年度': Y0, **{f'{x}{s}': m[x][t] for x in '款項目' for s, t in (('', '番号'), ('の名前', '名前'))}}
    F = {'jigyou': (f"事業シートの{len(W['P'])}事業。1行＝1事業。額は jigyou_kingaku にある", j),
         'jigyou_kingaku': (f'事業シートの金額。1行＝事業×行×額の年度×段階。額の段階が「{ZOU30}」のものは、市のシートの増減の欄の数', [{'載っていたシートの年度': Y0, '事業番号': p['id'], '行': y, '財源の名前': g['財源の名前'], '額の年度': v['年度'], '額の段階': ZOU30 if v['段階'] == '増減' else v['段階'], '原本の見出し': v['原本の見出し'], '額': v['数']} for p in W['P'] for y, g in p['生']['金額'].items() for v in g.values() if isinstance(v, dict)]),
         'shiryou': ('予算資料の事業の額。1行＝1つのまとまり（いくつかの事業で1つのものも、1回だけ）', [{'年度': Y0, **{k: i0(v) if k in ('本年度', '前年度', '予算資料のページ', '事業の数') else v for k, v in r.items()}} for r in W['YS']]),
         'moku': ('予算書の歳出。1行＝1目', [{**h(m), **{c: m[c] for c in ['本年度', '前年度', '比較', *Z]}, '事業シートの市長査定額の計': m['事業の計'], '事業の数': len(m['事業']), '予算書のページ': m['p'][0]} for m in W['M']]),
         'setsu': ('予算書の歳出の節。1行＝目×節', [{**h(m), '節': s['番号'], '節の名前': s['名前'], '本年度': s['額']} for m in W['M'] for s in m['節']]),
         'sainyuu': ('予算書の歳入。1行＝1目', [{**h(m), **{c: m[c] for c in ['本年度', '前年度', '比較']}, '財源充当表で充てられた額の計': sum(e['額'] for e in m['充当']), '予算書のページ': m['p'][0]} for m in W['I']]),
         'juutou': ('財源充当表。1行＝歳出の目×充てた歳入1つ', [{'年度': Y0, **{f'歳出の{x}': e['目'][x]['番号'] for x in '款項目'}, '歳出の目の名前': e['目']['名前'], **{f'歳入の{x}': e['歳入'][x]['番号'] for x in '款項目'}, '歳入の節': e['節'], '歳入の款の名前': e['歳入']['款']['名前'], '歳入の目の名前': e['歳入']['名前'], '充当表の説明': e['説明'], '充当額': e['額'], '充当表のページ': e['p']} for m in W['M'] for e in m['充当']]),
         'shukuhakuzei': ('市の宿泊税の表。1行＝1つの充当先', [{'年度': Y0, '番号': s['No'], '区分': s['区分'], '事業名': s['名前'], '充当額': s['額'], '担当課': s['課']} for s in W['SY']])}
    F['keiyaku'] = ('議会で議決した大きな契約。1行＝1つの議案。額は円', [r for r in csv.DictReader(open(KD / 'keiyaku_gian.csv', encoding='utf-8-sig')) if r['結果']])
    if ari: F['setsumei'] = ('予算書の「説明」の行。1行＝説明の1行', [{**h(m), '節': s['番号'], '節の名前': s['名前'], '説明': e['字'], '右の字': e['右'], '額': e['額']} for m in W['M'] for s in m['節'] for e in s['説明']])
    if ari: F['bunshou'] = ('事業シートの文章。1行＝事業×欄', [{'年度': Y0, '事業番号': p['id'], '欄': h, '字': t} for p in W['P'] for h, t in sagasu(p) if h not in ('事業名', '目の名前', '担当課', '財源の名前', '予算資料での名前', '市の計画の分野')])
    return F

def dokokara(o, man, gk):
    """「どこから来た？」の場面のデータ。setsumei/<年度>/dokokara.json から。建物の中と同じ形にそろえる。硬貨は町と同じ1枚100円分。帯の a は [名前, 円, 額, 行き先, 一般か]"""
    T0 = o['総額（千円）']; en_ = lambda x: f'{man(x):,}' if man(x) else '1円未満'; MA = o['一般財源']; f = lambda b: ''.join(x['文'] for x in b)
    def e_(e):
        v = e['額（千円）']; I = e['何に使われる']; a = [[x['名前'], en_(x['額（千円）']), x['額（千円）'], f"#{x['番地']}" if x['番地'] else f"kan/{x['款の番号']}.html", 0] for x in I[:3]]
        n = sum(x['額（千円）'] for x in I) - sum(x[2] for x in a); a += [['ほか', en_(n), n, None, 0]] if n else []; p = e['使い道が決まっていない（千円）']; a += [[e['決まっていない分の字'] or '市の一般のお金', en_(p), p, '#dokokara/ippan', 1]] if p else []
        M = [m for m in e['目'] if m['額（千円）']]; K = list(dict.fromkeys(m['番号'].split('-')[0] for m in M)); u = [[m['目'], f"zaigen/{m['番号']}.html"] for m in M] if len(M) < 3 else [[next(m['款'] for m in M if m['番号'].split('-')[0] == k), f'zaigen/index.html#k{k}'] for k in K]
        if len(u) > 3: u = [['', f'zaigen/index.html#k{K[0]}']]
        return {'k': e['絵'], 'i': e['番地'], 'n': e['名前'], 'y': man(v), 'r': yomu(v), 's': f(e['文']), 'm': int(v * 100 / T0 + .5), 'a': a, 'w': e['だれが払う']['文'], 't': f(e['足す']), 'u': u}
    g = [{'n': x['名前'], 'y': man(x['額（千円）']), 'v': x['額（千円）'], 'e': [e_(e) for e in x['絵']]} for x in o['看板']]; A = sorted(((e['使い道が決まっていない（千円）'], e) for x in o['看板'] for e in x['絵'] if e['使い道が決まっていない（千円）']), key=lambda x: -x[0]); n = sum(v for v, _ in A[3:])
    return {'id': 'dokokara', 'doko': 1, 'n': '高山市に入るお金', 'hd': '高山市のお金は、どこから来た？', 'hp': '1万円にすると', 'y': man(T0), 'r': yomu(T0), 's': f'高山市の{WA}の一般会計に入るお金を、1万円に置きかえました。', 'ji': 'yuki', 'u': 100, 'narabi': [[[0, 0, 6]], [[0, 6, 8], [1, 0, 5]], [[2, 0, 6], [3, 0, 1]]], 'g': g, 'gk': [gk['問い'], gk['短い名前'], gk['url']],
            'ippan': {'n': MA['名前'], 'y': man(MA['額（千円）']), 'r': yomu(MA['額（千円）']), 's': MA['文'], 't': f(MA['足す']), 'a': [[e['名前'], en_(v), v, f"#dokokara/{e['番地']}", 0] for v, e in A[:3]] + [['ほか', en_(n), n, None, 0]]}}
def machi(o, W, man, SAKI, GK):
    """町の絵のデータ。setsumei/<年度>/machi.json から、画面で使う分だけを短い名前で取り出す（根拠と原本の字は入れない）"""
    MS = {m['slug'] for m in W['M']}; KU = {k['番号']: k for k in W['KS']}; NO = {'議会費': '議会', '予備費': '予備費', '災害復旧費': '災害の復旧'}
    pct = lambda v, d: '1％未満' if v / d < .01 else '99％以上' if .99 < v / d < 1 else f'{int(v / d * 100 + .5)}％'
    def kyo(L):  # 契約の名前で共通する頭（かっこの終わりまで）。画面では2つ以上あるときだけ省く
        c = os.path.commonprefix([k['名前'] for k in L]) if len(L) > 1 else ''; return c[:c.rfind('）') + 1]
    SONO = lambda e: [p['財源の名前'] for x in e['事業'] for p in [PG[x['番号']]] if p[D8]['数']]; PG = {p['id']: p['生']['金額']['その他'] for p in W['P']}
    def hoka(e, a, zero):
        """「そのほか」の、4つめの「ほか」の中身。[名前の HTML, 行き先, 1万円のうちの円] の並び（額の大きい順。額が0円か書かれていない事業は、いちばん下）。残りの事業が無ければ、出さない"""
        N = e['入っている事業'][3:]; kyu = e['給料など（千円）']
        if not N: return {}
        assert len(a) == 4 and sum(x['額（千円）'] for x in N) + kyu == a[3][2], e; L = [[x['額（千円）'], [oru(x['名前']), f"jigyou/{x['番号']}.html", en1(x['額（千円）'])]] for x in N] + ([[kyu, ['職員の給料など', None, en1(kyu)]]] if kyu else [])
        ireta.update(p['id'] for p in zero); return {'hoka': [len(N) + len(zero), [x for _, x in sorted(L, key=lambda x: -x[0])] + [[oru(p['名前']), f"jigyou/{p['id']}.html", '書かれていません' if p['d'] is None else '0円'] for p in sorted(zero, key=lambda p: p['d'] is None)]]}
    ireta = set(); en1 = lambda x: f'{man(x):,}円' if man(x) else '1円未満'
    def e_(e, u, zero):
        v = e['額（千円）']; d = {'k': e['絵'], 'i': e['id'], 'n': e['名前'], 'y': man(v), 'r': yomu(v), 's': ''.join(b['文'] for b in e['文']), 'm': int(v * 10000 / o['総額（千円）'] / u + .5)}; en_ = lambda x: f'{man(x):,}' if man(x) else '1円未満'; d['a'] = [[x['名前'], en_(x['額（千円）']), x['額（千円）']] for x in e['何に使う']]
        if '入っている事業' in e: return {**d, 'naka': [f"jigyou/{x['番号']}.html" for x in e['入っている事業'][:3]], **hoka(e, d['a'], zero)}
        if e.get('職員'): return {**d, 'w': e['だれに払う']['文'], 'u': [[e['名前'], SAKI[id(e)]]], 'd': []}
        if e['預けて戻る（千円）']: d['b'] = min(d['m'] - 1, int(e['預けて戻る（千円）'] * 10000 / o['総額（千円）'] / u + .5))
        assert set(e['目']) <= MS; q = e['市が減らせる']
        return {**d, 'w': e['だれに払う']['文'], 'z': [[x['名前'], pct(x['額（千円）'], v), x['額（千円）'], (lambda s: f'#dokokara/{s}' if s else None)(tsunagu(x['名前'], SONO(e) if x['財源'] == ['その他'] else ()))] for x in e['どこから']], 'q': q and [q['組'], ''.join(b['文'] for b in q['文'])],
                'u': [[x['名前'], f"jigyou/{x['番号']}.html"] for x in e['事業']] + ([[e['名前'], SAKI[id(e)]]] if e['目'] else []), 'd': [[k['名前'][len(kyo(e['契約'])):], f"keiyaku/{k['id']}.html"] for k in e['契約']], **({'v': v23} if (v23 := [[W['T23'][m]['名前'], f"kaikei/{W['T23'][m]['slug']}.html"] for m in e['目'] if m in W['T23']]) else {})}
    def t_(t):
        g = [{'n': g['名前'], 'y': man(g['額（千円）']), 'v': g['額（千円）'], 'e': [e_(e, t['硬貨1枚'], [p for p in W['P'] if not p['d'] and p['目']['款']['名前'] == t['款'] and p['目']['項']['名前'] in {h['名前'] for h in g['項']}]) for e in g['絵']]} for g in t['看板']]; N = [[[int(i), *(map(int, r.split('-')) if r else (0, len(g[int(i)]['e'])))] for i, _, r in (x.partition(':') for x in R.split(','))] for R in t['並べ方'].split('|')]
        assert sorted((i, j) for R in N for i, a, b in R for j in range(a, b)) == [(i, j) for i, x in enumerate(g) for j in range(len(x['e']))], t['名前']; v = t['額（千円）']
        return {'id': t['番地'], 'kan': next(n for n, k in KU.items() if k['名前'] == t['款']), 'k': t['絵'], 'n': t['名前'], 't': t['款'], 'y': man(v), 'r': yomu(v), 'm': int(v * 10000 / o['総額（千円）'] / 100 + .5), 's': t['文'], 'u': t['硬貨1枚'], 'ji': t['足もと'], 'narabi': N, 'g': g, 'bk': any('b' in e for x in g for e in x['e']), 'gk': [GK[t['款']]['問い'], GK[t['款']]['短い名前'], GK[t['款']]['url']], **({'zan': o['市債の残り']['文']} if t['款'] == '公債費' else {})}
    TA = [t_(t) for t in sorted(o['建物'], key=lambda t: -t['額（千円）'])]; nai = [p['id'] for p in W['P'] if not p['d'] and p['id'] not in ireta]
    if nai: print('額が0円か書かれていない事業で、「そのほか」の一覧に入れられないもの', nai)
    return {'建物': TA, 'ない': [[NO[x['款']], man(x['額（千円）']), yomu(x['額（千円）']), next(n for n, k in KU.items() if k['名前'] == x['款'])] for x in sorted(o['絵にない款'], key=lambda x: -x['額（千円）'])]}

def ICON62(mt):
    """タブのマークの3行。mt：moto への道。3つのファイルは、moto のとなり（サイトの直下）にある"""
    return Markup('<link rel="icon" href="{0}favicon.ico" sizes="16x16 32x32 48x48">\n<link rel="icon" href="{0}favicon.svg" type="image/svg+xml">\n<link rel="apple-touch-icon" href="{0}apple-touch-icon.png">'.format(mt.removesuffix('moto/')))
def ogp51(top, ko, L, na, nashi, sheet):
    """リンクを貼ったときの箱。公開の形の全部のページの head に、説明と絵の行を足す。題は title、住所は canonical をそのまま使う。na：事業のページ → 事業の名前。nashi：お金の通り道の図が無い（額の欄が空か、0円の）事業のページ。sheet：予算書から出した数も字も無い、別の財布の事業のページ"""
    kihon = f'高山市の{WA}の当初予算を、1万円の町の絵からたどれるサイトです。個人が作った非公式のものです。'; ME = 'apple-touch-icon.png">\n'
    for x in L:
        s = (top / x).read_text(encoding='utf-8'); [t] = re.findall('<title>(.+?)</title>', s); [u] = re.findall('<link rel="canonical" href="(.+?)">', s); assert s.count(ME) == 1, x
        d = html.escape(f'{na[x]}（{WA} 高山市）' + ('。市の事業シートに書かれている、事業の目的や内容を見られます。' if x in nashi else 'の予算。どこから来たお金で、何に使うかを、' + ('市の資料' if x in sheet else '市の事業シートと予算書') + 'から見られます。') if x in na else kihon); t = html.escape(html.unescape(t))
        T = [('name="description"', d), ('property="og:type"', 'website'), ('property="og:site_name"', '予算ナビ＠高山市'), ('property="og:locale"', 'ja_JP'), ('property="og:title"', t), ('property="og:description"', d), ('property="og:url"', u), ('property="og:image"', ko + 'ogp.png'), ('property="og:image:width"', '1200'), ('property="og:image:height"', '630'), ('property="og:image:alt"', '町の絵。雪の山のふもとに、市役所や学校などの建物と、硬貨の山がならぶ。字は「予算ナビ＠高山市」「高山市の予算を、1万円の町の絵からたどる」「個人が作った非公式のサイトです」。'), ('name="twitter:card"', 'summary_large_image')]
        (top / x).write_text(s.replace(ME, ME + ''.join(f'<meta {k} content="{v}">\n' for k, v in T)), encoding='utf-8')
def kakidasu(ari, ko=''):
    """ko：公開の書き出しのときの住所（/ で終わる）。ふだんは空"""
    W = yomikomi()
    for p in W['P']: p['文章'] = bun(p['文章']['もと']) if ari else None
    if not ari:
        for s in W['SY']: s['概要'] = None
        for m in W['M']:
            for s in m['節']: s['説明'] = []
    top = ROOT / 'site' / ('koukai' if ko else 'ari' if ari else 'nashi'); out = top / NEN
    for d in (out, top / 'moto'):
        if d.exists(): shutil.rmtree(d)
    for d in ('kan', 'kou', 'moku', 'okane', 'jigyou', 'kaikei', 'tokubetsu', 'kigyou', 'zaigen', 'bunya', 'keiyaku', 'data', 'moto'): (out / d).mkdir(parents=True)
    env = Environment(loader=FileSystemLoader(MOTO), autoescape=True, undefined=StrictUndefined, trim_blocks=True, lstrip_blocks=True)
    U = lambda f: W['url'][ST['ファイル'][f]]['URL']
    env.globals.update(ICON62=ICON62, tasu=tasu, yen=yen, yomu=yomu, sen=sen, wari=wari, oku=oku, ari=ari, Z=Z, SHU=SHU, setsu_=setsu, zumi59=zumi59, TASU60=SET['税の説明に足す1文'], KEI59=KEI59, NA59=[n for k in ('使い道', '収入', 'お金の種類') for n in SET[k]], NA59K=list(SET['収入の款']), RETSU=[b for _, b in RETSU], total=sum(k['本年度'] for k in W['KS']), total7=sum(k['前年度'] for k in W['KS']), SHEET=sum(p['d'] or 0 for p in W['P']), YS=U('予算書'), JT=U('財源充当表'), SR=U('予算資料'), SK=U('宿泊税'), W=W, sumj=lambda L: sum(e['額'] for e in L), bslug={p['id']: g['slug'] for g in W['BU'] for p in g['事業']}, Y0=Y0, Y1=Y1, Y2=Y2, D8=D8, C7=C7, WA=WA, NEN=NEN, ST=ST, abs=abs)
    def hou_(o):  # 説明文1つ分の、使った法律の条（同じ条は1回）
        L = [o] if isinstance(o, dict) and o.get('資料') == '法令' else [y for v in (o.values() if isinstance(o, dict) else o if isinstance(o, list) else []) for y in hou_(v)]
        return list(dict.fromkeys((k['法令'], k['条'], k['url']) if isinstance(k, dict) else k for k in L))
    env.globals.update(hou_=hou_); env.filters['oru'] = oru; env.filters['oru39'] = oru39; env.filters['oru40'] = oru40; env.filters['oru66'] = nagare66.oru66; env.globals.update(TOI47=SS['お問い合わせ'], TOIN47=ai40.TOIN, SRC49=SS['ソースコード'], SRCN49=ai40.SRCN, SHIN63=ai40.SHIN, KUNI61=ai40.KUNI, KUNIATO61=ai40.KUNIATO, KO=ko, SHI='' if ko else '（試作）', SHI2='' if ko else '試作です。')
    KEI, MADA = keiyaku(ari); KJ = defaultdict(list); env.globals.update(HR=json.loads((ROOT / 'data/hourei/hourei.json').read_text(encoding='utf-8')), EG='https://laws.e-gov.go.jp/', hi4=lambda d: '{}年{}月{}日'.format(*map(int, d.split('-'))))  # 法令と条例
    for k in KEI:
        for j in k['事業']:
            if j['確かさ'] == '確か': KJ[j['事業番号']].append(k)
    # これは何のお金か（setsumei/<年度>/）。根拠の資料に、原本の場所を付ける
    SD = ROOT / 'setsumei' / NEN; SE = {f.stem: json.loads(f.read_text(encoding='utf-8')) for f in sorted(SD.glob('[0-9]*.json'))}; IR = json.loads((SD / 'iryou.json').read_text(encoding='utf-8')); GP = {p['id']: p['url'] for p in W['P']}
    def moto(o, i=None):
        if isinstance(o, dict):
            if '資料' in o and '字' in o:
                f = o.get('ファイル'); s = o['資料']; o['url'] = (o['もとのファイル'] if 'ページ' in o else None) if 'もとのファイル' in o else W['url'][f]['URL'] if f else o['url'] if s == '法令' else GP[o.get('番号', i)] if '事業シート' in s else U('予算書') if '予算書' in s else U(s) if s in ('財源充当表', '予算資料') else None
            else: [moto(v, i) for v in o.values()]
        elif isinstance(o, list): [moto(v, i) for v in o]
    [moto(s, i) for i, s in SE.items()]; moto(IR)
    NANI = {k['番号']: sorted((p for p in W['P'] if p['id'] in SE and p['目']['k'][0] == k['番号']), key=lambda p: -p['d']) for k in W['KS']}; T0 = sum(k['本年度'] for k in W['KS'])
    kan1 = lambda v: int(v * 10000 / T0 + .5); KK = [p for k in W['KS'] for h in k['項'].values() if h['名前'] == '観光費' for p in [h]]
    env.globals.update(SE=SE, IR=IR, IRMX=max(e['額（千円）'] for g in IR['組'] for e in g['中身']), NANI=NANI, man1=kan1, KANKOU={**KK[0], '款番号': next(k['番号'] for k in W['KS'] for h in k['項'].values() if h['名前'] == '観光費')}); env.filters['man1f'] = kan1
    # 絵（スクリプトなしで出す）と、事業ごとの「お金の通り道」の図
    EJ = json.loads((MOTO / 'e.json').read_text(encoding='utf-8')); assert EJ['moto'] == hashlib.sha256((MOTO / 'machi_e.js').read_text(encoding='utf-8').encode()).hexdigest(), '絵を直したら tools/62_e.py を流す'
    box = lambda k: ' '.join(map(str, EJ['e'][k][1])); ec = lambda k, c='': Markup(f'<svg class="ec {c}" viewBox="{box(k)}" aria-hidden="true">{EJ["e"][k][0]}</svg>'); esym = lambda k: Markup(f'<symbol id="e-{k}" viewBox="{box(k)}">{EJ["e"][k][0]}</symbol>')
    MO = json.loads((SD / 'machi.json').read_text(encoding='utf-8')); KAN_E = {t['款']: {'絵': t['絵'], '名前': t['名前'], '番地': t['番地'], '文': t['文']} for t in MO['建物']} | {k: {'絵': a, '名前': n, '番地': None, '文': ''} for k, a, n in (('議会費', 'gikai', '議会'), ('予備費', 'yobi', '予備費'), ('災害復旧費', 'fukkyu', '災害の復旧'))}
    KOU_G = {(t['款'], h['名前']): [i, g['名前']] for t in MO['建物'] for i, g in enumerate(t['看板']) for h in g['項']}; EB = {x['番号']: e for t in MO['建物'] for g in t['看板'] for e in g['絵'] for x in e['事業']}
    for p in W['P']:
        a, b = p['目']['款']['名前'], p['目']['項']['名前']; e = EB.get(p['id']); hi = e and len(e['事業']) == 1
        p.update(絵=e['絵'] if e else KAN_E[a]['絵'], 町=KAN_E[a], 看板=KOU_G.get((a, b)), 題=SE[p['id']]['題'] if p['id'] in SE else p['名前'], 町の絵=e, 図=zu10(p, e if hi else None, ari, [[x['内容'], x[nn(Y0, '査定額')]['数']] for x in p['生']['主な事業内容']], kan1, yomu, yosan38(p['id'], p['生'], p['d'])))
    for t in MO['建物']:  # 絵の番地（#omise/sukii）。同じ名前が建物の中に2つあるときは、看板の番号を付ける
        ks = [('kyuryo' if e.get('職員') else e['絵'], i, e) for i, g in enumerate(t['看板']) for e in g['絵']]
        for k, i, e in ks: e['id'] = k if sum(x[0] == k for x in ks) == 1 else f'{k}{i + 1}'
        assert len({e['id'] for *_, e in ks}) == len(ks)
    # 下の帯の「← 建物」の行き先。その事業の絵。「そのほか」の一覧の事業は「そのほか」の絵、どの絵にも無ければ看板の所
    ENO = {x['番号']: f"{t['番地']}/{e['id']}" for t in MO['建物'] for g in t['看板'] for e in g['絵'] for x in [*(e.get('入っている事業') or []), *(e.get('事業') or [])]}
    SONO41 = {(t['番地'], i): e['id'] for t in MO['建物'] for i, g in enumerate(t['看板']) for e in g['絵'] if len(e.get('入っている事業') or []) > 3}
    for p in W['P']:
        b = p['町']['番地']; i = p['看板'] and p['看板'][0]; p['絵の所'] = b and (ENO.get(p['id']) or (f'{b}/{SONO41[b, i]}' if (b, i) in SONO41 else f'{b}-{i}')); assert not b or p['絵の所'].startswith(b), p['id']
    n0 = lambda v: v or 0; ZMOKU, ZOKANE, SAKI = zue(MO, [{'slug': m['slug'], '款': m['款']['名前'], '項': m['項']['名前'], '名前': m['名前'], '番号の字': m['番号の字'], '事業の計': n0(m['事業の計']), '載っていない分': m['載っていない分'], **{c: n0(m[c]) for c in ('本年度', *Z)}} for m in W['M']], [{'款': p['目']['款']['名前'], '項': p['目']['項']['名前'], **{q['名前']: n0(q['額'][5]) for q in p['行']}} for p in W['P']], kan1)
    for n, z in ZOKANE.items(): z['絵の所'] = n.replace('-', '/', 1)
    KYU = {(z['款'], k): n for n, z in ZOKANE.items() if z['種類'] == '職員' for k in z['項']}; env.globals.update(KYU=KYU)
    # 議会（みらい議会＠高山市）の区切り。数と行き先だけ。70_gikai.py が書き出したもの
    GI = json.loads((DATA / 'gikai.json').read_text(encoding='utf-8')); hi = lambda d: '{}月{}日'.format(*map(int, d.split('-')[1:])); env.globals.update(GI=GI, GK={k['名前']: next(g for g in GI['区切り'] if k['番号'] in g['款']) for k in W['KS']}, hi=hi, kuno=nagare66.kuno, hi70=lambda d: f"令和{int(d[:4]) - 2018}年{hi(d)}")
    # 指定管理者。74_shitei_deta.py が書き出したもの
    SK = {i: shitei19.bun(d, yomu) for i, d in json.loads((DATA / 'shitei_kanri.json').read_text(encoding='utf-8'))['事業'].items()}; env.globals.update(SK19=SK, LINK19=shitei19.LINK)
    for p in W['P']:
        if p['id'] in SK and p['図']['だれ']: p['図']['だれ'] = shitei19.kesu(p['図']['だれ'])  # 下に団体の名前が出るので、同じ団体を言う短い行は消す
    # 年度ごとの額。番号が書いてある所は、この年度にページのある事業ならリンクにする（字は変えない）
    N21 = nendo21.yomikomi(W['P']); I21 = {p['id'] for p in W['P']}; env.globals.update(N21=N21, kugiri21=lambda t: [(a, a in I21) for a in re.split(r'(?<!\d)(\d{5})(?!\d)', t) if a])
    # 「どう決まった？」の、年度ごとの流れ（要求から決算の認定まで）。前の年度の議案は、122_gikai66.py が書き出したもの
    N66 = nagare66.yomikomi(GI, sen, {k['番号']: k['名前'] for k in W['KS']}); env.globals.update(N66=N66, NEN66=[(m, nagare66.W(m)) for m in nagare66.NEN3])
    # 市が書いた、2つ前の年度の実績と評価の字（その年度の並びの下の、たたみ）。市の文章を入れる版だけ
    J67 = jisseki67.yomikomi(W['P']) if ari else dict.fromkeys(p['id'] for p in W['P']); env.globals.update(J67=J67, NUKU67=jisseki67.NUKU, KOTOWARI67=jisseki67.KOTOWARI, ERABU67=jisseki67.ERABU)
    # 「自分の AI に聞く」でコピーする文。数字と字は、ページと同じデータから作る
    G1 = env.globals; hi_ = sorted({r['取った日時'][:10] for r in W['url'].values()}); assert len(hi_) == 1; bm_ = {m['slug']: m for m in W['M']}
    env.globals.update(SHITSU=SHITSUMON, SHITSU_TATE=SHITSU_TATE, SHITSU_ERABU=SHITSU_ERABU, MZ=lambda z: [bm_[m['slug']] for m in z['目']], AI=Ai15(SK=SK, yomu=yomu, man=kan1, total=G1['total'], WA=WA, Y0=Y0, Y2=Y2, C7=C7, GI=GI, GK=G1['GK'], SE=SE, YS=G1['YS'], JT=G1['JT'], SR=G1['SR'], hi4=G1['hi4'], toru=G1['hi4'](hi_[0])))
    env.globals.update(ec=ec, esym=esym, KAN_E=KAN_E, YK=YK, ZM=ZM)
    env.globals.update(en=en, yomu_en=yomu_en, KEI=KEI, KEI_MADA=MADA, KJ=KJ)
    # 特別会計（別の財布）。一般会計の額には足さない
    T23 = tokubetsu23.yomikomi(W, oku, sagasu, bun, bangou, GYOU, RETSU, ari); K24 = kigyou24.yomikomi(W, sagasu, bun, bangou, RETSU, ari); T23['渡す目'] = {**T23['渡す目'], **K24['渡す目']}; W['T23'] = T23['渡す目']; env.filters['hi4'] = G1['hi4']; env.globals.update(T23=T23, BETSU='保険料や使用料、国・県のお金などで回している、別の財布です。市の財布からも、お金を渡しています。', BETSUJ='市の財布（一般会計）とは別の財布のお金です。', K24=K24, BETSUK='水道料金や下水道の使用料などで回している、別の財布です。市の財布からも、お金を渡しています。', WAMAE=f'令和{int(NEN[1:]) - 1}年度', HOKA26='この1万円は、この財布だけのものです。町の絵（市の財布）の1万円とは別です。', SAIFU26={'t': '保険などの別の財布', 'k': '水道と下水道の財布'}, watasu23=lambda L: [T23['渡す目'][m['slug']] for m in L if m['slug'] in T23['渡す目']], SAIFU=[('', '市の財布', '一般会計', 'index.html'), ('tokubetsu', '保険などの別の財布', '特別会計', '#tokubetsu'), ('kigyou', '水道と下水道の財布', '企業会計', '#kigyou')])
    # 特別会計と企業会計の事業の、年度ごとの流れと、市が書いた実績と評価。議案は、128_gikai68.py が書き出したもの
    P68 = T23['事業'] + K24['事業']; N68 = nagare66.yomikomi68(P68, sen); J68 = jisseki67.yomikomi(P68) if ari else dict.fromkeys(p['id'] for p in P68); env.globals.update(N68=N68, J68=J68, HI68=sorted({r['取った日時'][:10] for m in nagare66.NEN3[1:] for r in csv.DictReader(open(ROOT / f'data/r{m}_hoka/genpon_ichiran.csv', encoding='utf-8-sig')) if r['結果'] == 'ok'})); kn68 = lambda p: (p['会計']['会計名'].replace('(', '（').replace(')', '）'), p['生']['事業番号'])
    n = 0
    def pg(path, tpl, **kw):
        nonlocal n; n += 1; (out / path).write_text(env.get_template(tpl).render(**{'R': (R := '../' * path.count('/')), 'MT': R + '../moto/', 'AIU': R + '../ai.html', 'MICHI': f'{NEN}/{path}', **kw}), encoding='utf-8')
    for f in ('kensaku', 'erabu', 'chigai', 'nani', 'iryou'): pg(f + '.html', f + '.html')
    if N21: pg('maedake.html', 'maedake.html')
    pg('kuwashiku.html', 'top.html', NG=W['NG'], na={g['id']: g['名前'] for x in '左中右' for g in W['NG'][x]}, DAI=sorted(W['P'], key=lambda p: -(p['d'] or 0)))
    KM = {k['名前']: k for k in W['KS']}; env.globals.update(AIT={t['番地']: G1['AI'].tatemono(t, MO, KM, [m for m in W['M'] if m['款']['名前'] == t['款']], ST['原本のページ']['BASE']) for t in MO['建物']})  # 建物ごとの文
    MC = machi(MO, W, kan1, SAKI, env.globals['GK']); DO = json.loads((SD / 'dokokara.json').read_text(encoding='utf-8')); MC['doko'] = dokokara(DO, kan1, next(g for g in GI['区切り'] if g['名前'] == '歳入全款')); MC['toku'], MC['kigyou'] = ({'id': i, 'toku': 1, 'hd': [hd + 'を', '1万円にすると？'], 'hp': hp, 'ho': G1['HOKA26'], 'cn': f"{oku(T['財布の計'])}を1万円にすると", 'cr': yomu(T['財布の計']), 'cs': cs, 'go': (lambda g: '全部足すと、ちょうど1万円です。' if g == 10000 else f'1円より下をまるめたので、全部足すと{g:,}円になります。')(sum(k['円'] for k in T['会計'])), 'g': [], 'tate': [{'k': k['絵'], 'n': k['名前'], 'f': k['会計名'], 'y': k['円'], 'r': yomu(k['額']), 'm': k['硬貨'], 'u': f"kaikei/{k['slug']}.html"} for k in T['会計']]} for i, hd, hp, T, cs in (('tokubetsu', G1['SAIFU26']['t'], G1['BETSU'], T23, f"高山市の{WA}の特別会計（当初予算。{len(T23['会計'])}つの建物の計）を、1万円に置きかえました。"), ('kigyou', G1['SAIFU26']['k'], G1['BETSUK'], K24, f"高山市の{WA}の企業会計（当初予算。{len(K24['会計'])}つの建物の計）を、1万円に置きかえました。"))); env.globals.update(DOE={m['番号']: e for g in DO['看板'] for e in g['絵'] for m in e['目']}); [moto(e) for g in DO['看板'] for e in g['絵']]; pg('index.html', 'machi.html', MC=MC, MCJ=Markup(json.dumps(MC, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')))
    pg('keiyaku.html', 'keiyaku.html'); [pg(f"keiyaku/{k['id']}.html", 'keiyaku1.html', k=k) for k in KEI]
    pg('zaigen/index.html', 'zaigen_top.html'); pg('bunya/index.html', 'bunya_top.html')
    for g in W['BU']: pg(f"bunya/{g['slug']}.html", 'bunya.html', g=g)
    for k in W['KS']:
        pg(f"kan/{k['番号']}.html", 'kan.html', k=k)
        for h in k['項'].values(): pg(f"kou/{h['slug']}.html", 'kou.html', k=k, h=h)
    for m in W['M']: pg(f"moku/{m['slug']}.html", 'moku.html', m=m, z=ZMOKU.get(m['slug']))
    for na, z in ZOKANE.items(): pg(f'okane/{na}.html', 'okane.html', z=z)
    for p in W['P']: pg(f"jigyou/{p['id']}.html", 'jigyou.html', p=p)
    for m in W['I']: pg(f"zaigen/{m['slug']}.html", 'zaigen.html', m=m)
    for k in T23['会計']: pg(f"kaikei/{k['slug']}.html", 'kaikei.html', k=k)
    for p in T23['事業']: pg(f"tokubetsu/{p['id']}.html", 'tokubetsu.html', p=p)
    for k in K24['会計']: pg(f"kaikei/{k['slug']}.html", 'kigyou.html', k=k)
    for p in K24['事業']: pg(f"kigyou/{p['id']}.html", 'kigyou1.html', p=p)
    F = {**kubaru(W, ari), **(kubaru40(W, T23, K24, ZOU30) if ari else {}), 'nagare': ('事業の、年度ごとの流れ（要求、査定、最終予算、決算と、議会の議案）。一般会計、特別会計、企業会計。1行＝事業×年度', nagare66.retsu(W['P'], N66) + nagare66.retsu(P68, N68, kn68)), **({'jisseki': (f'事業シートに市が書いた、{Y2}の実績・評価などの字。一般会計、特別会計、企業会計。予算ナビの評価ではない。1行＝事業×欄', jisseki67.retsu(W['P'], J67) + jisseki67.retsu(P68, J68, kn68))} if ari else {})}
    for nm, (_, rows) in F.items():
        (out / f'data/{nm}.json').write_text(json.dumps(rows, ensure_ascii=False, indent=0), encoding='utf-8')
        with open(out / f'data/{nm}.csv', 'w', encoding='utf-8-sig', newline='') as f: w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
    pg('data.html', 'data.html', F={k: (t, len(r), list(r[0])) for k, (t, r) in F.items()}, RETSU40=retsu40(F) if ari else [])
    TATE = lambda k: KAN_E[k]['名前'] if KAN_E[k]['番地'] else '絵にない分'  # 入っている建物の名前
    [oki] = {p['url'].rsplit('/', 1)[0] + '/' for p in W['P']}  # 事業シートの PDF の置き場所は1つ
    js = {'ai': {**G1['AI'].erabu(MO, ST['原本のページ']['BASE']), 'oki': oki}, 'nen': NEN, 'T': T0, 'D': D8, 'C': C7, 'jigyou': [{'i': p['id'], 'n': p['名前'], 'k': p['目']['k'][0], 'kn': p['目']['款']['名前'], 'm': p['目']['slug'], 'mn': p['目']['名前'], 'ka': p['担当課'], 'z': [g['額'][5] for g in p['行']], 'c': p['c'], 'y': None if p['d'] is None else kan1(p['d']), 'b': TATE(p['目']['款']['名前']), 'f': sagasu(p), 'g': [p['url'].rsplit('/', 1)[1], list(map(int, p['p']))]} for p in W['P']],
          'toku': [{'i': p['id'], 'n': p['名前'], 'kn': p['会計']['名前'], 'ka': p['担当課'], 'v': p['d'], 'f': p['f'], **({'d': 'kigyou'} if p in K24['事業'] else {})} for p in T23['事業'] + K24['事業']], 'saifu': str(env.get_template('t23.html').module.saifu()),
          'nashi': [{'i': m['sid'], 'n': m['名前'], 'kn': m['款']['名前'], 'm': m['slug'], 'd': m['本年度'], 'c': m['前年度'], 'w': m['渡す'], 'p': int(m['p'][0]), 'y': kan1(m['本年度'] or 0), 'b': TATE(m['款']['名前'])} for m in W['NA']],
          'kan': [[k['番号'], k['名前'], k['事業の計']] for k in W['KS']], 'moku': [[m['slug'], m['名前']] for m in W['M']], 'kou': [[h['slug'], h['名前'], k['名前']] for k in W['KS'] for h in k['項'].values()], 'sainyuu': [[m['slug'], m['名前'], m['款']['名前']] for m in W['I']], 'bunya': [[g['slug'] + '.html#' + s['id'], s['名前'], g['名前']] for g in W['BU'] for s in g['施策'] if s['名前']]}
    (out / 'moto/data.js').write_text('window.YOSAN=' + json.dumps(js, ensure_ascii=False).replace('</', '<\\/') + ';', encoding='utf-8')
    # 年度の外に置くもの：見た目、スクリプト、ライセンス、入口（いちばん新しい年度へ送る）
    (top / 'moto').mkdir()
    for f in ('app.js', 'iro.css', 'style.css', 'ai15.css', 'ai15.js', 'modoru41.js', 'machi.css', 'settei.js', 'machi.js', 'machi_e.js'): shutil.copy(MOTO / f, top / 'moto' / f)
    shutil.copy(ROOT / 'THIRD_PARTY_LICENSES.md', top / 'moto/THIRD_PARTY_LICENSES.txt')
    saishin = max((d.name for d in top.iterdir() if re.fullmatch(r'r\d+', d.name)), key=lambda x: int(x[1:]))
    # AI で読む方へ。文は ai40.py の1か所。ai.html・llms.txt・jigyou-ichiran.md は、年度の外（直下）に置く
    HK = [r for r in F['hoka_kaikei'][1]] if ari else []; BA = {**{('', p['id']): ('一般会計', '一般会計', p['id'], p['名前'], p['d'], f"{NEN}/jigyou/{p['id']}.html") for p in W['P']}, **{(s, p['id']): (s, p['会計']['会計名'], p['生']['事業番号'], p['名前'], p['d'], f"{NEN}/{d}/{p['id']}.html") for s, d, T in (('特別会計', 'tokubetsu', T23), ('企業会計', 'kigyou', K24)) for p in T['事業']}}
    dai = lambda L: max(L, key=lambda p: p['d'] or 0); g1 = max((m for m in W['M'] if 'n' not in m['k']), key=lambda m: m['本年度'] or 0); f_ = lambda x: W['url'][ST['ファイル'][x]]
    d40 = {'NEN': NEN, 'WA': WA, '前の年度': [y['年度'] for y in N21['年']] if N21 else [], '会計': HK, '計': {'一般会計': G1['total'], '特別会計': T23['財布の計'], '企業会計': K24['財布の計'], '事業シート': G1['SHEET'], '全部': T23['計'], '二重': T23['二重']}, 'F': F, '事業': list(BA.values()),
           '数': {'jigyou': len(W['P']), 'hoka': {'特別会計': len(T23['事業']), '企業会計': len(K24['事業'])}, '説明文': len(SE), '税の説明': sum(m['k'][0] == '1' for m in W['I']), '款の説明': len(W['KS']), '財源の款の説明': len(W['I']), '契約の説明': sum(bool(k['会社']) for k in KEI) + 1, 'ページ': {d.name: len(list(d.glob('*.html'))) for d in out.iterdir() if d.is_dir()}},
           '例': {'jigyou': f"jigyou/{dai(W['P'])['id']}.html", 'tokubetsu': f"tokubetsu/{dai(T23['事業'])['id']}.html", 'kigyou': f"kigyou/{dai(K24['事業'])['id']}.html", 'kan': f"kan/{g1['k'][0]}.html", 'kou': f"kou/{'-'.join(g1['k'][:2])}.html", 'moku': f"moku/{g1['slug']}.html", 'kaikei': f"kaikei/{T23['会計'][0]['slug']}.html", 'zaigen': f"zaigen/{max(W['I'], key=lambda m: m['本年度'] or 0)['slug']}.html", 'keiyaku': f"keiyaku/{KEI[0]['id']}.html"},
           'お問い合わせ': SS['お問い合わせ'], 'ソースコード': SS['ソースコード'], '資料': [(f'高山市「{WA}予算編成過程の公開」のページ（事業シートと、予算の資料）', ST['原本のページ']['BASE']), *((f"{f_(x)['リンクの字']}", f_(x)['URL']) for x in ('予算書', '財源充当表', '予算資料')), *((T['原本'][0], T['原本'][1]) for T in (T23, K24))]}
    if ari:
        t40 = ai40.bun(d40, ko); m40 = env.get_template('m.html').make_module(dict(env.globals)); (top / 'llms.txt').write_text(t40, encoding='utf-8', newline='\n'); (top / 'jigyou-ichiran.md').write_text(ai40.ichiran(d40, ko), encoding='utf-8', newline='\n')
        (top / 'ai.html').write_text(env.get_template('ai.html').render(R=f'{ko}{NEN}/', MT='moto/', AIU=ko + 'ai.html', MICHI='ai.html', NAKAMI=ai40.html(t40, SS['お問い合わせ'] and str(m40.toi47(ai40.TOIN)), SS['ソースコード'] and str(m40.gh49(ai40.SRCN)))), encoding='utf-8')
    (top / 'index.html').write_text(env.get_template('iriguchi.html').render(saishin=saishin, NANI40=ai40.NANI(d40), KOU40=''.join(ai40.KOUSHIKI)), encoding='utf-8')
    for x in ('favicon.svg', 'favicon.ico', 'apple-touch-icon.png'): shutil.copyfile(Path(__file__).parent / 'sonomama' / x, top / x)  # タブのマークは、手元用にも置く
    if ko:
        SONO = sorted((Path(__file__).parent / 'sonomama').iterdir()); [shutil.copyfile(f, top / f.name) for f in SONO]  # 直下にそのまま置くもの（Google の確認のファイル、リンクを貼ったときの絵、タブのマーク）。公開の形のときだけ。ページに数えない
        L_ = sorted(f.relative_to(top).as_posix() for f in top.rglob('*.html') if f not in [top / x.name for x in SONO]); (top / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f"<url><loc>{ko}{'' if x == 'index.html' else x}</loc></url>\n" for x in L_) + '</urlset>\n', encoding='utf-8', newline='\n')
        ogp51(top, ko, L_, {b[5]: b[3] for b in BA.values()}, {f"{NEN}/{d}/{p['id']}.html" for d, X in (('jigyou', W['P']), ('tokubetsu', T23['事業']), ('kigyou', K24['事業'])) for p in X if not p['図']},
              {f"{NEN}/{d}/{p['id']}.html" for d, X in (('tokubetsu', T23['事業']), ('kigyou', K24['事業'])) for p in X if p['図'] and not p.get('まとめ') and not yosan38(p['id'], p['生'], p['d'])})
    print(top.name, NEN, 'ページ', n, '＋入口1')
if __name__ == '__main__':
    SS = json.load(open(Path(__file__).parent / 'site_settei.json', encoding='utf-8')); assert SS['公開'] in ('はい', 'いいえ') and re.fullmatch(r'https://\S+/', SS['住所']) and all(re.fullmatch(r'(https://\S+)?', SS[x]) for x in ('お問い合わせ', 'ソースコード')); KO = SS['住所'] if '--koukai' in sys.argv or SS['公開'] == 'はい' else ''
    kakidasu(False) if '--nashi' in sys.argv else kakidasu(True, KO)
