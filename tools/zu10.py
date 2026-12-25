"""事業のページの頭の図「お金の通り道」の中身を作る。額は事業シート、名前は町の絵（setsumei/<年度>/machi.json）か事業シートの欄から。
作った文は、だれに払うか（HARAU）と、財源のやさしい呼び方（YASASHII）だけ。どちらも、もとの文と財源の名前の言いかえ"""
import re
from yosan38 import KYUSHOKU, chu38
KUNI, KEN, IPPAN, KARI = '国のお金', '県のお金', '市の一般のお金（一般財源）', '市が借りるお金'
# 「その他」の財源の名前（事業シート）→ やさしい呼び方。上から順に、最初に当たったもの
YASASHII = [(r'基金利子', '貯金の利子'), (r'ふるさと基金', 'ふるさと納税の貯金'), (r'福祉健康基金', '福祉や健康の貯金'), (r'夢・?まちづくり基金', 'まちづくりの貯金'), (r'公共施設整備基金', '公共施設の貯金'), (r'ごみ処理施設整備基金', 'ごみの施設の貯金'), (r'減債基金', '返済のための貯金'), (r'緑の基金繰入', '緑の貯金'), (r'緑の基金', '緑の基金の収入'), (r'スポーツ振興基金', 'スポーツの基金の収入'),
            (r'地方債|市債|事業債', KARI), (r'宿泊税', '宿泊税'), (r'寄附金', '寄附'), (r'預託金元金', '預けたお金が戻る分'), (r'貸付金元金', '貸したお金が戻る分'), (r'都市計画税', '都市計画税'), (r'介護保険事業特別会計', '介護保険の会計からのお金'), (r'特別会計繰入金', '市の別の会計のお金'), (r'保険金', '保険から入るお金'), (r'入湯税', '入湯税'), (r'原因者工事', '工事の原因の人の負担'),
            (r'デジタル基盤', 'デジタルの仕組みを変える事業の収入'), (r'弁償金', '弁償のお金'), (r'売払|販売', '物を売ったお金'), (r'学校施設移転補償', '学校の移転の補償金'), (r'白川村受託', '白川村からの仕事代'), (r'受託', '頼まれた仕事の収入'), (r'白川村', '白川村から受け取るお金'), (r'千代田区', '千代田区から受け取るお金'), (r'公平委員会共同設置', '公平委員会の共同運営の収入'), (r'職員派遣', '職員を派遣する事業の収入'), (r'日本スポーツ振興センタ', '日本スポーツ振興センターのお金'),
            (r'外国青年招致', '外国の若者を招く事業の収入'), (r'広告事業', '広告の収入'), (r'文化振興事業', '文化の事業の収入'), (r'優良雌牛', '雌牛の事業の収入'), (r'軽度生活援助|短期宿泊', '生活の手助けや宿泊の収入'), (r'ひとり親.*支援', 'ひとり親家庭の支援の収入'), (r'農業者年金', '農業者年金の仕事の収入'), (r'公園施設災害復旧', '公園を直すために入るお金'), (r'退職報償|公務災害', '退職の報償や公務災害の補償'), (r'高速救急', '高速道路の救急の収入'),
            (r'市有林整備', '市の森の事業の収入'), (r'保健介護', '保健・介護の収入'), (r'指定管理事業|維持管理適正化', '施設の管理の収入'), (r'過年度収入', '前の年度の収入'),
            (r'保護者負担', '保護者が払うお金'), (r'利用者負担', '利用する人が払うお金'), (r'老人保護費', '老人ホームの費用の負担金'), (r'消防手数料', '消防の手数料'), (r'消防施設等使用料', '消防施設などの使用料'), (r'母子生活支援施設費負担金', '母子を支える施設の負担金'), (r'養育医療負担金', '養育医療の負担金'), (r'土地改良事業費分担金', '土地改良の分担金'), (r'地元分担金', '地元が分担するお金'), (r'負担金|分担金', '分担して出すお金'), (r'占用料', '場所を使う料金'), (r'貸付収入', '借りる人が払うお金'), (r'使用料|使用雑入|放牧料', '使う人が払うお金'), (r'家畜診療|診療費等手数料', '家畜の診療などの収入'), (r'人工授精等手数料', '人工授精の手数料'), (r'畜犬登録', '犬の登録の手数料'), (r'駐車場.*協力金', '駐車場の協力金'), (r'手数料', '手数料'), (r'.', 'そのほかの収入')]
