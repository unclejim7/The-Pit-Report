/* The Pit Report: shared behavior.
   - "Copy for the group chat" turns the 30-second version into paste-ready text
   - the Next up strip counts down to each comp's start time
   - Pit Wrapped: "Save these cards" renders each story card to a PNG */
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

  // ---------------------------------------------------------------- next up countdown
  function untilText(ms) {
    var m = Math.max(1, Math.round(ms / 60000));
    if (m < 60) return 'in ' + m + 'm';
    var h = Math.floor(m / 60); m = m % 60;
    if (h < 24) return 'in ' + h + 'h ' + (m < 10 ? '0' : '') + m + 'm';
    return 'in ' + Math.floor(h / 24) + 'd ' + (h % 24) + 'h';
  }
  document.querySelectorAll('.nextup').forEach(function (box) {
    var items = box.querySelectorAll('li[data-starts]');
    function tick() {
      var now = Date.now(), shown = 0;
      items.forEach(function (li) {
        var t = new Date(li.getAttribute('data-starts'));
        var ms = t - now;
        var clock = li.querySelector('.nu-clock');
        if (isNaN(t) || ms < -2 * 3600000 || shown >= 3) { li.hidden = true; return; }
        li.hidden = false; shown++;
        var when = t.toLocaleString('en-US', { weekday: 'short', hour: 'numeric', minute: '2-digit', timeZone: 'America/Chicago' }) + ' CT';
        li.classList.toggle('is-live', ms <= 0);
        li.classList.toggle('is-soon', ms > 0 && ms < 3600000);
        clock.textContent = ms <= 0 ? 'started' : when + ' · ' + untilText(ms);
      });
      box.hidden = shown === 0;
    }
    tick();
    setInterval(tick, 30000);
  });

  // ---------------------------------------------------------------- Pit Wrapped cards
  function toBlob(canvas) { return new Promise(function (r) { canvas.toBlob(r, 'image/png'); }); }
  document.querySelectorAll('[data-save-cards]').forEach(function (btn) {
    var original = btn.textContent;
    btn.addEventListener('click', async function () {
      var deck = btn.closest('.wrapped-person').querySelector('.wdeck');
      var name = (deck.getAttribute('data-name') || 'pit').replace(/[^A-Za-z0-9]+/g, '-');
      if (!window.html2canvas) { btn.textContent = 'Still loading, tap again'; return; }
      btn.disabled = true;
      btn.textContent = 'Rendering…';
      var files = [];
      try {
        var cards = deck.querySelectorAll('.wcard');
        for (var i = 0; i < cards.length; i++) {
          var c = cards[i];
          var canvas = await window.html2canvas(c, { scale: 1080 / c.offsetWidth, backgroundColor: null, logging: false });
          var blob = await toBlob(canvas);
          files.push(new File([blob], 'pit-wrapped-' + name + '-' + (i + 1) + '.png', { type: 'image/png' }));
        }
        if (navigator.canShare && navigator.canShare({ files: files }) && /Mobi|Android|iPhone|iPad/i.test(navigator.userAgent)) {
          try { await navigator.share({ files: files, title: 'Pit Wrapped' }); } catch (e) {}
        } else {
          files.forEach(function (f) {
            var a = document.createElement('a');
            a.href = URL.createObjectURL(f);
            a.download = f.name;
            document.body.appendChild(a);
            a.click();
            a.remove();
          });
        }
        btn.textContent = 'Saved ✓';
      } catch (e) {
        btn.textContent = 'Could not save, try again';
      }
      btn.disabled = false;
      setTimeout(function () { btn.textContent = original; }, 2500);
    });
  });
})();
