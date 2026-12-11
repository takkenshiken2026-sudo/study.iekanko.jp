(function () {
  var el = document.getElementById('bigmap'), f = document.getElementById('zf');
  function start() {
    if (!window.L) return setTimeout(start, 50);
    var map = L.map(el, {scrollWheelZoom: false}).setView([36.2, 137.8], 5);
    L.tileLayer('https://cyberjapandata.gsi.go.jp/xyz/pale/{z}/{x}/{y}.png', {maxZoom: 18, attribution: '<a href="https://maps.gsi.go.jp/development/ichiran.html" target="_blank" rel="noopener">国土地理院</a>'}).addTo(map);
    var COL = {'国立': '#1a8f5a', '私立': '#1a8f5a', '公立': '#1a8f5a'};
    fetch('/shogaku/sagasu/schools.json').then(function (r) { return r.json(); }).then(function (D) {
      var groups = {};
      D.schools.forEach(function (s) {
        if (s.la == null) return;
        var g = groups[s.e] || (groups[s.e] = L.layerGroup().addTo(map));
        L.circleMarker([s.la, s.lo], {radius: 7, weight: 2, color: '#ffffff', fillColor: COL[s.e] || '#1a8f5a', fillOpacity: 1})
          .bindPopup('<a href="' + s.u + '">' + s.n.replace(/</g, '&lt;') + '</a><br>' + D.pref[s.p] + '・' + s.e + (s.st ? '<br>最寄り：' + s.st + '駅' : ''))
          .bindTooltip(s.n).addTo(g);
      });
      f.addEventListener('change', function (ev) {
        var t = ev.target;
        if (t.type === 'checkbox' && groups[t.name]) { if (t.checked) groups[t.name].addTo(map); else map.removeLayer(groups[t.name]); }
        if (t.name === 'area') {
          if (!t.value) { map.setView([36.2, 137.8], 5); return; }
          var a = t.value.split('-'), pts = D.schools.filter(function (s) { return s.la != null && s.p >= +a[0] && s.p <= +a[1]; }).map(function (s) { return [s.la, s.lo]; });
          if (pts.length) map.fitBounds(pts, {padding: [30, 30], maxZoom: 13});
        }
      });
    });
  }
  start();
})();