def sonota(na):
    """財源の名前 → 20字までの呼び方。2つまで並べ、残りは「など」"""
    if not na: return 'そのほかのお金'
    L = []; q = [x for x in re.split(r'[、\s　]+', re.sub(r'等$|ほか$', '', na.strip()).strip()) if x and x not in ('等', '10/100')]
    for x in q:
        y = next(b for a, b in YASASHII if re.search(a, x)); L += [y] if y not in L else []
    if KARI in L[2:]: L.remove(KARI); L.insert(1, KARI)  # 借りるお金は「など」に隠さない
    ato = 'など' if len(L) > 2 or re.search(r'等\s*$|ほか$', na) else ''
    if len(L) > 1 and all(x.endswith('の貯金') for x in L[:2]) and len(L[0][:-3] + 'と' + L[1][:-3] + 'の2つの貯金' + ato) <= 20: return L[0][:-3] + 'と' + L[1][:-3] + 'の2つの貯金' + ato  # 2つの貯金は、両方の名前を出す
    if len(L) > 1 and len(L[0] + 'と' + L[1] + ato) <= 20: return L[0] + 'と' + L[1] + ato
    return L[0] + ('など' if (len(L) > 1 or ato) and not L[0].endswith('など') else '')
# 中身ごとの払う先。町の絵の「だれに払う」の文の中で、中身の名前か額とつながるものだけ（帯の順。None は書かない）
HARAU = {'32200': ['市内の私立保育園', '小規模な保育の施設、市外の園など'], '21580': ['お礼の品を用意する事業者', '受付の仕事をする事業者', None], '21600': ['バスの運行を頼んだ相手', '送迎をする地域の団体', None], '21005': ['まちづくり協議会', '町内会など'], '72500': ['除雪の業者', '工事をする会社', '機械を売る会社など'],
         '42200': ['集めて運ぶ仕事を頼んだ相手', None], '62170': ['観光の組織', '観光客を呼ぶための協議会など'], '62160': ['補助金を受ける人', '各種の協議会、警備の会社など'], '61140': ['県の保証協会', '店や会社を始める人', None], '61145': ['県の保証協会', None], '61155': ['運営を任された団体など', '設計や工事をする会社'], '61120': ['まちづくり会社', '商店街など', None], '61150': ['仕事場をつくる会社、借りる会社', '事務所や共同の仕事場を開く人など'], '51310': ['動物をつかまえる人', '柵を付ける人', None], '81200': ['消防団の人', '消防団をやめる人', None], '62200': ['運営を任された団体', '工事をする会社']}
