// 学校ページの地図（地理院タイル）。.map 要素の data-lat / data-lon を中心に表示する
document.addEventListener('DOMContentLoaded', function () {
  document.querySelectorAll('.map[data-lat]').forEach(function (el) {
    var lat = +el.dataset.lat, lon = +el.dataset.lon;
    var map = L.map(el, { scrollWheelZoom: false }).setView([lat, lon], 15);
    var std = L.tileLayer('https://cyberjapandata.gsi.go.jp/xyz/pale/{z}/{x}/{y}.png',
      { maxZoom: 18, attribution: '<a href="https://maps.gsi.go.jp/development/ichiran.html" target="_blank" rel="noopener">地理院タイル</a>' }).addTo(map);
    var photo = L.tileLayer('https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/{z}/{x}/{y}.jpg',
      { maxZoom: 18, attribution: '<a href="https://maps.gsi.go.jp/development/ichiran.html" target="_blank" rel="noopener">地理院タイル</a>' });
    L.control.layers({ '地図': std, '写真': photo }, null, { collapsed: false }).addTo(map);
    L.marker([lat, lon], { title: el.dataset.name }).addTo(map);
  });
});
