"""市が事業シートに書いた、2つ前の年度の実績・評価などの字（事業のページの「どう決まった？」の、その年度の並びの下のたたみ）。
字は、この年度の事業シートから取り出したまま。1字も変えず、まとめず、順も変えない。ここで決めたのは、欄を出す順と、欄の名前の出し方だけ。空の欄は出さない。全部の欄が空の事業は、たたみを出さない（None）。
1つ前の年度の欄は、まだどのシートも空なので、出さない（字が入ったら、下の assert で止まる）"""
from nendo import NEN, WA, Y0, Y1, Y2, n
KOTOWARI = '高山市が事業シートに書いた文です。予算ナビが書いたものでも、予算ナビの評価でもありません。'
RAN = ('事業実績', '評価等', '次年度以降の考え方'); ERABU = '印を付けて選ぶ欄'; SHIRUSHI = ('□', None)
NUKU = tuple(f'{Y2}の{k}' for k in (*RAN, 'チェック欄'))  # 「事業シートの文章」から外す見出し（下のたたみへ移したので、二重に出さない）
def yomu(r):
    """1枚のシート → {'欄': [[欄の名前, 字]], '印': [[印, 字]], '指標': [[指標の名前, [[年度, 原本の見出し, 字]]]]}"""
    H = {h['年度']: h for h in r['実績評価(Check)']}; h, ato = H[Y2], H[Y1]; assert '事業シートの2枚目' not in r, r['事業番号']
    assert not any(ato[k] for k in RAN) and all(c['印'] in SHIRUSHI for c in ato['チェック欄']) and not any(v['字'] for s in r['指標'] for v in s['値'] if v['年度'] == Y1), (r['事業番号'], f'{Y1}の欄に字がある')
    assert all(any(v['字'] for v in s['値'] if v['年度'] == Y2) for s in r['指標']), (r['事業番号'], f'{Y2}の実績が空の指標がある')
    return {'欄': [[k, h[k]] for k in RAN if h[k]], '印': [[c['印'], c['字']] for c in h['チェック欄'] if c['印'] not in SHIRUSHI and c['字']], '指標': [[s['名前'], [[v['年度'], v['原本の見出し'], v['字']] for v in s['値'] if v['字']]] for s in r['指標']]}
def yomikomi(P):
    """P：この年度の事業。→ {番号: たたみの中身か None}"""
    o = {}
    for p in P:
        d = yomu(p['生']); aru = any(d.values()); hyouka = any(k == '評価等' for k, _ in d['欄'])
        o[p['id']] = {**d, '年度': n - 2, '見出し': f'市が書いた、令和{n - 2}年度の実績{"と評価" if hyouka else ""}を読む', 'シート': f'{WA}の事業シート', 'p': p['p'][0], 'url': p['url']} if aru else None
    return o
def retsu(P, J, kn=lambda p: ('一般会計', p['id'])):
    """配るデータの jisseki。1行＝事業×欄（指標は、指標×年度）。kn(p) → (会計, 事業番号)"""
    o = []
    for p in P:
        d = J[p['id']]
        if not d: continue
        L = [(Y2, k, None, t) for k, t in d['欄']] + [(Y2, ERABU, None, t) for _, t in d['印']] + [(y, f'指標（{m}）', na, t) for na, V in d['指標'] for y, m, t in V]
        o += [{'載っていたシートの年度': Y0, **dict(zip(('会計', '事業番号'), kn(p))), '事業名': p['名前'], '年度': y, '欄': k, '指標の名前': na, '字': t, '原本': p['url'], '原本のページ': p['p'][0]} for y, k, na, t in L]
    return o
