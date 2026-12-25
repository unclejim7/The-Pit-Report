/* The Pit Report: holiday snow, plus Santa and his reindeer flying across the masthead. Falls Dec 1 through Jan 1 (Central time), then turns itself off.
   Skipped for anyone with "reduce motion" on. Never blocks taps or scrolling. */
(function () {
  var now = new Date(new Date().toLocaleString('en-US', { timeZone: 'America/Chicago' }));
  var m = now.getMonth(), d = now.getDate();
  if (!(m === 11 || (m === 0 && d === 1))) return;
  if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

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
    var head = document.querySelector('header.mast2, header.masthead');
    if (!head) return;
    var css = document.createElement('style');
    css.textContent =
      'header.has-santa{position:relative;padding-top:70px}' +
      '.santa-sky{position:absolute;left:0;right:0;top:4px;height:66px;overflow:hidden;pointer-events:none}' +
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
    head.classList.add('has-santa');
    head.insertBefore(sky, head.firstChild);
  }
  function go() { start(); santa(); }
  if (document.body) go(); else document.addEventListener('DOMContentLoaded', go);
})();
