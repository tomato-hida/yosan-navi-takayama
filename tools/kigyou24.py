"""水道と下水道（企業会計）の2つの会計と、その事業シート11枚を、画面の形にまとめる。額は全部 data/<年度>_hoka（予算書と事業シートから取り出したもの）から。
一般会計の形には当てはめない。予算書の区分（収益的・資本的）のまま、図を2つにする。2つの図の額は足さない。足すのは、建物の額（2つの支出の計）、その2つの会計の計（財布の1万円のもと）、市の財布から来たお金の計だけ。
自分で書いたのは、箱の題（KUBUN）、ことばの説明（SETSU24）、会計の間のお金の言い方だけ"""
import csv, json, re
from nendo import C as C7, D as D8, DATA, ST, Y0, hiraku, nm
from tokubetsu23 import DH, en26
from zu10 import pct, uchiwake
TATE24 = {'水道': ('suidou', '水道', 'k_suidou'), '下水道': ('gesuidou', '下水道', 'k_gesuidou')}
KUBUN = [('収益的', '毎年の運営', '収益的収入と支出'), ('資本的', '施設を作る・借りたお金を返す', '資本的収入と支出')]
SETSU24 = [('支出', '減価償却費', '施設や設備を手に入れたときの額を、使う年数に分けて、毎年の費用にしたものです。その年にお金が出ていくものではありません。'),
           ('収入', '長期前受金戻入', '施設などを作るときに受けた補助金などを、使う年数に分けて、毎年の収入にしたものです。その年にお金が入るものではありません。')]
TAI = '職員退職手当基金積立負担金'
# 市の財布（一般会計）から来たお金。受ける側（この会計の予算書）の行の名前 → 払う側（一般会計の予算書）の目と、説明の名前。両方の額は並べるだけで、直さない
MOTO24 = {'水道': [(['水道事業負担金等'], ['4-3-1'], ['上水道事業負担金']), (['水利施設維持管理負担金', '消火栓設置負担金'], ['8-1-3'], ['水利施設維持管理負担金'])],
          '下水道': [(['雨水処理負担金', '下水道事業負担金等'], ['5-5-1', '7-6-1'], ['下水道事業負担金', '下水道事業補助金']), (['下水道事業出資金'], ['5-5-1', '7-6-1'], ['下水道事業出資金'])]}
WATASU24 = {'4-3-1': '水道', '5-5-1': '下水道', '7-6-1': '下水道'}
MOKU24 = {'8-1-3': '水道'}  # 目のページにだけリンクを出す。消防施設費の一部（水利施設の分）だけを渡していて、町の絵には、この分だけの絵が無い
f2 = lambda s: re.sub(r'[\s　]', '', s or '')
def gyou(m):
    """目の中の行：[(名前, 額)]。説明に額があれば説明、無ければ節"""
    o = []
    for s in m['節']:
        e = [(f2(x['字']), int(re.sub(r'[^\d]', '', x['右の字']))) for x in s['説明'] if x['字'] and re.fullmatch(r'[\d,]+', f2(x['右の字']))]
        o += e if sum(v for _, v in e) == s['金額']['数'] else [(f2(s['区分']), s['金額']['数'])]
    return o
