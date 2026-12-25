"""年度の引数と、年度ごとに違うもの（原本のファイル名、ページ、金額の列）。どの道具も --nen r8 の形で年度を受け取る。"""
import csv, json, os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
if '--nen' in sys.argv[:-1]: _i = sys.argv.index('--nen'); os.environ['YOSAN_NEN'] = sys.argv[_i + 1]; del sys.argv[_i:_i + 2]  # 環境変数は、同時に動かす子の側へ渡すため
elif 'YOSAN_NEN' not in os.environ: sys.exit('年度を書いてください。例: python tools/20_site.py --nen r8')
NEN = os.environ['YOSAN_NEN']
_all = json.load(open(ROOT / 'tools/nendo_settei.json', encoding='utf-8'))
if NEN not in _all: sys.exit(f'{NEN} は tools/nendo_settei.json にありません。あるのは {"、".join(_all)}')
ST = _all[NEN]; n = int(NEN[1:]); WA = f'令和{n}年度'
DATA = ROOT / 'data' / NEN
Y0, Y1, Y2 = f'R{n}', f'R{n - 1}', f'R{n - 2}'  # その年度、前の年度、その前の年度
# 事業シートの金額の列：どの年度の、どの段階の、原本の見出し、同じ見出しの何番目か
RETSU = [(Y2, '最終予算', '最終予算', 0), (Y2, '決算', '決算(a)', 0), (Y1, '当初予算', '当初予算(c)', 0), (Y1, '最終予算', '最終予算', 1), (Y1, '決算', '決算(b)', 0),
         (Y1, '増減', '増減(b)-(a)', 0), (Y0, '要求額', '要求額', 0), (Y0, '財務部査定額', '財務部査定額', 0), (Y0, '市長査定額', '市長査定額(d)', 0), (Y0, '増減', '増減(d)-(c)', 0)]
nm = lambda y, d: f'{y} {d}'
KEY = [nm(y, d) for y, d, *_ in RETSU]
D, C, YK, ZM, ZG = nm(Y0, '市長査定額'), nm(Y1, '当初予算'), nm(Y0, '要求額'), nm(Y0, '財務部査定額'), nm(Y0, '増減')  # 市長査定額、前年度の当初予算、要求額、財務部査定額、(d)-(c)
def hiraku(recs):
    """道具の中で引きやすくする：額の並び → {'R8 市長査定額': {...}}。ファイルの形は変えない"""
    for r in recs:
        for g in r.get('金額', {}).values(): g.update({nm(v['年度'], v['段階']): v for v in g.pop('額')})
        for x in r.get('主な事業内容', []): x.update({nm(v['年度'], v['段階']): v for v in x.pop('額')})
    return recs
def J(f):
    o = json.load(open(DATA / f, encoding='utf-8')); return hiraku(o) if f == 'jigyou_sheet_ippan.json' else o
def C_(f): return list(csv.DictReader(open(DATA / f, encoding='utf-8-sig')))
