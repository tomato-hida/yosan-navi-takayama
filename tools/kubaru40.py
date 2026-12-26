"""配るデータに足すもの。別の財布（特別会計・企業会計）の会計・事業・目、会計の間で動くお金、事業のページの図の帯（zu）。
額と字は、全部 data/<年度>・data/<年度>_hoka から取り出したもので、ページと同じ。ここで決めたのは、列の並びと、列の説明（RETSU40）だけ。いまの11の表の形と名前は、変えない（20_site.py の kubaru）"""
import csv, json, re
from nagare66 import NAI
from nendo import ST, WA, Y0
from tokubetsu23 import DH
SAIFU40 = {'': '一般会計', 'tokubetsu': '特別会計', 'kigyou': '企業会計'}
g_ = lambda f: json.loads((DH / f).read_text(encoding='utf-8'))
def moto_migi(p, q, j):
    """右の帯の名前のもと。j：上から何本目か"""
    if q['n'] == 'シートに内訳が無い分': return '残り'
    z = p['図']
    if z['分け方'] == '予算書': return '予算書'
    if z['分け方'] != '町の絵': return '事業シート'  # 主な事業内容の行の字か、分けられない1本（事業の名前）
    if q.get('分けた'): return '予算書' if p['id'] == '33200' else '事業シート'  # 町の絵の「ほか」を分けた行（zu10.py の wakeru37・wakeru38）
    if p['id'] == '95300' and q['n'] == '給食費を無料にする': assert f"{q['額']:,}" in json.dumps(p['生']['主要事業個票'], ensure_ascii=False), p['id']; return '個票'
    return '事業シート' if any(x['内容'] == q['n'] and q['額'] in [v['数'] for v in x.values() if isinstance(v, dict)] for x in p['生']['主な事業内容']) else 'こちらで付けた名前'
def moto_hidari(p, q):
    """左の帯の名前のもと。シートの行の名前か財源の名前と同じ字なら、事業シート"""
    return '事業シート' if q['n'] in [x for y in p['行'] for x in (y['名前'], y['財源']) if x] else 'こちらで付けた名前'
def kubaru40(W, T23, K24, zou):
    """返すもの：{ファイルの名前: (中身の説明, 行)}。zou：増減の欄の、額の段階の字"""
    kn = lambda p: p['会計']['会計名'].replace('(', '（').replace(')', '）'); num = lambda s: int(s) if s not in ('', None) else None; F = {}; HO = [('特別会計', T23), ('企業会計', K24)]; HP = [(s, p) for s, T in HO for p in T['事業']]
    def kaikei(s, T, k):
        su = {}
        if s == '企業会計': su = {f"{kb['言葉'][:3]}{d}": x['額'] for kb in k['図'] for d, x in zip(('収入', '支出'), kb['側'])}; assert k['額'] == su['収益的支出'] + su['資本的支出']
        return {'年度': Y0, '会計の名前': k['名前'], '会計': k['会計名'], '財布': s, '額': k['額'], **{c: su.get(c) for c in ('収益的収入', '収益的支出', '資本的収入', '資本的支出')}, '議案番号': k['議案']['議案番号'], '予算書': T['予算書'], '予算書のページ': k['ページ']['歳出'] if s == '特別会計' else k['ページ'], '事業の数': len(k['事業']), 'アドレスの印': k['slug']}
    F['hoka_kaikei'] = ('別の財布の会計と勘定。1行＝1つの会計', [kaikei(s, T, k) for s, T in HO for k in T['会計']])
    F['hoka_jigyou'] = (f'別の財布の事業シート（特別会計{len(T23["事業"])}、企業会計{len(K24["事業"])}）。1行＝1枚のシート。額は hoka_jigyou_kingaku にある', [{'年度': Y0, '会計': kn(p), '事業番号': p['生']['事業番号'], '事業名': p['名前'], **{f'{x}{s}': re.sub(r'[　 ]+', ' ', p['生'][x][t]) if p['生'][x][t] else None for x in '款項目' for s, t in (('', '番号'), ('の名前', '名前'))}, '担当課': p['担当課'],
          **{f'{x}分野{s}': p['生']['総合計画'][x + '分野'][t] for x in ('政策', '施策') for s, t in (('の番号', '番号'), ('', '名前'))}, 'つなぎ方': None, 'まとまりの番号': None, '原本': p['url'], '原本のページ': p['p'][0]} for _, p in HP])
    F['hoka_jigyou_kingaku'] = ('別の財布の事業シートの金額。1行＝事業×行×額の年度×段階', [{'載っていたシートの年度': Y0, '会計': kn(p), '事業番号': p['生']['事業番号'], '行': y, '財源の名前': g['財源の名前'], '額の年度': v['年度'], '額の段階': zou if v['段階'] == '増減' else v['段階'], '原本の見出し': v['原本の見出し'], '額': v['数']} for _, p in HP for y, g in p['生']['金額'].items() for v in g.values() if isinstance(v, dict)])
    na = {k['印']: k['会計名'] for _, T in HO for k in T['会計']}; ban = lambda m: {f'{x}{s}': m[x][t] for x in '款項目' for s, t in (('', '番号'), ('の名前', '名前'))}
    for f, moto, d in (('hoka_moku', 'tokubetsu_saishutsu.json', '歳出'), ('hoka_sainyuu', 'tokubetsu_sainyuu.json', '歳入')):
        F[f] = (f'特別会計の予算書の{d}。1行＝1目', [{'年度': Y0, '会計': na[q['印']], **ban(m), **{c: m[c]['数'] for c in ('本年度', '前年度', '比較')}, '予算書のページ': m['ページ'][0]} for q in g_(moto) for m in q['目']])
    F['kigyou_moku'] = ('水道と下水道の予算書の明細。1行＝1目', [{'年度': Y0, '会計': na[q['印']], '区分': m['区分'], '収入か支出か': m['収入支出'], **ban(m), **{c: m[c]['数'] for c in ('本年度', '前年度', '比較')}, '予算書のページ': m['ページ'][0] if isinstance(m['ページ'], list) else m['ページ']} for q in g_('kigyou_meisai.json') for m in q['行'] if m['段'] == '目'])
    F['kaikei_no_aida'] = ('会計の間で動くお金。1行＝払う会計×受ける会計×名目', [{'年度': Y0, '払う会計': r['から'], '受ける会計': r['へ'], '払う側の字': r['払う側の字'], '払う側の額': num(r['払う側の額']), '受ける側の字': r['受ける側の字'], '受ける側の額': num(r['受ける側の額']), '差（受ける側−払う側）': num(r['差（受ける側−払う側）']), '見方': r['見方']} for r in csv.DictReader(open(DH / 'kaikei_no_aida.csv', encoding='utf-8-sig'))])
    Z = [(s, p, kn(p), p['生']['事業番号']) for s, p in HP]; Z = [('一般会計', p, '一般会計', p['id']) for p in W['P'] if p['図']] + Z; L = []
    for s, p, k, i in Z:
        for w, X, f in (('左', p['図']['左'], lambda q, j: moto_hidari(p, q)), ('右', p['図']['右'], lambda q, j: moto_migi(p, q, j))):
            assert sum(q['額'] for q in X) == p['d'], (k, i); L += [{'年度': Y0, '財布': s, '会計': k, '事業番号': i, '左か右か': w, '順番': j + 1, '名前': q['n'], '額': q['額'], 'もと': f(q, j)} for j, q in enumerate(X)]
    F['zu'] = (f'事業のページの図の帯（{len(Z)}の事業）。1行＝帯1本', L); return F
