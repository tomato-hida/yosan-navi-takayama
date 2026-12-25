"""「自分の AI に聞く」でコピーする文を作る。数字と字は、全部、ページと同じデータから。サイトは AI を動かさず、どこへも送らない。
手で書いたのは、AI への決まり（KIMARI15）、質問（SHITSUMON）、つなぎの言葉だけ"""
import re
MADE = 4000  # 全体の字の数の目安。超えるときは、市の文章を短くする
KIMARI15 = """これから、高山市の予算についての資料と、質問を送ります。
・下の「資料」に書いてあることだけを使って答えてください。
・資料に無いことは、「この資料からは分かりません」と答えてください。数字を作らないでください。
・計算をしたときは、式と、使った数字を見せてください。
・この予算が良いか悪いかは、決めないでください。考えるための材料を並べてください。
・むずかしい言葉は、やさしく言いかえてください。"""
SHITSUMON = ['このお金は何に使うものか、小学生にも分かるように説明してください。',
             'このお金は、どこから来て、何に使われ、だれに払う予定ですか。数字を使って整理してください。',
             'この額が多いか少ないかを自分で考えるには、何と比べればよいですか。比べ方と、そのために足りない資料を教えてください。',
             '要求から査定までで額がどう動いたかを、資料にある数字だけで整理してください。',
             'ここに質問を書いてください：']
TSUZUKI = '（長いので、市の文章はここまでにしました。続きは、もとの資料で読めます。）'
SHITSU_TATE = ['この建物のお金を、やさしく説明してください。',
               'この中で、額の大きいものは何ですか。どこから来たお金でまかなっていますか。数字を使って整理してください。',
               'ほかの建物と比べると、このお金の大きさはどう見えますか。多いか少ないかを考えるには、何と比べればよいですか。足りない資料は何ですか。',
               'ここに質問を書いてください：']  # 町の絵の建物
SHITSU_ERABU = ['この組み合わせのお金を、やさしく説明してください。',
                'この中で、額の大きいものは何ですか。数字を使って整理してください。',
                'この組み合わせの大きさは、どう見えますか。多いか少ないかを考えるには、何と比べればよいですか。足りない資料は何ですか。',
                'ここに質問を書いてください：']  # 「選んで足す」で選んだ組み合わせ
NASHI = '書かれていません'; WAKARAN = 'この資料からは分かりません。'; HOKA_NAI = 'ほかに払う相手は、この資料からは分かりません。'
def hou(o):  # 使った法律の条（法令, 条, 取った日, URL）
    if isinstance(o, dict): return [(o['法令'], o['条'], o['取った日'], o['url'])] if o.get('資料') == '法令' else [x for v in o.values() for x in hou(v)]
    return [x for v in o for x in hou(v)] if isinstance(o, list) else []
def shiryou(o):  # 使った市の資料（名前, URL, ページ）
    if isinstance(o, dict): return [(o['資料'], o.get('url'), o['ページ'])] if '資料' in o and 'ページ' in o and o['資料'] != '法令' else [x for v in o.values() for x in shiryou(v)]
    return [x for v in o for x in shiryou(v)] if isinstance(o, list) else []
nendo = lambda s: re.sub(r'\bR(\d+)', r'令和\1年度', s)  # R6 → 令和6年度
YOMIKATA = ['資料の読み方：', '「書かれていません」は、0円という意味ではありません。', '額のかっこの中は、同じ額を読みやすく丸めたものです。計算には、千円の数字を使ってください。', '「どこから来たお金か」と「何に使うか」は、同じ額を2つの見方で分けたものです。たがいに足すと、二重になります。']
BUN15 = '（上の額のうちわけや、同じお金の額が、もう一度出てくることがあります。上の額に足さないでください。）'
PCT = '割合は四捨五入なので、足しても100％にならないことがあります。'
JUN = ['目的', '概要', '市長査定の考え方', '財務部査定の考え方', '担当課の予算要求ポイント']  # 市の文章の順。長くて切るときに、先に残すもの
tsunagi = lambda L: ''.join(b['文'] for b in L)

