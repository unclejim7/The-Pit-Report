/* The Pit Report: holiday snow. Falls Dec 1 through Jan 1 (Central time), then turns itself off.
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
  if (document.body) start(); else document.addEventListener('DOMContentLoaded', start);
})();