ZENTAI = {'22200': ['調べる仕事を頼んだ相手', '集める仕事を頼んだ相手', '税を返してもらう人など'], '72200': ['修理の工事をする会社', '点検やそうじを請け負う会社'], '42220': ['ごみを掘り出して運ぶ会社など'], '54120': ['手入れをする地域のグループ'], '31600': ['市町村が集まってつくる団体', '（岐阜県後期高齢者医療広域連合）'], '31500': ['資料に書かれていません'], '52245': ['相手の名前は、資料に書かれていません'], '97100': ['お金を貸した相手', '（名前は、資料に書かれていません）'], '20860': ['市の基金', '（外の会社などへの支払いではありません）'], '62220': ['資料に書かれていません'], '95205': ['工事をする会社', '（飛騨建設と堀口工務店のグループなど）'], '95300': ['食材や燃料を売る会社など', '給食センターを運営する組合'], '32510': ['対象の子どもを育てる父か母', 'かわりに育てている人']}
# 「どこから来た？」の場面の、どの絵へつなぐか。財源の名前（事業シート）で決める。全部が同じ1つの絵に当たるときだけ。雑入・受託などの「そのほかの収入」や、「等」「など」が付くもの、2つの絵にまたがるものは、つながない
EKI = [(r'基金繰入金?$', 'chokin'), (r'地方債$|市債$|事業債$', 'kariru'), (r'^宿泊税$', 'shukuhaku'), (r'^入湯税$', 'nyuutou'), (r'^都市計画税$', 'toshi'), (r'寄附金$', 'kifu'), (r'(預託金|貸付金)元金(収入)?$', 'modoru'), (r'雑入', None), (r'(使用料|手数料|占用料|放牧料|分担金|負担金|（利用者負担金）)$', 'tsukau'), (r'^(物品売払収入|土地貸付収入|建物貸付収入)(（.+?[）)]|\(.+?[）)])?$', 'zaisan')]
KIMARI = {IPPAN: 'ippan', KUNI: 'kuni', KEN: 'ken', KARI: 'kariru', '宿泊税': 'shukuhaku', '入湯税': 'nyuutou', '都市計画税': 'toshi'}
def tsunagu(na, moto=()):
    """帯の名前と、もとの財源の名前（事業ごと）→ 場面の絵の番地。決まらなければ None"""
    if na in KIMARI: return KIMARI[na]
    if not moto or na.endswith('など') or any(not m or re.search(r'等\s*$|ほか', m) for m in moto): return None
    s = {next((b for a, b in EKI if re.search(a, x)), None) for m in moto for x in re.split(r'[、・\s　]+(?!まちづくり)', m.strip()) if x}
    return s.pop() if len(s) == 1 else None
def warau(i, bun):
    """「だれに払う」の文を、1つ20字までの行に分ける"""
    if i in ZENTAI: return ZENTAI[i]
    return [x.strip('。') for x in re.split(r'。|や?、', bun) if x]
NOKORI36 = 'シートに内訳が無い分'  # 事業の額 − 内訳の行の計
CHU36 = '「何に使う」の名前と額は、事業シートの「主な事業内容」のものです。'
CHU36N = '「シートに内訳が無い分」は、事業の額から、内訳の額の計を引いた額です。'
IRO36 = (0, 1, 2, 5, 6, 7, 8, 9, 10, 11, 12)  # 内訳の行の色（iro.css の --b0 など）。3（灰色）は「シートに内訳が無い分」だけ、4 は別の財布の「市の財布から来たお金」だけに使う
def ippon(naiyou, d):
    """事業シートの主な事業内容に、額のある行が1つだけで、その額が事業の額と同じとき、その行の字（シートの字のまま）。ちがうときは None。市の文章を入れない版でも使う"""
    N = [x for x in naiyou if x[1]]; return N[0][0] if len(N) == 1 and N[0][1] == d else None
def uchiwake(naiyou, d, na, ari):
    """右の帯の中身（一般会計・特別会計・企業会計で同じ）。naiyou: [[シートの行の字, 額]]、na: 分けられないときの名前。返すもの：([(名前, 額, 色)], 分け方, 図に足す印)
    額のある行を、額の大きい順に全部、シートの字のまま（切らない）。計が事業の額より小さければ、いちばん下に「シートに内訳が無い分」。計が事業の額より大きければ分けない（いまは無い）"""
    N = sorted((x for x in naiyou if x[1]), key=lambda x: -x[1]) if ari else []; s = sum(x[1] for x in N)
    if N and s <= d and (len(N) > 1 or s < d): return [(a, b, IRO36[i]) for i, (a, b) in enumerate(N)] + ([(NOKORI36, d - s, 3)] if s < d else []), '事業シート', {'注': CHU36 + (CHU36N if s < d else '')}
    i = ippon(naiyou, d); return [(i or na, d, 0)], '1本', {'シートの1行': bool(i)}