def yomikomi(W, sagasu, bun, bangou, RETSU, ari):
    g = lambda f: json.loads((DH / f).read_text(encoding='utf-8')); M = {q['印']: q['行'] for q in g('kigyou_meisai.json')}; HS = ST['ほかの会計']['企業会計']; GI = g('gikai.json'); B4 = g('kigyou_dai4jou.json'); R = hiraku(g('jigyou_sheet_hoka.json'))
    GP = {r['ファイル名']: r for r in csv.DictReader(open(DH / 'genpon_ichiran.csv', encoding='utf-8-sig'))}; YSH = GP[ST['ほかの会計']['企業会計の予算書']]; hi = lambda x: x['取った日時'][:10]
    bm = {m['slug']: m for m in W['M']}; zai = next(m for m in W['I'] if m['名前'] == '職員退職手当積立負担金収入')['slug']; KA, P = {}, []; ip = {'-'.join(m[x]['番号'] or '' for x in '款項目'): m for m in json.loads((DATA / 'yosansho_saishutsu.json').read_text(encoding='utf-8'))['目']}; ko = lambda m, *w: sum(e['金額'] or 0 for s in m['節'] for e in s['説明'] if f2(e['字']) in w)
    for s in HS:
        i = s['印']; slug, na, e = TATE24[i]; L = M[i]; v = lambda k, d, q='本年度': next(m[q]['数'] for m in L if m['段'] == '款' and m['区分'].startswith(k) and m['収入支出'] == d)
        KA[i] = {'印': i, 'slug': slug, '名前': na, '会計名': s['会計'], '絵': e, '額': v('収益的', '支出') + v('資本的', '支出'), '議案': GI['議案'][s['議案']], '同じ議案': [], 'シート': s['シート'], 'シートの場所': W['url'][s['シート']]['URL'], 'ページ': s['予算書のページ']['明細書'][0], '文のページ': B4[i]['ページ'], '事業': []}
    for i, k in KA.items():
        L = M[i]; ai = next(x for x in KA.values() if x is not k); kara = {n for a, *_ in MOTO24[i] for n in a}; kita = {}; k['図'] = []; mx = max(m['本年度']['数'] for m in L if m['段'] == '款')
        for kb, dai, kotoba in KUBUN:
            z = {'題': dai, '言葉': kotoba, '側': [], '説明': [], '表': []}
            for d in ('収入', '支出'):
                N = [m for m in L if m['区分'].startswith(kb) and m['収入支出'] == d]; T, T7 = (next(m[q]['数'] for m in N if m['段'] == '款') for q in ('本年度', '前年度')); X = []
                for h in (m for m in N if m['段'] == '項'):
                    U = [m for m in N if m['段'] == '目' and m['項']['名前'] == h['項']['名前']]; assert sum(m['本年度']['数'] for m in U) == h['本年度']['数']
                    if not h['本年度']['数']: continue
                    uchi = []; tai = 0
                    for a, b in (y for m in U for y in gyou(m)):
                        if a in kara and d == '収入': kita[a] = b; uchi.append({'種': '市', '額': b, '名': a})
                        elif a == '管理事務費負担金': uchi.append({'種': '来' if d == '収入' else '渡', '額': b, '名': a, 'だれ': ai['名前'], 'u': ai['slug'] + '.html'})
                        elif a == '下水道使用料事務負担金': uchi.append({'種': '不明', '額': b, '名': a, 'だれ': ai['名前']})
                        elif a == TAI: tai += b
                    if tai: uchi.append({'種': '退', '額': tai, 'u': f'../zaigen/{zai}.html'})
                    U = [m for m in U if m['本年度']['数']]; X.append({'n': h['項']['名前'], '額': h['本年度']['数'], '中身': [] if len(U) == 1 and U[0]['目']['名前'] == h['項']['名前'] else [(m['目']['名前'], m['本年度']['数']) for m in U], 'うち': uchi, '市': sum(u['額'] for u in uchi if u['種'] == '市')})
                X.sort(key=lambda x: -x['額']); assert sum(x['額'] for x in X) == T, (i, kb, d); n = 0
                for x in X:
                    zen = x['市'] == x['額']; x.update({'％': pct(x['額'], T), '比': x['額'] / T * 100, '長': x['額'] / mx * 100, '色': 4 if zen else min(n, 3), '全': zen, '市の比': x['市'] / x['額'] * 100}); n += not zen
                z['側'].append({'題': {'収入': '入るお金', '支出': '出るお金'}[d], '額': T, '前': T7, '帯': X, '長さ': T / mx}); z['表'].append([d, [m for m in N if m['段'] == '目']])
                z['説明'] += [(w, t) for y, w, t in SETSU24 if y == d and any(m['目']['名前'] == w and m['本年度']['数'] for m in N if m['段'] == '目')]
            z['多い'] = z['側'][1]['額'] > z['側'][0]['額']; z['文'] = B4[i]['文'] if kb == '資本的' and z['多い'] else None
            assert not (z['多い'] and kb == '収益的') or not B4[i]['第3条に補てんの文']; k['図'].append(z)
        assert set(kita) == kara, (i, kita); k['市'] = []
        for a, mo, na in MOTO24[i]:
            h = sum(ko(ip[x], *na) for x in mo); k['市'].append({'名': a, '額': sum(kita[x] for x in a), '払う': h, '目': [bm[x] for x in mo]})
        k['来た額'] = sum(x['額'] for x in k['市']); k['合わない'] = [x for x in k['市'] if x['額'] != x['払う']]
    AI = [r for r in csv.DictReader(open(DH / 'kaikei_no_aida.csv', encoding='utf-8-sig')) if r['から'] == '一般会計' and r['へ'] in {k['会計名'] for k in KA.values()}]  # 会計の間で動くお金の表
    for k in KA.values(): assert sorted((x['払う'], x['額']) for x in k['市']) == sorted((int(r['払う側の額']), int(r['受ける側の額'])) for r in AI if r['へ'] == k['会計名']), k['印']
    for i, k in KA.items():
        MO = [m for m in M[i] if m['段'] == '目']
        for r in (r for r in R if r['原本'] == k['シート']):
            b = r['金額']; na = r['事業名']; G = list(b); p = {'id': f"{k['slug']}-{r['事業番号']}", '番号': r['事業番号'], '名前': na, '入っている': [na], '会計': k, '担当課': re.sub(r'[\s　]+', ' ', r['担当課']), 'p': r['ページ'], 'url': k['シートの場所'], '目': r['目'] if r['目']['名前'] else r['項'], '生': r, '番号の字': ' '.join(f"{x}{r[x]['番号']} {re.sub(r'[　 ]+', ' ', r[x]['名前'])}" for x in '款項目' if r[x]['名前']),
                 'd': b['歳出事業費'][D8]['数'], '予算資料': None, '分野': {x: {'番号': bangou(r['総合計画'][x + '分野']['番号']), '名前': (r['総合計画'][x + '分野']['名前'] or '').strip() or None} for x in ('政策', '施策')}, '文章': bun(r) if ari else None}
            p['c'] = b['歳出事業費'][C7]['数']; p['行'] = [{'名前': y, '財源': b[y]['財源の名前'], '額': [b[y][c]['数'] for c, _ in RETSU]} for y in G]
            p['まとめ'] = None
            if not r['目']['名前']: p['まとめ'] = f"このシートは、予算書の「{r['項']['名前']}」の項の、いくつもの目を1つにまとめたものです。"
            elif '・' in r['目']['名前']: q = r['目']['名前'].split('・'); assert set(q) <= {m['目']['名前'] for m in MO}; p['まとめ'] = f"このシートは、予算書の{len(q)}つの目（{'、'.join(q)}）を1つにまとめたものです。"
            p['図'] = zu(p, ari); p['f'] = sagasu(p); p['f'].insert(1, ['会計の名前', f"{k['名前']} {k['会計名']}"]); P.append(p); k['事業'].append(p)
    # 財布の中で2回数えているお金と、受ける側だけにあるお金（このデータについて）
    NAKA = {r['見方']: int(r['受ける側の額']) for r in csv.DictReader(open(DH / 'kaikei_no_aida.csv', encoding='utf-8-sig')) if r['から'] == '下水道事業会計' and r['へ'] == '水道事業会計'}; assert len(NAKA) == 2
    return {'財布の計': en26(KA.values(), P), '二重の中': NAKA['両方の額が同じ'], '受ける側だけ': NAKA['受ける側だけにある'], '会計': sorted(KA.values(), key=lambda k: -k['額']), '事業': P, '渡す目': {m: KA[i] for m, i in WATASU24.items()}, '目だけ': {m: KA[i] for m, i in MOKU24.items()}, '予算書': YSH['URL'], '予算書の日': hi(YSH), 'シートの日': sorted({hi(W['url'][k['シート']]) for k in KA.values()}), '原本': [YSH['リンクの字'], YSH['URL'], hi(YSH)]}
