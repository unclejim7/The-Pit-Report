/* The Pit Report: holiday extras, Dec 1 through Jan 1 (Central time), then they turn themselves off.
   - Countdown to New Year's and to Season 2 (Jan 2) at the top of the masthead (shown to everyone).
   - Snow, Christmas lights and Santa's sleigh (skipped for anyone with "reduce motion" on).
   Nothing here blocks taps or scrolling. */
(function () {
  var now = new Date(new Date().toLocaleString('en-US', { timeZone: 'America/Chicago' }));
  var m = now.getMonth(), d = now.getDate();
  if (!(m === 11 || (m === 0 && d === 1))) return;
  var calm = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var top = null;   // flow box at the top of the masthead that holds the countdown and the sleigh

  function topBox() {
    if (top) return top;
    var head = document.querySelector('header.mast2, header.masthead');
    if (!head) return null;
    var css = document.createElement('style');
    css.textContent =
      'header.has-holiday{position:relative}' +
      '.holiday-top{margin:-12px 0 4px}' +
      'header.has-lights .holiday-top{padding-top:30px}' +
      '.ny-count{display:inline-flex;flex-wrap:wrap;justify-content:center;gap:4px 12px;padding:5px 14px;border-radius:999px;' +
        'background:var(--card-bg);border:1px solid var(--border);font-family:var(--font-mono);font-size:12px;color:var(--text)}' +
      '.ny-count b{font-weight:600;color:var(--primary);font-variant-numeric:tabular-nums}' +
      'body.dark-mode .ny-count b{color:var(--teal-bright)}';
    document.head.appendChild(css);
    top = document.createElement('div');
    top.className = 'holiday-top';
    head.classList.add('has-holiday');
    head.insertBefore(top, head.firstChild);
    return top;
  }

  function countdown() {
    var box = topBox();
    if (!box) return;
    var y = m === 11 ? now.getFullYear() + 1 : now.getFullYear();
    var newYear = Date.UTC(y, 0, 1, 6), season2 = Date.UTC(y, 0, 2, 6);   // midnight Central (UTC-6)
    var el = document.createElement('div');
    el.className = 'ny-count';
    el.setAttribute('role', 'timer');
    box.appendChild(el);
    function fmt(ms) {
      var t = Math.max(0, Math.floor(ms / 1000)), dd = Math.floor(t / 86400), hh = Math.floor(t % 86400 / 3600),
          mm = Math.floor(t % 3600 / 60), ss = t % 60;
      function p(n) { return (n < 10 ? '0' : '') + n; }
      return (dd ? dd + 'd ' : '') + p(hh) + ':' + p(mm) + ':' + p(ss);
    }
    function tick() {
      var t = Date.now();
      var ny = t < newYear ? '\ud83c\udf86 New Year in <b>' + fmt(newYear - t) + '</b>' : '\ud83c\udf89 Happy New Year!';
      var s2 = t < season2 ? '\ud83c\udfc1 Season 2 in <b>' + fmt(season2 - t) + '</b>' : '\ud83c\udfc1 Season 2 is live';
      el.innerHTML = '<span>' + ny + '</span><span>' + s2 + '</span>';
    }
    tick();
    setInterval(tick, 1000);
  }

  function start() {
    var c = document.createElement('canvas');
    c.setAttribute('aria-hidden', 'true');
    c.style.cssText = 'position:fixed;inset:0;width:100%;height:100%;pointer-events:none;z-index:50';
    document.body.appendChild(c);
    var ctx = c.getContext('2d'), dpr = Math.min(window.devicePixelRatio || 1, 2), W, H, flakes = [];
    function size() {
      W = window.innerWidth; H = window.innerHeight;
      c.width = W * dpr; c.height = H * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      var want = Math.round(Math.min(110, W * H / 9000));
      while (flakes.length < want) flakes.push(flake(true));
      flakes.length = want;
    }
    function flake(anywhere) {
      var r = 1 + Math.random() * 2.6;
      return { x: Math.random() * W, y: anywhere ? Math.random() * H : -10, r: r,
               vy: 0.35 + r * 0.32, sway: Math.random() * Math.PI * 2, sw: 0.4 + Math.random() * 0.8,
               a: 0.45 + Math.random() * 0.5 };
    }
    var last = 0;
    function frame(t) {
      var dt = Math.min(3, last ? (t - last) / 16.7 : 1); last = t;
      var dark = document.body.classList.contains('dark-mode');
      ctx.clearRect(0, 0, W, H);
      ctx.fillStyle = dark ? '#ffffff' : '#8aa2d4';
      for (var i = 0; i < flakes.length; i++) {
        var f = flakes[i];
        f.y += f.vy * dt; f.sway += 0.012 * dt; f.x += Math.sin(f.sway) * f.sw * 0.5 * dt;
        if (f.y > H + 10) { flakes[i] = flake(false); continue; }
        if (f.x > W + 10) f.x = -10; else if (f.x < -10) f.x = W + 10;
        ctx.globalAlpha = dark ? f.a : f.a * 0.7;
        ctx.beginPath(); ctx.arc(f.x, f.y, f.r, 0, 6.2832); ctx.fill();
      }
      ctx.globalAlpha = 1;
      requestAnimationFrame(frame);
    }
    size();
    window.addEventListener('resize', size);
    requestAnimationFrame(frame);
  }
  function santa() {
    var box = topBox();
    if (!box) return;
    var css = document.createElement('style');
    css.textContent =
      '.santa-sky{position:relative;margin:0 -16px;height:62px;overflow:hidden;pointer-events:none}' +
      '.santa-fly{position:absolute;top:24px;left:100%;display:flex;align-items:flex-end;gap:2px;white-space:nowrap;' +
        'font-size:26px;line-height:1;animation:santa-cross 16s linear infinite}' +
      '.santa-fly .deer{display:inline-block;animation:santa-bob 0.9s ease-in-out infinite alternate}' +
      '.santa-fly .deer:nth-child(2){animation-delay:.3s}.santa-fly .deer:nth-child(3){animation-delay:.6s}' +
      '.santa-fly .rein{width:18px;height:2px;margin:0 2px 10px;background:#b3202c;border-radius:2px}' +
      '.santa-fly .ride{position:relative;display:inline-block;font-size:34px;animation:santa-bob 1.1s ease-in-out infinite alternate}' +
      '.santa-fly .ride .claus{position:absolute;left:6px;top:-18px;font-size:26px}' +
      '@keyframes santa-cross{0%{transform:translateX(0)}70%{transform:translateX(calc(-100vw - 320px))}100%{transform:translateX(calc(-100vw - 320px))}}' +
      '@keyframes santa-bob{from{transform:translateY(0)}to{transform:translateY(-5px)}}';
    document.head.appendChild(css);
    var sky = document.createElement('div');
    sky.className = 'santa-sky';
    sky.setAttribute('aria-hidden', 'true');
    sky.innerHTML = '<div class="santa-fly"><span class="deer">\ud83e\udd8c</span><span class="deer">\ud83e\udd8c</span>' +
      '<span class="deer">\ud83e\udd8c</span><span class="rein"></span>' +
      '<span class="ride"><span class="claus">\ud83c\udf85</span>\ud83d\udef7</span></div>';
    box.appendChild(sky);
  }
  function lights() {
    var head = document.querySelector('header.mast2, header.masthead');
    if (!head) return;
    var css = document.createElement('style');
    css.textContent =
      '.xmas-lights{position:absolute;left:0;right:0;top:0;height:38px;pointer-events:none;overflow:hidden}' +
      '.xmas-lights svg{position:absolute;left:0;top:0;width:100%;height:30px}' +
      '.xmas-lights .bulb{position:absolute;width:9px;height:13px;margin-left:-4.5px;border-radius:50% 50% 50% 50%/60% 60% 40% 40%;' +
        'background:currentColor;box-shadow:0 0 8px 2px currentColor;animation:xmas-tw 1.6s ease-in-out infinite alternate}' +
      '.xmas-lights .bulb::before{content:"";position:absolute;left:2px;top:-4px;width:5px;height:5px;border-radius:1px;background:#3a3f4b}' +
      '@keyframes xmas-tw{0%{opacity:1}100%{opacity:.35;box-shadow:0 0 2px 0 currentColor}}';
    document.head.appendChild(css);
    var box = document.createElement('div');
    box.className = 'xmas-lights';
    box.setAttribute('aria-hidden', 'true');
    head.classList.add('has-lights');
    head.insertBefore(box, head.firstChild);
    var colors = ['#e8323c', '#2fb35a', '#f5c518', '#3d7bff', '#ff7ad9'];
    function draw() {
      var w = head.clientWidth, gap = 34, n = Math.max(6, Math.floor(w / gap)), step = w / n, pts = [], html = '';
      for (var i = 0; i <= n; i++) {
        var x = i * step, y = 4 + (i % 2 ? 0 : 6);
        pts.push(x.toFixed(1) + ',' + y);
        if (i < n) {
          var bx = x + step / 2, by = 4 + 3 + 5;
          html += '<span class="bulb" style="left:' + bx.toFixed(1) + 'px;top:' + by + 'px;color:' + colors[i % colors.length] +
            ';animation-delay:' + ((i * 0.37) % 1.6).toFixed(2) + 's"></span>';
        }
      }
      box.innerHTML = '<svg viewBox="0 0 ' + w + ' 30" preserveAspectRatio="none"><polyline points="' + pts.join(' ') +
        '" fill="none" stroke="#555b68" stroke-width="1.5"/></svg>' + html;
    }
    draw();
    window.addEventListener('resize', draw);
  }
  function go() { countdown(); if (!calm) { start(); lights(); santa(); } }
  if (document.body) go(); else document.addEventListener('DOMContentLoaded', go);
})();