def wakeru38(i, e, naiyou, d, y):
    """こちらの名前の帯が、シートの行に当たらない2つの図の「ほか」を分ける。33200 は予算書の行（y）、95300 はシートの3行と残り。名前を付けた帯は、名前も額もそのまま"""
    B = e['何に使う']; te = B[:-1]; hoka = B[-1]['額（千円）']; assert B[-1]['名前'] == 'ほか'; na = lambda x: x['根拠'][0]['字'].rsplit(' ', 1)[0]
    if i == '33200':
        G = {a: b for a, b, _ in y['行']}; assert len(G) == len(y['行']) and all(G[na(x)] == x['額（千円）'] and x['根拠'][0]['資料'] == '予算書' for x in te); N = [(a, b) for a, b, _ in y['行'] if a not in map(na, te)]
        chu = '、'.join(f"「{x['名前']}」は予算書の「{na(x)}」" for x in te) + f"です。「何に使う」のほかの名前と、全部の額は、予算書（{y['ページ']}ページ）のものです。"
    else:
        G = {a: b for a, b in naiyou if b}; N = sorted(((a, G[a]) for a in KYUSHOKU['ほか']), key=lambda x: -x[1]); mu = next(x['額（千円）'] for x in te if x['名前'] == '給食費を無料にする'); s = sum(G[a] for a in KYUSHOKU['無料']); assert s != mu and set(G) - set(KYUSHOKU['ほか'] + KYUSHOKU['無料']) == {na(x) for x in te if x['名前'] != '給食費を無料にする'}
        chu = CHU36N + f'給食費を無料にする額は、主要事業個票の額です。事業シートの2行の計とは{abs(s - mu):,}千円違います。違うわけは、資料に書かれていません。'
    nai = hoka - sum(b for _, b in N); assert nai == 0 if i == '33200' else nai > 0, (i, nai)
    return [(x['名前'], x['額（千円）'], k) for k, x in enumerate(te)] + [(a, b, IRO36[len(te) + k]) for k, (a, b) in enumerate(N)] + ([(NOKORI36, nai, 3)] if nai else []), len(te), {'注': chu}
def wakeru37(i, e, naiyou, d, y38=None):
    """町の絵の字を使う図の右の帯。こちらで名前を付けた帯は、名前も額もそのまま。最後の「ほか」だけを、シートに名前がある行（シートの字のまま、額の大きい順）と「シートに内訳が無い分」に分ける。返すもの：([(名前, 額, 色)], 名前を付けた帯の数, 図に足す印)
    名前を付けた帯に入っている行は、町の絵の根拠の字で見分ける。帯の額が、入っている行の計と1つでも違えば止まる（二重にしないため）"""
    B = e['何に使う']; ima = [(x['名前'], x['額（千円）'], k) for k, x in enumerate(B)]
    if i in ('33200', '95300'): return wakeru38(i, e, naiyou, d, y38)
    if B[-1]['名前'] != 'ほか': assert all(x['名前'] != 'ほか' for x in B[:-1]), i; return ima, len(B), {}
    W = lambda s: re.sub(r'\s', '', s); G = {W(f'{a}{b:,}'): (a, b) for a, b in naiyou if b}; te = B[:-1]; assert len(G) == sum(bool(b) for _, b in naiyou), i; haitta = [[W(k['字']) for k in x['根拠']] for x in te]
    for x, L in zip(te, haitta): assert all(k in G for k in L) and sum(G[k][1] for k in L) == x['額（千円）'], (i, x['名前'])
    mi = [k for L in haitta for k in L]; assert len(mi) == len(set(mi)), i; N = sorted((v for k, v in G.items() if k not in mi), key=lambda v: -v[1]); s = sum(x['額（千円）'] for x in te) + sum(b for _, b in N); assert s <= d and len(te) + len(N) <= len(IRO36), i
    return ima[:-1] + [(a, b, IRO36[len(te) + k]) for k, (a, b) in enumerate(N)] + ([(NOKORI36, d - s, 3)] if s < d else []), len(te), {'注': CHU36N} if s < d else {}
