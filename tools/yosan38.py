"""予算書の行で、右の帯（何に使う？）を分ける事業。額と名前は、全部 data/<年度>・data/<年度>_hoka の予算書のデータから取る（ここに額は書かない）。
SETSU：目の全部が、この事業のもの。節ごとに分け、細かい行を「中身」にそえる。GYOU38：目の中の、ここに書いた名前の行だけ。33200 は、町の絵の字の「ほか」を分けるための行"""
import json, re
from nendo import DATA, ST
JOKYO = ('給料', '職員手当等', '共済費')  # 事業シートの額に入っていない、職員の給料などの節
SETSU = {'20400', '21900', '32400', '33100', '91100', 'kaigo-12100', 'kouki-11100'}
GYOU38 = {'31140': ['行旅死亡人等保護援護費', '浮浪者等保護援護費'], '61130': ['地場産業総合振興事業補助金', '地場産業活性化対策事業補助金', '地場産業振興事業推進費補助金', '地場産業振興センター運営費補助金'], '33200': None}  # None：目の全部の行
# 95300：「ほか」に入れるシートの3行と、町の絵の「給食費を無料にする」（主要事業個票の額）に当たるシートの2行
KYUSHOKU = {'ほか': ['古川国府給食センター利用組合負担金（管理運営）', '県産農産物を活用した学校給食推進強化事業', '学校給食アレルギー対応代替弁当補助事業'], '無料': ['古川国府給食センター利用組合負担金（小中学校の給食費無償化等）', '高山市内6センター分 小中学校の給食費無償化']}
INJI = {'kaigo': '介護', 'kouki': '後期'}; _M = {}
def _moku(i, r):
    """事業シート r の款・項・目に当たる、予算書の目"""
    k = i.split('-')[0] if '-' in i else ''
    if k not in _M:
        if k: D = next(x for x in json.loads((DATA.parent / (DATA.name + '_hoka') / 'tokubetsu_saishutsu.json').read_text(encoding='utf-8')) if x['印'] == INJI[k])['目']
        else: D = json.loads((DATA / 'yosansho_saishutsu.json').read_text(encoding='utf-8'))['目']
        _M[k] = {tuple(m[x]['番号'] for x in '款項目'): m for m in D}
    m = _M[k][tuple(r[x]['番号'] for x in '款項目')]; W = lambda s: re.sub(r'[\s　]', '', s); assert W(m['目']['名前']) == W(r['目']['名前']), i; return m
def yosan38(i, r, d):
    """i: 事業の番号（特別会計は kaigo-12100 の形）、r: 事業シート、d: 事業の額。返すもの：None（分けない事業か、計が合わない事業）か {'行': [(名前, 額, 中身か None)]（額の大きい順）, 'ページ': '66・67', '除いた': 職員の給料などの節があったか}"""
    if i not in SETSU and i not in GYOU38: return None
    m = _moku(i, r); jo = False; L = []; P = set()
    for s in m['節']:
        v = s['金額']['数']; E = [(re.sub(r'[\s　]+', '', e['字']), e['金額'], e['ページ']) for e in s['説明'] if e['字']]
        if i in GYOU38:
            for a, b, p in E:
                if GYOU38[i] is None or a in GYOU38[i]: assert b, (i, a); L.append((a, b, None)); P.add(p)
            continue
        if s['区分'] in JOKYO: jo = True; continue
        if not v: continue
        assert len(E) < 2 or sum(b or 0 for _, b, _ in E) == v, (i, s['区分'])
        L.append((s['区分'] + (f'（{E[0][0]}）' if len(E) == 1 else ''), v, '、'.join(f'{a} {b:,}千円' for a, b, _ in E) if len(E) > 1 else None)); P |= set(s['ページ'])
    assert not GYOU38.get(i) or sorted(a for a, _, _ in L) == sorted(GYOU38[i]), i; L.sort(key=lambda x: -x[1])
    if sum(b for _, b, _ in L) != d: print('予算書の行の計が、事業の額と合わないので、分けない', i, sum(b for _, b, _ in L), d); return None
    return {'行': L, 'ページ': '・'.join(map(str, sorted(P))), '除いた': jo}
TAI39 = '職員退職手当基金積立負担金'  # 給料などの節は除くが、この行は事業シートの額に入っているので、図に出ている。注でことわる
def chu38(y): return f"「何に使う」の名前と額は、予算書（{y['ページ']}ページ）のものです。" + ('職員の給料などの行は、入れていません。' if y['除いた'] else '') + (f'{TAI39}は、事業シートの額に入っているので、入れています。' if y['除いた'] and any(TAI39 in f'{a}{c}' for a, _, c in y['行']) else '')
