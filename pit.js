/* The Pit Report: shared behavior for v2 editions.
   "Copy for the group chat" turns the 30-second version into paste-ready text. */
(function () {
  function clean(s) { return s.replace(/\s+/g, ' ').trim(); }

  function buildText() {
    var head = document.querySelector('.lead-headline');
    var bullets = document.querySelectorAll('.tldr li');
    var urlMeta = document.querySelector('meta[property="og:url"]');
    var url = urlMeta ? urlMeta.getAttribute('content') : location.href;
    var meta = document.querySelectorAll('.mast2-meta span');
    var label = meta.length > 1 ? clean(meta[0].textContent) + ', ' + clean(meta[1].textContent) : '';
    var lines = ['🐍 The Pit Report' + (label ? ' (' + label + ')' : '')];
    if (head) lines.push(clean(head.textContent));
    lines.push('');
    bullets.forEach(function (li) { lines.push('• ' + clean(li.textContent)); });
    lines.push('', 'Full report: ' + url);
    return lines.join('\n');
  }

  function fallbackCopy(text) {
    var ta = document.createElement('textarea');
    ta.value = text;
    ta.setAttribute('readonly', '');
    ta.style.position = 'fixed';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.select();
    var ok = false;
    try { ok = document.execCommand('copy'); } catch (e) {}
    document.body.removeChild(ta);
    return ok;
  }

  document.querySelectorAll('[data-copy-tldr]').forEach(function (btn) {
    var original = btn.textContent;
    function done(ok) {
      btn.textContent = ok ? 'Copied ✓' : 'Copy failed';
      btn.classList.toggle('copied', ok);
      setTimeout(function () { btn.textContent = original; btn.classList.remove('copied'); }, 2000);
    }
    btn.addEventListener('click', function () {
      var text = buildText();
      if (navigator.share && /Mobi|Android|iPhone/i.test(navigator.userAgent)) {
        navigator.share({ text: text }).then(function () { done(true); }, function () {});
        return;
      }
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(function () { done(true); }, function () { done(fallbackCopy(text)); });
      } else {
        done(fallbackCopy(text));
      }
    });
  });
})();
