"""事業のページに並べる、年度ごとの額（当初予算）と、前の年度にだけシートがある事業。前の年度と、その前の年度を見る。
額は、それぞれの年度の事業シートの市長査定額（千円）。事業番号だけでつなぐ。差や割合は作らない。前の年度のデータが無いときは None"""
import csv, json, re, unicodedata
from nendo import ROOT, n
KARA = '書かれていません'; NENSUU = 2  # いくつ前の年度まで見るか
soro = lambda s: re.sub(r'\s', '', unicodedata.normalize('NFKC', s or ''))
def utsuri(r):
    """市がシートに、ほかの事業の番号と「統合・移行・結合」を書いているときだけ、移った先とする。担当課の欄、無ければ財務部の欄"""
    return next((t for t in (r['担当課の予算要求ポイント'], r['財務部査定の考え方']) if t and re.search(r'\d{5}[^\n]*(統合|移行|結合)', t)), None)
def nen(m, P, atarashii, kyuu):
    """m 年度の1年分。P: この年度の事業の並び。atarashii: m より新しい年度の {番号: 年度の名前}。kyuu: m より新しい年度の「(旧)」のシート {番号: シート}"""
    DM = ROOT / 'data' / f'r{m}'
    if not (DM / 'jigyou_sheet_ippan.json').exists(): return None
    st = json.loads((ROOT / 'tools/nendo_settei.json').read_text(encoding='utf-8'))[f'r{m}']
    G = {r['ファイル名']: r for r in csv.DictReader(open(DM / 'genpon_ichiran.csv', encoding='utf-8-sig')) if r['結果'] == 'ok'}
    R = [r for r in json.loads((DM / 'jigyou_sheet_ippan.json').read_text(encoding='utf-8')) if '金額' in r]
    for r in R: r['額'] = next(v['数'] for v in r['金額']['歳出事業費']['額'] if (v['年度'], v['段階']) == (f'R{m}', '市長査定額'))
    kaz = [r['事業番号'] for r in R]; kyu = [r for r in R if kaz.count(r['事業番号']) > 1 and '旧' in (r['ページ下の字'] or '')]  # 同じ番号が2枚あるときは、紙の下に「(旧)」とあるほうを外す
    B = {r['事業番号']: r for r in R if not any(r is k for k in kyu)}; assert len(B) + len(kyu) == len(R)
    # 新しい年度で「(旧)」のシートと名前が同じなら、その番号は、いまは別の事業に使われている。いまの事業とはつながず、一覧に出す
    BETSU = {i: r for i, r in B.items() if i in kyuu and soro(kyuu[i]['事業名']) == soro(r['事業名'])}; B = {i: r for i, r in B.items() if i not in BETSU}
    J = {}
    for p in P:
        r = B.get(p['id'])
        J[p['id']] = {'前': None if r is None else r['額'], 'シート': r is not None, '前の名前': r['事業名'] if r and soro(r['事業名']) != soro(p['名前']) else None, 'url': r and G[r['原本']]['URL'], 'p': r and r['ページ'][0]}
    dake = []
    for i in sorted(set(B) - set(atarashii) | set(BETSU)):
        r = BETSU.get(i) or B[i]; k = kyuu[i] if i in BETSU else None
        dake.append({'番号': i, '名前': r['事業名'], '額': r['額'], '移った先': utsuri(k or r), '別': k and {'年度': k['年度'], '名前': k['いまの名前']}, 'url': G[r['原本']]['URL'], 'p': r['ページ'][0]})
    hi = sorted({r['取った日時'][:10] for r in G.values()}); assert len(hi) == 1; W = f'令和{m}年度'
    return {'印': f'r{m}', '番号': set(B), '旧シート': {r['事業番号']: {**r, 'いまの名前': B[r['事業番号']]['事業名']} for r in kyu}, 'J': J, 'だけ': dake, '旧': [{'番号': r['事業番号'], '名前': r['事業名'], 'ある年度': atarashii[r['事業番号']]} for r in kyu], '年度': W, '取った日': hi[0], 'ページ': st['原本のページ']['BASE'], 'ない': 'シートはありません'}
def yomikomi(P):
    """P: この年度の事業（id、名前、d）の並び"""
    aru = {p['id']: f'令和{n}年度' for p in P}; Y = []; kyuu = {}
    for m in range(n - 1, n - 1 - NENSUU, -1):
        y = nen(m, P, aru, kyuu)
        if y is None: break
        Y.append(y); aru = {**{i: y['年度'] for i in y['番号']}, **aru}; kyuu = {**y['旧シート'], **kyuu}
    if not Y: return None
    na = {}
    for p in P:  # 名前が違う年度。同じ名前の年度は1行にまとめる
        L = na[p['id']] = []
        for y in Y:
            b = y['J'][p['id']]['前の名前']; o = b and next((x for x in L if soro(x[1]) == soro(b)), None)
            if o: o[0].append(y['年度'])
            elif b: L.append([[y['年度']], b])
    return {'年': Y, '名前': na, '別の番号': [d['番号'] for y in Y for d in y['だけ'] if d['別']], 'から': KARA}