def pct(v, d): return '1％未満' if v / d < .01 else '99％以上' if .99 < v / d < 1 else f'{int(v / d * 100 + .5)}％'
def migi38(y):
    """予算書の行だけで分ける図"""
    return [(a, b, IRO36[k]) for k, (a, b, _) in enumerate(y['行'])], '予算書', {'注': chu38(y), '中身38': [c for _, _, c in y['行']]}
def zu10(p, e, ari, naiyou, man, yomu, y38=None):
    """p: 事業、e: 町の絵（1つの事業だけの絵のとき。無ければ None）、naiyou: [[名前, 額]]（事業シートの主な事業内容。2本より多く分けるのは、市の文章を入れる版だけ。1行だけのときの字は、どちらにも出す）。20字までの決まりは、財源の呼び方と、こちらが作った名前（町の絵の字）だけ。シートの字は切らない"""
    d = p['d'] or 0; g = {q['名前']: q for q in p['行']}; v = lambda k: g[k]['額'][5] or 0
    if not d: return None
    so = next((x['名前'] for x in e['どこから'] if x['財源'] == ['その他']), None) if e else None
    so = so if so and len(so) <= 20 else sonota(g['その他']['財源'])  # 町の絵の呼び方が20字より長いときは、財源の名前から短く作る
    L = [(IPPAN, v('一般財源')), (KUNI, v('国費')), (KEN, v('県費')), (so, v('その他'))]; L = sorted((x for x in L if x[1]), key=lambda x: -x[1]); assert sum(x[1] for x in L) == d, p['id']
    if e: R, te, shirushi = wakeru37(p['id'], e, naiyou, d, y38); kata = '町の絵'
    else: R, kata, shirushi = migi38(y38) if y38 else uchiwake(naiyou, d, p['名前'], ari); te = 0  # te：こちらで名前を付けた帯の数
    assert sum(x[1] for x in R) == d and all(x[1] > 0 for x in R), p['id']
    ha = HARAU.get(p['id']) if e else None; assert not ha or len(ha) == len(e['何に使う']), p['id']; ha = ha and ha[:te] + [None] * (len(R) - te); w = e and e['だれに払う']['文']
    f = lambda L, ha=None: [{'n': a, '額': b, '％': pct(b, d), '比': b / d * 100, '色': c, 'ha': ha[i] if ha else None} for i, (a, b, c) in enumerate(L)]
    o = {'左': [{**x, '絵': tsunagu(x['n'], [g['その他']['財源']])} for x in f([(*x, i) for i, x in enumerate(L)])], '右': f(R, ha), 'だれ': None if ha or not w else warau(p['id'], w), '分け方': kata, '円': man(d), **shirushi}
    for y, c in zip(o['右'], shirushi.get('中身38', [])): y['中身'] = c
    for y in o['右'][te:] if e else []: y['分けた'] = True  # 「ほか」を分けた帯。だれに払うかは、どこにも書かない
    for x in [y['n'] for y in o['左'] + o['右'][:te]] + [y['ha'] or '' for y in o['右']] + (o['だれ'] or []): assert len(x) <= 20, (p['id'], x, len(x))
    return o

