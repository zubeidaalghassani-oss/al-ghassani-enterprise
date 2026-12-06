/* =========================================================
   AL GHASSANI ENTERPRISES — "Orbit to Dubai" film hero
   The scroll bar is the playhead. Scroll position becomes a target
   film time, the playhead eases toward it, and the video is seeked
   frame by frame (it never plays on its own). Technique after
   Brandmotion's scroll-film builds: a video with a keyframe on every
   frame, fetched whole into memory, and seeks that are coalesced so
   the playhead can never fall behind the scroll.
   ========================================================= */
(() => {
  const root = document.documentElement, body = document.body;
  const film = document.getElementById('top');
  if (!film || !root.classList.contains('film-js')) return;   // static hero: reduced motion or an old browser

  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const smooth = x => { x = clamp(x); return x * x * (3 - 2 * x); };

  /* ---- the film ---- */
  const FPS = 24, FRAMES = 552, DUR = FRAMES / FPS;   // 18 s zoom + 5 s through the clouds to the skyline
  const HOLD = 0.9;                                    // the last tenth of the scroll rests on the skyline
  const STILLS = 6;                                    // evenly spaced stills, shown until the film has loaded
  const portrait = matchMedia('(max-aspect-ratio: 4/5)').matches;
  const conn = navigator.connection || {};
  const lite = !!conn.saveData || /(^|-)2g$/.test(conn.effectiveType || '');
  const small = Math.min(innerWidth, screen.width || innerWidth) <= 1000 || (navigator.deviceMemory && navigator.deviceMemory <= 2);
  const SRC = portrait ? 'assets/orbit/descent-portrait-720.mp4' : small ? 'assets/orbit/descent-960.mp4' : 'assets/orbit/descent-1600.mp4';
  const stillSrc = i => `assets/orbit/still-${portrait ? 'p' : 'l'}-${i}.jpg`;

  /* telemetry of the rendered camera, sampled every STEP frames: altitude (km), latitude, longitude */
const TEL = {"l":{"alt":[35786.0,34439.0,33087.0,31736.0,30391.0,29057.0,27739.0,26440.0,25165.0,23916.0,22697.0,21510.0,20357.0,19241.0,18162.0,17122.0,16122.0,15162.0,14242.0,13363.0,12524.0,11726.0,10967.0,10246.0,9563.9,8918.5,8309.0,7734.3,7193.3,6684.6,6206.9,5759.1,5339.7,4947.3,4580.8,4238.8,3919.9,3623.0,3346.8,3090.1,2851.7,2630.5,2425.6,2235.7,2060.0,1897.5,1747.3,1608.7,1480.7,1362.6,1253.7,1153.4,1061.1,976.05,897.81,825.84,759.67,698.85,642.97,591.62,544.47,501.17,461.42,424.94,391.45,360.71,332.51,306.63,282.88,261.09,241.09,222.74,205.9,190.44,176.24,163.21,151.25,140.26,130.16,120.88,112.36,104.52,97.313,90.683,84.583,78.969,73.8,69.04,64.655,60.614,56.889,53.454,50.286,47.362,44.664,42.174,39.874,37.75,35.788,33.976,32.302,30.755,29.326,28.006,26.787,25.662,24.624,23.668,22.975,22.396,21.141,19.372,17.269,15.014,12.759,10.623,8.6859,6.9911,5.5519,4.3603,3.3946,2.6259,2.0229,1.5557,1.1971,0.92383,0.71671,0.56026,0.44234,0.35354,0.28672,0.23651,0.19888,0.17089,0.1504,0.1359,0.12635,0.12117,0.12],"lat":[11.43,11.442,11.479,11.544,11.639,11.766,11.926,12.12,12.35,12.615,12.915,13.25,13.619,14.019,14.45,14.908,15.39,15.893,16.413,16.947,17.489,18.035,18.582,19.124,19.657,20.178,20.682,21.165,21.626,22.06,22.466,22.843,23.188,23.502,23.784,24.034,24.253,24.442,24.602,24.736,24.845,24.931,24.997,25.046,25.08,25.103,25.117,25.124,25.127,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.129,25.131,25.132,25.134,25.137,25.139,25.142,25.145,25.149,25.152,25.156,25.16,25.164,25.167,25.171,25.175,25.179,25.182,25.186,25.189,25.192,25.195,25.197,25.2,25.201,25.203,25.204,25.205,25.205],"lon":[26.933,26.953,27.016,27.126,27.287,27.503,27.775,28.107,28.501,28.958,29.479,30.063,30.711,31.42,32.19,33.016,33.896,34.826,35.8,36.812,37.858,38.929,40.019,41.119,42.223,43.32,44.404,45.465,46.495,47.487,48.433,49.326,50.161,50.932,51.636,52.27,52.833,53.325,53.747,54.101,54.392,54.624,54.803,54.936,55.03,55.092,55.129,55.149,55.157,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.161,55.162,55.164,55.166,55.169,55.172,55.176,55.181,55.185,55.19,55.195,55.2,55.206,55.211,55.217,55.222,55.228,55.233,55.238,55.243,55.248,55.252,55.256,55.26,55.263,55.266,55.268,55.27,55.271,55.271]},"p":{"alt":[35786.0,34487.0,33181.0,31874.0,30571.0,29277.0,27995.0,26731.0,25487.0,24267.0,23073.0,21909.0,20777.0,19677.0,18613.0,17584.0,16593.0,15640.0,14724.0,13847.0,13009.0,12208.0,11446.0,10720.0,10031.0,9377.9,8759.4,8174.7,7622.8,7102.5,6612.8,6152.2,5719.8,5314.2,4934.2,4578.6,4246.2,3935.7,3646.1,3376.2,3124.8,2890.9,2673.4,2471.4,2284.0,2110.1,1948.9,1799.6,1661.4,1533.5,1415.2,1305.9,1205.0,1111.8,1025.8,946.39,873.2,805.71,743.52,686.21,633.42,584.79,540.02,498.8,460.86,425.93,393.79,364.2,336.98,311.92,288.86,267.64,248.1,230.12,213.57,198.33,184.29,171.37,159.46,148.5,138.39,129.07,120.48,112.56,105.25,98.511,92.288,86.544,81.24,76.34,71.813,67.629,63.761,60.185,56.877,53.817,50.985,48.365,45.94,43.696,41.618,39.696,37.916,36.27,34.748,33.34,32.04,30.839,29.966,29.173,27.459,25.049,22.201,19.165,16.153,13.325,10.785,8.586,6.7395,5.2288,4.0195,3.0692,2.3335,1.7708,1.3447,1.0243,0.78448,0.60565,0.47249,0.37339,0.29963,0.24476,0.20403,0.17398,0.15213,0.13675,0.12668,0.12123,0.12],"lat":[11.43,11.442,11.479,11.544,11.639,11.766,11.926,12.12,12.35,12.615,12.915,13.25,13.619,14.019,14.45,14.908,15.39,15.893,16.413,16.947,17.489,18.035,18.582,19.124,19.657,20.178,20.682,21.165,21.626,22.06,22.466,22.843,23.188,23.502,23.784,24.034,24.253,24.442,24.602,24.736,24.845,24.931,24.997,25.046,25.08,25.103,25.117,25.124,25.127,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.128,25.129,25.131,25.132,25.134,25.137,25.139,25.142,25.145,25.149,25.152,25.156,25.16,25.164,25.167,25.171,25.175,25.179,25.182,25.186,25.189,25.192,25.195,25.197,25.2,25.201,25.203,25.204,25.205,25.205],"lon":[26.933,26.953,27.016,27.126,27.287,27.503,27.775,28.107,28.501,28.958,29.479,30.063,30.711,31.42,32.19,33.016,33.896,34.826,35.8,36.812,37.858,38.929,40.019,41.119,42.223,43.32,44.404,45.465,46.495,47.487,48.433,49.326,50.161,50.932,51.636,52.27,52.833,53.325,53.747,54.101,54.392,54.624,54.803,54.936,55.03,55.092,55.129,55.149,55.157,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.16,55.161,55.162,55.164,55.166,55.169,55.172,55.176,55.181,55.185,55.19,55.195,55.2,55.206,55.211,55.217,55.222,55.228,55.233,55.238,55.243,55.248,55.252,55.256,55.26,55.263,55.266,55.268,55.27,55.271,55.271]}};
  const tel = portrait ? TEL.p : TEL.l;
  const sample = (arr, t) => {
    const x = clamp(t / DUR) * (arr.length - 1), i = Math.min(arr.length - 2, Math.floor(x)), f = x - i;
    return arr[i] + (arr[i + 1] - arr[i]) * f;
  };
  const altAt = t => {                                   // altitude is exponential in time, so interpolate its log
    const a = tel.alt, x = clamp(t / DUR) * (a.length - 1), i = Math.min(a.length - 2, Math.floor(x)), f = x - i;
    return Math.exp(Math.log(a[i]) + (Math.log(a[i + 1]) - Math.log(a[i])) * f);
  };

  /* ---- elements ---- */
  const stage = $('#stage'), video = $('#filmVideo'), stills = $('#stills');
  const cards = $$('.card', film).map(el => ({ el, t0: +el.dataset.t0, t1: +el.dataset.t1, o: -1 }));
  const hudAlt = $('#hudAlt'), hudUnit = $('#hudUnit'), hudPos = $('#hudPos'), hudT = $('#hudT'), hudLoad = $('#hudLoad');
  const bar = $('#filmBar'), rail = $('#rail'), mark = $('#railMark');

  /* altitude rail: log scale from geostationary orbit down to 100 m */
  const TOP = 35786, BOTTOM = 0.1;
  const railPos = km => clamp(Math.log(TOP / Math.max(km, BOTTOM)) / Math.log(TOP / BOTTOM));
  const TICKS = [[35786, 'Geostationary'], [20200, 'GPS'], [400, 'Space station'], [100, 'Edge of space'], [11, 'Airliner'], [0.828, 'Burj Khalifa']];
  const ticks = TICKS.map(([km, name]) => {
    const el = document.createElement('span');
    el.className = 'tick'; el.textContent = name; el.style.top = (railPos(km) * 100).toFixed(2) + '%';
    rail.insertBefore(el, mark);
    return { el, km };
  });

  /* stills: stacked in film order, each fades in over the one before it */
  const stillEls = [];
  for (let i = 1; i < STILLS; i++) {
    const im = new Image();
    im.decoding = 'async'; im.alt = ''; im.src = stillSrc(i);
    stills.appendChild(im); stillEls.push(im);
  }

  /* ---- scroll -> film time ---- */
  const progress = () => {
    const span = film.offsetHeight - stage.offsetHeight;
    return span > 0 ? clamp(-film.getBoundingClientRect().top / span) : 0;
  };

  let ready = false, seeking = false, seekAt = 0, lastSet = -1, cur = 0, lastNow = performance.now(), raf = 0, visible = true;
  video.addEventListener('seeked', () => { seeking = false; });
  const seek = t => {
    t = clamp(t, 0, (video.duration || DUR) - 0.04);
    if (Math.abs(t - lastSet) < 0.5 / FPS) return;
    if (seeking && performance.now() - seekAt < 400) return;      // one seek in flight at a time; the next takes the newest time
    seeking = true; seekAt = performance.now(); lastSet = t;
    video.currentTime = t;
  };

  const fmtAlt = km => {
    if (km >= 100) return [Math.round(km).toLocaleString('en-US'), 'km'];
    if (km >= 1) return [km.toFixed(1), 'km'];
    return [String(Math.round(km * 100) * 10), 'm'];
  };
  const fmtT = t => { const m = Math.floor(t / 60), s = t - m * 60; return `T+ ${String(m).padStart(2, '0')}:${s.toFixed(1).padStart(4, '0')}`; };

  let lastAlt = '', lastPos = '', lastT = '', onFilm = null, moving = null;
  function paint(t, p) {
    /* cards */
    for (const c of cards) {
      const o = +(smooth((t - c.t0) / 0.7) * (1 - smooth((t - c.t1) / 0.7))).toFixed(3);
      if (o === c.o) continue;
      c.o = o;
      c.el.classList.toggle('live', o > 0.01);
      c.el.style.opacity = o;
      c.el.style.transform = `translate3d(0,${((1 - o) * (t < c.t1 ? 22 : -22)).toFixed(1)}px,0)`;
    }
    /* instruments */
    const km = altAt(t), [a, u] = fmtAlt(km);
    if (a !== lastAlt) { hudAlt.textContent = a; hudUnit.textContent = u; lastAlt = a; }
    const pos = `${sample(tel.lat, t).toFixed(3)}° N · ${sample(tel.lon, t).toFixed(3)}° E`;
    if (pos !== lastPos) { hudPos.textContent = pos; lastPos = pos; }
    const tc = fmtT(t);
    if (tc !== lastT) { hudT.textContent = tc; lastT = tc; }
    const y = railPos(km);
    mark.style.transform = `translate3d(0,${(y * rail.offsetHeight).toFixed(1)}px,0)`;
    for (const k of ticks) k.el.classList.toggle('passed', km <= k.km * 1.001);
    bar.style.transform = `scaleX(${p.toFixed(4)})`;
    stage.style.setProperty('--land', smooth((t - (DUR - 1.2)) / 1.2).toFixed(3));
    /* stills stand in for the film until it is ready */
    if (!ready) {
      const x = t / DUR * (STILLS - 1);
      stillEls.forEach((im, i) => { im.style.opacity = clamp(x - i).toFixed(3); });
    }
    const m = t > 0.5; if (m !== moving) { film.classList.toggle('moving', m); moving = m; }
  }

  function frame(now) {
    raf = 0;
    const dt = Math.min(0.1, (now - lastNow) / 1000); lastNow = now;
    const p = progress(), target = clamp(p / HOLD) * DUR;
    cur += (target - cur) * (1 - Math.exp(-dt * 8));
    if (Math.abs(target - cur) < 0.004) cur = target;
    if (ready) seek(cur);
    paint(cur, p);
    const on = film.getBoundingClientRect().bottom > innerHeight + 4;   // the stage is still pinned
    if (on !== onFilm) { body.classList.toggle('film-on', on); onFilm = on; }
    if (visible || Math.abs(target - cur) > 0.004) raf = requestAnimationFrame(frame);
  }
  const kick = () => { if (!raf) { lastNow = performance.now(); raf = requestAnimationFrame(frame); } };
  new IntersectionObserver(([e]) => { visible = e.isIntersecting; kick(); }).observe(film);
  addEventListener('scroll', kick, { passive: true });
  addEventListener('resize', kick);
  document.addEventListener('visibilitychange', () => { if (!document.hidden) kick(); });
  kick();

  /* ---- load the film whole into memory, then scrub it from there ---- */
  async function load() {
    if (lite || !window.fetch || !video.canPlayType || !video.canPlayType('video/mp4; codecs="avc1.640028"')) return;
    try {
      const res = await fetch(SRC);
      if (!res.ok) throw new Error(res.status);
      const total = +res.headers.get('content-length') || 0;
      let blob;
      if (res.body && total) {
        const reader = res.body.getReader(), chunks = []; let got = 0;
        for (;;) {
          const { done, value } = await reader.read();
          if (done) break;
          chunks.push(value); got += value.length;
          hudLoad.textContent = `Loading film ${Math.round(got / total * 100)}% ·`;
        }
        blob = new Blob(chunks, { type: 'video/mp4' });
      } else blob = await res.blob();
      video.src = URL.createObjectURL(blob);
      video.addEventListener('loadeddata', async () => {
        try { await video.play(); video.pause(); } catch (e) { /* seeking still works without a first play in most browsers */ }
        ready = true; lastSet = -1; seeking = false;
        video.addEventListener('seeked', () => { video.classList.add('on'); hudLoad.textContent = ''; }, { once: true });
        seek(cur); kick();
        setTimeout(() => { video.classList.add('on'); hudLoad.textContent = ''; }, 1200);   // in case no seek was needed
      }, { once: true });
      video.load();
    } catch (e) {
      hudLoad.textContent = '';   // the stills carry the descent on their own
    }
  }
  load();
})();
