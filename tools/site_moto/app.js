/* 次のものを元にした所があります： https://github.com/thunder-19900512/komoro-budget （コミット 39dbe4f の index.html）

MIT License

Copyright (c) 2026 Yuji Yamada

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE. */
'use strict';
(function () {
  var NEN = (location.pathname.match(/\/(r\d+)\/(?:[a-z]+\/)?[^\/]*$/) || [0, ''])[1], KEY = 'yosan-navi-erabi-' + NEN, R = (document.querySelector('.mikata a').getAttribute('href').match(/^(\.\.\/)*/) || [''])[0], D = window.YOSAN;
  // ---- 金額の書き方（tools/20_site.py と同じ） ----
  function com(n) { return String(n).replace(/\B(?=(\d{3})+$)/g, ','); }
  function yomu(n) {
    var a = Math.abs(n), t;
    if (a < 10) t = a ? com(a * 1000) + '円' : '0円';
    else { var m = Math.floor((a + 5) / 10), o = Math.floor(m / 10000), w = m % 10000; t = (o ? com(o) + '億' : '') + (w ? com(w) + '万' : '') + '円'; }
    return (n < 0 ? '−' : '') + t;
  }
  function sen(n) { return (n < 0 ? '−' : '') + com(Math.abs(n)) + '千円'; }
  function wari(a, b) { if (!b) return '－'; if (!a) return '0%'; var x = Math.abs(a / b * 100); return (a < 0 ? '−' : '') + (x < 0.05 ? '0.1%未満' : x.toFixed(1) + '%'); }
  function el(tag, at, kids) {
    var e = document.createElement(tag); at = at || {};
    Object.keys(at).forEach(function (k) { if (k === 'on') e.addEventListener('click', at[k]); else e.setAttribute(k, at[k]); });
    [].concat(kids === undefined ? [] : kids).forEach(function (c) { e.appendChild(typeof c === 'object' ? c : document.createTextNode(c)); }); return e;
  }
  function yen(n) { return n === null ? el('span', { 'class': 'kara' }, '－') : el('span', { 'class': 'yen' }, [el('b', {}, yomu(n)), ' ', el('small', {}, sen(n))]); }

  // ---- 選んだもの：{事業番号か、事業シートの無い目（m＋目の番号）: 'h'（含める）か 'k'（関連）}。同じ番号は1つしか持てない。年度ごとに分けて持つ ----
  var mem = {}, shared = null;
  function yomi(s) { var o = {}; (s || '').replace(/^#/, '').split('&').forEach(function (p) { var q = p.split('='); if (q[0] === 'h' || q[0] === 'k') (q[1] || '').split(',').forEach(function (i) { if (/^(\d+|m\d+(-(\d+|n))+)$/.test(i) && !o[i]) o[i] = q[0]; }); }); return o; }
  function kaki(o) { function f(k) { return Object.keys(o).filter(function (i) { return o[i] === k; }).sort().join(','); } return 'n=' + NEN + '&h=' + f('h') + '&k=' + f('k'); }
  function get() { if (shared) return shared; try { return yomi(localStorage.getItem(KEY)); } catch (e) { return mem; } }
  function set(o) { mem = o; shared = null; try { localStorage.setItem(KEY, kaki(o)); } catch (e) { } refresh(); }
  function oshi(id, k) { var o = Object.assign({}, get()); if (o[id] === k) delete o[id]; else o[id] = k; set(o); }
  function botan(id) { return el('span', { 'class': 'sel', 'data-id': id }, [el('button', { type: 'button', 'data-k': 'h' }, '含める'), el('button', { type: 'button', 'data-k': 'k' }, '関連として含める')]); }
  function refresh() {
    var o = get(), n = Object.keys(o).length;
    document.getElementById('kazu').textContent = n ? '（' + n + '）' : '';
    document.querySelectorAll('nav a[href$="erabu.html"],nav a[href*="erabu.html#"],a.ire[href*="erabu.html"]').forEach(function (a) { a.setAttribute('href', R + 'erabu.html' + (n ? '#' + kaki(o) : '')); });
    if (E) erabu();
    document.querySelectorAll('.sel button').forEach(function (b) { b.setAttribute('aria-pressed', String(o[b.parentNode.dataset.id] === b.dataset.k)); });
  }
  document.addEventListener('click', function (e) { var b = e.target.closest && e.target.closest('.sel button'); if (!b) return; var y = b.getBoundingClientRect().top; oshi(b.parentNode.dataset.id, b.dataset.k); if (E && b.isConnected) window.scrollBy(0, b.getBoundingClientRect().top - y); }); // 上の「選んだもの」がのびても、押したボタンの場所は動かさない

  // ---- 検索 ----
  var K = document.getElementById('kekka');
  function n1(s) { return s.normalize('NFKC').toLowerCase().replace(/[\s　]+/g, ''); }
  function sagasu(q) {
    var ws = q.normalize('NFKC').toLowerCase().split(/[\s　]+/).filter(Boolean); if (!ws.length) return null;
    var ataru = function (A) { var hit = []; A.forEach(function (p, ix) {
      var f = p.f.map(function (x) { return [x[0], n1(x[1]), x[1]]; });
      if (!ws.every(function (w) { return f.some(function (x) { return x[1].indexOf(w) >= 0; }); })) return;
      var at = f.filter(function (x) { return ws.some(function (w) { return x[1].indexOf(w) >= 0; }); });
      hit.push({ p: p, ix: ix, at: at, na: at.some(function (x) { return x[0] === '事業名'; }) });
    });
    return hit.sort(function (a, b) { return (b.na - a.na) || (a.ix - b.ix); }); };
    var na = function (x) { return ws.every(function (w) { return n1(x[1]).indexOf(w) >= 0; }); };
    return { ws: ws, hit: ataru(D.jigyou), toku: ataru(D.toku), moku: D.moku.filter(na), kou: D.kou.filter(na), sainyuu: D.sainyuu.filter(na), bunya: D.bunya.filter(na), nashi: D.nashi.filter(function (x) { return na([x.i, x.n]); }) };
  }
  window.yosanSagasu = D && sagasu;
  function fuda(u, n, b, ka, y, v) { // 札：名前、建物、担当の課、1万円に置きかえた額、本当の額。札の全部が、図のページへのリンク
    return el('li', {}, el('a', { href: u }, [el('b', { 'class': 'kn' }, n), el('span', { 'class': 'kb' }, b), el('span', { 'class': 'kk' }, ka),
      y === null ? el('span', { 'class': 'kh' }, '額は、書かれていません') : el('span', { 'class': 'ky' }, [el('small', {}, '1万円のうち'), ' ', el('strong', {}, y || !v ? com(y) + '円' : '1円未満')]),
      y === null ? '' : el('span', { 'class': 'kh' }, '本当の額は ' + yomu(v))]));
  }
  function fudaB(p) { // 別の財布（特別会計と企業会計）の事業の札。1万円には置きかえない
    var s = el('span', { 'class': 'kb betsu' }, '別の財布：' + p.kn); s.insertAdjacentHTML('afterbegin', D.saifu);
    return el('li', {}, el('a', { href: (p.d || 'tokubetsu') + '/' + p.i + '.html' }, [el('b', { 'class': 'kn' }, p.n), s, el('span', { 'class': 'kk' }, p.ka), el('span', { 'class': 'ky' }, [el('small', {}, '本当の額は'), ' ', el('strong', {}, yomu(p.v))])]));
  }
  if (K && D) {
    var q = new URLSearchParams(location.search).get('q') || ''; document.getElementById('q').value = q; var r = sagasu(q), jun = false;
    var deru = function () {
      K.textContent = ''; if (!r) return;
      var L = r.hit.slice(); if (jun) L.sort(function (a, b) { return (b.p.z[0] || 0) - (a.p.z[0] || 0) || a.ix - b.ix; });
      var P = [['項のページ', r.kou, 'kou/'], ['目のページ', r.moku, 'moku/'], ['財源のページ', r.sainyuu, 'zaigen/'], ['市の計画の分野', r.bunya, 'bunya/']].filter(function (g) { return g[1].length; });
      var B = r.toku.slice(); if (jun) B.sort(function (a, b) { return b.p.v - a.p.v || a.ix - b.ix; });
      if (!L.length && !r.nashi.length && !P.length && !B.length) { K.appendChild(el('p', { 'class': 'nakatta' }, '見つかりませんでした。別のことばで、ためしてください。')); return; }
      K.appendChild(el('h2', {}, '「' + q + '」で見つかった事業　' + L.length + '件'));
      if (L.length > 1 || B.length > 1) K.appendChild(el('p', {}, el('button', { type: 'button', on: function () { jun = !jun; deru(); } }, jun ? 'もとの順にもどす' : '金額の大きい順にする')));
      if (L.length) K.appendChild(el('ul', { 'class': 'ken' }, L.map(function (h) { var p = h.p; return fuda('jigyou/' + p.i + '.html', p.n, p.b, p.ka, p.y, p.z[0]); })));
      if (r.nashi.length) { K.appendChild(el('h3', {}, '事業シートの無いお金　' + r.nashi.length + '件')); K.appendChild(el('ul', { 'class': 'ken nashi' }, r.nashi.map(function (m) { return fuda('moku/' + m.m + '.html', m.n, m.b, m.w ? 'ほかの会計へ渡すお金' : '事業シートの無いお金', m.y, m.d); }))); }
      if (B.length) { K.appendChild(el('h3', { id: 'betsu23' }, '別の財布（特別会計と企業会計）の事業　' + B.length + '件')); K.appendChild(el('ul', { 'class': 'ken betsu23' }, B.map(function (h) { return fudaB(h.p); }))); }
      if (P.length) K.appendChild(el('h3', {}, '名前が当たった、ほかのページ'));
      P.forEach(function (g) { var p = el('p', {}, g[0] + '：'); g[1].forEach(function (x, i) { if (i) p.appendChild(document.createTextNode('、')); p.appendChild(el('a', { href: g[2] + (x[0].indexOf('.html') > 0 ? x[0] : x[0] + '.html') }, x[1])); }); K.appendChild(p); });
      refresh();
    };
  }

  // ---- 選んで足す ----
  var E = D && document.getElementById('erabu');
  var ZN = ['国費', '県費', 'その他', '一般財源'];
  function keisan(o) {
    var f = function () { return { n: 0, z: [0, 0, 0, 0, 0], c: 0, L: [], kara: [], karaC: [], N: [], nd: 0, nc: 0 }; }, s = { h: f(), k: f() };
    D.jigyou.forEach(function (p) { var g = s[o[p.i]]; if (!g) return; g.n++; g.L.push(p); if (p.z[0] === null) g.kara.push(p); if (p.c === null) g.karaC.push(p); p.z.forEach(function (v, i) { g.z[i] += v || 0; }); g.c += p.c || 0; });
    D.nashi.forEach(function (m) { var g = s[o[m.i]]; if (!g) return; g.N.push(m); g.nd += m.d || 0; g.nc += m.c || 0; }); return s;
  }
  window.yosanKeisan = D && function () { return keisan(get()); };
  var G = [['h', '含める'], ['k', '関連として含める']];
  function csv(s) {
    var c = function (v) { v = v === null ? '' : String(v); return /[",\n]/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : v; };
    var rows = [['選び方', '種類', '番号', '名前', '款', '目', '担当課', D.D + '（千円）', D.C + '（千円）'].concat(ZN)];
    G.forEach(function (g) { s[g[0]].L.forEach(function (p) { rows.push([g[1], '事業シート', p.i, p.n, p.kn, p.mn, p.ka, p.z[0], p.c].concat(p.z.slice(1))); }); });
    G.forEach(function (g) { s[g[0]].N.forEach(function (m) { rows.push([g[1], '事業シートの無いお金（予算書の額）', m.m, m.n, m.kn, m.n, '', m.d, m.c, '', '', '', '']); }); });
    return '\ufeff' + rows.map(function (r) { return r.map(c).join(','); }).join('\r\n') + '\r\n';
  }
  window.yosanCsv = D && function () { return csv(keisan(get())); };
  var kb = D && document.querySelector('#kanbetsu .bou');
  function kurabe(L, all) { // 款ごとの棒の上に、選んだ事業の棒を入れる。いちばん長い棒に合わせて引き直す
    kb.querySelectorAll('.jibun').forEach(function (x) { x.remove(); });
    var mx = Math.max.apply(null, D.kan.map(function (k) { return k[2]; }).concat(L.map(function (x) { return x[1]; })));
    var w = function (v) { return (v / mx * 100).toFixed(2) + '%'; }, ks = D.kan.filter(function (k) { return k[2]; });
    kb.querySelectorAll('li').forEach(function (li, i) { li.querySelector('.b i').style.width = w(ks[i][2]); });
    L.slice().reverse().forEach(function (x) { kb.insertBefore(el('li', { 'class': 'jibun' }, [el('span', {}, x[0]), el('span', { 'class': 'v' }, [yen(x[1]), ' ', el('span', { 'class': 'w' }, wari(x[1], all))]), el('span', { 'class': 'b' }, el('i', { style: 'width:' + w(x[1]) }))]), kb.firstChild); });
  }
  function hazusu(i, n) { return el('button', { type: 'button', 'data-x': i, 'aria-label': '外す：' + n, on: function () { var q = Object.assign({}, get()); delete q[i]; set(q); } }, '外す'); }
  function hyou(id, hd, rows) { return el('div', { 'class': 'hyou' }, el('table', { 'class': 'su', id: id }, [el('thead', {}, el('tr', {}, hd.map(function (t) { return el('th', {}, t); }))), el('tbody', {}, rows.map(function (r) { return el('tr', {}, r.map(function (c) { return el('td', {}, c); })); }))])); }
  // 1万円に置きかえた額（tools/20_site.py の kan1 と同じ。選んだ額を足してから、1回だけ丸める）
  function man(v) { var y = Math.floor(v * 10000 / D.T + 0.5); return y || !v ? com(y) + '円' : '1円未満'; }
  var NASHI34 = '額は、書かれていません';
  function aruka(L, v) { return L.length && L.every(function (p) { return p.z[0] === null; }) ? null : v; } // 選んだ事業の全部で額が空なら null。1つも選んでいなければ、そのまま
  function man34(v) { return v === null ? NASHI34 : man(v); }
  function ookii(v) { return v === null ? [el('p', { 'class': 'kh' }, NASHI34)] : [el('p', { 'class': 'ky' }, [el('small', {}, '1万円のうち'), ' ', el('strong', {}, man(v))]), el('p', { 'class': 'kh' }, '本当の額は ' + yomu(v))]; }
  function erabu() { // 押したボタンが作り直されるので、キーボードの場所を覚えて戻す
    var a = document.activeElement, box = a && a.closest('#erabu,#hyou17'), ix = box ? [].indexOf.call(box.querySelectorAll('button'), a) : -1, sel = box && a.parentNode.dataset.id;
    egaku(); if (ix < 0) return;
    var L = box.querySelectorAll('button'), t = sel ? box.querySelector('.sel[data-id="' + sel + '"] button[data-k="' + a.dataset.k + '"]') : a.dataset.x ? [].filter.call(L, function (b, i) { return b.dataset.x && i >= ix; })[0] || [].filter.call(L, function (b) { return b.dataset.x; }).pop() : L[ix];
    if (!t || box.hidden) t = document.querySelector('#eranda h2'); t.focus({ preventScroll: true });
  }
  // ---- この組み合わせを、自分の AI に聞く。何を選んでも変わらない字は、書き出しのときに ai15.py が作る（D.ai）----
  var A17 = E && document.getElementById('ai17'), AK = E && window.ai15(A17.firstElementChild);
  var KASANE = {}; if (E) D.jigyou.forEach(function (p) { KASANE[p.n] = (KASANE[p.n] || 0) + 1; }); // 同じ名前の事業は、番号も書く
  function aiBun(s) { // 4,000字（質問は、いちばん長いもので数える）を超えるときは、額の小さい事業からまとめる
    var A = D.ai, ooi = function (x, y) { return y.v - x.v; }, f = function (v) { return sen(v) + '、' + man(v); }, F = function (v) { return v === null ? NASHI34 : sen(v) + '（' + yomu(v) + '）、' + man(v); };
    var J = [], both = aruka(s.h.L.concat(s.k.L), s.h.z[0] + s.k.z[0]), n = s.h.n + s.k.n, nn = s.h.N.length + s.k.N.length, q = Math.max.apply(null, A.q.map(function (x) { return x.length; }));
    G.forEach(function (g) { s[g[0]].L.forEach(function (p) { J.push({ k: g[0], p: p, v: p.z[0] === null ? -1 : p.z[0] }); }); }); J.sort(ooi);
    var tsukuru = function (N) {
      var nokori = J.slice(0, J.length - N), su = J.slice(J.length - N), kei = function (L) { return L.reduce(function (a, x) { return a + Math.max(x.v, 0); }, 0); }, kara = function (L) { return L.filter(function (x) { return x.v < 0; }).length; };
      var retsu = function (k) {
        var a = nokori.filter(function (x) { return x.k === k; }), b = su.filter(function (x) { return x.k === k; }), c = kara(b);
        return s[k].n ? a.map(function (x) { var p = x.p; return '・' + p.n + '（' + p.b + (KASANE[p.n] > 1 ? '。事業番号 ' + p.i : '') + '）：' + (x.v < 0 ? '書かれていません' : f(x.v)); }).concat(b.length ? ['・小さい事業のまとめ（' + b.length + '事業' + (c ? '。うち' + c + '事業は、額が書かれていません' : '') + '）：' + f(kei(b))] : []) : ['選んだ事業はありません。'];
      };
      var Z = [A.nani.concat(N ? ['文が長くなるので、額の小さい事業' + N + 'こは、「小さい事業のまとめ」にしました。まとめた額は、合わせて ' + sen(kei(su)) + 'です。計は、まとめる前と同じです。'] : [])];
      if (n) {
        var K0 = kara(J), tasu = K0 ? '額が書かれていない事業が' + K0 + 'こあり、計に足していません。' : '';
        Z.push(['「含める」で選んだ事業', '額の大きい順です。'].concat(retsu('h'), '「含める」の計（' + s.h.n + '事業）：' + F(aruka(s.h.L, s.h.z[0]))));
        Z.push(['「関連として含める」で選んだ事業', '一部だけ関わるか、入れるかどうか迷うと考えて、見る人が選んだものです。'].concat(retsu('k'), '「関連」も入れた計（' + n + '事業）：' + F(both), tasu || []));
      }
      if (nn) Z.push(['事業シートの無いお金', '予算書の額です。' + (n ? '上の事業の計には、入れていません。' : '')].concat([].concat.apply([], G.filter(function (g) { return s[g[0]].N.length; }).map(function (g) {
        var Q = s[g[0]]; return Q.N.slice().sort(function (x, y) { return y.d - x.d; }).map(function (m) { return '・' + m.n + '（' + m.b + (m.w ? '。ほかの会計へ渡すお金' : '') + '）：' + f(m.d); }).concat('事業シートの無いお金の「' + g[1] + '」の計（' + Q.N.length + 'こ）：' + F(Q.nd));
      }))));
      Z.push(A.kurabe, A.yomi);
      var d = {}, pe = [22]; nokori.forEach(function (x) { var g = x.p.g; d[g[0]] = (d[g[0]] || []).concat(g[1]); }); s.h.N.concat(s.k.N).forEach(function (m) { pe.push(m.p); });
      var narabe = function (L) { return L.filter(function (v, i) { return L.indexOf(v) === i; }).sort(function (x, y) { return x - y; }).join('・') + 'ページ'; };
      Z.push(['もとの資料'].concat(nokori.length ? ['事業シート（' + A.oki + ' の中の、次の PDF）' + (N ? '。まとめた事業のページは、書いていません。' : '')] : [], Object.keys(d).sort().map(function (u) { return '・' + u + '　' + narabe(d[u]); }), '予算書　' + narabe(pe) + '（' + A.ys + '）', A.page));
      return A.kimari + '\n\n質問：\n' + A.q[0] + '\n\n資料：\n' + Z.map(function (z, i) { return (i + 1) + '　' + z.join('\n'); }).join('\n\n') + '\n';
    };
    for (var N = 0; ; N += N ? 1 : 2) { var x = tsukuru(Math.min(N, J.length)); if (N >= J.length || x.trim().length - A.q[0].length + q <= A.made) return x; }
  }
  var HY = document.getElementById('hyou17'), MI = document.getElementById('mini'), YO = document.getElementById('yomi');
  function egaku() {
    var o = get(), s = keisan(o), both = s.h.z.map(function (v, i) { return v + s.k.z[i]; }), all = D.kan.reduce(function (a, k) { return a + k[2]; }, 0), n = s.h.n + s.k.n, nn = s.h.N.length + s.k.N.length, H = HY.lastElementChild, hK = aruka(s.h.L, s.h.z[0]), bK = aruka(s.h.L.concat(s.k.L), both[0]); A17.hidden = !n && !nn; E.parentNode.appendChild(A17); E.textContent = H.textContent = ''; HY.hidden = !n && !nn;
    document.querySelectorAll('#fudas .sel').forEach(function (x) { var c = x.closest('li').classList; c.toggle('on', !!o[x.dataset.id]); c.toggle('kan', o[x.dataset.id] === 'k'); });
    if (betsu) E.appendChild(el('p', { 'class': 'oshirase' }, 'このリンクは、別の年度（' + betsu + '）の選び方です。このページでは使っていません。'));
    if (shared) E.appendChild(el('div', { 'class': 'oshirase' }, [el('p', {}, 'リンクに入っていた選び方を見ています。前に自分で選んだものは、残してあります。'),
      el('button', { type: 'button', on: function () { set(shared); } }, 'この選び方を使う'), ' ', el('button', { type: 'button', on: function () { shared = null; set(get()); } }, '前の自分の選び方にもどす')]));
    MI.textContent = ''; if (n || nn) [el('span', {}, '選んだもの ' + (n + nn) + 'つ'), el('b', {}, n ? '「含める」の計 ' + man34(hK) : ''), el('span', {}, '見る')].forEach(function (x) { MI.appendChild(x); }); miniru();
    YO.textContent = n || nn ? '選んだもの ' + (n + nn) + 'つ。' + (n ? '「含める」の計 ' + man34(hK) + '、「関連」も入れた計 ' + man34(bK) : '') : 'まだ選んでいません';
    if (!shared && !betsu) kakikae(n || nn ? kaki(o) : '');
    kurabe((s.h.n ? [['選んだ事業（「含める」だけ）', hK]] : []).concat(s.k.n ? [['選んだ事業（「関連」も足す）', bK]] : []).filter(function (x) { return x[1] !== null; }), all); // 選んだ事業の全部で額が空なら、その棒は出さない。「含める」が0件なら、「含める」だけの棒は出さない
    if (!n && !nn) { A17.firstElementChild.open = false; E.appendChild(el('p', { 'class': 'mada' }, 'まだ選んでいません')); return; }
    if (n) {
      E.appendChild(el('div', { 'class': 'kei', id: 'kei' }, [[hK, '「含める」の計', s.h.n], [bK, '「関連」も入れた計', n]].map(function (g) { return el('div', {}, [el('p', {}, g[1] + '（' + g[2] + '事業）')].concat(ookii(g[0]))); })));
      E.appendChild(el('p', { 'class': 'chu', id: 'jinken' }, '事業シートの額なので、職員の人件費は入っていません。予算書の額（町の絵の建物の額）とは違います。'));
      E.appendChild(el('p', { 'class': 'chu', id: 'zure17' }, '計は、本当の額を足してから1万円に置きかえています。札の円を足した数と、1円ほど違うことがあります。'));
      var K0 = s.h.kara.concat(s.k.kara); if (K0.length) E.appendChild(el('p', { id: 'kara' }, D.D + ' の欄が空の事業が ' + K0.length + ' あり、足していません：' + K0.map(function (p) { return p.n; }).join('、')));
    }
    var retsu = function (h, L, k) { if (L.length) { E.appendChild(el('h3', {}, h + '（' + L.length + '）')); E.appendChild(el('ul', { 'class': 'eri' }, L.map(function (x) { return el('li', { 'class': k === 'k' ? 'on kan' : 'on' }, [el('a', { href: x[0] }, x[1]), el('span', {}, x[2] === null ? '額は、書かれていません' : [man(x[2]), ' ', el('small', {}, '本当の額は ' + yomu(x[2]))]), hazusu(x[3], x[1])]); }))); } };
    G.forEach(function (g) { retsu(g[1], s[g[0]].L.map(function (p) { return ['jigyou/' + p.i + '.html', p.n, p.z[0], p.i]; }), g[0]); });
    G.forEach(function (g) { var q = s[g[0]]; retsu('事業シートの無いお金：' + g[1], q.N.map(function (m) { return ['moku/' + m.m + '.html', m.n, m.d, m.i]; }), g[0]); });
    if (nn) E.appendChild(el('div', { 'class': 'kei', id: 'kei2' }, G.filter(function (g) { return s[g[0]].N.length; }).map(function (g) { var q = s[g[0]]; return el('div', {}, [el('p', {}, '事業シートの無いお金：「' + g[1] + '」の計（' + q.N.length + '）')].concat(ookii(q.nd), el('p', { 'class': 'chu' }, '予算書の額です。事業の計には、入っていません。' + (q.N.every(function (m) { return m.w; }) ? 'ほかの会計へ渡すお金です。' : q.N.some(function (m) { return m.w; }) ? 'ほかの会計へ渡すお金を含みます。' : '')))); })));
    AK.moto(aiBun(s)); E.appendChild(A17);
    E.appendChild(el('p', { 'class': 'dougu' }, [el('button', { type: 'button', on: function () { var a = el('a', { href: URL.createObjectURL(new Blob([csv(keisan(get()))], { type: 'text/csv' })), download: 'eranda_' + NEN + '.csv' }); document.body.appendChild(a); a.click(); a.remove(); } }, 'CSVで書き出す'), ' ',
      el('button', { type: 'button', on: function () { if (confirm('選んだものを、全部外しますか。')) set({}); } }, '全部外す')]));
    E.appendChild(el('p', { 'class': 'chu' }, '選んだ中身は、このページのアドレスに入っています。アドレスを写して渡すと、同じ選び方が見られます。'));
    // たたんだ表：額は千円まで
    if (n) {
      H.appendChild(el('p', {}, '大きい数字は ' + D.D + ' です。％は、' + D.jigyou.length + '事業の計に対する割合です。'));
      var J = s.h.L.concat(s.k.L), kk = function (L, f, v) { return L.some(function (p) { return f(p) !== null; }) ? v : null; }, za = function (i) { return function (p) { return p.z[i]; }; }, zc = function (p) { return p.c; }, wa = function (L, v) { v = kk(L, za(0), v); return v === null ? yen(null) : wari(v, all); };  // 選んだ事業の、その欄が全部空なら「－」
      H.appendChild(hyou('zai', ['', '「含める」だけ', '「関連」も足す'], [[D.D, yen(kk(s.h.L, za(0), s.h.z[0])), yen(kk(J, za(0), both[0]))], [D.jigyou.length + '事業の計に対する割合', wa(s.h.L, s.h.z[0]), wa(J, both[0])], [D.C, yen(kk(s.h.L, zc, s.h.c)), yen(kk(J, zc, s.h.c + s.k.c))]].concat(ZN.map(function (z, i) { return ['財源：' + z, yen(kk(s.h.L, za(i + 1), s.h.z[i + 1])), yen(kk(J, za(i + 1), both[i + 1]))]; }))));
      var KC = s.h.karaC.concat(s.k.karaC); if (KC.length) H.appendChild(el('p', { id: 'karaC' }, D.C + ' の欄が空の事業が ' + KC.length + ' あり、足していません：' + KC.map(function (p) { return p.n; }).join('、')));
    }
    G.forEach(function (g) {
      if (!s[g[0]].n) return; H.appendChild(el('h3', {}, g[1] + '（' + s[g[0]].n + '）'));
      H.appendChild(hyou('l' + g[0], ['事業', D.D, D.C, '選び方'], s[g[0]].L.map(function (p) { return [[el('a', { href: 'jigyou/' + p.i + '.html' }, p.n), ' ', el('small', {}, p.i + '　' + p.kn)], yen(p.z[0]), yen(p.c), botan(p.i)]; })));
    });
    if (nn) { H.appendChild(el('h3', {}, '事業シートの無いお金（' + nn + '）')); H.appendChild(hyou('ln', ['目', '予算書の額', '前年度', '選び方'], s.h.N.concat(s.k.N).map(function (m) { return [[el('a', { href: 'moku/' + m.m + '.html' }, m.n), ' ', el('small', {}, m.kn + (m.w ? '　ほかの会計へ渡すお金' : ''))], yen(m.d), yen(m.c), botan(m.i)]; }))); }
  }
  // さがす：「事業をさがす」と同じ sagasu を使う。札の中にボタンがあるので、リンクは名前だけ
  var SG = document.getElementById('sagashita'), NK = document.getElementById('nanken'), FD = document.getElementById('fudas');
  function fudaT(u, n, b, ka, y, v, id) {
    var s = botan(id); s.setAttribute('role', 'group'); s.setAttribute('aria-label', n);
    return el('li', {}, [el('a', { 'class': 'kn', href: u }, n), el('span', { 'class': 'kb' }, b), el('span', { 'class': 'kk' }, ka),
      y === null ? el('span', { 'class': 'kh' }, '額は、書かれていません') : el('span', { 'class': 'ky' }, [el('small', {}, '1万円のうち'), ' ', el('strong', {}, y || !v ? com(y) + '円' : '1円未満')]),
      y === null ? '' : el('span', { 'class': 'kh' }, '本当の額は ' + yomu(v)), s]);
  }
  function sagasuT(q, jun) {
    var r = sagasu(q); SG.hidden = !r; document.getElementById('tasu').classList.toggle('aru', !!r); FD.textContent = ''; if (!r) return;
    var L = r.hit.slice(); if (jun) L.sort(function (a, b) { return (b.p.z[0] || 0) - (a.p.z[0] || 0) || a.ix - b.ix; });
    var U42 = new URLSearchParams(location.search), s42 = !jun && U42.get('q') === q && D.jigyou.filter(function (p) { return p.i === U42.get('s'); })[0]; // 事業のページから来たとき（?q=名前&s=番号）は、その事業の札をいちばん上に
    if (s42) L = [{ p: s42 }].concat(L.filter(function (h) { return h.p !== s42; }));
    NK.textContent = '「' + q + '」で見つかった事業　' + L.length + '件'; SG.querySelector('.erisetsu').hidden = !L.length && !r.nashi.length;
    if (!L.length && !r.nashi.length) FD.appendChild(el('p', { 'class': 'nakatta' }, '見つかりませんでした。別のことばで、ためしてください。'));
    if (L.length > 1) FD.appendChild(el('p', {}, el('button', { type: 'button', id: 'jun', on: function () { sagasuT(q, !jun); refresh(); document.getElementById('jun').focus(); } }, jun ? 'もとの順にもどす' : '金額の大きい順にする')));
    if (L.length) FD.appendChild(el('ul', { 'class': 'ken tasuken' }, L.map(function (h) { var p = h.p; return fudaT('jigyou/' + p.i + '.html', p.n, p.b, p.ka, p.y, p.z[0], p.i); })));
    if (r.nashi.length) { FD.appendChild(el('h3', {}, '事業シートの無いお金　' + r.nashi.length + '件')); FD.appendChild(el('p', { 'class': 'chu' }, '予算書の額です。選ぶと、事業の計とは別の行に出ます。')); FD.appendChild(el('ul', { 'class': 'ken tasuken nashi' }, r.nashi.map(function (m) { return fudaT('moku/' + m.m + '.html', m.n, m.b, m.w ? 'ほかの会計へ渡すお金' : '事業シートの無いお金', m.y, m.d, m.i); }))); }
  }
  // 「選んだもの」が画面の外にある間だけ、下のはしに計を出す（狭い画面。広い画面では、横にいつも見えている）
  var mieru = true;
  function miniru() { MI.hidden = mieru || !MI.firstChild; document.documentElement.classList.toggle('mini', !MI.hidden); }
  if (E) {
    document.documentElement.style.overflowAnchor = 'none';
    new IntersectionObserver(function (e) { mieru = e[e.length - 1].isIntersecting; miniru(); }).observe(document.getElementById('eranda'));
    MI.addEventListener('click', function () { var h = document.querySelector('#eranda h2'); h.scrollIntoView(); h.focus({ preventScroll: true }); });
    var FQ = document.getElementById('q'); FQ.value = new URLSearchParams(location.search).get('q') || ''; sagasuT(FQ.value);
    FQ.form.addEventListener('submit', function (e) { // ページを開き直さない。ことばはアドレスに残す（戻ったときに、同じ札が出る）
      e.preventDefault(); var q = FQ.value; sagasuT(q);
      try { history.replaceState(history.state, '', location.pathname + (q.trim() ? '?q=' + encodeURIComponent(q) : '') + location.hash); } catch (x) { }
      refresh(); if (SG.hidden) return; NK.focus({ preventScroll: true }); if (NK.getBoundingClientRect().top > innerHeight * 0.6) NK.scrollIntoView();
    });
  }
  function kakikae(h) { if (location.hash.slice(1) !== h) { try { history.replaceState(history.state, '', h ? '#' + h : location.pathname + location.search); } catch (e) { location.replace('#' + h); } } }
  var betsu = '';
  function hashYomi() {
    var y = (location.hash.match(/[#&]n=(r\d+)/) || [])[1]; betsu = y && y !== NEN ? y : ''; if (betsu) return;
    var u = yomi(location.hash), me = get(); if (!Object.keys(u).length || kaki(u) === kaki(me)) return;
    if (Object.keys(me).length) shared = u; else set(u);
  }
  // ---- 流れの図：四角を押すと、その流れだけを残して内訳を出す。もう一度押すか「全部を見る」で戻る。押した四角はアドレスにも残る ----
  var U = document.getElementById('uchis');
  function zu(id, ugoku) {
    if (!document.getElementById('u-' + id)) id = '';
    U.querySelectorAll('.uchi').forEach(function (x) { x.classList.toggle('on', x.id === 'u-' + (id || 'zenbu')); });
    document.querySelectorAll('svg.zu').forEach(function (g) {
      var nokoru = {}; nokoru[id] = 1; g.classList.toggle('erabi', !!id);
      g.querySelectorAll('.obi').forEach(function (p) { var on = p.dataset.a === id || p.dataset.b === id; p.classList.toggle('on', on); if (on) nokoru[p.dataset.a] = nokoru[p.dataset.b] = 1; });
      g.querySelectorAll('.shikaku').forEach(function (a) { a.classList.toggle('on', !!nokoru[a.dataset.id]); a.setAttribute('aria-pressed', String(a.dataset.id === id)); });
    });
    if (ugoku) {
      try { history.replaceState(history.state, '', id ? '#u-' + id : location.pathname + location.search); } catch (e) { }
      var y = U.getBoundingClientRect().top; if (id && y > innerHeight * 0.6) window.scrollBy(0, y - innerHeight * 0.45); // スマホでは内訳が下にあるので、見える所まで動かす
    }
    now = id;
  }
  var now = '';
  if (U) {
    document.querySelectorAll('.shikaku').forEach(function (a) { a.setAttribute('role', 'button'); a.addEventListener('keydown', function (e) { if (e.key === ' ') { e.preventDefault(); zu(a.dataset.id === now ? '' : a.dataset.id, 1); } }); });
    document.addEventListener('click', function (e) {
      var a = e.target.closest && e.target.closest('.shikaku,.zenbu,#uchis a[href^="#u-"]'); if (!a) return; e.preventDefault();
      if (a.classList.contains('zenbu')) { zu('', 1); var d = document.getElementById('nagare'); d.setAttribute('tabindex', '-1'); d.focus(); return; }
      var id = a.getAttribute('href').slice(3); zu(id === now ? '' : id, 1);
    });
    // 説明の箱：カーソルを乗せたときと、キーボードで選んだときに出す。図の名前と額を隠さない所のうち、いちばん近い所に置く
    var H = document.createElement('div'); H.className = 'fukidashi'; H.hidden = true; H.setAttribute('aria-hidden', 'true'); document.body.appendChild(H);
    var kesu = function () { H.hidden = true; };
    var kasanari = function (a, b) { return Math.max(0, Math.min(a.right, b.right) - Math.max(a.left, b.left)) * Math.max(0, Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top)); };
    var dasu = function (t, px, py) {
      var g = t.closest('svg'), obi = t.classList.contains('obi'), p = document.createElement('p'); H.textContent = ''; p.className = 'na';
      p.textContent = obi ? t.dataset.na + '　' + t.dataset.gaku : t.getAttribute('aria-label').replace(/ (\S+)$/, '　$1'); H.appendChild(p);
      if (!obi) document.getElementById('d-' + t.dataset.id).querySelectorAll('p').forEach(function (q) { H.appendChild(q.cloneNode(true)); });
      H.hidden = false;
      var s = g.getBoundingClientRect(), n = obi ? { left: px, right: px, top: py, bottom: py } : t.querySelector('.hako').getBoundingClientRect(), W = document.documentElement.clientWidth, T = innerHeight;
      if (!obi) py = Math.max(n.top, Math.min(n.bottom, py === undefined ? (n.top + n.bottom) / 2 : py));
      var ji = [].map.call(g.querySelectorAll('text'), function (x) { var r = x.getBoundingClientRect(); return { left: r.left - 3, right: r.right + 3, top: r.top - 2, bottom: r.bottom + 2 }; });
      var x0 = Math.max(4, s.left), x1 = Math.min(W - 4, s.right), y0 = Math.max(4, s.top - 8), y1 = Math.min(T - 4, s.bottom + 60), best = null;
      (obi ? [0, 240, 180, 136] : [320, 270, 220, 180, 150, 136]).forEach(function (w, i) {
        H.style.width = w ? w + 'px' : 'max-content'; H.classList.toggle('hosoi', !!w && w < 160); H.style.maxWidth = (x1 - x0) + 'px'; H.style.left = H.style.top = '0'; var b = H.getBoundingClientRect(), bw = b.width, bh = b.height;
        for (var x = x0; x <= x1 - bw; x += 6) for (var y = y0; y <= y1 - bh; y += 6) {
          var r = { left: x, right: x + bw, top: y, bottom: y + bh }, dx = Math.max(0, r.left - n.right, n.left - r.right), dy = Math.max(0, r.top - py, py - r.bottom), k = 0;
          ji.forEach(function (q) { k += kasanari(r, q); });
          var ten = k * 1000 + kasanari(r, { left: n.left - 5, right: n.right + 5, top: n.top - 5, bottom: n.bottom + 5 }) * 50 + dx + dy + i * 25 + (obi && dy < 10 && dx < 10 ? 60 : 0);
          if (!best || ten < best.t) best = { t: ten, x: x, y: y, w: H.style.width };
        }
      });
      if (!best) { kesu(); return; }
      H.style.width = best.w; H.classList.toggle('hosoi', parseInt(best.w, 10) < 160); H.style.left = best.x + 'px'; H.style.top = best.y + 'px';
    };
    document.querySelectorAll('svg.zu').forEach(function (g) {
      g.querySelectorAll('.shikaku,.obi').forEach(function (t) {
        t.addEventListener('pointerenter', function (e) { if (e.pointerType !== 'touch') dasu(t, e.clientX, e.clientY); });
        t.addEventListener('pointerleave', kesu);
        if (t.classList.contains('shikaku')) { t.addEventListener('focus', function () { if (t.matches(':focus-visible')) dasu(t); }); t.addEventListener('blur', kesu); t.addEventListener('click', kesu); }
      });
    });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') kesu(); });
    window.addEventListener('scroll', function () { var t = document.activeElement; if (t && t.classList.contains('shikaku') && t.matches(':focus-visible') && !H.hidden) dasu(t); else kesu(); }, { passive: true }); // キーボードで選んでいる間は、画面が動いても説明を出し直す
    window.addEventListener('resize', kesu);
    zu((location.hash.match(/^#u-(\w+)$/) || [0, ''])[1]);
  }
  // ---- 事業のページの「大きな契約を見る（◯件）」：たたんだ「くわしい数字」を開いてから、一覧へ動く ----
  var K34 = document.getElementById('keiyaku1'), aku = function () { for (var d = K34; d; d = d.parentElement) if (d.tagName === 'DETAILS') d.open = true; };
  if (K34) {
    document.querySelectorAll('a[href="#keiyaku1"]').forEach(function (a) { a.addEventListener('click', function () { aku(); K34.setAttribute('tabindex', '-1'); setTimeout(function () { K34.scrollIntoView(); K34.focus({ preventScroll: true }); }, 0); }); });
    if (location.hash === '#keiyaku1') { aku(); K34.scrollIntoView(); }
  }
  // ---- 大きな契約の並べ替え ----
  var KL = document.getElementById('keiyaku'), NB = document.getElementById('narabi');
  if (KL && NB) NB.addEventListener('click', function (e) {
    var b = e.target.closest('button'); if (!b) return; var h = b.dataset.n === 'hi';
    [].slice.call(KL.children).sort(function (x, y) { return (h ? (x.dataset.hi < y.dataset.hi ? 1 : x.dataset.hi > y.dataset.hi ? -1 : 0) : 0) || x.dataset.i - y.dataset.i; }).forEach(function (l) { KL.appendChild(l); });
    NB.querySelectorAll('button').forEach(function (q) { q.setAttribute('aria-pressed', String(q === b)); });
    document.getElementById('narabi-bun').textContent = h ? 'いまは、いちばん新しい議決の日が、新しい順です。' : 'いまは、額の大きい順です。';
  });
  if (E) { hashYomi(); window.addEventListener('hashchange', function () { shared = null; hashYomi(); refresh(); }); }
  window.addEventListener('storage', refresh); window.addEventListener('pageshow', refresh);
  if (K && D && r) deru();
  refresh();
})();
/* 「どう決まった？」の年度のボタン（幅700px までの画面だけに出る。形は style.css）。動かないときは、全部の年度が出たまま */
(function () {
  var K = document.querySelector('.nagare66'); if (!K) return;
  var B = [].slice.call(K.querySelectorAll('.erabu66 button')), S = [].slice.call(K.querySelectorAll('.nen66'));
  B.forEach(function (b) { b.addEventListener('click', function () {
    B.forEach(function (q) { q.setAttribute('aria-pressed', String(q === b)); });
    S.forEach(function (s) { s.classList.toggle('on', s.dataset.nen === b.dataset.nen); });
  }); });
  K.classList.add('ugoku66');
})();
/* 自分の AI に聞く（部品は ai15.js） */
(function () { var D = document.querySelector('.ai15'); if (D && !document.getElementById('ai17')) window.addEventListener('pageshow', window.ai15(D)); })();
