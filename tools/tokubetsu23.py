"""特別会計（別の財布）の6つの会計と、その事業シート41枚を、画面の形にまとめる。額は全部 data/<年度>_hoka（予算書と事業シートから取り出したもの）から。
一般会計の額とは足さない。6つの計を1万円として、円に置きかえる（en26）。3つの財布の円は、足さない・くらべない。自分で書いたのは、建物の名前（TATE）と、帯の呼び方（KURE・ZAIGEN）だけ"""
import csv, json, re
from nendo import C as C7, D as D8, DATA, ST, WA, Y0, hiraku, nm
from yosan38 import yosan38
from zu10 import KARI, KEN, KUNI, migi38, pct, uchiwake
DH = DATA.parent / (DATA.name + '_hoka'); IPPAN23 = '市の財布から来たお金'
def en26(KA, P):
    """財布の計を1万円としたときの円。丸め方と硬貨の数は、町の絵（20_site.py の kan1 と machi）と同じ。返すのは財布の計"""
    T = sum(k['額'] for k in KA)
    for k in KA: k['円'] = int(k['額'] * 10000 / T + .5); k['硬貨'] = int(k['額'] * 10000 / T / 100 + .5)
    for p in P: p['円'] = int(p['d'] * 10000 / T + .5)
    return T
# 建物の名前と、言いかえの根拠（事業シートの字。[事業番号, 欄, 字]）。根拠の字が無くなっていれば止まる
TATE = {'国保事業': ('kokuho', '国民健康保険', [['21100', '目的', '被保険者の負担を軽減し、安心して医療機関等に受診できる'], ['11100', '目的', '国民健康保険事業の安定運営を図り、安心して医療を受け続けられるようにする']]),
        '介護': ('kaigo', '介護保険', [['11100', '目的', '介護保険への理解を深め、介護保険事業の健全な運営を図る'], ['21100', '目的', '要介護認定を受けた被保険者が在宅生活を継続できるようにする']]),
        '後期': ('kouki', '後期高齢者医療', [['11100', '目的', '高齢者の医療の確保に関する法律に基づき、安心して医療を受け続けられるよう、安定的な運営を図る']]),
        '国保直診': ('shinryou', '市の診療所', [['11100', '主な事業内容', '診療所の管理運営'], ['11100', '目的', '地域住民がいつでも安心して医療が受けられる環境の整備とへき地医療の確保を図る']]),
        '観光施設': ('kankou', 'スキー場と駐車場', [['11100', '概要', '乗鞍高原飛騨高山スキー場及びあかんだな駐車場の管理運営を行う']]),
        '市場': ('ichiba', '魚や野菜の市場', [['11100', '概要', '市場棟（水産・青果物）'], ['11100', '目的', '生鮮食料品を安定的に供給']])}
