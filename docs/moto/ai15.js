/* 自分の AI に聞く。選んだ質問と資料を、この機械のクリップボードに入れるだけ。どこへも送らない */
/* D: 欄の全体（m.html の ai15）。返すのは、選んである質問に文を合わせる働き。文が選ぶたびに変わるページ（選んで足す）は、.moto(文) で入れかえる */
window.ai15 = function (D) {
  var T = D.querySelector('textarea'), R = D.querySelectorAll('input[type=radio]'), K = D.querySelector('.ai-kekka'), B = D.querySelector('.ai-bun'), moto, i, q0 = R[0].parentNode.textContent.trim();
  function ireru(t) { moto = t; i = t.indexOf('\n質問：\n' + q0 + '\n') + 5; }
  ireru(T.defaultValue);
  function kaku() { var r = D.querySelector('input:checked'), q = r === R[R.length - 1] ? 'ここに質問を書いてください：' : r.parentNode.textContent.trim(); T.value = moto.slice(0, i) + q + moto.slice(i + q0.length); K.textContent = ''; }
  function deta() { K.textContent = 'コピーしました。ChatGPT や Claude などに貼ってください。'; }
  function furui() { /* 新しい仕組みが使えないとき：文を開いて選び、むかしの仕組みでコピーする。それもだめなら、選んだままにして知らせる */
    var ake = B.open, ok = false; B.open = true; T.focus({ preventScroll: true }); T.select(); try { ok = document.execCommand('copy'); } catch (e) { }
    if (ok) { B.open = ake; D.querySelector('.ai-utsusu').focus({ preventScroll: true }); deta(); } else K.textContent = 'コピーできませんでした。下の文を選んであります。自分でコピーしてください。';
  }
  R.forEach(function (r) { r.addEventListener('change', kaku); }); kaku();
  D.querySelector('.ai-utsusu').addEventListener('click', function () { K.textContent = ''; if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(T.value).then(deta, furui); else furui(); });
  kaku.moto = function (t) { if (t !== moto) { ireru(t); kaku(); } };
  return kaku;
};
