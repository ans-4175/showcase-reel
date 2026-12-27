// showcase-reel live stage. Puts one section of a real page on the Etalase stage by injecting
// elements at run time. Nothing is written into the page's files, and the page keeps its own code.
(function (root) {
  'use strict';
  function css(t) {
    return '#sr-stage{position:fixed;inset:0;overflow:hidden;z-index:2147483647;font-family:' + t.font + ';-webkit-font-smoothing:antialiased}' +
      '#sr-stage.sr-r9{width:1080px;height:1920px}#sr-stage.sr-r16{width:1920px;height:1080px}' +
      '#sr-light{position:absolute;inset:0;background:radial-gradient(72% 44% at 50% 48%,' + t.studio_light + ' 0%,rgba(255,255,255,0) 72%)}' +
      '#sr-window{position:absolute;inset:0;overflow:hidden}' +
      '#sr-stage.sr-r9 #sr-window{clip-path:inset(560px 0 0 0)}#sr-stage.sr-r16 #sr-window{clip-path:inset(0 0 0 580px)}' +
      '.sr-copy{position:absolute;z-index:3}' +
      '#sr-stage.sr-r9 .sr-copy{left:72px;top:220px;width:936px}' +
      '#sr-stage.sr-r16 .sr-copy{left:96px;top:96px;width:470px}' +
      '.sr-title{margin:0;font-weight:700;letter-spacing:-.025em;line-height:1.06;color:' + t.ink + ';white-space:pre-line;font-size:' + t.title_size + 'px}' +
      '#sr-stage.sr-r16 .sr-title{font-size:' + Math.round(t.title_size * 0.75) + 'px}' +
      '.sr-caps{position:relative;height:3.2em;margin-top:24px;font-size:' + t.caption_size + 'px}' +
      '#sr-stage.sr-r16 .sr-caps{margin-top:18px;font-size:' + Math.round(t.caption_size * 0.8) + 'px}' +
      '.sr-cap{position:absolute;left:0;top:0;margin:0;font-weight:500;line-height:1.35;color:' + t.muted + ';opacity:0}' +
      '#sr-tilt{position:absolute;perspective:1600px;transform-style:preserve-3d;transform-origin:50% 50%;will-change:transform}' +
      '#sr-card{position:absolute;inset:0;border-radius:' + t.radius + ';overflow:hidden;background:#fff;transform-origin:50% 50%;will-change:transform;' +
      'box-shadow:0 60px 120px rgba(0,0,0,.65),0 16px 40px rgba(0,0,0,.5)}' +
      '#sr-edge{position:absolute;inset:0;border-radius:inherit;box-shadow:inset 0 0 0 1px rgba(255,255,255,.14);pointer-events:none;z-index:3}' +
      '#sr-fit{position:absolute;left:0;top:0;transform-origin:0 0}';
  }
  function fitScale(ratio, w, h) {
    return ratio === '16:9' ? Math.min(1280 / w, 980 / h) : Math.min(936 / w, 840 / h);
  }
  // The resting layout is what gets measured: entrance animations are finished first and rewound when filming.
  function finishAnimations() {
    document.getAnimations().forEach(function (an) { try { an.finish(); } catch (e) { /* infinite */ } });
  }
  // Step 1: move the section onto the stage with a default card size, and report sizes in css px.
  function prepare(o) {
    var old = document.getElementById('sr-stage');
    if (old) old.remove();
    if (document.getElementById('sr-style')) document.getElementById('sr-style').remove();
    window.scrollTo(0, 0);
    var section = document.querySelector(o.section);
    if (!section) throw new Error('section not found: ' + o.section);
    var r = section.getBoundingClientRect();
    var cssW = Math.max(1, Math.round(r.width)), k = fitScale(o.ratio, cssW, r.height);
    var style = document.createElement('style'); style.id = 'sr-style'; style.textContent = css(o.tokens);
    var stage = document.createElement('div'); stage.id = 'sr-stage'; stage.className = o.ratio === '16:9' ? 'sr-r16' : 'sr-r9';
    stage.style.background = o.tokens.canvas;
    var light = document.createElement('div'); light.id = 'sr-light';
    var window_ = document.createElement('div'); window_.id = 'sr-window';
    var tilt = document.createElement('div'); tilt.id = 'sr-tilt';
    var card = document.createElement('div'); card.id = 'sr-card';
    var edge = document.createElement('div'); edge.id = 'sr-edge';
    var fit = document.createElement('div'); fit.id = 'sr-fit';
    document.head.appendChild(style);
    document.body.appendChild(stage);
    stage.appendChild(light); stage.appendChild(window_); window_.appendChild(tilt); tilt.appendChild(card); card.appendChild(fit); card.appendChild(edge);
    fit.appendChild(section);
    section.style.margin = '0'; section.style.boxShadow = 'none'; section.style.borderRadius = '0'; section.style.maxWidth = 'none';
    // the fit scale has to be in place before anything is measured, so every box below is in the same space
    fit.style.width = cssW + 'px'; fit.style.transform = 'scale(' + k + ')';
    var cssH = Math.max(1, Math.round(section.getBoundingClientRect().height / k));
    fit.style.height = cssH + 'px';
    fit.style.background = getComputedStyle(section).backgroundColor || '#fff';
    Array.prototype.forEach.call(document.body.children, function (el) {
      if (el !== stage && el.tagName !== 'SCRIPT' && el.tagName !== 'STYLE') el.style.visibility = 'hidden';
    });
    document.documentElement.style.background = o.tokens.canvas;
    document.body.style.background = o.tokens.canvas;
    var copy = document.createElement('div'); copy.className = 'sr-copy';
    copy.innerHTML = '<h1 class="sr-title"></h1><div class="sr-caps"></div>';
    copy.querySelector('.sr-title').textContent = o.title || '';
    stage.appendChild(copy);
    root.__sr = { tilt: tilt, card: card, fit: fit, section: section, copy: copy, cssSize: [cssW, cssH], k: k };
    finishAnimations();   // moving the section restarts its CSS animations; measure the resting layout
    return info(o.parts || {});
  }
  // Part boxes relative to the section, divided by the fit scale: css px, like a captured image.
  function info(parts) {
    var s = root.__sr, base = s.section.getBoundingClientRect(), out = {}, missing = [];
    Object.keys(parts).forEach(function (n) {
      var el = s.section.querySelector(parts[n]);
      if (!el) { missing.push(parts[n]); return; }
      var q = el.getBoundingClientRect();
      out[n] = [Math.round((q.left - base.left) / s.k), Math.round((q.top - base.top) / s.k), Math.round(q.width / s.k), Math.round(q.height / s.k)];
    });
    return { css_size: s.cssSize, parts: out, missing: missing };
  }
  // Step 2: apply the plan (card size, camera, captions) and expose __sr.frame(t).
  function start(o, plan) {
    var s = root.__sr, W = plan.card[0], H = plan.card[1];
    s.k = W / plan.asset.css_size[0];
    s.fit.style.transform = 'scale(' + s.k + ')';
    s.tilt.style.width = W + 'px'; s.tilt.style.height = H + 'px';
    var measured = info(o.parts || {}), parts = {};
    Object.keys(measured.parts).forEach(function (n) {
      var r = measured.parts[n], kk = s.k;
      parts[n] = { x: r[0] * kk, y: r[1] * kk, w: r[2] * kk, h: r[3] * kk };
    });
    var capsWrap = s.copy.querySelector('.sr-caps');
    var capsEls = plan.keyframes.filter(function (kf) { return kf.caption; }).sort(function (a, b) { return a.t - b.t; })
      .map(function (kf) { var p = document.createElement('p'); p.className = 'sr-cap'; capsWrap.appendChild(p); return p; });
    plan.geom = {
      W: W, H: H, parts: parts, grow: plan.grow == null ? 70 : plan.grow,
      widePoint: { x: plan.anchor.wide[0], y: plan.anchor.wide[1] }, focusPoint: { x: plan.anchor.focus[0], y: plan.anchor.focus[1] }
    };
    var partEls = {};
    Object.keys(o.parts || {}).forEach(function (n) { partEls[n] = s.section.querySelector(o.parts[n]); });
    var reel = root.ShowcaseReel.mount({
      plan: plan, tiltEl: s.tilt, cardEl: s.card, titleEl: s.copy.querySelector('.sr-title'), captionEls: capsEls,
      onFrame: function (st) {
        Object.keys(partEls).forEach(function (n) {
          if (partEls[n]) partEls[n].style.filter = (st.blur > 0.05 && st.focus && n !== st.focus) ? 'blur(' + st.blur + 'px)' : 'none';
        });
      }
    });
    s.reel = reel; s.frame = reel.frame; s.plan = plan;
    return { card: [W, H], missing: measured.missing };
  }
  function seek(ms) {
    var anims = document.getAnimations();
    for (var i = 0; i < anims.length; i++) { anims[i].pause(); anims[i].currentTime = ms; }
    return anims.length;
  }
  root.ShowcaseReelLive = { prepare: prepare, start: start, seek: seek };
})(typeof window !== 'undefined' ? window : this);