class Ai15:
    """v: 書き出しで使うもの（yomu, sen, man, total, WA, Y0, Y2, C7, GI, GK, SE, YS, JT, SR, ari, hi, hi4, toru）"""
    def __init__(s, **v): s.__dict__.update(v)
    def gaku(s, v): return NASHI if v is None else f'{v:,}千円（{s.yomu(v)}）'.replace('-', '−')
    def en(s, v): return f'{s.man(v):,}円' if s.man(v) else '0円' if not v else '1円未満'
    def nani(s, x): return ['1　何の資料か', f'高山市の{s.WA}の一般会計の当初予算（総額{s.yomu(s.total)}）のうち、{x}についての資料です。', '作った所：予算ナビ＠高山市。高山市の公式のサイトではありません。個人が、市が公開している資料から取り出したものです。', f'もとの資料を市のサイトから取った日：{s.toru}', *YOMIKATA]
    def doko(s, z, moto):
        L = ['4　どこから来たお金か']
        for q in z['左'] if z else []: L.append(f"{q['n']}：{s.gaku(q['額'])}、{q['％']}。市の書き方：{moto(q['n'])}")
        return L + ([PCT] if len(L) > 2 else []) if z else L + ['額が0円か、書かれていないので、ありません。']
    def nani_ni(s, z):
        L = ['5　何に使うか']
        if not z: return L + ['額が0円か、書かれていないので、ありません。']
        if z.get('分け方') == '1本': return L + [f"{z['右'][0]['n']}：{s.gaku(z['右'][0]['額'])}、{z['右'][0]['％']}"] + (['事業シートの「主な事業内容」で、額が書かれている行は、この1つだけです。'] if z.get('シートの1行') else [])
        return L + [f"{q['n']}：{s.gaku(q['額'])}、{q['％']}" + (f"。中身：{q['中身']}" if q.get('中身') else '') for q in z['右']] + ([PCT] if len(z['右']) > 1 else []) + ([z['注']] if z.get('注') else [])
    def gikai(s, kan, L):
        g = s.GK[kan]; G = s.GI
        return L + [f"議会：予算の議案は{G['議案番号']}「{G['件名']}」。{s.hi4(G['議決の日'])}に{G['結果']}。", f"委員会の質疑の区切り「{g['名前']}」の問いの数：{g['問い']}問。これは区切り全部の数で、このお金だけについての数ではありません。", f"質疑を読む所（みらい議会＠高山市。予算ナビと同じ個人が作るサイトで、市や市議会の公式のサイトではありません）：{g['url']}"]
    def houritsu(s, *o):
        d = {}
        for a, b, t, u in dict.fromkeys(x for y in o for x in hou(y)): d.setdefault((a, t, u), []).append(b)
        return ['9　法令の根拠', *[f"{a}　{'、'.join(dict.fromkeys(b))}（{s.hi4(t)}に取った。{u}）" for (a, t, u), b in d.items()]] if d else []
    def moto(s, L):
        d = {}
        for a, u, p in L:
            if u: d.setdefault((a, u), []).append(int(p))
        return ['もとの資料', *[f"{a}　{'・'.join(map(str, sorted(set(p))))}ページ（{u}）" for (a, u), p in d.items()]]
    def matome(s, dan, bun, Q=SHITSUMON):
        """段をつなぐ。bun（市の文章）は、全体が MADE 字に入るまで。質問は、いちばん長いもので数える"""
        def tsu(D):
            n = 0; o = []
            for d in D:
                if not d: continue
                n += 1; o.append('\n'.join([f"{n}　{re.sub(r'^[0-9]+　', '', d[0])}", *d[1:]]))
            return KIMARI15 + '\n\n質問：\n' + '@@' + '\n\n資料：\n' + '\n\n'.join(o) + '\n'
        nagasa = lambda D: len(tsu(D)) - 2 + max(map(len, Q)); a, b = dan[:-1], dan[-1]
        if bun:
            H = '市の文章（市の事業シートの字のまま）'; t = '\n'.join([BUN15, *bun])
            if nagasa(a + [[H, t], b]) > MADE:
                nokori = MADE - nagasa(a + [[H, TSUZUKI], b]) - 1; t = t[:max(nokori, 0)]; k = max(t.rfind('\n'), t.rfind('。') + 1); t = (t[:k].rstrip() if k > 0 else ''); t = (t + '\n' if t else '') + TSUZUKI
            a = a + [[H, t]]
        return tsu(a + [b]).replace('@@', Q[0], 1)
    def bunshou(s, p):
        """市の文章。市の文章を入れる版だけ"""
        b = p['文章']
        if not b: return []
        g = lambda v: NASHI if v is None else f'{v:,}千円' if isinstance(v, int) else str(v); B = [(h, t) for h, t in b['文'] if t]; L = [f'{h}：\n{t}' for k in JUN for h, t in B if h == k]
        if b['内容']: L += ['主な事業内容：'] + [f"{r['新規・拡充の印'] or ''}{r['内容']}：{nendo(s.Y0)}の{b['見出し'][0] or '査定額'} {g(r['額'][3])}、{nendo(s.C7).replace(' ', 'の')} {g(r['額'][2])}" + (f"。{r['説明']}" if r['説明'] else '') for r in b['内容']]
        L += [f'{h}：\n{t}' for h, t in B if h not in JUN]
        for k in b['個票']:
            L += [f"主要事業個票「{k['内容']}」", f"目的：{k['目的'] or NASHI}", f"概要：{k['概要'] or NASHI}"]
            for d in k['段']:
                if not (d['額'] or d['経費'] or d['考え方'] or any(not re.fullmatch(r'\s*\[.*\]\s*', x) for t in d['本文'] for x in t.split('\n') if x.strip())): continue  # 見出しだけで中身の無い段
                L += [x for x in [f"{d['見出し']}" + ('：' + '、'.join(f'{a} {v}' for a, v in d['額']) + '（千円）' if d['額'] else ''), d['経費'] and '主な経費：' + d['経費'], d['考え方'], *d['本文']] if x]
        return [re.sub(r'\n{2,}', '\n', x) for x in L]
    def jigyou(s, p):
        z, e, m, y = p['図'], p['町の絵'], p['目'], p['予算資料']; se = s.SE.get(p['id']); G = {q['名前']: q['財源'] for q in p['行']}; H = p['行'][0]['額']
        KATA = {'市の一般のお金（一般財源）': '一般財源', '国のお金': '国費', '県のお金': '県費'}
        moto = lambda n: KATA[n] + (f"（{G[KATA[n]]}）" if G.get(KATA[n]) else '') if n in KATA else 'その他' + (f"（{G['その他']}）" if G['その他'] else '')
        D = [s.nani('1つの事業')]
        D.append(['事業'] + ([f"やさしい題：{p['題']}（予算ナビが付けた題）"] if p['題'] != p['名前'] else []) + [f"市の事業名：{p['名前']}", f"事業番号：{p['範囲'] or p['id']}", f"予算書の分け方：款「{m['款']['名前']}」、項「{m['項']['名前']}」、目「{m['名前']}」", f"担当課：{p['担当課']}"])
        D.append(['額', f"{s.WA}の額（市長の査定額）：{s.gaku(p['d'])}"] + ([f"一般会計の総額を1万円とすると：{s.en(p['d'])}"] if p['d'] is not None else []) + ['この額は、職員の人件費を除いた額です。'] + ([f"予算資料では「{y['名前']}」{s.gaku(y['本年度'])}です。" + (f"事業番号{'・'.join(y['仲間'])}の{len(y['仲間'])}つを合わせた額です。" if y['まとめて1つ'] else '事業シートの額と違います。')] if y and (y['額が違う'] or y['まとめて1つ']) else []))
        D.append(s.doko(z, moto)); D.append(s.nani_ni(z))
        w = [f"{q['n']}：{q['ha'] or WAKARAN}" for q in z['右'] if not q.get('分けた')] if z and any(q['ha'] for q in z['右']) else []; k = s.SK.get(p['id']); w = w or (z and z['だれ']) or ([] if k and e else [tsunagi(se['だれに払う'])] if se else [e['だれに払う']['文']] if e else [WAKARAN]); nai = k and w == [WAKARAN]; D.append(['だれに払うか', *([] if nai else w), *([k['見出し'] + '：', *[f'{a}　施設：{b}' for a, b in k['団体']], *[x for x in (k['ほか'], k['額'], k['説明'], nai and HOKA_NAI) if x]] if k else [])])
        D.append(s.gikai(m['款']['名前'], ['どう決まったか', *[f'{n}：{s.gaku(H[i])}' for n, i in ((f'{nendo(s.Y2)}の最終予算', 0), (f'{nendo(s.Y2)}の決算', 1), (nendo(s.C7).replace(' ', 'の'), 2), (f'{nendo(s.Y0)}の課の要求額', 3), (f'{nendo(s.Y0)}の財務部の査定額', 4), (f'{nendo(s.Y0)}の市長の査定額', 5))], *[f'{a}（議案を見る所：{u}）' for a, u in (k['議案'] if k else [])]]))
        AI = '予算ナビが書いた説明です。AI が市の資料や国の法律をもとに下書きし、機械と別の AI で確かめました。市が書いたものではありません。'; T = []
        if se: q = se['市が減らせるか']; T = ['説明', AI, tsunagi(se['説明'] + se['足した1文']), 'だれのため：' + tsunagi(se['だれのため']), 'だれに払う：' + tsunagi(se['だれに払う']).replace('上の図に', '上の「だれに払うか」に'), '何でまかなう：' + se['何でまかなう']['文'] + tsunagi(se['何でまかなう'].get('法律', [])), f"市が減らせるか：{q['組']}" + ('。' + x if (x := tsunagi(q['文']).replace('この資料だけでは分かりません。', '') if q['組'] == 'この資料だけでは分かりません' else tsunagi(q['文'])) else '')]
        elif e:
            q = e['市が減らせる']; n = len(e['事業']); T = ['説明', AI] + ([f"次の説明は、この事業を含む{n}つの事業をまとめた「{e['名前']}」のものです。"] if n > 1 else []) + [tsunagi(e['文']), 'だれに払う：' + e['だれに払う']['文']] + ([f"市が減らせるか：{q['組']}。{tsunagi(q['文'])}"] if q else [])
        D.append(T); o = se or e; D.append(s.houritsu(o) if o else [])
        D.append(s.moto([('事業シート', p['url'], q) for q in p['p']] + ([('予算資料', s.SR, y['p'])] if y else []) + (shiryou(se) if se else [])))
        return s.matome(D, s.bunshou(p))
    def okane(s, z, M, MK=None):
        """事業シートの無いお金。z: 図、M: 予算書の目（書き出しのもとの形）、MK: 目のページなら、その目"""
        kyu = z['種類'] == '職員'; KATA = {'国のお金': '国庫支出金', '県のお金': '県支出金', '市が借りるお金': '地方債', '市の一般のお金（一般財源）': '一般財源', 'そのほかのお金': '地方債とその他'}; moto = lambda n: KATA.get(n, 'その他')
        D = [s.nani('職員の給料など、事業シートの無いお金' if kyu else '事業シートの無いお金')]
        D.append(['お金の名前', f"{z['名前']}（{z['小さく']}）", f"予算書の分け方：款「{z['款']}」、" + '、'.join(f"項「{m['項']['名前']}」目「{m['名前']}」" for m in M)] + (['予算書の番号：' + M[0]['番号の字'].replace(' ', '、')] if MK else []))
        L = ['額', f"{s.WA}の額：{s.gaku(z['額'])}", f"一般会計の総額を1万円とすると：{s.en(z['額'])}"]
        if kyu: L += ['この額は、引き算で出しました。下の目ごとに、予算書の目の額から事業シートの額の計を引き、残りを足したものです。市の資料に、この額がそのまま書かれているわけではありません。'] + (['残りが0千円の目は、予算書の額と、事業シートの額の計が同じ目です。'] if any((m['本年度'] or 0) == (m['事業の計'] or 0) for m in M) else []) + [f"{m['項']['名前']}・{m['名前']}：{m['本年度'] or 0:,}千円 − {m['事業の計'] or 0:,}千円 ＝ {(m['本年度'] or 0) - (m['事業の計'] or 0):,}千円" for m in M]
        elif MK: L += [f"前の年度の当初予算：{s.gaku(MK['前年度'])}", f"前の年度の当初予算との差：{s.gaku(MK['比較'])}", '予算書の額です。']
        else: L += [f"{len(M)}つの目の額を足したものです。"] + [f"{m['項']['名前']}・{m['名前']}：{s.gaku(m['本年度'])}" for m in M]
        D += [L, s.doko(z, moto) + (['この額も、財源ごとに、同じ引き算で出しました。'] if kyu else []), s.nani_ni(z), ['だれに払うか', *(z['だれ'] or [WAKARAN])]]
        D.append(s.gikai(z['款'], ['どう決まったか', '課の要求額と、財務部・市長の査定額は、この資料にはありません。要求から査定までの額の動きは、分かりません。']))
        D.append(['説明', '予算ナビが書いた説明です。AI が市の資料をもとに下書きし、機械と別の AI で確かめました。市が書いたものではありません。', z['文']])
        J = [('予算書', s.YS, m['p'][0]) for m in M] + ([('財源充当表', s.JT, MK['充当'][0]['p'])] if MK and MK['充当'] else [])
        if MK and MK['充当']: D.append(['充てた財源の一覧（財源充当表）', *[f"{e['歳入']['款']['名前']}・{e['説明']}：{s.gaku(e['額'])}" for e in MK['充当']]])
        if MK and MK['節']: D.append(['予算書の節の額（種類で分けた額）', '上の「額」と同じお金を、種類で分けたものです。', *[f"{q['名前']}：{s.gaku(q['額'])}" for q in MK['節']]])
        D.append(s.moto(J)); return s.matome(D, [])
    def erabu(s, o, page):
        """「選んで足す」の文のうち、何を選んでも変わらない所。選んだものの一覧と計は、画面の app.js（aiBun）が足す。o: 町の絵のもと、page: 市のページ"""
        f = lambda v: f'{v:,}千円、{s.en(v)}'; B = sorted(o['建物'], key=lambda x: -x['額（千円）']); K = sorted(o['絵にない款'], key=lambda x: -x['額（千円）']); assert sum(x['額（千円）'] for x in B + K) == s.total
        return {'q': SHITSU_ERABU, 'made': MADE, 'kimari': KIMARI15,
                'nani': ['何の資料か', f'高山市の{s.WA}・一般会計・当初予算から、見る人が選んだお金の資料です。年度が始まる前に決めた予算です。使ったあとの決算ではありません。', '選んだのは、予算ナビの画面を見る人です。予算ナビや市が決めた分け方ではありません。', '作った所：予算ナビ＠高山市。高山市の公式のサイトではありません。個人が、市が公開している資料から取り出したものです。', f'もとの資料を市のサイトから取った日：{s.toru}'],
                'kurabe': ['一般会計の総額と、9つの建物の額', f'一般会計の総額：{s.gaku(s.total)}。これを1万円としています。', '予算ナビの町の絵では、予算書の款1つを、1つの建物にしています。'] + [f"・{x['名前']}（{x['款']}）：{f(x['額（千円）'])}" for x in B] + [f"・絵にない分（{'、'.join(x['款'] for x in K)}）：{f(sum(x['額（千円）'] for x in K))}"],
                'yomi': ['資料の読み方', YOMIKATA[1], YOMIKATA[2], '「◯円」とだけ書いた額は、一般会計の総額を1万円としたときの額です。計は、千円の額を足してから置きかえました。1円より下を丸めたので、「◯円」を足した数と、1円ほど合わないことがあります。', '事業の額は、市の事業シートの額（市長の査定額）です。職員の人件費は入っていません。', '建物の額は、予算書の額です。職員の人件費も入っています。選んだお金は、建物か「絵にない分」の額の中に、もう入っています。たがいに足すと、二重になります。', '事業の名前は、市の事業名です。かっこの中は、入っている建物です。建物の名前は、予算ナビが付けた名前です。'],
                'ys': s.YS, 'page': f'市の事業シートなどがある市のページ（{page}）'}
    def tatemono(s, t, o, K, M, page, made=MADE):
        """町の絵の建物1つ。t: 建物、o: 町の絵のもと（machi.json）、K: 款（款の名前→額と財源）、M: この款の目、page: 事業シートの一覧のある市のページ。市の文章と、AI が書いた説明は入れない"""
        n = lambda v: f'{v:,}千円'; f = lambda v: f'{n(v)}、{s.en(v)}'; k = K[t['款']]; ALL = 'この建物の'
        KATA = (('一般財源', '市の一般のお金（一般財源。使い道が決められていないお金）'), ('国庫支出金', '国のお金（国庫支出金）'), ('県支出金', '県のお金（県支出金）'), ('地方債', '市が借りるお金（地方債）'), ('その他', 'そのほかのお金（予算書の「その他」）'))
        d = {}; az = {}; modoru = 0  # modoru: 預けたお金が戻る収入（歳入の目の名前が「…預託金元利収入」のもの。財源充当表の説明は「預託金」を略すことがある）
        for m in M:
            for e in m['充当']:
                r = e['歳入']['款']['名前']
                if r in ('国庫支出金', '県支出金', '市債'): continue
                d[r] = d.get(r, 0) + e['額']; b = e['説明']; yt = '預託金' in e['歳入']['名前']; modoru += e['額'] if yt else 0
                if r == '市税' or yt: az.setdefault(r, {}); az[r][b] = az[r].get(b, 0) + e['額']
        zai = ['どこから来たお金か', '款の全体で足した額です。どの絵に、どのお金が使われるかは、ここでは分けていません。'] + [f'{na}：{f(k[c])}' for c, na in KATA if k[c]] + [f"計：{f(t['額（千円）'])}"]
        if d: zai += ['「そのほかのお金」のうちわけ（財源充当表から。上の額に足さないでください）：'] + [f'・{r}：{n(v)}' + (f"（{'、'.join(f'{b} {n(x)}' for b, x in sorted(az[r].items(), key=lambda q: -q[1]))}{'' if sum(az[r].values()) == v else ' を含む'}）" if r in az else '') for r, v in sorted(d.items(), key=lambda q: -q[1])]
        assert sum(d.values()) == (k['その他'] or 0) and sum(k[c] or 0 for c, _ in KATA) == t['額（千円）'] == k['本年度']
        TS = [e for g in t['看板'] for e in g['絵']]; matomeru = sorted((e for e in TS if not e.get('職員') and '入っている事業' not in e), key=lambda e: e['額（千円）']); azu = any(e['預けて戻る（千円）'] for e in TS); kyu = any(e.get('職員') for e in TS); sono = any('入っている事業' in e for e in TS); hoka = any(e['目'] for e in TS if 'だれに払う' in e and '目' in e)
        PJ = {p['id']: next(q for q in p['行'] if q['名前'] == 'その他') for m in M for p in m['事業']}
        azuke = lambda e: e['預けて戻る（千円）'] or sum(q['額'][5] for x in e.get('入っている事業', ()) for q in [PJ[x['番号']]] if '預託金元金' in (q['財源'] or ''))  # 「そのほか」は、中の事業のシートの、その他の財源が預託金の元金のもの
        assert sum(map(azuke, TS)) == modoru, (t['名前'], sum(map(azuke, TS)), modoru); modori = lambda v: f"（うち{n(v)}は、預けて戻る見込みのお金）" if v else ''
        if modoru: zai += [f'上のうちわけの諸収入のうち、市が預けたお金（預託金）が戻る分は、計 {n(modoru)}です。「絵の名前と額」に書いた「預けて戻る見込みのお金」の計と同じです。']
        def e_(N):  # N: まとめる絵の数（額の小さい方から）
            su = {id(e) for e in matomeru[:N]}; L = ['絵の名前と額', '看板ごとに、額の大きい順です。'] + ([f'文が長くなるので、額の小さい絵{N}つは、看板ごとに「小さい絵のまとめ」にしました。'] if N else [])
            for g in t['看板']:
                G = [(e['名前'] + (f"（予算書の額から事業シートの額を引いた数）" if e.get('職員') else '（絵にしていないものの合計）' if '入っている事業' in e else f"（{'、'.join(x['名前'] for x in e['事業'])}）" if e['事業'] else ''), e['額（千円）'], modori(azuke(e)) + (f"（うち職員の給料など {n(e['給料など（千円）'])}）" if e.get('給料など（千円）') else '')) for e in g['絵'] if id(e) not in su]
                x = [e['額（千円）'] for e in g['絵'] if id(e) in su]; G += [(f'小さい絵のまとめ（{len(x)}つ）', sum(x), modori(sum(azuke(e) for e in g['絵'] if id(e) in su)))] if x else []
                assert sum(v for _, v, _ in G) == g['額（千円）']; L += [f"［{g['名前']}］"] + [f'・{a}：{f(v)}{c}' for a, v, c in sorted(G, key=lambda q: -q[1])]
            return L
        B = sorted(o['建物'], key=lambda x: -x['額（千円）']); kara = lambda c: {'議会費': '議会', '予備費': '予備費', '災害復旧費': '災害の復旧'}[c]
        yomi = ['資料の読み方', YOMIKATA[1], YOMIKATA[2], '「◯円」とだけ書いた額は、一般会計の総額を1万円としたときの額です。1円より下を丸めたので、足すと1円ほど合わないことがあります。', '「どこから来たお金か」と、看板や絵の額は、同じお金を2つの見方で分けたものです。たがいに足すと、二重になります。',
                '建物と看板の額は、予算書の額です。絵の額は、市の事業シートの額です。' + ('ほかの会計へ渡すお金の絵は、予算書の額です。' if hoka else ''), '事業シートの額には、職員の人件費が入っていません。' + ('「職員の給料など」は、予算書の額から、事業シートの額を引いた数です。市の資料に、この額がそのまま書かれているわけではありません。' if kyu else 'この建物には「職員の給料など」の絵はありません。')] + (['「預けて戻る見込みのお金」は、市が預けて、あとで市に戻ってくる見込みのお金です。'] if azu else []) + ['この資料は、予算書の款ごとの分け方です。同じ目的のお金が、ほかの建物に入っていることがあります。', '建物・看板・絵の名前は、予算ナビが付けた名前です。絵の名前のうしろに、市の事業名をかっこで足しました。']
        def bun(N):
            return s.matome([
                ['何の資料か', f"高山市の{s.WA}・一般会計・当初予算の資料です。年度が始まる前に決めた予算です。使ったあとの決算ではありません。", '作った所：予算ナビ＠高山市。高山市の公式のサイトではありません。個人が、市が公開している資料から取り出したものです。', f'もとの資料を市のサイトから取った日：{s.toru}'],
                ['建物と、予算書の款', f"建物の名前：{t['名前']}", f"予算書の款の名前：{t['款']}", '予算ナビの町の絵では、予算書の款1つを、1つの建物にしています。'],
                ['額', f"{s.WA}の額：{s.gaku(t['額（千円）'])}", f"一般会計の総額を1万円とすると：{s.en(t['額（千円）'])}", f"置きかえ方：額 ÷ 一般会計の総額 {n(s.total)} × 1万円"],
                ['看板ごとの額', '看板は、建物の中の分け方です。'] + [f"{g['名前']}：{f(g['額（千円）'])}（予算書の項：{'、'.join(h['名前'] for h in g['項'])}）" for g in t['看板']] + [f"計：{f(t['額（千円）'])}"],
                e_(N), zai,
                ['ほかの建物の額', '町の絵の9つの建物：'] + [f"・{x['名前']}（{x['款']}）：{f(x['額（千円）'])}" + ('　←この建物' if x is t else '') for x in B] + ['絵にない分（町に建物が無いお金）：'] + [f"・{kara(x['款'])}（{x['款']}）：{f(x['額（千円）'])}" for x in sorted(o['絵にない款'], key=lambda x: -x['額（千円）'])] + [f'計：{f(s.total)}'],
                ['前の年度の当初予算の額', f"{nendo(s.C7).split()[0]}の{t['款']}：{s.gaku(k['前年度'])}", f"{nendo(s.C7).split()[0]}の一般会計の総額：{s.gaku(sum(x['前年度'] for x in K.values()))}", '予算書にある額です。前の年度との差の理由は、この資料にはありません。'],
                [x.replace('このお金だけ', 'この建物だけ' if len(s.GK[t['款']]['款']) > 1 else '1つの事業') for x in s.gikai(t['款'], ['議会'])], yomi,
                ['もとの資料', f"予算書　22ページと{min(p for m in M for p in m['p'])}〜{max(p for m in M for p in m['p'])}ページ（{s.YS}）"] + ([f"財源充当表（{s.JT}）"] if d else []) + [f'市の事業シートなどがある市のページ（{page}）']], [], SHITSU_TATE)
        for N in range(len(matomeru) + 1):
            x = bun(N)
            if len(x.rstrip()) - len(SHITSU_TATE[0]) + max(map(len, SHITSU_TATE)) <= made: return x
        raise AssertionError(('まとめても長い', t['名前'], len(x)))