MARU = {'国保事業': 1, '国保直診': 1}  # 予算書の名前に勘定を書くもの
# 繰入金の款は、来た先が違うものが混ざるので、項で分ける
KURE = [('一般会計', IPPAN23), ('事業勘定', None), ('基金', '貯金から来たお金')]
# 事業シートの「その他」の財源の名前が1つだけのときの呼び方。2つ以上のときは yobu38。シートの字を下にそえる
ZAIGEN = [('一般会計繰入金', IPPAN23), ('診療収入', '診療でもらうお金'), ('国民健康保険料', '保険料'), ('保険料', '保険料')]
SHIN = [('国保事業', 10), ('国保直診', 5), ('市場', 1), ('介護', 20), ('観光施設', 1), ('後期', 4)]
def yomikomi(W, oku_, sagasu, bun, bangou, GYOU, RETSU, ari):
    """W: 20_site.py の一般会計のデータ（行き先のページを引くだけ）。返すもの：{'会計': [...額の大きい順], '事業': [...], '渡す目': {目: 会計}, ...}"""
    g = lambda f: json.loads((DH / f).read_text(encoding='utf-8')); si = {q['印']: q for q in g('tokubetsu_sainyuu.json')}; so = {q['印']: q for q in g('tokubetsu_saishutsu.json')}
    R = hiraku(g('jigyou_sheet_hoka.json')); GI = g('gikai.json'); GP = {r['ファイル名']: r for r in csv.DictReader(open(DH / 'genpon_ichiran.csv', encoding='utf-8-sig'))}; AI = list(csv.DictReader(open(DH / 'kaikei_no_aida.csv', encoding='utf-8-sig')))
    HS = ST['ほかの会計']['特別会計']; assert len(HS) == len(si) == len(so) == len(TATE); YSH = GP[ST['ほかの会計']['特別会計の予算書']]; f2 = lambda s: re.sub(r'\s', '', s or '')
    bm = {m['slug']: m for m in W['M']}; zai = lambda na: next(m for m in W['I'] if m['名前'] == na); KA, P, WATASU = {}, [], {}
    for s in HS:
        i = s['印']; slug, na, kon = TATE[i]; I, U = si[i]['目'], so[i]['目']; T = sum(m['本年度']['数'] for m in U); assert T == sum(m['本年度']['数'] for m in I), i
        KA[i] = {'印': i, 'slug': slug, '名前': na, '会計名': s['会計'] + (f"（{s['勘定']}）" if s['勘定'] else ''), '絵': 't_' + slug, '額': T, '前': sum(m['前年度']['数'] for m in U), '議案': GI['議案'][s['議案']], '同じ議案': [x['勘定'] for x in HS if x['議案'] == s['議案'] and x is not s],
                 '根拠': kon, '歳入': I, '歳出': U, 'シート': s['シート'], 'シートの場所': W['url'][s['シート']]['URL'], 'ページ': {'歳入': s['予算書のページ']['歳入'][0], '歳出': s['予算書のページ']['歳出'][0]}, '事業': []}
        assert KA[i]['前'] == sum(m['前年度']['数'] for m in I), i
    for r in AI:  # 一般会計の歳出の目 → 渡す先の会計。額は、払う側＝一般会計のページの目の額、受ける側＝特別会計の一般会計繰入金
        k = next((k for k in KA.values() if r['から'] == '一般会計' and r['へ'] == k['会計名']), None)
        if k: m, = re.findall(r'^歳出 (\S+) ', r['払う側の字']); assert bm[m]['本年度'] == int(r['払う側の額']) == int(r['受ける側の額']) == sum(x['本年度']['数'] for x in k['歳入'] if x['項']['名前'] == '一般会計繰入金'), m; WATASU[m] = k; k['来た目'] = m; k['来た額'] = bm[m]['本年度']
    assert len(WATASU) == len(KA) and set(WATASU) <= set(ST['ほかの会計へ渡す目'])
    TAI = '職員退職手当基金積立負担金'
    for i, k in KA.items():
        L = {}  # 左：歳入の款ごと。繰入金だけは、来た先で分ける
        for m in k['歳入']:
            d = m['款']['名前']; h = None if d != '繰入金' else next(a for a, _ in KURE if m['項']['名前'].startswith(a) or a in m['項']['名前']); x = L.setdefault((m['款']['番号'], h), {'n': d, '額': 0, '項': m['項']['名前'], '組': h}); x['額'] += m['本年度']['数']
        for (_, h), x in L.items():
            if h: x['n'] = dict(KURE)[h] or f"「{KA['国保事業']['名前']}」の会計から来たお金"; x['小'] = f"予算書では、繰入金のうちの「{x['項']}」"; x['u'] = {'一般会計': f"../moku/{k.get('来た目')}.html", '事業勘定': f"{KA['国保事業']['slug']}.html"}.get(h); x['印'] = h == '一般会計'
        Q = {}
        for m in k['歳出']:
            x = Q.setdefault(m['款']['番号'], {'n': m['款']['名前'], '額': 0, '渡す': []}); x['額'] += m['本年度']['数']; w = [0]
            for e in (e for s in m['節'] for e in s['説明'] if e['字']):
                j = f2(e['字'])
                if j == TAI: w[0] += e['金額']
            for e in m['節']:
                if e['区分'] != '繰出金': continue
                j = m['目']['名前']; assert j in ('直営診療施設勘定繰出金', '一般会計繰出金') and e['金額']['数'] == m['本年度']['数'], j
                x['渡す'].append({'額': e['金額']['数'], 'だれ': f"「{KA['国保直診']['名前']}」の会計", 'u': f"{KA['国保直診']['slug']}.html"} if j[0] == '直' else {'額': e['金額']['数'], 'だれ': '市の財布（一般会計）', 'u': f"../zaigen/{zai('介護保険事業特別会計繰入金')['slug']}.html"})
            if w[0]:
                q = next((y for y in x['渡す'] if y.get('退')), None)
                if q: q['額'] += w[0]
                else: x['渡す'].append({'額': w[0], 'だれ': '市の財布（一般会計）', 'u': f"../zaigen/{zai('職員退職手当積立負担金収入')['slug']}.html", '退': True})
        def obi(X):
            X = sorted((x for x in X if x['額']), key=lambda x: -x['額']); n = 0; assert sum(x['額'] for x in X) == k['額'], i
            for x in X:
                x.update({'％': pct(x['額'], k['額']), '比': x['額'] / k['額'] * 100, '色': 4 if x.get('印') else min(n, 3)}); n += not x.get('印')
            return X
        k['左'], k['右'] = obi(L.values()), obi(Q.values())
    # 会計の間で動く額が、照らし合わせの表（17_kenzan_hoka.py）と同じこと
    ai = lambda a, b: next(int(r['払う側の額']) for r in AI if r['から'] == a and r['へ'] == b); W_ = lambda i, t: sum(y['額'] for x in KA[i]['右'] for y in x['渡す'] if t in y['u'] and not y.get('退'))
    assert W_('国保事業', 'shinryou') == ai(KA['国保事業']['会計名'], KA['国保直診']['会計名']) == next(x['額'] for x in KA['国保直診']['左'] if x.get('組') == '事業勘定') and W_('介護', 'zaigen') == ai(KA['介護']['会計名'], '一般会計') == zai('介護保険事業特別会計繰入金')['本年度']
    for i, n in SHIN:
        k = KA[i]; S = [r for r in R if r['原本'] == k['シート']]; assert len(S) == n, (i, len(S))
        for r in S:
            na = [x['名前'] for x in r.get('1枚に入っている事業') or []] or [r['事業名']]; b = r['金額']; p = {'id': f"{k['slug']}-{r['事業番号']}", '番号': '・'.join(x['番号'] for x in r.get('1枚に入っている事業') or []) or r['事業番号'], '名前': '、'.join(na), '入っている': na, '会計': k, '担当課': re.sub(r'[\s　]+', ' ', r['担当課']), 'p': r['ページ'], 'url': k['シートの場所'], '目': r['目'] if r['目']['名前'] else r['項'], '生': r,
                 '番号の字': ' '.join(f"{x}{r[x]['番号']} {re.sub(r'[　 ]+', ' ', r[x]['名前'])}" for x in '款項目' if r[x]['名前']), 'd': b['歳出事業費'][D8]['数'], 'c': b['歳出事業費'][C7]['数'], '行': [{'名前': y, '財源': b[y]['財源の名前'], '額': [b[y][c]['数'] for c, _ in RETSU]} for y in GYOU], '予算資料': None,
                 '分野': {x: {'番号': bangou(r['総合計画'][x + '分野']['番号']), '名前': (r['総合計画'][x + '分野']['名前'] or '').strip() or None} for x in ('政策', '施策')}, '文章': bun(r) if ari else None}
            p['図'] = zu(p, ari); p['f'] = sagasu(p); p['f'].insert(1, ['会計の名前', f"{k['名前']} {k['会計名']}"]); P.append(p); k['事業'].append(p)
    for i, k in KA.items():  # 建物の名前の根拠の字が、シートにあること
        for b, ran, ji in k['根拠']:
            r = next(p['生'] for p in k['事業'] if p['生']['事業番号'] == b); t = '\n'.join(x['内容'] for x in r['主な事業内容']) if ran == '主な事業内容' else r[ran]; assert f2(ji) in f2(t), (i, ji)
    kz = g('kenzan_hoka.json')['二重になる額']; sa = [[('上水道' if '水道事業会計' == r['へ'] else '下水道'), int(r['差（受ける側−払う側）'])] for r in AI if r['見方'] == '両方にあるが、額が違う']; hi = lambda x: x['取った日時'][:10]
    return {'財布の計': en26(KA.values(), P), '会計': sorted(KA.values(), key=lambda k: -k['額']), '事業': P, '渡す目': WATASU, '予算書': YSH['URL'], '予算書の日': hi(YSH), 'シートの日': sorted({hi(W['url'][k['シート']]) for k in KA.values()}), '計': kz['全部の会計の歳出の計'], '二重': kz['A＋B'], '受ける側だけ': kz['C 受ける側だけ'], '差': sa, '二重の中': ai(KA['国保事業']['会計名'], KA['国保直診']['会計名']), '議会の時点': GI['もと']['データの時点（コミットの日）'], '原本': [YSH['リンクの字'], YSH['URL'], hi(YSH)]}
