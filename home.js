/* =========================================================
   AL GHASSANI ENTERPRISES — homepage interactions (vanilla JS)
   Layout and motion adapted from Brandmotion's "Northbank Capital".
   ========================================================= */
(() => {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];

  /* ---- load-in: headline lines rise through their masks ---- */
  requestAnimationFrame(() => requestAnimationFrame(() => document.body.classList.add('loaded')));

  /* ---- nav ---- */
  const nav = $('#nav'), burger = $('#burger');
  const navScroll = () => nav.classList.toggle('scrolled', scrollY > 40);
  addEventListener('scroll', navScroll, { passive: true }); navScroll();
  const setMenu = open => {
    nav.classList.toggle('open', open);
    burger.setAttribute('aria-expanded', open);
    burger.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
  };
  burger.addEventListener('click', () => setMenu(!nav.classList.contains('open')));
  $$('#drawer a').forEach(a => a.addEventListener('click', () => setMenu(false)));
  addEventListener('keydown', e => { if (e.key === 'Escape') setMenu(false); });

  /* ---- hero: pointer + scroll parallax on the skyline photograph ---- */
  const sky = $('#sky'), hero = $('.hero');
  let tx = 0, ty = 0, cx = 0, cy = 0, heroOn = true;
  if (!reduce && sky && hero) {   // the photo hero only; the film hero is driven by orbit.js
    hero.addEventListener('pointermove', e => { if (e.pointerType === 'touch') return; tx = e.clientX / innerWidth - .5; ty = e.clientY / innerHeight - .5; });
    hero.addEventListener('pointerleave', () => { tx = ty = 0; });
    new IntersectionObserver(([e]) => { heroOn = e.isIntersecting; if (heroOn) requestAnimationFrame(heroLoop); }).observe(hero);
    function heroLoop() {
      if (!heroOn || document.hidden) return;
      cx += (tx - cx) * .05; cy += (ty - cy) * .05;
      sky.style.transform = `translate3d(${(-cx * 18).toFixed(2)}px, ${(-cy * 12 + scrollY * .22).toFixed(2)}px, 0)`;
      requestAnimationFrame(heroLoop);
    }
    document.addEventListener('visibilitychange', () => !document.hidden && heroOn && requestAnimationFrame(heroLoop));
  }

  /* =========================================================
     MARQUEE — the eight AGE solutions
     ========================================================= */
  const SOL = [
    ['AGE LAUNCH™', 'MARKET ENTRY'], ['AGE CONNECT™', 'STRATEGIC INTRODUCTIONS'], ['AGE SCALE™', 'BUSINESS GROWTH'],
    ['AGE AI™', 'AI TRANSFORMATION'], ['AGE CAPITAL™', 'INVESTMENT READINESS'], ['AGE TRADE™', 'EXPORT & IMPORT'],
    ['AGE SPORTS™', 'SOCCER ACADEMY & PLACEMENTS'], ['AGE HOSPITALITY™', 'FOOD & BEVERAGE LOGISTICS']
  ];
  const track = $('#track');
  const row = SOL.map(s => `<div class="tk"><span class="n">${s[0]}</span><span class="s">${s[1].replace('&', '&amp;')}</span></div>`).join('');
  track.innerHTML = row + row + row + row; // repeated for a seamless loop on wide screens

  /* ---- reveals ---- */
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { threshold: .12, rootMargin: '0px 0px -6% 0px' });
  $$('.rv').forEach(el => io.observe(el));

  /* ---- count-up numbers ---- */
  const cio = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return;
    const el = e.target, end = +el.dataset.count, t0 = performance.now(), dur = reduce ? 0 : 1400;
    const tick = now => { const p = dur ? Math.min(1, (now - t0) / dur) : 1;
      el.textContent = Math.round(end * (1 - Math.pow(1 - p, 4))).toLocaleString('en-US');
      if (p < 1) requestAnimationFrame(tick); };
    requestAnimationFrame(tick); cio.unobserve(el);
  }), { threshold: .5 });
  $$('[data-count]').forEach(el => cio.observe(el));

  /* =========================================================
     OBJECTIVE TABS — accessible tablist with arrow-key support
     ========================================================= */
  const tabs = $$('[role="tab"]');
  function select(i, focus) {
    tabs.forEach((t, j) => {
      const on = i === j, panel = $('#' + t.getAttribute('aria-controls'));
      t.setAttribute('aria-selected', on); t.tabIndex = on ? 0 : -1;
      panel.hidden = !on;
      if (on) { panel.classList.remove('show'); void panel.offsetWidth; panel.classList.add('show'); }
    });
    if (focus) tabs[i].focus();
    const list = tabs[i].parentElement;      // keep the active pill in view on phones without moving the page
    if (list.scrollWidth > list.clientWidth) list.scrollTo({ left: tabs[i].offsetLeft - 20, behavior: reduce ? 'auto' : 'smooth' });
  }
  tabs.forEach((t, i) => {
    t.addEventListener('click', () => select(i));
    t.addEventListener('keydown', e => {
      const k = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[e.key];
      if (k) { e.preventDefault(); select((i + k + tabs.length) % tabs.length, true); }
    });
  });

  /* =========================================================
     INQUIRY FORM — same Web3Forms delivery as the previous site
     (same access key, subject and message layout), plus the
     notifier's admin alert and visitor auto-reply when present.
     ========================================================= */
  const ACCESS_KEY = 'dc0090f0-d1d8-451a-a1c1-36f1728a3e47';
  const form = $('#inquiry-form'), note = $('#formNote');
  const val = id => { const el = document.getElementById(id); return el ? el.value.trim() : ''; };
  const say = (cls, html) => { note.className = 'form-note ' + cls; note.innerHTML = html; };
  form.addEventListener('submit', async e => {
    e.preventDefault();
    const name = val('contact-name'), role = val('contact-role'), email = val('contact-email'),
          phone = val('contact-phone'), company = val('contact-company'), message = val('contact-message');
    if (!name || !company || !/^\S+@\S+\.\S+$/.test(email)) {
      say('err', 'Please add your name, a valid email and your company name.');
      return;
    }
    const btn = $('button[type="submit"]', form), label = btn.innerHTML;
    btn.disabled = true; btn.textContent = 'Sending…'; say('', '');
    try {
      if (typeof AGEVisitorNotifier !== 'undefined' && AGEVisitorNotifier.sendFormSubmissionNotification) {
        AGEVisitorNotifier.sendFormSubmissionNotification({ name, role, email, phone, company, message });
      }
      const res = await fetch('https://api.web3forms.com/submit', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
        body: JSON.stringify({
          access_key: ACCESS_KEY,
          name, email,
          replyto: 'info@alghassani.com',
          subject: `AGE Advisory Request - ${company}`,
          message: `AGE Advisory Inquiry Details:\n---------------------------------------------\nFull Name: ${name}\nCorporate Title: ${role}\nSecure Corporate Email: ${email}\nDirect Contact Number: ${phone}\nEnterprise Name: ${company}\n\nGrowth Directives & Friction Areas:\n${message}\n---------------------------------------------`
        })
      });
      const json = await res.json().catch(() => ({}));
      if (!res.ok || json.success === false) throw new Error(json.message || 'Request failed');
      say('ok', 'Request received. It has been routed to the Chairman’s Office.');
      form.reset();
    } catch (err) {
      say('err', 'We could not send your request. Please email <a href="mailto:info@alghassani.com">info@alghassani.com</a> instead.');
    } finally {
      btn.disabled = false; btn.innerHTML = label;
    }
  });

  /* ---- footer year ---- */
  const yr = $('#yr'); if (yr) yr.textContent = new Date().getFullYear();
})();