def zue(MO, M, P, man):
    """事業シートの無い絵の図。返すもの：{目: 図}（目のページの頭）、{ファイル名: 図}（okane/ のページ。目が2つ以上の絵と、職員の給料など）、{絵の id(): くわしく見る の行き先}
    M: 予算書の目、P: 事業シート（どちらも額だけの形）。職員の給料などの財源は、看板の項の予算書の財源 − 事業シートの財源"""
    ZN = (('国庫支出金', KUNI), ('県支出金', KEN), ('地方債', '市が借りるお金'), ('その他', None), ('一般財源', IPPAN)); moku, okane, saki = {}, {}, {}
    f = lambda L, d: [{'n': a, '額': b, '％': pct(b, d), '比': b / d * 100, 'ha': None} for a, b in L]
    def tsukuru(e, na, sho, L, R, michi, **k):
        L = sorted((x for x in L if x[1]), key=lambda x: -x[1]); d = sum(x[1] for x in R); assert sum(x[1] for x in L) == d and all(x[1] > 0 for x in L + R), (na, L, R)
        o = {'絵': e['絵'], '名前': na, '小さく': sho, '左': [{**x, '絵': tsunagu(x['n'])} for x in f(L, d)], '右': f(R, d), 'だれ': [e['だれに払う']['文']], '円': man(d), '額': d, '道': michi + [[e['絵'], na, None]], '款': t['款'], **k}
        for x in [na] + [y['n'] for y in o['左'] + o['右']] + o['だれ']: assert len(x) <= 20, (na, x, len(x))
        return o
    for t in MO['建物']:
        for i, g in enumerate(t['看板']):
            MC = [['machi', '町', '../index.html'], [t['絵'], t['名前'], '../index.html#' + t['番地']], ['kanban', g['名前'], f"../index.html#{t['番地']}-{i}"]]; ko = {h['名前'] for h in g['項']}
            for e in g['絵']:
                R = [(x['名前'], x['額（千円）']) for x in e['何に使う']]
                if e.get('職員'):
                    ko2 = ko - {'繰出金', '上水道費', '下水道費'}; mm = [m for m in M if m['款'] == t['款'] and m['項'] in ko2 and (m['本年度'] or m['事業の計'])]; pp = [p for p in P if p['款'] == t['款'] and p['項'] in ko2]; s = lambda A, *c: sum(a[k] for a in A for k in c)
                    L = [(KUNI, s(mm, '国庫支出金') - s(pp, '国費')), (KEN, s(mm, '県支出金') - s(pp, '県費')), ('そのほかのお金', s(mm, '地方債', 'その他') - s(pp, 'その他')), (IPPAN, s(mm, '一般財源') - s(pp, '一般財源'))]; assert all(x[1] >= 0 for x in L), (g['名前'], L)
                    n = f"{t['番地']}-{e['id']}"; okane[n] = tsukuru(e, e['名前'], f"「{g['名前']}」の看板の分", L, R, MC, 種類='職員', 目=mm, 文=''.join(b['文'] for b in e['文']), 項=sorted(ko2), 款=t['款']); saki[id(e)] = f'okane/{n}.html'
                elif e.get('目'):
                    so = next((x['名前'] for x in e['どこから'] if x['財源'] == ['その他']), None); mm = [next(m for m in M if m['slug'] == k) for k in e['目']]; L = lambda A: [(b or so, sum(m[a] for m in A)) for a, b in ZN]; bun_ = ''.join(b['文'] for b in e['文'])
                    if len(mm) == 1: moku[mm[0]['slug']] = tsukuru(e, e['名前'], '予算書の目の名前：' + mm[0]['名前'], L(mm), R, MC, 種類='目', 文=bun_); saki[id(e)] = f"moku/{mm[0]['slug']}.html"; continue
                    n = f"{t['番地']}-{e['id']}"; saki[id(e)] = f'okane/{n}.html'; okane[n] = tsukuru(e, e['名前'], f'予算書の{len(mm)}つの目を合わせた額', L(mm), R, MC, 種類='目を合わせた', 目=mm, 文=bun_, 項=sorted({m['項'] for m in mm}), 款=t['款'])
                    for m in mm: a, = [x for x in R if x[1] == m['本年度']]; moku[m['slug']] = tsukuru(e, a[0], f"町の絵の「{e['名前']}」の1つ", L([m]), [a], MC + [[e['絵'], e['名前'], f'../okane/{n}.html']], 種類='目', 文=bun_)
    return moku, okane, saki
