/* せまい画面（幅620px以下）の、下のはしの帯。形は iro.css。町の絵の中の帯の出し入れは machi.js。
   前のページは、履歴の中（history.state.mae）に置く：u＝前のページの住所、n＝そこまで何回戻るか。リンクを押したときに sessionStorage で次のページへ渡す。どこへも送らない。
   使えないとき（スクリプトなし、保存の禁止、直に開いた）は、左のボタンは、書いてあるとおりのただのリンク。「← 戻る」は出ない */
(function () {
  var N = document.getElementById('modo41'); if (!N) return;
  var H = N.querySelector('.hi41'), KEY = 'yosan-navi-mae', NE = new URL('../', N.querySelector('.mi41').href).href, MACHI = N.hasAttribute('data-machi'), ima = null, saigo = location.href, matsu = 0;
  var kara = function (u) { return u.split('#')[0]; }, futsuu = function (e) { return !(e.defaultPrevented || e.button || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey); };
  /* iPhone の下の線の高さ（safe-area-inset-bottom）は、viewport-fit=cover のときだけ分かる。広い画面では付けない */
  var Q = matchMedia('(max-width:620px)'), V = document.querySelector('meta[name=viewport]'), v0 = V.content;
  function haba() { V.content = v0 + (Q.matches ? ',viewport-fit=cover' : ''); }
  haba(); if (Q.addEventListener) Q.addEventListener('change', haba); else Q.addListener(haba);

  document.addEventListener('click', function (e) { /* このサイトの別のページへ行くとき、いまの住所を渡す */
    saigo = location.href; var a = e.target.closest && e.target.closest('a[href]'); if (!a || !futsuu(e) || a.hasAttribute('download') || (a.target && a.target !== '_self')) return;
    var u = new URL(a.getAttribute('href'), document.baseURI).href; if (u.indexOf(NE) !== 0 || (u.indexOf('#') >= 0 && kara(u) === kara(saigo))) return;
    try { sessionStorage.setItem(KEY, JSON.stringify({ to: kara(u), m: u === saigo ? ima : { u: saigo, n: 1 } })); } catch (x) { } /* 同じ住所を押したときは、履歴が増えない */
  });
  var o = null; try { o = JSON.parse(sessionStorage.getItem(KEY)); sessionStorage.removeItem(KEY); } catch (x) { }
  if (MACHI) return;

  document.documentElement.classList.add('ob41');
  function oku() { try { history.replaceState(Object.assign({}, history.state, { mae: ima }), ''); } catch (x) { } }
  var s = history.state; ima = s && s.mae || (o && o.m && o.to === kara(location.href) && history.length > 1 ? o.m : null); if (ima) oku();
  addEventListener('popstate', function () { /* ページの中のリンク（#keiyaku1 など）で履歴が増えたら、その分も数える */
    var s = history.state; if (s && s.mae) ima = s.mae; else if (ima) { ima = { u: ima.u, n: ima.n + (location.href === saigo ? 0 : 1) }; oku(); } saigo = location.href;
  });
  if (!H) return;
  var TADA = !H.hasAttribute('href'); /* 「← 戻る」のページ */
  if (TADA && ima) { H.href = ima.u; H.hidden = false; }
  function onaji() { /* 前のページが、左のボタンの行き先か。町の絵のページは、建物が同じなら、絵はちがってもよい */
    if (!ima) return false; if (TADA) return true; var t = function (u) { return u.split(/[?#]/)[0]; }, b = function (u) { return (u.split('#')[1] || '').split(/[-\/]/)[0]; };
    return t(ima.u) === t(H.href) && (!b(H.href) || b(ima.u) === b(H.href));
  }
  H.addEventListener('click', function (e) {
    if (!futsuu(e) || !onaji()) return; e.preventDefault(); clearTimeout(matsu); matsu = setTimeout(function () { location.href = H.href; }, 2000); /* 戻れなかったときは、リンクとして開く */ history.go(-ima.n);
  });
  addEventListener('pagehide', function () { clearTimeout(matsu); });
})();