# 「このデータについて」の「列の説明」に足すもの
def retsu40(F):
    R = F['hoka_jigyou'][1]; mai = [r for r in R if '、' in r['事業名']]; J = {r['事業番号'] for r in F['jigyou'][1]}; H = [r['事業番号'] for r in R]; onaji = sorted({i for i in H if H.count(i) > 1 or i in J}, key=int); ko, = [r for r in F['kaikei_no_aida'][1] if r['払う側の額'] is None]; assert onaji[0] in J and onaji[0] in H and all(r['事業番号'].isdigit() for r in mai)
    return [('会計、事業番号', f'事業番号は、会計が違うと、同じ番号があります（{len(onaji)}の番号）。たとえば {onaji[0]} は、一般会計にも、ほかの会計にもあります。hoka_ の付くファイルと zu では、会計と事業番号を組で使うと、1つに決まります。会計の字は、予算書の名前です。'),
            ('会計の名前、アドレスの印', '会計の名前は、予算ナビの画面で使っている呼び方で、市の呼び方ではありません。アドレスの印は、会計と事業のページのアドレスに入っている字です。'),
            ('収益的収入・収益的支出・資本的収入・資本的支出', '企業会計の予算書の4つの計です。hoka_kaikei の「額」は、2つの支出を足した額です。特別会計には無いので、空です。'),
            ('つなぎ方、まとまりの番号（hoka_jigyou）', 'jigyou と列をそろえるためにあり、全部空です。別の財布の事業は、予算資料と結んでいません。'),
            ('事業名（hoka_jigyou）', f'1枚のシートにいくつかの事業が入っているものは、名前を「、」でつなぎ、番号は初めの1つです（{len(mai)}枚）。'),
            ('払う側・受ける側', f"同じお金が、2つの会計の予算書にどう書かれているかです。払う側の額と差が空の1行（{ko['受ける側の額']:,}千円）は、払う側の予算書に、同じ名前の行が見つからなかったものです。"),
            ('左か右か、順番（zu）', '左は「どこから来た？」、右は「何に使う？」です。順番は、図の上からの順です。1つの事業の左の計と右の計は、どちらも事業の額（市長査定額）と同じです。額が0円か、書かれていない事業には、図がありません。'),
            ('もと（zu）', '帯の名前が、どこから来たかです。「事業シート」と「予算書」は、その資料の字です。「こちらで付けた名前」は、予算ナビが付けた呼び方です。額は、市の資料の額か、それを足し引きしたものです。「個票」は、額を事業シートの主要事業個票から取った帯で、名前はこちらで付けました。「残り」は、事業の額から、内訳の額の計を引いた額です。'),
            ('年度、つなぎ方（nagare）', f'年度は、額の年度です。つなぎ方が「{NAI}」の行は、その年度の事業シートに、同じ事業が見当たらないもので、額と議案は空です。つなぎ方の決まりは、上の「決算までの流れ」に書いています。'),
            ('最終予算、決算（nagare）', '事業シートの欄の額で、職員人件費を除いたものです。「最終予算と決算のシートの年度」が空の行は、欄のあるシートがまだ出ていないか、つながない年度です。'),
            ('問いの数、リンク（nagare）', '問いの数は、その年度の議案の、款の区切りの全部の数です。空は、質疑がまだ載っていないか、議案がまだ出ていないか、つながない年度です。リンクの先は、みらい議会＠高山市です。')]