def yobu38(moto):
    """「その他」の財源の名前が2つ以上か「等」付きのときの呼び方。前から2つまでを「と」でつなぎ、3つ以上か「等」のときは「など」を付ける。言いかえは ZAIGEN だけ。無いものはシートの字のまま"""
    t = re.sub(r'[\s　]+', '、', (moto or '').strip()); q = [x for x in t.split('、') if x]; ato = q[-1] == '等' or q[-1].endswith('等'); q = [x[:-1] if x.endswith('等') else x for x in q]; q = [x for x in q if x]; assert q
    return 'と'.join(next((b for a, b in ZAIGEN if a == x), x) for x in q[:2]) + ('など' if ato or len(q) > 2 else '')
def zu(p, ari):
    """事業の図。左は事業シートの財源、右は事業シートの「主な事業内容」（分けるのは、市の文章を入れる版だけ。中身は zu10.py の uchiwake）"""
    d = p['d']; g = {q['名前']: q for q in p['行']}; v = lambda k: g[k]['額'][5] or 0; assert d, p['id']; so = [x for x in re.split(r'[、\s　]+', g['その他']['財源'] or '') if x]
    na = next((b for a, b in ZAIGEN if a == so[0]), None) if len(so) == 1 else None
    L = [{'n': KUNI, '額': v('国費')}, {'n': KEN, '額': v('県費')}, {'n': na or (yobu38(g['その他']['財源']) if v('その他') else None), '額': v('その他'), '印': na == IPPAN23, 'u': f"../moku/{p['会計']['来た目']}.html" if na == IPPAN23 else None, '小': None if na else 'シートの財源の名前：' + re.sub(r'[\s　]+', ' ', g['その他']['財源'] or '')}, {'n': '一般財源', '額': v('一般財源')}]
    y = yosan38(p['id'], p['生'], d); R, kata, shirushi = migi38(y) if y else uchiwake([[x['内容'], x[nm(Y0, '査定額')]['数']] for x in p['生']['主な事業内容']], d, '、'.join(p['入っている']), ari); U = [{'n': a, '額': b, '色': c} for a, b, c in R]
    for x, c in zip(U, shirushi.get('中身38', [])): x['中身'] = c
    L = sorted((x for x in L if x['額']), key=lambda x: -x['額'])
    for X in (L, U):
        assert sum(x['額'] for x in X) == d, p['id']; n = 0
        for x in X: x.update({'％': pct(x['額'], d), '比': x['額'] / d * 100, '色': x['色'] if '色' in x else 4 if x.get('印') else min(n, 3)}); n += not x.get('印')
    return {'左': L, '右': U, '分け方': kata, **shirushi}
