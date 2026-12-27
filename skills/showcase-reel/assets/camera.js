// showcase-reel camera. Every value is a function of time t (seconds), so two renders of the same
// plan are identical. No timers, no transitions: the renderer sets t, then captures the frame.
(function (root) {
  'use strict';
  var clamp01 = function (x) { return Math.max(0, Math.min(1, x)); };
  var easeOut = function (x) { x = clamp01(x); return 1 - Math.pow(1 - x, 4); };
  var easeInOut = function (x) { x = clamp01(x); return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
  var lerp = function (a, b, k) { return a + (b - a) * k; };
  var lerpPt = function (a, b, k) { return { x: lerp(a.x, b.x, k), y: lerp(a.y, b.y, k) }; };
  var lerpRect = function (a, b, k) { return { x: lerp(a.x, b.x, k), y: lerp(a.y, b.y, k), w: lerp(a.w, b.w, k), h: lerp(a.h, b.h, k) }; };
  var mid = function (r) { return { x: r.x + r.w / 2, y: r.y + r.h / 2 }; };
  var grow = function (r, p) { return { x: r.x - p, y: r.y - p, w: r.w + 2 * p, h: r.h + 2 * p }; };

  // A keyframe: { t, scale?, target?, tilt?, blur?, focus?, anchor?, caption? }.
  //   target  "center" or a part name: the card point that lands on the anchor.
  //   anchor  "wide" or "focus": the stage point the target lands on (defaults from target).
  //   focus   part that stays sharp while blur > 0 (defaults to target).
  //   caption text shown from this keyframe until the next keyframe that has a caption.
  // A missing field inherits the value of the previous keyframe.
  function compile(keys, geom) {
    var M = { x: geom.W / 2, y: geom.H / 2 };
    var parts = geom.parts || {};
    keys = keys.slice().sort(function (a, b) { return a.t - b.t; });
    var pad = geom.grow == null ? 70 : geom.grow;

    function inherit(i, field, fallback) {
      for (var j = i; j >= 0; j--) if (keys[j][field] != null) return keys[j][field];
      return fallback;
    }
    function pointOf(name) { return (!name || name === 'center') ? M : mid(parts[name]); }
    function anchorOf(name) { return name === 'focus' ? geom.focusPoint : geom.widePoint; }
    function focusRect(name) { return name && parts[name] ? grow(parts[name], pad) : null; }

    return function at(t) {
      var i = 0;
      while (i < keys.length - 1 && t >= keys[i + 1].t) i++;
      var a = keys[i], b = keys[Math.min(i + 1, keys.length - 1)];
      var k = a === b ? 1 : easeInOut((t - a.t) / ((b.t - a.t) || 1));
      var ta = inherit(i, 'target', 'center'), tb = inherit(Math.min(i + 1, keys.length - 1), 'target', ta);
      var aa = a.anchor || (ta === 'center' ? 'wide' : 'focus');
      var ab = b.anchor || (tb === 'center' ? 'wide' : 'focus');
      var fa = inherit(i, 'focus', ta === 'center' ? null : ta);
      var fb = inherit(Math.min(i + 1, keys.length - 1), 'focus', tb === 'center' ? null : tb);
      var ra = focusRect(fa), rb = focusRect(fb);
      return {
        scale: lerp(a.scale == null ? 1 : a.scale, b.scale == null ? (a.scale == null ? 1 : a.scale) : b.scale, k),
        tilt: lerp(a.tilt || 0, b.tilt == null ? (a.tilt || 0) : b.tilt, k),
        blur: lerp(a.blur || 0, b.blur == null ? (a.blur || 0) : b.blur, k),
        P: lerpPt(pointOf(ta), pointOf(tb), k),
        C: lerpPt(anchorOf(aa), anchorOf(ab), k),
        focus: k < 0.5 ? fa : fb,
        focusRect: ra && rb ? lerpRect(ra, rb, k) : (rb || ra)
      };
    };
  }

  // Where the card wrapper goes on the stage for one camera state.
  function layout(state, geom) {
    var M = { x: geom.W / 2, y: geom.H / 2 }, s = state.scale;
    return {
      left: state.C.x - M.x - (state.P.x - M.x) * s,
      top: state.C.y - M.y - (state.P.y - M.y) * s,
      scale: s,
      transform: 'rotateX(' + state.tilt + 'deg) rotateY(' + (-state.tilt) + 'deg)'
    };
  }

  function mount(opts) {
    var plan = opts.plan, g = plan.geom;
    var at = compile(plan.keyframes, g);
    var caps = (opts.captionEls || []).map(function (el) { return { el: el, t: null, text: null }; });
    var cues = plan.keyframes.filter(function (k) { return k.caption; }).sort(function (a, b) { return a.t - b.t; });
    if (caps.length !== cues.length) throw new Error('caption element count ' + caps.length + ' != caption keyframes ' + cues.length);
    cues.forEach(function (c, i) { caps[i].t = c.t; caps[i].text = c.caption; });

    function captionsAt(t) {
      return caps.map(function (c, i) {
        var next = caps[i + 1] ? caps[i + 1].t : Infinity;
        var o = Math.min(easeOut((t - c.t) / 0.3), clamp01((next - t) / 0.2));
        return { opacity: o, y: (1 - o) * 10, text: c.text };
      });
    }
    function frame(t) {
      var state = at(t), lo = layout(state, g);
      opts.tiltEl.style.left = lo.left + 'px';
      opts.tiltEl.style.top = lo.top + 'px';
      opts.tiltEl.style.transform = lo.transform;
      opts.cardEl.style.transform = 'scale(' + lo.scale + ')';
      captionsAt(t).forEach(function (c, i) {
        var el = caps[i].el;
        if (el.textContent !== c.text) el.textContent = c.text;
        el.style.opacity = c.opacity;
        el.style.transform = 'translateY(' + c.y + 'px)';
      });
      if (opts.titleEl) {
        var h = easeOut(t / 0.45);
        opts.titleEl.style.opacity = h;
        opts.titleEl.style.transform = 'translateY(' + ((1 - h) * 24) + 'px)';
      }
      if (opts.onFrame) opts.onFrame(state, t);
    }
    return { frame: frame, at: at, captionsAt: captionsAt, duration: plan.duration };
  }

  root.ShowcaseReel = { compile: compile, layout: layout, mount: mount, easeOut: easeOut, easeInOut: easeInOut, clamp01: clamp01, lerp: lerp };
})(typeof window !== 'undefined' ? window : this);
