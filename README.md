# 予算ナビ＠高山市

岐阜県高山市の令和8年度の予算が、何に、どれだけ配分されているかを、自分で調べて比べられるサイトです。

サイト：https://tomato-hida.github.io/yosan-navi-takayama/

- 高山市の公式のサイトではありません。
- 個人が運営しています。政党が運営するものではありません。
- 配分の良し悪しは、評価していません。

## もとの資料

数字と、事業の説明などの字は、高山市が公開している予算の資料から、道具で取り出しました。

- 出典：高山市「令和8年度予算編成過程の公開」 https://www.city.takayama.lg.jp/shisei/1000060/1021690/1022971.html
- ほかの資料も入れた1つずつの住所は、`data` の中の `genpon_ichiran.csv` にあります。
- 市の PDF は、ここに入れていません。市のページで見てください。

## 入っているもの

| 場所 | 中身 |
|---|---|
| `docs` | サイト。GitHub Pages が配ります |
| `tools` | サイトを書き出す道具と、ページのひな形 |
| `data` | 市の資料から取り出したデータのうち、サイトの書き出しに使うもの |
| `setsumei` | 事業や町の絵の説明の文 |

市の PDF からデータを取り出す道具は、入れていません。

## 道具の流し方

Python 3.14 で動かしています。次は Windows の PowerShell の形です。

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python tools\kakidasu.py
```

`data` と `setsumei` を読んで、`docs` を作り直します。

## 権利

- こちらで書いた道具は MIT License です（`LICENSE`）。MIT License は、道具だけのものです。
- こちらで書いた説明の文（`setsumei` と、サイトの中のこちらで書いた文）は [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.ja) です。使うときは、名前を「とまと（予算ナビ＠高山市）」と書いてください。
- 市の資料から取り出した数字と字（`data` と、`docs` や `setsumei` などに出てくるもの）は、高山市のものです。MIT License にも CC BY 4.0 にも入りません。
- ほかの人のコードを元にした所があります。`THIRD_PARTY_LICENSES.md` を見てください。

## 作った人

とまと。作るのに、AI（Claude Code、Codex）を使いました。

まちがいの知らせ先：[誤りの報告・お問い合わせ](https://docs.google.com/forms/d/e/1FAIpQLSdvSNYJOoOjN9Foii-kVbao8jtbPhud2IxwcU7HiydCmO8_lw/viewform)
