/* The Pit Report: Trader vs Trader. Data is embedded in compare.html by build.py. */
(function () {
  var data = JSON.parse(document.getElementById('vsData').textContent);
  var A = document.getElementById('vsA'), B = document.getElementById('vsB');
  var out = document.getElementById('vsOut'), share = document.getElementById('vsShare');

  function esc(s) {
    return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; });
  }
  function money(v) {
    if (v === null || v === undefined) return 'n/a';
    var a = Math.abs(v), cents = a !== Math.floor(a);
    var s = '$' + a.toLocaleString('en-US', { minimumFractionDigits: cents ? 2 : 0, maximumFractionDigits: cents ? 2 : 0 });
    return v < 0 ? '\u2212' + s : v > 0 ? '+' + s : s;
  }
  function cls(v) { return !v ? '' : v > 0 ? 'chg-up' : 'chg-dn'; }
  function slug(n) { return 'trader-' + n.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') + '.html'; }

  function render() {
    var a = A.value, b = B.value;
    if (a === b) { out.innerHTML = '<p class="dek">Pick two different traders.</p>'; return; }
    var shared = data.comps.filter(function (c) { return c.r[a] && c.r[b]; });
    var aw = 0, bw = 0, at = 0, bt = 0, an = 0, bn = 0, big = null;
    shared.forEach(function (c) {
      var x = c.r[a], y = c.r[b];
      if (x[0] < y[0]) aw++; else if (y[0] < x[0]) bw++;
      if (x[0] === 1) at++;
      if (y[0] === 1) bt++;
      if (x[1] !== null) an += x[1];
      if (y[1] !== null) bn += y[1];
      if (x[1] !== null && y[1] !== null) {
        var gap = Math.abs(x[1] - y[1]);
        if (!big || gap > big.gap) big = { gap: gap, c: c, winner: x[1] > y[1] ? a : b };
      }
    });
    var jabs = data.jabs.filter(function (j) { return (j.from === a && j.to === b) || (j.from === b && j.to === a); });
    var lead = aw > bw ? a : bw > aw ? b : null;
    var verdict = !shared.length ? 'They have never finished in the same comp.' :
      lead ? esc(lead) + ' leads the series ' + Math.max(aw, bw) + '-' + Math.min(aw, bw) + '.' : 'Dead even at ' + aw + '-' + bw + '.';
    var rows = shared.slice().reverse().map(function (c) {
      var x = c.r[a], y = c.r[b], aWon = x[0] < y[0];
      return '<li class="' + (aWon ? 'a' : 'b') + '"><a class="vs-comp" href="' + esc(c.f) + '">' + esc(c.c) + '</a>' +
        '<span class="vs-fin ' + (aWon ? 'won' : '') + '">' + x[0] + ' <small class="' + cls(x[1]) + '">' + money(x[1]) + '</small></span>' +
        '<span class="vs-fin ' + (aWon ? '' : 'won') + '">' + y[0] + ' <small class="' + cls(y[1]) + '">' + money(y[1]) + '</small></span></li>';
    }).join('');
    var jabHtml = jabs.map(function (j) {
      return '<li class="jab"><blockquote>\u201c' + esc(j.text) + '\u201d</blockquote><div class="jab-who">' + esc(j.from) +
        ' <span class="jab-arrow">\u2192</span> ' + esc(j.to) + '</div><div class="jab-meta">' + esc(j.comp) +
        ' \u00b7 <a href="' + esc(j.f) + '">edition</a></div></li>';
    }).join('');
    out.innerHTML =
      '<section class="vs-score">' +
        '<div class="vs-side"><a href="' + slug(a) + '">' + esc(a) + '</a><div class="vs-big">' + aw + '</div></div>' +
        '<div class="vs-mid">head to head<br><small>' + shared.length + ' shared comps</small></div>' +
        '<div class="vs-side"><a href="' + slug(b) + '">' + esc(b) + '</a><div class="vs-big">' + bw + '</div></div>' +
      '</section>' +
      '<p class="dek vs-verdict">' + verdict + '</p>' +
      '<div class="strip">' +
        '<div class="strip-item"><div class="strip-label">Titles in shared comps</div><div class="strip-value">' + at + ' to ' + bt + '</div><div class="strip-sub">' + esc(a) + ' to ' + esc(b) + '</div></div>' +
        '<div class="strip-item"><div class="strip-label">Net in shared comps</div><div class="strip-value"><span class="' + cls(an) + '">' + money(an) + '</span></div><div class="strip-sub">' + esc(a) + '</div></div>' +
        '<div class="strip-item"><div class="strip-label">Net in shared comps</div><div class="strip-value"><span class="' + cls(bn) + '">' + money(bn) + '</span></div><div class="strip-sub">' + esc(b) + '</div></div>' +
        (big ? '<div class="strip-item"><div class="strip-label">Biggest beatdown</div><div class="strip-value">' + esc(big.winner) + '</div><div class="strip-sub">by ' + money(big.gap).replace('+', '') + ', ' + esc(big.c.c) + '</div></div>' : '') +
      '</div>' +
      (rows ? '<section class="comp crypto"><div class="comp-top"><h2>Every shared comp</h2><div class="comp-sub">Finish and P&amp;L · ' + esc(a) + ' left, ' + esc(b) + ' right</div></div>' +
        '<div class="comp-body"><ol class="vs-list">' + rows + '</ol></div></section>' : '') +
      (jabHtml ? '<section><h3 class="section-head">The Jabs</h3><ol class="jabs">' + jabHtml + '</ol></section>' : '');
    var q = '?a=' + encodeURIComponent(a) + '&b=' + encodeURIComponent(b);
    if (location.search !== q) history.replaceState(null, '', q);
    document.title = a + ' vs ' + b + ' \u00b7 The Pit Report';
  }

  var params = new URLSearchParams(location.search);
  var pa = params.get('a'), pb = params.get('b');
  A.value = data.names.indexOf(pa) >= 0 ? pa : data.default[0];
  B.value = data.names.indexOf(pb) >= 0 ? pb : data.default[1];
  A.addEventListener('change', render);
  B.addEventListener('change', render);
  share.addEventListener('click', function () {
    var url = location.href, orig = share.textContent;
    function done(ok) { share.textContent = ok ? 'Link copied \u2713' : 'Copy failed'; setTimeout(function () { share.textContent = orig; }, 2000); }
    if (navigator.share && /Mobi|Android|iPhone/i.test(navigator.userAgent)) {
      navigator.share({ url: url, title: document.title }).then(function () { done(true); }, function () {});
    } else if (navigator.clipboard) {
      navigator.clipboard.writeText(url).then(function () { done(true); }, function () { done(false); });
    } else { done(false); }
  });
  render();
})();
