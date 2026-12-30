/* iNeeds Opticals — shared site script (every page). Store data lives in assets/stores.js */
(() => {
  const $ = (s, c = document) => c.querySelector(s), $$ = (s, c = document) => [...c.querySelectorAll(s)];
  const hasGsap = !!window.gsap && !!window.ScrollTrigger;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const fine = matchMedia('(hover:hover) and (pointer:fine)').matches;
  const D = window.INEEDS || { main: '918095428199', stores: [] };
  const ROOT = document.body.dataset.root || '';
  const MAIN = ROOT;
  if (!hasGsap || reduce) document.documentElement.classList.add('no-anim');
  $$('.cy').forEach(e => e.textContent = new Date().getFullYear());
  const fmt = n => '+' + n.slice(0, 2) + ' ' + n.slice(2, 7) + ' ' + n.slice(7);
  const waOf = s => (s && s.wa) || D.main;

  /* ---------- Page transition curtain ---------- */
  const curtain = $('#curtain');
  const reveal = () => { if (curtain) { curtain.classList.add('up'); } };
  addEventListener('pageshow', e => { if (e.persisted && curtain) { curtain.classList.remove('cover'); curtain.classList.add('up'); } });

  /* ---------- Smooth scroll ---------- */
  let lenis = null;
  if (hasGsap && !reduce && window.Lenis) {
    lenis = new Lenis({ lerp: 0.16, smoothWheel: true, wheelMultiplier: 1, syncTouch: false,
      prevent: n => !!(n.closest && n.closest('#storeMap, .leaflet-container, iframe, .dd, .mnav, .ns, [data-lenis-prevent]')) });
    lenis.on('scroll', ScrollTrigger.update);
    gsap.ticker.add(t => lenis.raf(t * 1000));
    gsap.ticker.lagSmoothing(0);
    window.lenis = lenis;
  }
  const hdr = $('#hdr');
  const setHH = () => { const t = $('.topbar'), h = $('#hdr'); const hh = (t ? t.offsetHeight : 0) + (h ? h.offsetHeight : 0); if (hh) document.documentElement.style.setProperty('--hh', hh + 'px'); };
  setHH(); addEventListener('resize', setHH); addEventListener('load', setHH);
  const goTo = (el, instant) => {
    if (typeof el === 'string') el = document.getElementById(el.slice(1));
    if (!el) return;
    const off = -((hdr ? hdr.offsetHeight : 0) + ($('.pnav') ? 64 : 0) + 8);
    if (lenis) lenis.scrollTo(el, { offset: off, duration: instant ? 0 : 1.4, immediate: !!instant });
    else window.scrollTo({ top: el.getBoundingClientRect().top + scrollY + off, behavior: instant ? 'auto' : 'smooth' });
  };
  $$('a[href*="#"]').forEach(a => a.addEventListener('click', e => {
    const url = new URL(a.getAttribute('href'), location.href);
    if (url.pathname !== location.pathname || url.hash.length < 2) return;
    const t = document.getElementById(url.hash.slice(1)); if (!t) return;
    e.preventDefault(); document.body.classList.remove('menu-open'); lenis && lenis.start(); goTo(t);
    history.replaceState(null, '', url.hash);
  }));

  /* ---------- Header + menu ---------- */
  if (hdr) { const onScroll = () => hdr.classList.toggle('small', scrollY > 120); addEventListener('scroll', onScroll, { passive: true }); onScroll(); }
  const burger = $('#burger');
  // Phone menu: one section open at a time
  const heads = $$('.mlist button.mi');
  const openSec = h => heads.forEach(x => x.setAttribute('aria-expanded', x === h));
  heads.forEach(h => h.addEventListener('click', () => {
    const opening = h.getAttribute('aria-expanded') !== 'true', nav = $('#mnav'), t0 = performance.now();
    openSec(opening ? h : null);
    // while the previous section closes above, keep the tapped heading just below the header
    if (opening) (function keep(now) {
      const gap = h.getBoundingClientRect().top - (hdr ? hdr.getBoundingClientRect().bottom : 0) - 8;
      if (gap < 0) nav.scrollTop += gap;
      if (now - t0 < 450) requestAnimationFrame(keep);
    })(t0);
  }));
  $$('.mnav a').forEach(a => a.addEventListener('click', () => { if (!document.body.classList.contains('menu-open')) burger && burger.setAttribute('aria-expanded', 'false'); }));
  burger && burger.addEventListener('click', () => {
    const open = document.body.classList.toggle('menu-open');
    burger.setAttribute('aria-expanded', open);
    burger.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
    if (open) { openSec(null); $('#mnav').scrollTop = 0; }
    if (lenis) open ? lenis.stop() : lenis.start();
  });

  /* ---------- Hero slider (home) ---------- */
  const slides = $$('.slide'), bars = $$('.bar'), DUR = 7;
  let idx = 0, tween = null;
  const animateIn = (s, first) => {
    if (!hasGsap || reduce || !s) return;
    const d = first ? .25 : 0;
    gsap.fromTo($('.media .fr', s), { clipPath: 'inset(100% 0 0 0 round 26px)' }, { clipPath: 'inset(0% 0 0 0 round 26px)', duration: 1.1, ease: 'power4.inOut', delay: d });
    gsap.fromTo($('.media img', s), { scale: 1.08 }, { scale: 1, duration: 1.6, ease: 'power3.out', delay: d });
    gsap.fromTo($$('.kick, h1, p, .ctas', s), { y: 30, opacity: 0 }, { y: 0, opacity: 1, duration: .9, ease: 'power3.out', stagger: .08, delay: first ? .45 : .15 });
  };
  const runBar = () => {
    if (!bars.length) return;
    bars.forEach((b, i) => { b.classList.toggle('done', i < idx); $('i', b).style.transform = i < idx ? 'scaleX(1)' : 'scaleX(0)'; });
    if (tween) tween.kill();
    const bi = $('i', bars[idx]);
    if (hasGsap && !reduce) tween = gsap.fromTo(bi, { scaleX: 0 }, { scaleX: 1, duration: DUR, ease: 'none', onComplete: () => show((idx + 1) % slides.length) });
    else { bi.style.transform = 'scaleX(1)'; tween = { t: setTimeout(() => show((idx + 1) % slides.length), DUR * 1000), kill() { clearTimeout(this.t); } }; }
  };
  function show(n) {
    if (n === idx) { runBar(); return; }
    const prev = slides[idx], next = slides[n]; idx = n;
    $('#cnt').textContent = String(n + 1).padStart(2, '0');
    prev.classList.remove('on'); next.classList.add('on');
    animateIn(next); runBar();
  }
  if (slides.length > 1) {
    bars.forEach((b, i) => b.addEventListener('click', () => show(i)));
    $('#next').addEventListener('click', () => show((idx + 1) % slides.length));
    $('#prev').addEventListener('click', () => show((idx - 1 + slides.length) % slides.length));
    let sx = 0; const hero = $('#hero');
    hero.addEventListener('touchstart', e => sx = e.touches[0].clientX, { passive: true });
    hero.addEventListener('touchend', e => { const dx = e.changedTouches[0].clientX - sx; if (Math.abs(dx) > 50) show((idx + (dx < 0 ? 1 : -1) + slides.length) % slides.length); });
    slides.slice(1).forEach(s => { const i = new Image(); i.src = $('img', s).src; });
  }

  /* ---------- Intro ---------- */
  const loader = $('#loader');
  let started = false;
  const start = () => {
    if (started) return; started = true;
    if (loader) loader.classList.add('done');
    reveal();
    if (slides.length) { animateIn(slides[0], true); runBar(); }
    if (hasGsap && !reduce) {
      gsap.from('.phero .crumbs, .phero h1, .phero .lead, .phero .ctas, .phero .facts', { y: 36, opacity: 0, duration: 1, ease: 'power3.out', stagger: .09, delay: .35 });
      gsap.from('.phero .pmedia', { clipPath: 'inset(0 0 100% 0 round 26px)', duration: 1.2, ease: 'power4.inOut', delay: .3 });
      if ($('.hglass')) {
        const path = $('.arcline path');
        if (path && getComputedStyle($('.arcline')).display !== 'none') {
          const L = path.getTotalLength();
          gsap.fromTo(path, { strokeDasharray: `${L} ${L}`, strokeDashoffset: L }, { strokeDashoffset: 0, duration: 1.6, ease: 'power2.inOut', delay: .2, onComplete: () => { path.style.strokeDasharray = ''; } });
        }
        const t = gsap.timeline({ delay: .15 });
        t.from('.specs .glens', { scale: .6, opacity: 0, duration: 1.1, ease: 'back.out(1.4)', stagger: .12 }, 0)
         .from('.specs .bridge, .specs .temple', { scaleX: 0, opacity: 0, duration: .7, ease: 'power3.out' }, .45)
         .from('.mid .mlogo', { y: -30, opacity: 0, duration: .8, ease: 'power3.out' }, .6)
         .from('.yrs b', { scale: .4, opacity: 0, duration: .9, ease: 'back.out(2)' }, .8)
         .from('.ribbon', { scaleX: 0, duration: .7, ease: 'power3.out' }, 1.05)
         .from('.lstats li', { x: -24, opacity: 0, duration: .6, ease: 'power3.out', stagger: .08 }, .9)
         .from('.lensR img', { scale: 1.5, opacity: 0, duration: 1.2, ease: 'power3.out' }, .7)
         .from('.lm', { y: 30, scale: .5, opacity: 0, duration: .8, ease: 'back.out(1.8)', stagger: .1 }, .5)
         .from('.tagline span', { y: 16, opacity: 0, duration: .6, stagger: .1 }, 1.2)
         .from('.hctas .btn', { y: 20, opacity: 0, duration: .7, stagger: .1 }, 1.35);
        gsap.to('.specs', { y: -8, duration: 3, ease: 'sine.inOut', yoyo: true, repeat: -1, delay: 2.4 });
        gsap.to('.lm .ph', { y: -6, duration: 2.4, ease: 'sine.inOut', yoyo: true, repeat: -1, stagger: { each: .3, from: 'random' }, delay: 2 });
      }
    }
  };
  const seen = sessionStorage.getItem('ineeds-intro');
  if (loader && !seen) { sessionStorage.setItem('ineeds-intro', '1'); document.fonts.ready.then(() => setTimeout(start, 1000)); setTimeout(start, 2400); }
  else { if (loader) loader.remove(); requestAnimationFrame(() => setTimeout(start, 60)); }

  /* ---------- Split headings + scroll animations ---------- */
  const split = el => {
    const walk = node => [...node.childNodes].forEach(n => {
      if (n.nodeType === 3) {
        const frag = document.createDocumentFragment();
        n.textContent.split(/(\s+)/).forEach(t => {
          if (!t) return;
          if (/^\s+$/.test(t)) { frag.appendChild(document.createTextNode(' ')); return; }
          const o = document.createElement('span'); o.className = 'sw';
          const i = document.createElement('span'); i.textContent = t; o.appendChild(i); frag.appendChild(o);
        });
        n.replaceWith(frag);
      } else if (n.nodeType === 1 && n.tagName !== 'BR') walk(n);
    });
    walk(el);
  };
  if (hasGsap && !reduce) {
    gsap.registerPlugin(ScrollTrigger);
    $$('[data-split]').forEach(h => {
      split(h);
      gsap.set($$('.sw>span', h), { yPercent: 105 });
    });
    /* Fade in whatever is really on screen. One owner per element: never add a second opacity tween to [data-reveal]. */
    const showEls = els => gsap.fromTo(els, { y: 18, opacity: 0 }, { y: 0, opacity: 1, duration: .6, ease: 'power2.out', stagger: { amount: Math.min(.35, els.length * .05) }, overwrite: true, clearProps: 'transform' });
    const showHead = h => gsap.to($$('.sw>span', h), { yPercent: 0, duration: .75, ease: 'power3.out', stagger: .025, overwrite: true });
    const rio = new IntersectionObserver(es => {
      const on = es.filter(e => e.isIntersecting).map(e => e.target);
      on.forEach(t => rio.unobserve(t));
      on.filter(t => t.hasAttribute('data-split')).forEach(showHead);
      const els = on.filter(t => t.hasAttribute('data-reveal'));
      if (els.length) showEls(els);
    }, { rootMargin: '0px 0px -3% 0px' });
    $$('[data-reveal],[data-split]').forEach(e => rio.observe(e));
    $$('.num[data-to]').forEach(n => {
      const to = +n.dataset.to, o = { v: 0 };
      gsap.to(o, { v: to, duration: 2.2, ease: 'power3.out', scrollTrigger: { trigger: n, start: 'top 92%', once: true }, onUpdate: () => n.textContent = Math.round(o.v).toLocaleString('en-IN') });
    });
    if ($('.about-media .tag')) gsap.to('.about-media .tag', { y: -30, ease: 'none', scrollTrigger: { trigger: '.about-media', start: 'top bottom', end: 'bottom top', scrub: true } });
    const tl = $('.tl');
    if (tl) {
      gsap.to('.tl .prog', { height: '100%', ease: 'none', scrollTrigger: { trigger: tl, start: 'top 60%', end: 'bottom 60%', scrub: true } });
      $$('.tli').forEach(li => {
        gsap.from($('.im', li), { clipPath: 'inset(0 0 100% 0 round 22px)', duration: 1.2, ease: 'power4.inOut', scrollTrigger: { trigger: li, start: 'top 80%' } });
        gsap.from($('.tx', li), { y: 40, opacity: 0, duration: 1, ease: 'power3.out', scrollTrigger: { trigger: li, start: 'top 80%' } });
      });
    }
    addEventListener('load', () => ScrollTrigger.refresh());
  }

  /* ---------- Brand marquee rows ---------- */
  if ($('#row1')) {
    const B = [["Ray-Ban","f1"],["Oakley","f3"],["Vogue","f4"],["Emporio Armani","f5"],["Maui Jim","f1"],["Nike","f2"],["adidas","f2"],["Police","f3"],["Montblanc","f2"],["Silhouette","f1"],["DKNY","f2"],["Tommy Hilfiger","f5"],["Calvin Klein","f5"],["Lacoste","f4"],["Levi's","f3"],["Polaroid","f2"],["ELLE","f4"],["Fossil","f3"],["Lee Cooper","f2"],["French Connection","f5"],["BOSS","f3"],["Carrera","f1"],["Charmant","f4"],["Stepper","f2"],["Esprit","f5"],["Puma","f3"]];
    const row = a => { const h = a.map(([n, c]) => `<span class="bp ${c}">${n}</span>`).join(''); return h + h; };
    $('#row1').innerHTML = row(B.slice(0, 13)); $('#row2').innerHTML = row(B.slice(13));
  }

  /* ---------- Eye-test journey (home) ---------- */
  const steps = $$('.step'), jimgs = $$('#jmedia img');
  if (steps.length) {
    const so = new IntersectionObserver(es => es.forEach(e => {
      if (!e.isIntersecting) return;
      const i = steps.indexOf(e.target);
      steps.forEach((s, k) => s.classList.toggle('on', k === i));
      jimgs.forEach((m, k) => m.classList.toggle('on', k === i));
      $('#jnum').textContent = 'Step 0' + (i + 1);
    }), { rootMargin: '-45% 0px -45% 0px' });
    steps.forEach(s => so.observe(s));
  }

  /* ---------- Focus lens (home) ---------- */
  let cursor = null;
  const box = $('#chartBox');
  if (box) {
    const sharp = $('#sharp'), lens = $('#lens');
    const R = () => lens.offsetWidth / 2 - 10;
    const move = (x, y) => { const r = box.getBoundingClientRect(); const lx = x - r.left, ly = y - r.top; sharp.style.clipPath = `circle(${R()}px at ${lx}px ${ly}px)`; lens.style.left = lx + 'px'; lens.style.top = ly + 'px'; };
    box.addEventListener('pointerenter', e => { box.classList.add('active'); cursor && (cursor.style.opacity = 0); move(e.clientX, e.clientY); });
    box.addEventListener('pointermove', e => move(e.clientX, e.clientY));
    box.addEventListener('pointerleave', e => { if (e.pointerType === 'mouse') { box.classList.remove('active'); sharp.style.clipPath = 'circle(0 at 50% 50%)'; cursor && (cursor.style.opacity = 1); } });
    box.addEventListener('pointerdown', e => { box.classList.add('active'); move(e.clientX, e.clientY); });
    if (!fine) new IntersectionObserver((es, o) => es.forEach(e => { if (e.isIntersecting) { const r = box.getBoundingClientRect(); box.classList.add('active'); move(r.left + r.width / 2, r.top + r.height * .42); o.disconnect(); } }), { threshold: .6 }).observe(box);
  }

  /* ---------- Frame finder (home) ---------- */
  const stage = $('#stage');
  if (stage) {
    const U = id => `https://images.unsplash.com/${id}?auto=format&fit=crop&crop=faces&w=500&h=500&q=75`;
    const REC = [
      { face: 'Round', fdesc: 'A round face has soft curves, with similar width and length.', fshape: '<circle cx="50" cy="51.5" r="31.5"/>', fimg: 'assets/face-round.jpg', fp: [0.5, 0.5, 1], title: 'Rectangular', img: 'assets/rec-rectangular.jpg', why: 'Adds definition and angles to balance the softness of a round face.', w: U('photo-1581915649317-41fc6eb9597d'), m: U('photo-1752486268357-e43b17dbaa23') },
      { face: 'Square', fdesc: 'A square face has a strong jawline and broad forehead, with equal width and length.', fshape: '<rect x="27" y="24" width="50" height="63" rx="2"/>', fimg: 'assets/face-square.jpg', fp: [0.5, 0.5, 1], title: 'Round', img: 'assets/rec-round.jpg', why: 'Softens angular features and adds balance to a strong jawline.', w: U('photo-1554250660-d8ba2d397fed'), m: U('photo-1591258739299-5b65d5cbb235') },
      { face: 'Oval', fdesc: 'An oval face is well-balanced, with a slightly wider forehead and a rounded jawline.', fshape: '<ellipse cx="50.5" cy="52" rx="23" ry="34"/>', fimg: 'assets/face-oval.jpg', fp: [0.5, 0.5, 1], title: 'Wayfarer', img: 'assets/rec-wayfarer.jpg', why: 'Complements your natural balance and adds character without overwhelming.', w: U('photo-1728871228369-0cbc3a23bec4'), m: U('photo-1752486268217-7c925730663b') },
      { face: 'Heart', fdesc: 'A heart face has a wider forehead and a narrower chin — the face tapers down.', fshape: '<g transform="translate(11 -8.6) scale(.78 1.03)"><path d="M50 30C44 18 18 16 18 38c0 20 16 38 32 52C66 76 82 58 82 38 82 16 56 18 50 30z"/></g>', fimg: 'assets/face-heart.jpg', fp: [0.5, 0.5, 1], title: 'Aviator', img: 'assets/rec-aviator.jpg', why: 'Draws attention downward and balances a wider forehead.', w: U('photo-1707664025807-a6c9f7b9749c'), m: U('photo-1578773729191-61366a60b850') }
    ];
    REC.forEach(r => [r.img, r.w, r.m, r.fimg].forEach(src => { const i = new Image(); i.src = src; }));
    window.fitFace = (i, fx, fy, sc) => { const ar = i.naturalHeight / i.naturalWidth; i.style.width = sc * 100 + '%'; i.style.left = (50 - fx * sc * 100) + '%'; i.style.top = (50 - fy * sc * ar * 100) + '%'; i.style.opacity = 1; };
    const render = r => {
      const t = r.title || r.face, n = t.toLowerCase();
      $('#rec').innerHTML = `<div class="ftype"><figure class="fphoto"><img src="${r.fimg}" alt="Example of a ${r.face.toLowerCase()} face" onload="fitFace(this,${r.fp})"><svg viewBox="0 0 100 100" aria-hidden="true">${r.fshape}</svg></figure><div><small>Face type</small><h4>${r.face} face</h4></div></div><p>${r.fdesc}</p>`;
      $('#faceTag').innerHTML = `<span>Face type: <b>${r.face}</b></span><i>→</i><span>Best frame: <b>${t}</b></span>`;
      $('#rfImg').src = r.img; $('#rfImg').alt = `${t} frames`;
      $('#rfName').textContent = t; $('#rfWhy').textContent = r.why;
      $('#seeOn').textContent = `See ${n} frames on`;
      $('#pW').src = r.w; $('#pW').alt = `Woman wearing ${n} frames`;
      $('#pM').src = r.m; $('#pM').alt = `Man wearing ${n} frames`;
    };
    render(REC[0]);
    $$('.shape').forEach(b => b.addEventListener('click', () => {
      $$('.shape').forEach(x => x.classList.toggle('on', x === b));
      stage.classList.add('swap');
      setTimeout(() => { render(REC[+b.dataset.i]); stage.classList.remove('swap'); }, 300);
    }));
  }

  /* ---------- FAQ ---------- */
  $$('.qa button').forEach(b => b.addEventListener('click', () => {
    const qa = b.parentElement, open = !qa.classList.contains('open'), wrap = qa.parentElement;
    $$('.qa', wrap).forEach(q => { q.classList.remove('open'); $('button', q).setAttribute('aria-expanded', 'false'); });
    if (open) { qa.classList.add('open'); b.setAttribute('aria-expanded', 'true'); }
    setTimeout(() => window.ScrollTrigger && ScrollTrigger.refresh(), 550);
  }));

  /* ---------- Booking / enquiry forms → WhatsApp of the chosen store ---------- */
  const bySlug = slug => D.stores.find(s => s.slug === slug);
  $$('form[data-wa]').forEach(f => {
    const sel = f.store, note = $('.waNote', f);
    if (sel && !sel.options.length) {
      sel.innerHTML = D.stores.map(s => `<option value="${s.slug}">${s.name}</option>`).join('');
      if (f.dataset.store) sel.value = f.dataset.store;
    }
    const target = () => sel ? bySlug(sel.value) : (f.dataset.store ? bySlug(f.dataset.store) : null);
    const upd = () => {
      if (!note) return;
      const s = target(), own = s && s.wa;
      note.textContent = (s ? (own ? `Your request goes to iNeeds ${s.name} on WhatsApp (${fmt(s.wa)}).` : `Your request for ${s.name} goes to our main WhatsApp line (${fmt(D.main)}) and we'll pass it to the store.`) : `Your enquiry goes to our main WhatsApp line (${fmt(D.main)}).`) + ' Nothing is stored on this website.';
    };
    sel && sel.addEventListener('change', upd); upd();
    f.addEventListener('submit', e => {
      e.preventDefault();
      const req = $$('[required]', f); let ok = true;
      req.forEach(i => { const bad = !i.value.trim(); i.style.borderColor = bad ? 'var(--red)' : ''; if (bad) ok = false; });
      if (!ok) return;
      const s = target(), lines = [f.dataset.wa];
      $$('input,select,textarea', f).forEach(i => { if (i.value.trim() && i.name) lines.push(`${i.dataset.label || i.name}: ${i.name === 'store' ? (bySlug(i.value) || {}).name : i.value.trim()}`); });
      window.open(`https://wa.me/${waOf(s)}?text=` + encodeURIComponent(lines.join('\n')), '_blank', 'noopener');
    });
  });

  /* ---------- Nearby store locator (GPS + town / PIN search) ---------- */
  const km = (a, b) => { const R = 6371, r = Math.PI / 180, dLa = (b.lat - a.lat) * r, dLo = (b.lng - a.lng) * r; const x = Math.sin(dLa / 2) ** 2 + Math.cos(a.lat * r) * Math.cos(b.lat * r) * Math.sin(dLo / 2) ** 2; return 2 * R * Math.asin(Math.sqrt(x)); };
  const fmtKm = d => (d < 1 ? 'Under 1' : d < 10 ? d.toFixed(1) : Math.round(d)) + ' km';
  const esc = t => String(t).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const rank = me => D.stores.map(s => ({ s, d: km(me, s) })).sort((a, b) => a.d - b.d);
  // Google Maps directions. With GPS we leave the origin out, so Google uses the phone's own current location.
  const dirUrl = (s, origin) => 'https://www.google.com/maps/dir/?api=1' + (origin ? '&origin=' + encodeURIComponent(origin) : '') + `&destination=${s.lat},${s.lng}&travelmode=driving`;
  // Towns around our stores, for searching without GPS (approximate town centres)
  const TOWNS = { mangaluru: [12.8698, 74.843], mangalore: [12.8698, 74.843], udupi: [13.3409, 74.7421], manipal: [13.3525, 74.7928], surathkal: [13.0103, 74.7943], kundapura: [13.6269, 74.6907], kundapur: [13.6269, 74.6907],
    karkala: [13.2142, 74.9925], moodabidri: [13.0687, 74.9949], moodbidri: [13.0687, 74.9949], hebri: [13.4644, 74.9783], kalasa: [13.2333, 75.3667], padubidri: [13.1414, 74.771], puttur: [12.7597, 75.2018],
    bantwal: [12.8906, 75.0348], ullal: [12.8058, 74.8573], kaup: [13.2264, 74.7456], brahmavar: [13.437, 74.743], byndoor: [13.8667, 74.6333], belthangady: [12.9876, 75.2813], sullia: [12.559, 75.387],
    kota: [13.5276, 74.7069], mulki: [13.091, 74.793], kinnigoli: [13.0731, 74.855], bajpe: [12.979, 74.887], thokkottu: [12.8264, 74.8611], kateel: [13.042, 74.871], uppinangady: [12.84, 75.25],
    sringeri: [13.417, 75.252], koppa: [13.53, 75.36], chikmagalur: [13.3161, 75.772], chikkamagaluru: [13.3161, 75.772], bhatkal: [13.985, 74.555], shirva: [13.246, 74.843], bejai: [12.885, 74.843], kavoor: [12.9226, 74.856],
    kankanady: [12.87, 74.86], hampankatta: [12.87, 74.842], kadri: [12.885, 74.855], kulai: [12.995, 74.8], panambur: [12.95, 74.81], malpe: [13.35, 74.703], katapady: [13.29, 74.75], hiriyadka: [13.33, 74.87] };
  const nm = { gps: $('#nmGps'), form: $('#nmForm'), q: $('#nmQ'), st: $('#nmStatus'), res: $('#nmResults') };
  let meLayer = null;
  const status = (html, kind) => { if (nm.st) { nm.st.className = 'nm-status' + (kind ? ' ' + kind : ''); nm.st.innerHTML = html; } if (kind === 'err' && nm.res) { nm.res.hidden = true; nm.res.innerHTML = ''; if (meLayer && map) { map.removeLayer(meLayer); meLayer = null; } } };
  const loading = on => { if (nm.gps) { nm.gps.classList.toggle('loading', on); nm.gps.disabled = on; $('.nm-gl', nm.gps).textContent = on ? 'Finding your location…' : 'Find Stores Near Me'; } nm.res && nm.res.classList.toggle('busy', on); };

  function render(me, label, origin, quiet) {
    const ranked = rank(me), top = ranked.slice(0, 3);
    if (nm.res) {
      nm.res.innerHTML = top.map((r, k) => {
        const s = r.s, addr = s.address ? esc(s.address) : esc(s.area) + ' <small>(exact address to be confirmed)</small>';
        return `<article class="nm-card${k ? '' : ' best'}" style="--k:${k}">
          ${k ? '' : '<span class="nm-badge">Nearest to you</span>'}
          <div class="nm-top"><h3>iNeeds ${esc(s.name)}</h3><div class="nm-km"><b>${s.exact ? fmtKm(r.d) : '~' + (r.d < 1 ? '1 km' : fmtKm(r.d))}</b><span>${s.exact ? 'away' : 'approx.'}</span></div></div>
          <ul class="nm-meta"><li>${pinI}<span>${addr}</span></li><li>${phoneI}<a href="tel:${s.phone}">${esc(s.phone_txt)}</a></li><li>${clockI}<span>${s.hours ? esc(s.hours) : 'Timings to be confirmed'}</span></li></ul>
          <div class="nm-acts"><a class="btn" href="${dirUrl(s, origin)}" target="_blank" rel="noopener">Get Directions</a><a class="btn btn-line" href="tel:${s.phone}">Call</a><a class="btn btn-line" href="${s.url}">Store page</a></div>
        </article>`;
      }).join('');
      nm.res.hidden = false;
      status(`Showing the stores nearest to <b>${esc(label)}</b>. Distances are straight-line; road distance may be a little more.`, 'ok');
    }
    // full list: show distances and sort nearest first
    if (list) {
      ranked.forEach(r => { const el = $(`.scard[data-slug="${r.s.slug}"] .dist`); if (el) { el.textContent = r.s.exact ? fmtKm(r.d) : '~' + (r.d < 1 ? '1 km' : fmtKm(r.d)); el.hidden = false; } });
      sortList(ranked.map(r => r.s.slug));
      $$('.scard').forEach(c => c.classList.toggle('hl', c.dataset.slug === ranked[0].s.slug));
    }
    // map: customer marker, line to the nearest store, zoom to fit
    if (map && window.L) {
      meLayer && map.removeLayer(meLayer);
      const best = ranked[0].s;
      meLayer = L.layerGroup([
        L.circleMarker([me.lat, me.lng], { radius: 9, color: '#fff', weight: 3, fillColor: '#111', fillOpacity: 1 }).bindTooltip(origin ? esc(label) : 'You are here', { permanent: true, direction: 'top', offset: [0, -8], className: 'nm-tip' }),
        L.polyline([[me.lat, me.lng], [best.lat, best.lng]], { color: '#E30613', weight: 3, dashArray: '6 8', opacity: .85 })
      ]).addTo(map);
      map.fitBounds([[me.lat, me.lng], ...top.map(r => [r.s.lat, r.s.lng])], { padding: [50, 50], maxZoom: 13 });
      markers[best.slug] && markers[best.slug].openPopup();
    }
    nm.res && !quiet && goTo($('#near-me'));
  }

  function gps() {
    if (!window.isSecureContext) { status('Location only works on a secure (https) page. Please type your town or PIN code instead.', 'err'); nm.q && nm.q.focus(); return; }
    if (!navigator.geolocation) { status('Your browser can’t share its location. Please type your town or PIN code instead.', 'err'); nm.q && nm.q.focus(); return; }
    loading(true); status('Finding your location… please allow location access if your browser asks.');
    navigator.geolocation.getCurrentPosition(p => {
      loading(false);
      const me = { lat: p.coords.latitude, lng: p.coords.longitude };
      try { sessionStorage.setItem('ineeds-near', JSON.stringify(me)); } catch (e) {}
      render(me, 'your location', '');
    }, e => {
      loading(false);
      if (e.code === 1) { try { localStorage.setItem('ineeds-ns-off', String(Date.now() + 365 * 864e5)); } catch (x) {} }
      const msg = e.code === 1 ? 'Location access was blocked. Type your town, area or PIN code above to find stores, or allow location in your browser settings and try again.'
        : e.code === 3 ? 'Finding your location took too long. Please try again, or type your town or PIN code above.'
        : 'Your location isn’t available right now (GPS may be off or the signal is weak). Please try again, or type your town or PIN code above.';
      status(msg, 'err'); nm.q && nm.q.focus();
    }, { enableHighAccuracy: true, timeout: 12000, maximumAge: 300000 });
  }

  async function search(raw) {
    const q = raw.trim(); if (!q) { nm.q.focus(); return; }
    const key = q.toLowerCase().replace(/[^a-z0-9 ]/g, '').trim();
    const store = D.stores.find(s => s.name.toLowerCase() === key || s.slug === key);
    const town = TOWNS[key] || TOWNS[key.split(' ')[0]] || Object.entries(TOWNS).find(([t]) => key.includes(t))?.[1];
    if (store) return render({ lat: store.lat, lng: store.lng }, store.name, store.name + ', Karnataka');
    if (town && !/^\d{6}$/.test(key)) return render({ lat: town[0], lng: town[1] }, q, q + ', Karnataka');
    // anything else (PIN codes, villages, landmarks): look it up on OpenStreetMap
    status('Looking up <b>' + esc(q) + '</b>…'); nm.res && nm.res.classList.add('busy');
    try {
      const u = 'https://nominatim.openstreetmap.org/search?format=json&limit=1&countrycodes=in&accept-language=en&' + (/^\d{6}$/.test(key) ? 'postalcode=' + key : 'q=' + encodeURIComponent(q + ', Karnataka'));
      const ctl = new AbortController(), t = setTimeout(() => ctl.abort(), 9000);
      const r = await fetch(u, { signal: ctl.signal, headers: { Accept: 'application/json' } }); clearTimeout(t);
      const js = r.ok ? await r.json() : [];
      nm.res && nm.res.classList.remove('busy');
      if (!js.length) { status(`We couldn’t find “${esc(q)}”. Try a nearby town such as Udupi, Mangaluru or Karkala.`, 'err'); return; }
      render({ lat: +js[0].lat, lng: +js[0].lon }, q, q + ', Karnataka');
    } catch (e) {
      nm.res && nm.res.classList.remove('busy');
      status(`We couldn’t look up “${esc(q)}” right now. Try a nearby town such as Udupi, Mangaluru or Karkala, or browse all stores below.`, 'err');
    }
  }

  const pinI = '<svg viewBox="0 0 24 24"><path d="M12 21s-7-6.2-7-11.5A7 7 0 0 1 19 9.5C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/></svg>';
  const phoneI = '<svg viewBox="0 0 24 24"><path d="M5 4h3l2 5-2.5 1.5a11 11 0 0 0 6 6L15 14l5 2v3a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/></svg>';
  const clockI = '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>';
  let markers = {}, map = null;
  const list = $('#storeList');
  nm.gps && nm.gps.addEventListener('click', gps);
  nm.form && nm.form.addEventListener('submit', e => { e.preventDefault(); search(nm.q.value); });

  /* ---------- Nearest-store suggestion when a visitor arrives ----------
     Safe by design: we ask in our own words first, the browser only asks after "Allow location",
     "Don't allow" is final (we never ask again), and the location never leaves the device. */
  (function suggest() {
    const OFF = 'ineeds-ns-off', DONE = 'ineeds-ns-done';
    try { if (sessionStorage.getItem(DONE) || +localStorage.getItem(OFF) > Date.now()) return; } catch (e) {}
    if (!document.querySelector('.himg')) return;   // Home page only
    if (!window.isSecureContext || !navigator.geolocation || !D.stores.length) return;
    const snooze = days => { try { localStorage.setItem(OFF, String(Date.now() + days * 864e5)); } catch (e) {} };
    const done = () => { try { sessionStorage.setItem(DONE, '1'); } catch (e) {} };
    const lockI = '<svg viewBox="0 0 24 24"><rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/></svg>';
    const trust = `<p class="ns-safe">${lockI}<span>Used only to find your nearest store. Never saved or shared.</span></p>`;
    let card = null, timer = null;
    const close = () => { if (!card) return; clearTimeout(timer); card.classList.remove('in'); const c = card; card = null; setTimeout(() => c.remove(), 450); document.removeEventListener('keydown', onKey); };
    const onKey = e => { if (e.key === 'Escape') { snooze(7); done(); close(); } };
    const open = html => {
      if (!card) {
        card = document.createElement('aside');
        card.className = 'ns'; card.setAttribute('role', 'dialog'); card.setAttribute('aria-label', 'Your nearest iNeeds store');
        card.innerHTML = '<button class="ns-x" type="button" aria-label="Close">' + '<svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18"/></svg></button><div class="ns-body"></div>';
        document.body.appendChild(card);
        $('.ns-x', card).addEventListener('click', () => { snooze(7); done(); close(); });
        document.addEventListener('keydown', onKey);
        requestAnimationFrame(() => requestAnimationFrame(() => card && card.classList.add('in')));
      }
      $('.ns-body', card).innerHTML = html;
    };
    const head = '<span class="ns-ic">' + pinI + '</span>';
    const declined = () => {
      snooze(365); done();
      open(`${head}<div class="ns-main"><b class="ns-t">Okay, we won’t ask again.</b>
        <p>You can still find a store by typing your town on our Locations page.</p><a class="ns-more" href="${MAIN}locations.html#near-me">Search by town →</a></div>`);
      timer = setTimeout(close, 6000);
    };
    const locate = auto => {
      if (!auto) open(`${head}<div class="ns-main"><b class="ns-t">Finding your nearest store…</b><span class="ns-load"><i></i><i></i><i></i></span></div>`);
      navigator.geolocation.getCurrentPosition(p => {
        done();
        const me = { lat: p.coords.latitude, lng: p.coords.longitude }, best = rank(me)[0], s = best.s;
        try { sessionStorage.setItem('ineeds-near', JSON.stringify(me)); } catch (e) {}
        if (nm.res) { render(me, 'your location', '', true); close(); return; }
        const dist = s.exact ? fmtKm(best.d) : '~' + (best.d < 1 ? '1 km' : fmtKm(best.d));
        open(`${head}<div class="ns-main"><small>Your nearest iNeeds store</small><b class="ns-t">iNeeds ${esc(s.name)} <em>${dist}</em></b>
          <p>${s.address ? esc(s.address) : esc(s.area)}</p>
          <div class="ns-acts"><a class="btn" href="${dirUrl(s, '')}" target="_blank" rel="noopener">Get Directions</a><a class="btn btn-line" href="tel:${s.phone}">Call</a></div>
          <a class="ns-more" href="${MAIN}locations.html#near-me">See all stores near you →</a></div>`);
      }, e => {
        if (auto) { done(); return; }
        if (e.code === 1) return declined();          // the visitor said no in the browser too: respect it
        done();
        open(`${head}<div class="ns-main"><b class="ns-t">We couldn’t find your location.</b>
          <p>GPS may be off. You can type your town instead.</p><a class="ns-more" href="${MAIN}locations.html#near-me">Search by town →</a></div>`);
        timer = setTimeout(close, 8000);
      }, { enableHighAccuracy: false, timeout: 12000, maximumAge: 600000 });
    };
    const ask = () => {
      if (nm.res) return;
      open(`${head}<div class="ns-main"><b class="ns-t">Find your nearest iNeeds store?</b>
        <p>Allow location to see the closest store with distance and directions.</p>
        <div class="ns-acts"><button class="btn ns-yes" type="button">Allow location</button><button class="btn btn-line ns-no" type="button">Don’t allow</button></div>${trust}</div>`);
      $('.ns-yes', card).addEventListener('click', () => locate(false));
      $('.ns-no', card).addEventListener('click', () => { snooze(365); done(); close(); });
    };
    const firstOpen = document.documentElement.classList.contains('nocurtain') ? 1800 : 3800;
    setTimeout(() => {
      if (navigator.permissions && navigator.permissions.query) {
        navigator.permissions.query({ name: 'geolocation' }).then(st => {
          if (st.state === 'granted') locate(true);
          else if (st.state === 'prompt') ask();
          else snooze(365);                              // blocked in the browser: stay quiet
        }).catch(ask);
      } else ask();
    }, firstOpen);
  })();

  // "Find Stores Near Me" buttons elsewhere (home hero, locations hero)
  $$('[data-near]').forEach(btn => btn.addEventListener('click', () => {
    if (nm.gps) { goTo($('#near-me')); gps(); return; }
    // home page: find the nearest store here, then offer the full list
    const out = $('#nearOut');
    if (!window.isSecureContext || !navigator.geolocation) { location.href = MAIN + 'locations.html#near-me'; return; }
    out && (out.textContent = 'Finding your nearest store…');
    navigator.geolocation.getCurrentPosition(p => {
      const me = { lat: p.coords.latitude, lng: p.coords.longitude }, best = rank(me)[0];
      try { sessionStorage.setItem('ineeds-near', JSON.stringify(me)); } catch (e) {}
      if (out) out.innerHTML = `Your nearest store is <b>iNeeds ${esc(best.s.name)}</b>, about ${fmtKm(best.d)} away. <a href="${dirUrl(best.s, '')}" target="_blank" rel="noopener" style="color:var(--red);font-weight:500">Get directions ↗</a> · <a href="${MAIN}locations.html#near-me" style="color:var(--red);font-weight:500">All stores near you →</a>`;
    }, e => { if (out) out.innerHTML = (e.code === 1 ? 'Location access was blocked.' : 'We couldn’t get your location.') + ` <a href="${MAIN}locations.html#near-me" style="color:var(--red);font-weight:500">Search by town instead →</a>`; }, { enableHighAccuracy: true, timeout: 12000, maximumAge: 300000 });
  }));

  /* ---------- Locations page ---------- */
  function sortList(order) { order.forEach(sl => list.appendChild($(`.scard[data-slug="${sl}"]`, list))); }
  function highlight(slug, scroll) {
    $$('.scard').forEach(c => c.classList.toggle('hl', c.dataset.slug === slug));
    if (map && markers[slug]) { map.flyTo(markers[slug].getLatLng(), 12, { duration: 1 }); markers[slug].openPopup(); }
    if (scroll) { const c = $(`.scard[data-slug="${slug}"]`); c && goTo(c); }
  }
  if (list) {
    const filt = () => {
      const q = ($('#q').value || '').toLowerCase().trim(), reg = ($('.ftab.on') || {}).dataset?.reg || 'all';
      $$('.scard', list).forEach(c => { const s = bySlug(c.dataset.slug); const hit = (!q || (s.name + ' ' + s.area + ' ' + s.address + ' ' + s.region).toLowerCase().includes(q)) && (reg === 'all' || s.region === reg); c.hidden = !hit; });
      window.ScrollTrigger && ScrollTrigger.refresh();
    };
    $('#q').addEventListener('input', filt);
    $$('.ftab').forEach(t => t.addEventListener('click', () => { $$('.ftab').forEach(x => x.classList.toggle('on', x === t)); filt(); }));
    $$('.scard', list).forEach(c => c.addEventListener('mouseenter', () => highlight(c.dataset.slug)));
    if (window.L && $('#storeMap')) {
      map = L.map('storeMap', { scrollWheelZoom: false, zoomControl: true }).setView([13.25, 74.9], 9);
      L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', { attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors', maxZoom: 19 }).addTo(map);
      const icon = L.divIcon({ className: 'mk', html: '<svg viewBox="0 0 34 44"><path d="M17 0C7.6 0 0 7.6 0 17c0 12.8 17 27 17 27s17-14.2 17-27C34 7.6 26.4 0 17 0z" fill="#E30613"/><circle cx="17" cy="17" r="6.5" fill="#fff"/></svg>', iconSize: [34, 44] });
      const pts = [];
      D.stores.forEach(s => {
        const m = L.marker([s.lat, s.lng], { icon }).addTo(map).bindPopup(`<b>iNeeds ${s.name}</b><br>${s.area}<br><a href="${s.url}">Store page →</a> &nbsp; <a href="${s.dir}" target="_blank" rel="noopener">Directions ↗</a>`);
        m.on('click', () => highlight(s.slug, true)); markers[s.slug] = m; pts.push([s.lat, s.lng]);
      });
      map.fitBounds(pts, { padding: [40, 40] });
    }
    const h = location.hash.slice(1); if (bySlug(h)) setTimeout(() => highlight(h, true), 900);
    if (h === 'near-me' && nm.res) { let me = null; try { me = JSON.parse(sessionStorage.getItem('ineeds-near') || 'null'); } catch (e) {} if (me && me.lat) setTimeout(() => render(me, 'your location', ''), 700); else setTimeout(() => { goTo($('#near-me')); nm.q && nm.q.focus({ preventScroll: true }); }, 700); }
  }

  /* ---------- CTA band reveal ---------- */
  $$('.cta2').forEach(c => {
    if (reduce || !('IntersectionObserver' in window)) { c.classList.add('in'); return; }
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { c.classList.add('in'); io.disconnect(); } }), { threshold: .3 });
    io.observe(c);
  });

  /* ---------- Hero image live counters ---------- */
  const hns = $$('.hn');
  if (hns.length) {
    const fmt = n => n.toLocaleString('en-IN');
    let beatT = null;
    const run = () => {
      clearInterval(beatT);
      hns.forEach((el, k) => {
        const b = $('b', el), plus = $('i', el), to = +el.dataset.to, dur = 1800 + k * 120, t0 = performance.now() + k * 140;
        plus && plus.classList.remove('pop'); plus && (plus.style.opacity = 0);
        if (reduce) { b.textContent = fmt(to); plus && (plus.style.opacity = 1); return; }
        const step = now => {
          const t = Math.min(1, Math.max(0, (now - t0) / dur)), e = 1 - Math.pow(1 - t, 4);
          b.textContent = fmt(Math.round(to * e));
          if (t < 1) requestAnimationFrame(step);
          else if (plus) { plus.style.opacity = ''; void plus.offsetWidth; plus.classList.add('pop'); }
        };
        requestAnimationFrame(step);
      });
      if (!reduce) beatT = setInterval(() => {
        hns.forEach((el, k) => setTimeout(() => { el.classList.remove('beat'); void el.offsetWidth; el.classList.add('beat'); }, k * 180));
      }, 4200);
    };
    let seen = false;
    new IntersectionObserver(es => es.forEach(e => {
      if (e.isIntersecting && !seen) { seen = true; setTimeout(run, $('#loader') && !$('#loader').classList.contains('done') ? 1400 : 500); }
      if (!e.isIntersecting) seen = false;
    }), { threshold: .35 }).observe($('.himg-in'));
  }

  /* ---------- Certificates: tap to see one full size ---------- */
  const certs = $$('.cert-ph img');
  if (certs.length) {
    const box = document.createElement('div'); box.className = 'lb'; box.setAttribute('role', 'dialog'); box.setAttribute('aria-modal', 'true'); box.setAttribute('aria-label', 'Certificate');
    box.innerHTML = '<div><img alt=""><p></p></div><button class="x" aria-label="Close">✕</button>';
    document.body.append(box);
    let from = null;
    const shut = () => { box.classList.remove('on'); lenis && lenis.start(); from && from.focus({ preventScroll: true }); from = null; };
    certs.forEach(i => {
      const b = i.parentElement; b.tabIndex = 0; b.setAttribute('role', 'button'); b.setAttribute('aria-label', 'Enlarge: ' + i.alt);
      const show = () => { from = b; $('img', box).src = i.src; $('img', box).alt = i.alt; $('p', box).textContent = $('h3', b.parentElement)?.textContent || ''; box.classList.add('on'); lenis && lenis.stop(); $('.x', box).focus({ preventScroll: true }); };
      b.addEventListener('click', show);
      b.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); show(); } });
    });
    box.addEventListener('click', e => { if (e.target.tagName !== 'IMG') shut(); });
    addEventListener('keydown', e => { if (e.key === 'Escape' && box.classList.contains('on')) shut(); });
  }

  /* ---------- Gallery filter + lightbox ---------- */
  const gal = $('.masonry');
  if (gal) {
    const figs = $$('figure', gal);
    $$('.gtabs .ftab').forEach(t => t.addEventListener('click', () => {
      $$('.gtabs .ftab').forEach(x => x.classList.toggle('on', x === t));
      figs.forEach(f => f.classList.toggle('hide', t.dataset.f !== 'all' && f.dataset.cat !== t.dataset.f));
      window.ScrollTrigger && ScrollTrigger.refresh();
    }));
    const lb = $('#lb'); let cur = 0;
    if (lb) {
    const vis = () => figs.filter(f => !f.classList.contains('hide'));
    const open = i => { const v = vis(); cur = (i + v.length) % v.length; const f = v[cur]; $('img', lb).src = $('img', f).src; $('p', lb).textContent = $('figcaption', f)?.textContent || ''; lb.classList.add('on'); lenis && lenis.stop(); };
    const close = () => { lb.classList.remove('on'); lenis && lenis.start(); };
    figs.forEach(f => f.addEventListener('click', () => open(vis().indexOf(f))));
    $('.x', lb).addEventListener('click', close);
    $('.pv', lb).addEventListener('click', e => { e.stopPropagation(); open(cur - 1); });
    $('.nx', lb).addEventListener('click', e => { e.stopPropagation(); open(cur + 1); });
    lb.addEventListener('click', e => { if (e.target === lb) close(); });
    addEventListener('keydown', e => { if (!lb.classList.contains('on')) return; if (e.key === 'Escape') close(); if (e.key === 'ArrowLeft') open(cur - 1); if (e.key === 'ArrowRight') open(cur + 1); });
    }
  }

  /* ---------- Products sub-nav highlight ---------- */
  const pn = $$('.pnav a');
  if (pn.length) {
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) pn.forEach(a => a.classList.toggle('on', a.getAttribute('href') === '#' + e.target.id)); }), { rootMargin: '-40% 0px -55% 0px' });
    $$('.prod').forEach(p => io.observe(p));
  }

  /* ---------- Transition-lens slider ---------- */
  $$('.tdemo').forEach(t => {
    const dk = $('.dark', t), hd = $('.handle', t);
    const set = x => { const r = t.getBoundingClientRect(); const p = Math.min(96, Math.max(4, (x - r.left) / r.width * 100)); dk.style.clipPath = `inset(0 0 0 ${p}%)`; hd.style.left = p + '%'; };
    let drag = false, demo = null;
    const stop = () => { if (demo) { demo.scrollTrigger && demo.scrollTrigger.kill(); demo.kill(); demo = null; } };
    t.addEventListener('pointerdown', e => { stop(); drag = true; set(e.clientX); });
    addEventListener('pointerup', () => drag = false);
    t.addEventListener('pointermove', e => { if (drag || e.pointerType === 'mouse') { stop(); set(e.clientX); } });
    if (hasGsap && !reduce) { const o = { p: 50 }; demo = gsap.to(o, { keyframes: [{ p: 88, duration: 1.1 }, { p: 12, duration: 1.6 }, { p: 50, duration: 1.1 }], ease: 'power2.inOut', scrollTrigger: { trigger: t, start: 'top 70%', once: true }, onUpdate: () => { dk.style.clipPath = `inset(0 0 0 ${o.p}%)`; hd.style.left = o.p + '%'; } }); }
  });

  /* ---------- Smart glasses: tap a pair, it goes on his face ---------- */
  $$('.tryon').forEach(t => {
    const pic = $('.ty-p', t), cap = $('.ty-cap', t), st = $('.ty-stage', t), btns = $$('.ty-row button', t);
    btns.forEach(b => b.addEventListener('click', () => {
      btns.forEach(x => x.setAttribute('aria-pressed', x === b));
      cap.textContent = b.dataset.cap;
      if (b.dataset.view) { pic.src = b.dataset.view; pic.classList.add('on'); }
      else { pic.classList.remove('on'); $$('.ty-g', t).forEach(g => g.classList.toggle('on', g.dataset.g === b.dataset.try)); }
      const need = (hdr ? hdr.offsetHeight : 0) + ($('.pnav') ? 64 : 0);
      if (st.getBoundingClientRect().top < need - 60) goTo(st);   // bring the face back into view on phones
    }));
  });

  /* ---------- Cursor ring ---------- */
  const cur = $('#cursor');
  if (cur && fine) {
    cursor = cur; let cx = innerWidth / 2, cy = innerHeight / 2, tx = cx, ty = cy;
    addEventListener('pointermove', e => { tx = e.clientX; ty = e.clientY; });
    (function loop() { cx += (tx - cx) * .22; cy += (ty - cy) * .22; cursor.style.transform = `translate(${cx}px,${cy}px) translate(-50%,-50%)`; requestAnimationFrame(loop); })();
  } else if (cur) cur.remove();
})();

/* ---------- Home tiles: crossfade slider (men & women) ---------- */
(() => {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  document.querySelectorAll('.tile-sl').forEach((t, n) => {
    const imgs = [...t.querySelectorAll('img.sl')], dots = [...t.querySelectorAll('.sl-dots i')];
    if (imgs.length < 2 || reduce) return;
    imgs.forEach(i => { i.loading = 'eager'; });
    let k = 0;
    setTimeout(() => setInterval(() => {
      if (document.hidden) return;
      imgs[k].classList.remove('on'); dots[k] && dots[k].classList.remove('on');
      k = (k + 1) % imgs.length;
      imgs[k].classList.add('on'); dots[k] && dots[k].classList.add('on');
    }, 3600), n * 1300);
  });
})();
