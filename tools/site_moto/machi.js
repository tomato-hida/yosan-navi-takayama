/* 予算ナビ＠高山市：町の絵の動き。額と文は、ページの中のデータ（#dt、道具が予算書と事業シートから出したもの）だけを使う */
(function () {
  var A = window.MACHI_E, E = A.E, r = A.r, p = A.p, c = A.c, tree = A.tree, S = '#16304a', D = JSON.parse(document.getElementById('dt').textContent), BA = D['建物'].concat([D.doko, D.toku, D.kigyou]), T = document.getElementById('town'), $ = function (i) { return document.getElementById(i); };
  var naka = null, sel = -1, haba = 0, AI = {}, hajime = [$('ca').innerHTML, $('ci').innerHTML, $('hd').innerHTML, $('hp').innerHTML], C = ['var(--b0)', 'var(--b1)', 'var(--b2)', 'var(--b3)', 'var(--b4)'];
  var fmt = function (n) { return n.toLocaleString('ja-JP'); }, esc = function (s) { return String(s).replace(/[&<>"]/g, function (x) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[x]; }); };
  var shizuka = function () { return matchMedia('(prefers-reduced-motion:reduce)').matches; };
  function ban() { return innerWidth >= 1100 ? 3 : innerWidth >= 600 ? 2 : 1; } /* 広い・中くらい・せまい */
  /* 硬貨の山。n 枚、うち b 枚は預けて戻る見込み（青白い）。9枚で次の列。n が 0 なら小さい硬貨1つ */
  function yama(x, y, n, b) {
    if (!n) return '<g class="yama"><ellipse cx="' + x + '" cy="' + (y + 3) + '" rx="5" ry="2.6" fill="#c98a10"/><ellipse cx="' + x + '" cy="' + (y + 1) + '" rx="5" ry="2.6" fill="#f5bd33"/></g>';
    for (var o = '<g class="yama">', i = 0; i < n; i++) { var X = x + Math.floor(i / 9) * 23, Y = y - i % 9 * 7, k = i < n - b; o += '<ellipse cx="' + X + '" cy="' + (Y + 4) + '" rx="11" ry="5" fill="' + (k ? '#c98a10' : '#5f7f95') + '"/><ellipse cx="' + X + '" cy="' + Y + '" rx="11" ry="5" fill="' + (k ? '#f5bd33' : '#e8f1f6') + '"/>'; }
    return o + '</g>';
  }
  /* 絵1つ：絵、硬貨、名札。lw は名札の幅、h は絵の高さの限り */
  function hitotsu(i, x, y, lw, h, d, mx, ph, fn, fy) {
    var ys = fmt(d.y) + '円', f = fn, re = Math.max(1, Math.ceil(d.m / 9)), cx = lw / 2 - 15 - (re - 1) * 23, ty = 10 + ph / 2;
    return '<g class="b" data-i="' + i + '" role="button" tabindex="0" aria-label="' + esc(d.n) + ' ' + ys + '" transform="translate(' + x + ' ' + y + ')"><rect x="' + -lw / 2 + '" y="' + -h + '" width="' + lw + '" height="' + (h + 10 + ph) + '" fill="transparent"/><ellipse cx="0" cy="2" rx="' + lw * .4 + '" ry="8" fill="#16304a" opacity=".13"/><g class="oki" data-w="' + (lw - 10 - re * 23 - 6) + '" data-l="' + (-lw / 2 + 5) + '" data-h="' + h + '" data-m="' + mx + '"><g class="art">' + E[d.k] + '</g></g>' + yama(cx, -2, d.m, d.b || 0) +
      '<rect class="pl" x="' + -lw / 2 + '" y="10" width="' + lw + '" height="' + ph + '" rx="' + ph / 2 + '" fill="#fff" stroke="#16304a" stroke-width="3"/><text class="ptx" x="' + (-lw / 2 + 11) + '" y="' + (ty + f * .36) + '" font-size="' + f + '" data-fit="' + (lw - 28) + '" font-weight="700" fill="#16304a">' + esc(d.n) + '</text><text class="ptx" x="' + (lw / 2 - 11) + '" y="' + (ty + fy * .36) + '" font-size="' + fy + '" font-weight="900" text-anchor="end" fill="#16304a">' + ys + '</text></g>';
  }
  /* 別の財布の建物：札は2段（名前と円、予算書の名前）。円は、その財布の計を1万円としたもの */
  function hitotsu23(i, x, y, lw, h, d) {
    var re = Math.max(1, Math.ceil(d.m / 9)), cx = lw / 2 - 17 - (re - 1) * 23;
    return '<g class="b" data-i="' + i + '" role="link" tabindex="0" aria-label="' + esc(d.n) + '（' + esc(d.f) + '） ' + fmt(d.y) + '円" transform="translate(' + x + ' ' + y + ')"><rect x="' + -lw / 2 + '" y="' + -h + '" width="' + lw + '" height="' + (h + 72) + '" fill="transparent"/><ellipse cx="0" cy="2" rx="' + lw * .4 + '" ry="8" fill="#16304a" opacity=".13"/><g class="oki" data-w="' + (lw - 10 - re * 23 - 6) + '" data-l="' + (-lw / 2 + 5) + '" data-h="' + h + '" data-m="1.15"><g class="art">' + E[d.k] + '</g></g>' + yama(cx, -2, d.m, 0) +
      '<rect class="pl" x="' + -lw / 2 + '" y="10" width="' + lw + '" height="60" rx="18" fill="#fff" stroke="#16304a" stroke-width="3"/><text class="ptx" x="' + (-lw / 2 + 14) + '" y="36" font-size="20" data-fit="' + (lw - 36) + '" font-weight="700" fill="#16304a">' + esc(d.n) + '</text><text class="ptx" x="' + (lw / 2 - 14) + '" y="36" font-size="20" font-weight="900" text-anchor="end" fill="#16304a">' + fmt(d.y) + '円</text><text class="ptx p23" x="' + (-lw / 2 + 14) + '" y="58" font-size="13" data-haba="' + (lw - 28) + '" fill="#16304a">（' + esc(d.f) + '）</text></g>';
  }
  /* 絵の大きさを、置ける幅と高さに合わせる（硬貨や看板と重ならないように） */
  function awaseru() {
    T.querySelectorAll('.oki').forEach(function (g) {
      var b = g.firstChild.getBBox(), w = +g.dataset.w, s = Math.min(+g.dataset.m, w / b.width, +g.dataset.h / -b.y);
      g.setAttribute('transform', 'translate(' + (+g.dataset.l + (w - b.width * s) / 2 - b.x * s) + ' 0) scale(' + s + ')');
    });
  }
  /* 名札の字は、額の字にかからない大きさにする（実際の幅を測る） */
  function jiawase() {
    var NS = 'http://www.w3.org/2000/svg', sho = 11.5 / T.getScreenCTM().a; /* 画面で 11px になる大きさ */
    T.querySelectorAll('[data-haba]').forEach(function (e) { var w = e.getComputedTextLength(); if (w > +e.dataset.haba) e.setAttribute('font-size', (13 * e.dataset.haba / w).toFixed(2)); });
    T.querySelectorAll('[data-fit]').forEach(function (e) {
      var a = +e.dataset.fit - e.nextSibling.getComputedTextLength(), w = e.getComputedTextLength(), f = +e.getAttribute('font-size'), s = e.textContent, x = e.getAttribute('x'), y = +e.getAttribute('y') - f * .36;
      if (w <= a) return; var g = f * a / w * .99; if (g >= sho || !e.classList.contains('ptx')) return e.setAttribute('font-size', g.toFixed(2));
      for (var k = 0, best = 99, i = 2; i < s.length - 1; i++) { var d = Math.abs(i - s.length / 2) - (/[のをとやへ・が]/.test(s[i - 1]) || s.substr(i, 2) === 'など' ? 2.5 : /[ぁ-んー]/.test(s[i]) ? -1.5 : 0); if (d < best) { best = d; k = i; } } /* 切れ目：「の」「を」などのうしろを先に選ぶ */
      e.textContent = ''; g = sho; [s.slice(0, k), s.slice(k)].forEach(function (z, i) { var q = document.createElementNS(NS, 'tspan'); q.setAttribute('x', x); q.setAttribute('y', (y + g * (i ? .98 : -.14)).toFixed(2)); q.textContent = z; e.appendChild(q); }); e.setAttribute('font-size', g.toFixed(2)); var n = e.nextSibling, hi = (+e.dataset.fit + 4 - e.getComputedTextLength.call(e.firstChild.getComputedTextLength() > e.lastChild.getComputedTextLength() ? e.firstChild : e.lastChild)) / n.getComputedTextLength(); if (hi < 1) n.setAttribute('font-size', (n.getAttribute('font-size') * hi).toFixed(2)); /* 2行でも入らないときは、額の字を少し小さく */
    });
  }
  /* 季節の景色。色は iro.css、季節は settei.js。冬は、もとの絵のまま */
  var KI = window.SETTEI.ima, FUYU = KI === 'fuyu', v = function (n) { return '" style="fill:var(--' + n + ')'; };
  var DEF = '<defs><linearGradient id="m" x2="0" y2="1">' + { fuyu: [[0, 0], [1, 3]], haru: [[0, 0], [.13, 1], [.3, 2], [1, 3]], natsu: [[0, 0], [.25, 1], [.55, 2], [1, 3]], aki: [[0, 0], [.25, 1], [.55, 2], [1, 3]] }[KI].map(function (a) { return '<stop offset="' + a[0] + '" style="stop-color:var(--ya' + a[1] + ')"/>'; }).join('') + '</linearGradient></defs>';
  function ki(t, i) { /* 木：冬は雪をかぶった木、ほかは丸い木。大きさはどれも同じ枠の中 */
    if (FUYU) return tree(t[0], t[1], t[2]); var a = 'kiA kiB kiC'.split(' ')[i % 3];
    return '<g transform="translate(' + t[0] + ' ' + t[1] + ') scale(' + t[2] + ')">' + r(-3.5, -24, 7, 24, '#6b4a35') + p('M-1-22L-10-34M1-22L10-36', 'none', 'stroke="#6b4a35" stroke-width="3.5"') + [[-11, -34, 11], [11, -34, 11], [0, -30, 11]].map(function (q) { return c(q[0], q[1], q[2], v(a + 'k')); }).join('') + [[-9, -43, 12], [9, -44, 12], [0, -56, 13], [0, -42, 11]].map(function (q) { return c(q[0], q[1], q[2], v(a)); }).join('') + '</g>';
  }
  function sora(hi, kumo) { /* 空のもの：お日さまと、夏は入道雲、秋はうろこ雲 */
    var o = hi ? c(hi[0], hi[1], hi[2], v('hi')) : ''; if (KI === 'natsu') kumo.forEach(function (a) { o += '<g transform="translate(' + a[0] + ' ' + a[1] + ') scale(' + a[2] + ')">' + [[-58, 28, 24], [-32, 6, 30], [2, -18, 36], [36, 4, 30], [62, 28, 23], [0, 26, 40]].map(function (q) { return c(q[0], q[1], q[2], '#fff'); }).join('') + c(14, 26, 30, '#e3f2fa') + c(-34, 30, 20, '#e3f2fa') + r(-60, 30, 122, 40, '#e3f2fa') + '</g>'; });
    if (KI === 'aki') kumo.forEach(function (a) { for (var y = 0; y < 4; y++) for (var x = 0; x < 7 - y % 2; x++) o += '<ellipse cx="' + (a[0] + a[2] * ((x - 3) * 25 + y % 2 * 12 + y * 5)) + '" cy="' + (a[1] + a[2] * (y * 14 - 34)) + '" rx="' + a[2] * (10 - Math.abs(x - 3)) + '" ry="' + a[2] * 4.4 + '" fill="#fff" opacity=".82"/>'; });
    return o;
  }
  function oka(W, H, y, f, k) { f = v(f); return p('M-900 ' + y + 'H0Q' + W * .25 + ' ' + (y - k) + ' ' + W * .5 + ' ' + y + 'T' + W + ' ' + y + 'H' + (W + 900) + 'V' + H + 'H-900Z', f); }
  var US = '<g id="us" aria-hidden="true" pointer-events="none"></g>'; /* うさぎの場所：景色の上、絵と札の下 */
  function machi(k, B) { /* B は別の財布の場面。景色は同じで、建物の置き場所と、木と橋の場所だけを変える */
    var W = [0, 400, 640, 1240][k], H = [0, 1025, 700, 640][k], w = k === 3, o = DEF, P = w ? [[128, 330], [376, 315], [624, 335], [872, 315], [1112, 335], [165, 545], [440, 560], [745, 560], [1040, 545]] : k === 2 ? [[112, 250], [320, 240], [528, 250], [112, 435], [320, 425], [528, 435], [112, 620], [320, 610], [528, 620]] : [[100, 265], [300, 265], [100, 440], [300, 440], [100, 615], [300, 615], [100, 790], [300, 790], [200, 965]];
    if (B) { P = w ? [[215, 325], [620, 330], [1025, 325], [215, 548], [620, 556], [1025, 548]] : k === 2 ? [[163, 250], [477, 250], [163, 435], [477, 435], [163, 620], [477, 620]] : [[200, 262], [200, 412], [200, 562], [200, 712], [200, 862], [200, 1012]]; if (k === 1) H = 1100; if (B.tate.length === 2) { P = w ? [[330, 336], [910, 336]] : k === 2 ? [[163, 262], [477, 262]] : [[200, 262], [200, 440]]; H = [0, 530, 360, 520][k]; } }
    T.setAttribute('viewBox', '0 0 ' + W + ' ' + H);
    o += sora([W * .83, w ? 70 : 60, w ? 34 : 24], w ? [[700, 92, 1.1], [205, 100, .85]] : k === 2 ? [[395, 78, .75]] : [[112, 74, .75]]);
    o += p(w ? 'M-900 330V190L-760 90L-640 170L-500 50L-370 160L-240 80L-90 190L0 160L110 95L190 160L330 30L450 140L560 70L700 175L830 60L960 150L1090 50L1240 170L1380 80L1500 170L1640 60L1790 180L1920 100L2140 200V330Z' : 'M-900 260V130L-700 40L-520 140L-340 40L-170 150L0 170L60 80L110 130L190 30L260 120L320 60L400 140L470 60L560 150L640 90L760 160L900 50L1100 150L1300 60L1540 150V260Z', 'url(#m)');
    o += p(w ? 'M330 30L395 90L360 150L340 95L310 170L300 60ZM830 60L890 105L850 170L835 110L800 160Z' : 'M190 30L225 75L205 130L190 80L170 120Z', v('yak'));
    (w ? [[235, 'yu1'], [430, 'yu3']] : k === 2 ? [[170, 'yu1'], [350, 'yu2'], [530, 'yu3']] : [[190, 'yu1'], [355, 'yu2'], [530, 'yu1'], [705, 'yu2'], [875, 'yu3']]).forEach(function (a) { o += oka(W, H, a[0], a[1], 34); });
    if (w) o += p('M-900 438H0Q310 400 620 432T1240 428H2140V462H1240Q930 440 620 466T0 474H-900Z', '#58aed6') + '<g transform="translate(' + (B ? '418 -8' : '590 0') + ')">' + p('M-52 470Q0 402 52 470', 'none', 'stroke="#a52c1b" stroke-width="13"') + p('M-52 464Q0 396 52 464', 'none', 'stroke="#e0442e" stroke-width="9"') + [-36, -18, 0, 18, 36].map(function (x) { return r(x - 2, 412 + Math.abs(x) * .75, 4, 20, '#e0442e'); }).join('') + p('M-46 446Q0 386 46 446', 'none', 'stroke="#e0442e" stroke-width="5"') + '</g>';
    (B && B.tate.length === 2 ? w ? [[60, 262, .72], [620, 262, .8], [1190, 258, .72], [150, 505, .72], [690, 512, .72], [1080, 508, .72]] : k === 2 ? [[320, 200, .6]] : [[388, 205, .5], [12, 370, .5]] : B ? w ? [[417, 262, .72], [823, 260, .72], [14, 262, .72], [1228, 258, .72], [823, 500, .72], [12, 482, .72], [1230, 482, .72]] : k === 2 ? [[320, 185, .6], [320, 365, .6], [320, 550, .6]] : [[388, 205, .5], [12, 350, .5], [388, 500, .5], [12, 650, .5], [388, 800, .5], [12, 950, .5]] : w ? [[252, 262, .72], [500, 258, .72], [748, 262, .72], [990, 256, .72], [25, 480, .72], [303, 496, .72], [592, 524, .72], [893, 500, .72], [1200, 480, .72]] : k === 2 ? [[216, 185, .6], [424, 185, .6], [216, 365, .6], [424, 365, .6], [216, 550, .6], [424, 550, .6]] : [[200, 215, .5], [200, 385, .5], [200, 560, .5], [200, 735, .5], [40, 930, .6], [360, 930, .6]]).forEach(function (t, i) { o += ki(t, i); });
    if (B) { B.tate.forEach(function (d, i) { o += hitotsu23(i, P[i][0], P[i][1], w ? B.tate.length === 2 ? 420 : 344 : k === 2 ? 298 : 372, w ? 140 : k === 2 ? 108 : B.tate.length === 2 ? 96 : 74, d); }); return o; }
    o += US;
    D['建物'].forEach(function (d, i) { o += hitotsu(i, P[i][0], P[i][1], w ? 212 : k === 2 ? 196 : 188, w ? 150 : 118, d, 1, 42, 16, w ? 20 : 18); });
    return o;
  }
  /* 足もと：畑、道、雪 */
  function ashi(j, W, y, h) {
    if (j === 'michi') return r(-900, y, W + 1800, h, '#5b6f80') + p('M-900 ' + (y + h / 2) + 'H' + (W + 900), 'none', 'stroke="#fff" stroke-width="3" stroke-dasharray="26 18"');
    if (j === 'hatake') { for (var o = r(-900, y, W + 1800, h, '#b98a5a'), x = -880; x < W + 900; x += 24) o += p('M' + x + ' ' + (y + h - 6) + 'v-14m0 8l-6-8m6 8l6-8', 'none', 'stroke="#2f7a66" stroke-width="3"'); return o; }
    return r(-900, y, W + 1800, h, v('yu3'));
  }
  function heya(k) {
    var B = BA[naka], G = B.g, W = [0, 400, 620, 1240][k], w = k === 3, o = '', L = [], y = 0, n = 0, oks = [], rows = [];
    G.forEach(function (g) { g.at = n; n += g.e.length; });
    if (w) B.narabi.forEach(function (R) { rows.push(R.map(function (q) { return { g: q[0], a: q[1], b: q[2] }; })); });
    else G.forEach(function (g, gi) { for (var a = 0; a < g.e.length; a += k + 1) rows.push([{ g: gi, a: a, b: Math.min(g.e.length, a + k + 1) }]); });
    rows.forEach(function (R, ri) {
      var ko = R.reduce(function (s, q) { return s + q.b - q.a; }, 0), pt = w ? 1240 / Math.max(6, ko) : W / (k + 1), kan = w || !R[0].a, xx = w ? 0 : 0; /* 看板を立てる段か */
      if (w && n <= 2) pt = 330;
      var top = y + (kan ? 100 : 12), h = w ? 112 : 108; y = top + h; oks.push(top - (kan ? 40 : 0));
      if (w && n <= 2) xx = (1240 - pt * ko) / 2;
      R.forEach(function (q) {
        var g = G[q.g], lw = Math.min(pt - 12, w ? 196 : 188);
        if (kan) { var na = g.n + (q.a ? '（つづき）' : ''), ys = q.a ? '' : fmt(g.y) + '円', sw = Math.min((q.b - q.a) * pt - (w ? 14 : 6), q.b - q.a > 1 ? (w ? 280 : 380) : 200), sx = xx + (pt - lw) / 2; if (w && q.b - q.a === 1 && xx) { sw = 210; sx = xx + (pt + lw) / 2 - sw; } /* 右はしの1つだけの看板は、左へ広げる */
          L.push('<g class="kanban" data-g="' + q.g + '" transform="translate(' + sx + ' ' + (top - 46) + ')">' + r(20, 0, 6, 36, '#8a4b36') + r(sw - 40, 0, 6, 36, '#8a4b36') + '<rect class="ita" y="-26" width="' + sw + '" height="38" rx="8" fill="#16304a"/><text x="13" y="0" font-size="18" data-fit="' + (sw - 34) + '" font-weight="900" fill="#fff">' + esc(na) + '</text><text x="' + (sw - 13) + '" y="0" font-size="21" font-weight="900" text-anchor="end" fill="#f5bd33">' + ys + '</text></g>'); }
        for (var i = q.a; i < q.b; i++) { L.push(hitotsu(g.at + i, xx + pt / 2, y, lw, h - (kan ? 6 : 0), g.e[i], w ? .9 : .84, w ? 34 : 40, 15, w ? 17 : 18)); xx += pt; }
      });
      y += w ? 58 : 54;
    });
    y += 14; var jh = B.ji === 'yuki' ? 14 : 44, H = y + jh - (B.ji === 'yuki' ? 0 : 20);
    T.setAttribute('viewBox', '0 0 ' + W + ' ' + H);
    o = DEF + (FUYU ? '' : sora(w ? [960, 58, 30] : [k === 2 ? 430 : 300, 50, 22], w ? [[600, 80, .9], [230, 80, .75]] : [[130, 66, .6]])) + p(w ? 'M-900 260V120L-700 40L-520 130L-330 30L-140 130L60 40L230 120L420 20L600 120L790 36L960 125L1130 30L1300 120L1500 40L1700 130L1900 50L2140 130V260Z' : 'M-900 250V120L-700 40L-500 130L-300 40L-120 130L0 150L70 60L130 110L220 20L300 105L350 60L430 130L520 50L620 130L760 50L900 140L1100 60L1520 150V250Z', 'url(#m)');
    oks.forEach(function (t, i) { if (w || rows[i][0].a === 0) o += oka(W, H, Math.max(t + 60, 170), B.ji === 'hatake' ? ['ha1', 'ha2', 'ha3', 'ha2'][rows[i][0].g % 4] : ['he1', 'he2'][(w ? i : rows[i][0].g) % 2], 22); });
    return o + ashi(B.ji, W, H - jh, jh) + US + L.join('');
  }
  function kaku(zettai) { var k = ban(); if (k === haba && !zettai) return; haba = k; T.innerHTML = naka === null ? machi(k) : BA[naka].toku ? machi(k, BA[naka]) : heya(k); awaseru(); jiawase(); kaku.a = T.getScreenCTM().a; shirushi(); fuchi(); }
  function obi(a, u, links, hoka) { /* hoka は「ほか」に入っている事業の数。x[3] は行き先、x[4] は「市の一般のお金」（いつも同じ色） */ var iro = function (x, i) { return C[x[4] ? 4 : i]; }, s = a.reduce(function (q, x) { return q + x[2]; }, 0); return '<div class="strip">' + a.map(function (x, i) { return '<i style="flex:' + (x[2] / s * 100).toFixed(3) + ' 0 0;background:' + iro(x, i) + '"></i>'; }).join('') + '</div><ul class="lg">' + a.map(function (x, i) { var h = links ? links[i] : x[3]; return '<li><i style="background:' + iro(x, i) + '"></i><span>' + (h ? '<a href="' + h + '">' + esc(x[0]) + '</a>' : hoka && i === 3 ? '<button id="hk" type="button" aria-controls="hi" aria-expanded="' + ake() + '">' + esc(x[0]) + ' ' + hoka + '事業を見る</button>' : esc(x[0])) + '</span><span>' + esc(x[1]) + (/未満$/.test(x[1]) ? '' : u) + '</span></li>'; }).join('') + '</ul>'; }
  /* 「そのほか」の「ほか」の中の事業の一覧。開いているかは、履歴の中（history.state.ake）に置く。事業のページから戻ったとき、開いたままにするため。名前は、書き出しの道具が言葉ごとに包んだ HTML */
  function ake() { return !!(history.state && history.state.ake); }
  function ichiran(L) { return '<ul id="hi" aria-live="off"' + (ake() ? '' : ' hidden') + '>' + L.map(function (x) { return '<li><span>' + (x[1] ? '<a href="' + x[1] + '">' + x[0] + '</a>' : x[0]) + '</span><span>' + esc(x[2]) + '</span></li>'; }).join('') + '</ul>'; }
  function atama(n, y, s, real) { $('ca').innerHTML = '<h2>' + esc(n) + '</h2><p class="big">' + fmt(y) + '<small>円</small></p>' + '<p class="honto">本当の額は <span>' + esc(real) + '</span></p>' + '<p class="say">' + esc(s) + '</p>'; }
  function hyouji(i) {
    sel = i; var B = BA[naka], h = '';
    if (B.doko && i < 0 && location.hash === '#dokokara/ippan') { var P = B.ippan; atama(P.n, P.y, P.s, P.r); $('ci').innerHTML = '<h3>中身</h3>' + obi(P.a, '円') + '<p class="pay">' + esc(P.t) + '</p><p>名前か絵を押すと、どんなお金かが出ます。</p><button id="mo" type="button">↑ 絵にもどる</button>'; return shirushi(); }
    if (i < 0) { atama(B.doko ? B.n : B.n + '（' + B.t + '）', B.y, B.s, B.r); if (B.g.length > 1) h = '<h3>分けると</h3>' + obi(B.g.map(function (g) { return [g.n, fmt(g.y), g.v]; }), '円'); if (B.zan) h += '<p class="pay">' + esc(B.zan) + '</p>'; h += '<div class="shitsugi"><p><a class="okii" href="' + B.gk[2] + '">議会の質疑を読む（' + B.gk[0] + '問）&#8288;<svg class="soto" viewBox="0 0 12 12" aria-hidden="true"><path d="M4 1.5h6.5V8M10.2 1.8 2 10" fill="none" stroke="currentColor" stroke-width="1.8"/></svg></a><small>' + esc(B.gk[1]) + 'の区切り。<span>みらい議会＠高山市へ移ります</span></small></p></div>'; $('ci').innerHTML = h + '<p>絵を押すと、' + (B.doko ? 'だれが払うか、何に使われるか' : '何に使うお金か') + 'が出ます。</p>'; if (AI[B.id]) { var ai = AI[B.id].cloneNode(true); $('ci').querySelector('.shitsugi').appendChild(ai); window.ai15(ai); } return shirushi(); }
    var d; B.g.forEach(function (g) { if (i >= g.at && i < g.at + g.e.length) d = g.e[i - g.at]; });
    atama(d.n, d.y, d.s, d.r);
    if (B.doko) { h = '<h3>だれが払う？</h3><p class="pay">' + esc(d.w) + '</p><h3>何に使われる？</h3>' + obi(d.a, '円') + (d.t ? '<p class="pay">' + esc(d.t) + '</p>' : '') + '<ul class="michi">' + d.u.map(function (x) { return '<li><a href="' + x[1] + '">くわしく見る' + (d.u.length > 1 ? '：' + esc(x[0]) : '') + '</a></li>'; }).join('') + '</ul>'; }
    else h = '<h3>何に使う？</h3>' + obi(d.a, '円', d.naka, d.hoka && d.hoka[0]) + (d.hoka ? ichiran(d.hoka[1]) : '');
    if (!d.naka && !B.doko) {
      h += '<h3>だれに払う？</h3><p class="pay">' + esc(d.w) + '</p>' + (d.z ? '<h3>どこから来たお金？</h3>' + obi(d.z, '') : '');
      if (d.q) h += '<details><summary>市が減らせる？</summary><p><b>' + esc(d.q[0]) + '</b>。' + esc(d.q[1]) + '</p></details>';
      if (d.u) h += (d.v ? '<ul class="michi wataru23">' + d.v.map(function (x) { return '<li><a href="' + x[1] + '">渡した先の会計を見る：' + esc(x[0]) + '</a></li>'; }).join('') + '</ul>' : '') + '<ul class="michi">' + d.u.map(function (x) { return '<li><a href="' + x[1] + '">くわしく見る' + (d.u.length > 1 ? '：' + esc(x[0]) : '') + '</a></li>'; }).join('') + d.d.map(function (x) { return '<li><a class="dou" href="' + x[1] + '">どう決まった？' + (d.d.length > 1 ? '：' + esc(x[0]) : '') + '</a></li>'; }).join('') + '</ul>';
    }
    $('ci').innerHTML = h + '<button id="mo" type="button">↑ 絵にもどる</button>'; shirushi();
  }
  function shirushi() { T.querySelectorAll('.b').forEach(function (e) { if (naka === null || BA[naka].toku) return e.removeAttribute('aria-pressed'); var on = +e.dataset.i === sel; e.classList.toggle('on', on); e.setAttribute('aria-pressed', on); }); obi41(); }
  /* せまい画面の下の帯：町の絵と別の財布の場面では出さない。左は、絵を押したあとだけ */
  function obi41() { var on = naka !== null && !BA[naka].toku; $('modo41').hidden = !on; $('hi41').hidden = !$('mo'); document.documentElement.classList.toggle('ob41', on); }
  function basho() { var h = decodeURIComponent(location.hash.slice(1)).split(/[-\/]/)[0], i = BA.findIndex(function (b) { return b.id === h; }); return i < 0 ? null : i; }
  function eban() { /* #omise/sukii の、うしろの名前の絵 */ var h = decodeURIComponent(location.hash).split('/')[1], r = -1, n = 0; if (naka !== null && h) BA[naka].g.forEach(function (g) { g.e.forEach(function (e) { if (e.i === h) r = n; n++; }); }); return r; }
  /* うさぎ：めったに出ない。絵のうしろから出て、となりの絵のうしろへ跳ぶ。かざりなので、押せない・読み上げない。間と当たりは settei.js */
  var kuji = 0, deta = false; /* deta＝さっきのくじで出た（つぎの1回は、はずれにする） */
  function usagi() {
    var u = document.getElementById('us'), P = [], N = [], me = function (q) { var b = q.getBoundingClientRect(); return b.top >= 0 && b.bottom <= innerHeight; }; if (shizuka() || !u || u.firstChild) return false;
    T.querySelectorAll('.b').forEach(function (e) { var m = /translate\(([-\d.]+) ([-\d.]+)\)/.exec(e.getAttribute('transform')), a = e.querySelector('.oki').getBBox(), t = +/translate\(([-\d.]+)/.exec(e.querySelector('.oki').getAttribute('transform'))[1], s = +/scale\(([-\d.]+)/.exec(e.querySelector('.oki').getAttribute('transform'))[1]; P.push({ e: e, y: +m[2], x: +m[1] + t + (a.x + a.width / 2) * s, h: a.height * s, w: a.width * s }); });
    P.forEach(function (a, i) { var b = P[i + 1]; if (b && Math.abs(a.y - b.y) < 40) N.push([a, b], [b, a]); });
    var M = N.filter(function (q) { return me(q[0].e) && me(q[1].e); }); if (M.length) N = M; if (!N.length) return false;
    var q = N[Math.floor(Math.random() * N.length)], a = q[0], b = q[1], k = Math.min(1, a.h / 4 / 26, b.h / 4 / 26), muki = b.x > a.x ? 1 : -1, taka = Math.max(a.h, b.h) * .45 + 34, hajimari = null;
    u.innerHTML = '<g opacity="0"><ellipse cx="-13" cy="-7" rx="4" ry="3.6" class="us2"/><ellipse cx="-2" cy="-8" rx="11.5" ry="7.5" class="us1"/><ellipse cx="-7" cy="-3" rx="6.5" ry="3" class="us1"/><path d="M5-3L10 0" class="us3"/><ellipse cx="5" cy="-20" rx="2.3" ry="6.4" transform="rotate(-24 5 -20)" class="us2"/><ellipse cx="8.5" cy="-20" rx="2.4" ry="6.6" transform="rotate(-8 8.5 -20)" class="us1"/><circle cx="9" cy="-12" r="5.4" class="us1"/><circle cx="11" cy="-13" r=".95" fill="#16304a"/></g>';
    var g = u.firstChild; requestAnimationFrame(function koma(ima) {
      if (!g.isConnected) return; if (hajimari === null) hajimari = ima; var t = (ima - hajimari) / 1000; if (t >= 1) return g.remove();
      var x = a.x + (b.x - a.x) * t, y = a.y + (b.y - a.y) * t - 10 - 4 * taka * t * (1 - t); g.setAttribute('opacity', Math.min(1, t / .08, (1 - t) / .08).toFixed(2));
      g.setAttribute('transform', 'translate(' + x.toFixed(1) + ' ' + y.toFixed(1) + ') scale(' + (k * muki).toFixed(3) + ' ' + k.toFixed(3) + ') rotate(' + (-26 + 52 * t).toFixed(1) + ')'); requestAnimationFrame(koma);
    }); return true;
  }
  function kujibiki() { /* 場面が変わるたびに、はじめから数えなおす */
    var U = window.SETTEI.usagi; clearTimeout(kuji); if (naka !== null && BA[naka].toku) return; /* 別の財布の場面には出ない */ if (window.SETTEI.dasu === '0') return;
    if (window.SETTEI.dasu === '1') { kuji = setTimeout(function () { window.SETTEI.dasu = '0'; usagi(); }, 3000); return; }
    kuji = setTimeout(function () { var atari = Math.random() < 1 / U.atari, tsuzuki = deta; deta = atari && !tsuzuki && !document.hidden && usagi(); kujibiki(); }, (U.ma[0] + Math.random() * (U.ma[1] - U.ma[0])) * 1000);
  }
  function yoseru(s) { var q = $('card').getBoundingClientRect(); if (q.top > innerHeight - 180) $('card').scrollIntoView({ behavior: s ? 'smooth' : 'auto', block: innerWidth >= 1100 ? 'end' : 'start' }); }
  function utsuru(ugoku) { /* アドレスに合わせて、町か、建物の中を出す */
    var mae = naka; naka = basho(); sel = eban(); var dk = naka !== null && !!BA[naka].doko, tk = naka !== null && !!BA[naka].toku; $('bk').hidden = naka === null || dk || tk; /* 「どこから来た？」は、切りかえで町に戻る */ document.querySelector('.at').classList.toggle('tate', dk || tk); document.querySelector('.at').classList.toggle('betsu', tk); $('saifu').hidden = naka !== null && !dk && !tk; $('saifu').querySelectorAll('a').forEach(function (a) { var on = a.dataset.b === (tk ? BA[naka].id : ''); a.classList.toggle('ima', on); if (on) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current'); }); $('f0').hidden = !tk || BA[naka].id !== 'tokubetsu'; $('f2').hidden = !tk || BA[naka].id !== 'kigyou'; $('f1').hidden = tk; $('kiri').hidden = naka !== null && !dk; $('kt').classList.toggle('ima', naka === null); $('kd').classList.toggle('ima', dk); $(dk ? 'kd' : 'kt').setAttribute('aria-current', 'page'); $(dk ? 'kt' : 'kd').removeAttribute('aria-current');
    if (naka === null) { $('ca').innerHTML = hajime[0]; $('ci').innerHTML = hajime[1]; $('hd').innerHTML = hajime[2]; $('hp').innerHTML = hajime[3]; T.setAttribute('aria-label', '町の絵。建物を押すと、中に入ります'); document.title = hajime[4]; }
    else if (tk) { var K = BA[naka]; $('hd').innerHTML = K.hd.map(esc).join('<br>'); $('hp').innerHTML = esc(K.hp) + '<small>' + esc(K.ho) + '</small>'; T.setAttribute('aria-label', $('saifu').querySelector('[data-b="' + K.id + '"] b').textContent + 'の絵。建物を押すと、その会計のページへ移ります'); document.title = K.hd.join('') + '｜' + hajime[4].split('｜')[1]; $('ca').innerHTML = '<h2>' + esc(K.cn) + '</h2><p class="honto">本当の額は <span>' + K.cr + '</span></p><p class="say">' + esc(K.cs) + '</p>'; $('ci').innerHTML = '<h3>建物ごとの額</h3><p class="soe">押すと、会計のページへ移ります。' + esc(K.go) + '</p><ul class="nashi">' + K.tate.map(function (t) { return '<li><a href="' + t.u + '"><span>' + esc(t.n) + '</span><span>' + fmt(t.y) + '円<small>' + t.r + '</small></span></a></li>'; }).join('') + '</ul>'; }
    else { var B = BA[naka], na = B.hd || B.n + 'の中'; $('hd').textContent = na; $('hp').textContent = B.hp || (B.bk ? '青白い硬貨は、預けて戻ってくる見込みのお金です。' : ''); T.setAttribute('aria-label', (B.doko ? '市に入るお金の絵' : B.n + 'の中の絵') + '。絵を押すと、下に説明が出ます'); document.title = na + '｜' + hajime[4].split('｜')[1]; }
    kaku(true); if (naka !== null && !tk) hyouji(sel); if (!ugoku || mae !== naka) { deta = false; kujibiki(); }
    var kb = naka !== null && location.hash.split('-')[1]; if (kb) { var gg = BA[naka].g[+kb]; if (gg) { gg = T.querySelector('.b[data-i="' + gg.at + '"]'); if (gg.getBoundingClientRect().bottom > innerHeight) gg.scrollIntoView({ block: 'center' }); } } /* #omise-1 は、2つめの看板の所へ */ tsuku();
    if (!ugoku) { /* ほかのページから戻ったときは、離れたときの所へ */
      var y = history.state && history.state.y; if (y === undefined || y === null) { if (sel >= 0 || ip()) yoseru(); return; }
      history.scrollRestoration = 'manual'; scrollTo(0, y); addEventListener('load', function () { scrollTo(0, y); setTimeout(function () { history.scrollRestoration = 'auto'; }, 0); }); var st = Object.assign({}, history.state); delete st.y; history.replaceState(st, ''); return;
    }
    T.classList.remove('go'); void T.getBoundingClientRect(); T.classList.add('go'); scrollTo(0, 0);
    if (sel >= 0 || ip()) { $('hd').focus({ preventScroll: true }); return yoseru(); }
    var f = naka === null && mae !== null ? T.querySelector('.b[data-i="' + mae + '"]') || $('hd') : $('hd'); f.focus({ preventScroll: true });
    if (f !== $('hd') && f.getBoundingClientRect().bottom > innerHeight) f.scrollIntoView({ block: 'center' });
  }
  /* #omise-1 で着いたとき、その番号の看板（「（つづき）」も）のふちを、少しの間だけ目立たせる。形は machi.css の .tsuita。時間は、画面に映ってから数える（裏のタブでは、まだ数えない） */
  var tsuita = null, tsuitaT = 0, tsuitaR = 0;
  function fuchi() { T.querySelectorAll('.kanban').forEach(function (e) { e.classList.toggle('tsuita', tsuita !== null && +e.dataset.g === tsuita); }); }
  function tsuku() {
    var m = /^#[^\/-]+-(\d+)$/.exec(location.hash); clearTimeout(tsuitaT); cancelAnimationFrame(tsuitaR); tsuita = m && naka !== null && !BA[naka].toku && BA[naka].g[+m[1]] ? +m[1] : null; fuchi();
    if (tsuita !== null) tsuitaR = requestAnimationFrame(function () { tsuitaT = setTimeout(function () { tsuita = null; fuchi(); }, 2500); });
  }
  function ip() { return location.hash === '#dokokara/ippan'; }
  function osu(e) {
    var g = e.target.closest && e.target.closest('.b'); if (!g) return; var i = +g.dataset.i;
    if (naka === null) { history.pushState({ machi: 1 }, '', '#' + D['建物'][i].id); return utsuru(true); }
    if (BA[naka].toku) { history.replaceState(Object.assign({}, history.state, { y: scrollY }), ''); location.href = BA[naka].tate[i].u; return; }
    if (ake()) history.replaceState(Object.assign({}, history.state, { ake: false }), ''); /* 絵を押しかえたら、閉じたところから */
    hyouji(i); var id; BA[naka].g.forEach(function (x) { if (i >= x.at && i < x.at + x.e.length) id = x.e[i - x.at].i; });
    history.replaceState(history.state, '', '#' + BA[naka].id + '/' + id); yoseru(!shizuka()); /* 押しかえは、履歴を足さない */
  }
  document.querySelectorAll('.nojs .ai15').forEach(function (d) { AI[d.parentNode.dataset.id] = d; d.remove(); }); /* 自分の AI に聞く：建物ごとの欄。スクリプトなしの所にあるものを、帯で使う */
  hajime.push(document.title);
  T.addEventListener('click', osu); T.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); osu(e); } });
  function machie() { if (history.state && history.state.machi) return history.back(); history.replaceState(null, '', location.href.split('#')[0]); utsuru(true); }
  $('bk').addEventListener('click', machie);
  $('kiri').addEventListener('click', function (e) { var a = e.target.closest('a'); if (!a || e.ctrlKey || e.metaKey || e.shiftKey) return; e.preventDefault(); if (a.getAttribute('aria-current')) return; if (a.id === 'kt') return machie(); history.pushState({ machi: 1 }, '', '#dokokara'); utsuru(true); }); /* 頭の切りかえ */
  $('saifu').addEventListener('click', function (e) { var a = e.target.closest('a'); if (!a || e.ctrlKey || e.metaKey || e.shiftKey) return; e.preventDefault(); if (a.getAttribute('aria-current')) return; history.pushState(null, '', a.dataset.b ? '#' + a.dataset.b : location.href.split('#')[0]); utsuru(true); }); /* 財布の切りかえ */
  $('card').addEventListener('click', function (e) { if (e.target.id !== 'hk') return; history.replaceState(Object.assign({}, history.state, { ake: !ake() }), ''); e.target.setAttribute('aria-expanded', ake()); $('hi').hidden = !ake(); });
  function eni() { var g = T.querySelector('.b[data-i="' + Math.max(sel, 0) + '"]'); g.scrollIntoView({ behavior: shizuka() ? 'auto' : 'smooth', block: 'center' }); g.focus({ preventScroll: true }); }
  $('card').addEventListener('click', function (e) { if (e.target.id === 'mo') eni(); }); $('hi41').addEventListener('click', eni);
  $('mi41').addEventListener('click', function (e) { if (e.ctrlKey || e.metaKey || e.shiftKey) return; e.preventDefault(); machie(); });
  document.addEventListener('click', function (e) { if (e.target.closest && e.target.closest('a[href]')) history.replaceState(Object.assign({}, history.state, { y: scrollY }), ''); }); /* 離れるときの画面の位置 */
  addEventListener('popstate', function () { utsuru(true); }); addEventListener('resize', function () { kaku(Math.abs(T.getScreenCTM().a - kaku.a) > .01); });
  utsuru(false);
})();
