/* =========================================================
   AL GHASSANI ENTERPRISES — "Space station to the Burj Khalifa" film hero
   The scroll bar is the playhead. Scroll position becomes a target
   film time, the playhead eases toward it, and the video is seeked
   frame by frame (it never plays on its own). Technique after
   Brandmotion's scroll-film builds: a video with a keyframe every 8 frames,
   fetched whole into memory, and seeks that are coalesced so the
   playhead can never fall behind the scroll.
   The film is three AI-generated clips joined end to end; each one
   starts on the last frame of the one before.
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
  const FPS = 24, FRAMES = 473, DUR = FRAMES / FPS;   // three 8 s clips, joined on their shared frames and retimed to drop the holds
  const HOLD = 0.9;                                    // the last tenth of the scroll rests on the tower
  const STILLS = 6;                                    // evenly spaced stills, shown until the film has loaded
  const portrait = matchMedia('(max-aspect-ratio: 4/5)').matches;
  const conn = navigator.connection || {};
  const lite = !!conn.saveData || /(^|-)2g$/.test(conn.effectiveType || '');
  const small = Math.min(innerWidth, screen.width || innerWidth) <= 1000 || (navigator.deviceMemory && navigator.deviceMemory <= 2);
  const CUT = 2;                                       // raise when the film files change, so browsers fetch the new cut
  const SRC = (portrait ? 'assets/orbit/iss-portrait.mp4' : small ? 'assets/orbit/iss-960.mp4' : 'assets/orbit/iss-1600.mp4') + '?c=' + CUT;
  const stillSrc = i => `assets/orbit/iss-${portrait ? 'p' : 'l'}-${i}.jpg` + (i ? '?c=' + CUT : '');   // the first still is preloaded by the page under its plain name

  /* The instruments. The film is generated, so there is no real camera to read: the altitude is
     interpolated (in log space, eased within each passage) between the heights the keyframes were
     composed for, plus two points read off the picture: the airliner's cruising level, where the A380
     passes, and the foot of the cloud deck. The position is the Burj Khalifa, which the camera falls
     straight toward. */
  const KEYS = [[0, 408], [6.4, 40], [8.75, 11], [9.9, 2.2], [13.1, 1.1], [19.7, 0.5]];   // film second, altitude in km
  const LAT = 25.1972, LON = 55.2744;
  const altAt = t => {
    t = clamp(t, 0, KEYS[KEYS.length - 1][0]);
    let i = 0; while (i < KEYS.length - 2 && t > KEYS[i + 1][0]) i++;
    const [t0, a0] = KEYS[i], [t1, a1] = KEYS[i + 1];
    return Math.exp(Math.log(a0) + (Math.log(a1) - Math.log(a0)) * smooth((t - t0) / (t1 - t0)));
  };

  /* ---- elements ---- */
  const stage = $('#stage'), video = $('#filmVideo'), stills = $('#stills');
  const cards = $$('.card', film).map(el => ({ el, t0: +el.dataset.t0, t1: +el.dataset.t1, o: -1 }));
  const hudAlt = $('#hudAlt'), hudUnit = $('#hudUnit'), hudPos = $('#hudPos'), hudT = $('#hudT'), hudLoad = $('#hudLoad');
  const bar = $('#filmBar'), rail = $('#rail'), mark = $('#railMark');

  /* altitude rail: log scale from the space station's orbit down to 300 m */
  const TOP = 408, BOTTOM = 0.3;
  const railPos = km => clamp(Math.log(TOP / Math.max(km, BOTTOM)) / Math.log(TOP / BOTTOM));
  const TICKS = [[408, 'Space station'], [100, 'Edge of space'], [40, 'Stratosphere'], [11, 'Airliner'], [0.828, 'Burj Khalifa']];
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

  let lastAlt = '', lastT = '', onFilm = null, moving = null;
  hudPos.textContent = `${LAT.toFixed(3)}° N · ${LON.toFixed(3)}° E`;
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
