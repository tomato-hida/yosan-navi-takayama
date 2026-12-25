/* 予算ナビ＠高山市：季節とうさぎの設定。変えるときは、ここだけ */
var SETTEI = {
  kisetsu: { haru: [4, 5], natsu: [6, 7, 8], aki: [9, 10, 11], fuyu: [12, 1, 2, 3] }, /* 季節と月 */
  usagi: { ma: [30, 90], atari: 8 } /* くじを引く間（秒。この間のどこか）と、何回に1回当たるか */
};
/* いまの季節：アドレスの印（?kisetsu=haru・natsu・aki・fuyu）があればそれ、無ければ見ている人の機械の月 */
(function () {
  var q = new URLSearchParams(location.search), s = q.get('kisetsu'), K = SETTEI.kisetsu, tsuki = new Date().getMonth() + 1;
  if (!Object.prototype.hasOwnProperty.call(K, s)) s = Object.keys(K).find(function (k) { return K[k].indexOf(tsuki) >= 0; }) || 'fuyu';
  SETTEI.ima = s; SETTEI.dasu = q.get('usagi'); /* 0＝うさぎを出さない、1＝3秒後に必ず1回 */
  document.documentElement.setAttribute('data-kisetsu', s);
})();