def yobu38(k, na, zai):
    """左の帯の名前。k: 会計の印（水道・下水道）、na: シートの財源の欄の名前、zai: シートの財源の名前。返すもの：(名前, 小さい字)。ここに無い組み合わせが出たら止まる"""
    sho = 'シートの財源の名前：' + re.sub(r'[\s　]+', ' ', zai) if zai else None
    if na == '一般財源' and not zai and k == '水道': return '水道の会計のお金', 'シートでは「一般財源」。市の財布の一般財源とは別のものです。'
    if na == 'その他財源' and not zai and k == '下水道': return '下水道の会計のお金', 'シートでは「その他財源」。中身は、シートに書かれていません。'
    return {('国費', None): '国のお金', ('起債', None): '借りるお金（市債）', ('その他', '企業債'): '借りるお金（企業債）', ('その他', '出資金、企業債'): '出資金と借りるお金（企業債）'}[na, zai if na == 'その他' else None], sho
def zu(p, ari):
    """事業の図。左は事業シートの財源（名前は yobu38）、右は主な事業内容（市の文章を入れる版だけ）"""
    d = p['d']; assert d, p['id']; L = [dict(zip(('n', '小'), yobu38(p['会計']['印'], q['名前'], q['財源'])), 額=q['額'][5]) for q in p['行'][1:] if q['額'][5]]
    R, kata, shirushi = uchiwake([[x['内容'], x[nm(Y0, '査定額')]['数']] for x in p['生']['主な事業内容']], d, p['名前'], ari); U = [{'n': a, '額': b, '色': c} for a, b, c in R]
    L.sort(key=lambda x: -x['額'])
    for X in (L, U):
        assert sum(x['額'] for x in X) == d, p['id']
        for n, x in enumerate(X): x.update({'％': pct(x['額'], d), '比': x['額'] / d * 100, '色': x.get('色', min(n, 3))})
    return {'左': L, '右': U, '分け方': kata, **shirushi}
