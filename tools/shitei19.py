"""指定管理の文。画面（m.html）と「自分の AI に聞く」（ai15.py）が、同じ文を使う。中身は data/<年度>/shitei_kanri.json（74_shitei_deta.py）"""
import re
MIDASHI = '施設の運営を任せている団体（指定管理者）'
SETSUMEI = '指定管理者とは、市の施設の運営を、市議会の議決を経て任せている団体のことです。'
HOKA = 'ほかにも任せている施設があります。'
WAKERARENAI = '施設ごとには分けられません。'
LINK = 'この議案を見る（みらい議会＠高山市へ）'
def kesu(L):
    """「だれに払う？」の短い行から、指定管理者のことを言う行を消す。消した行に「など」があれば、残った最後の行へ移す（ほかにも相手がいる、という意味を落とさない）"""
    o = [x for x in L if not re.search('運営を任された団体(など)?$', x)]; nado = any(x.endswith('団体など') for x in L if x not in o)
    if o and nado and not o[-1].endswith('など'): o[-1] += 'など'
    return o
def bun(d, yomu):
    g = d['額']; G = d['議案']; hitotsu = not d['ほか'] and sum(len(x['施設']) for x in d['団体']) == 1
    moto = g and (f"予算書の「{g['目']}」にある指定管理の額" if g['もと'] == '予算書' else '事業シートにある指定管理の額')
    return {'見出し': MIDASHI, '団体': [[x['名前'], '、'.join(x['施設'])] for x in d['団体']], 'ほか': HOKA if d['ほか'] else '', '説明': SETSUMEI,
            '額': f"{moto}は、{yomu(g['額（千円）'])}です。{'' if hitotsu else WAKERARENAI}" if g else '',
            '議案': [[f"{'' if len(G) == 1 else '、'.join(x['施設']) + 'を'}任せる相手は、{x['市議会']}の市議会で決まりました（{x['番号']}、{x['結果']}）。期間は{x['から']}から{x['まで']}まで。", x['url']] for x in G]}
