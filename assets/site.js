/* iNeeds Opticals — shared site script (every page). Store data lives in assets/stores.js */
(() => {
  const $ = (s, c = document) => c.querySelector(s), $$ = (s, c = document) => [...c.querySelectorAll(s)];
  const hasGsap = !!window.gsap && !!window.ScrollTrigger;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const fine = matchMedia('(hover:hover) and (pointer:fine)').matches;
  const D = window.INEEDS || { main: '918095428199', stores: [] };
  const ROOT = document.body.dataset.root || '';
  if (!hasGsap || reduce) document.documentElement.classList.add('no-anim');
  $$('.cy').forEach(e => e.textContent = new Date().getFullYear());
  const fmt = n => '+' + n.slice(0, 2) + ' ' + n.slice(2, 7) + ' ' + n.slice(7);
  const waOf = s => (s && s.wa) || D.main;

  /* ---------- Page transition curtain ---------- */
  const curtain = $('#curtain');
  const reveal = () => { if (curtain) { curtain.classList.add('up'); } };
  addEventListener('pageshow', e => { if (e.persisted && curtain) { curtain.classList.remove('cover'); curtain.classList.add('up'); } });
  $$('a[href]').forEach(a => {
    const h = a.getAttribute('href');
    if (!h || h.startsWith('#') || h.startsWith('http') || h.startsWith('tel:') || h.startsWith('mailto:') || a.target === '_blank') return;
    a.addEventListener('click', e => {
      if (e.metaKey || e.ctrlKey || e.shiftKey || !curtain || reduce) return;
      const url = new URL(h, location.href);
      if (url.pathname === location.pathname && url.hash) return;
      e.preventDefault();
      curtain.classList.remove('up', 'down'); curtain.classList.add('cover');
      setTimeout(() => location.href = url.href, 520);
    });
  });

  /* ---------- Smooth scroll ---------- */
  let lenis = null;
  if (hasGsap && !reduce && window.Lenis) {
    lenis = new Lenis({ duration: 1.15, smoothWheel: true });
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
  burger && burger.addEventListener('click', () => {
    const open = document.body.classList.toggle('menu-open');
    burger.setAttribute('aria-expanded', open);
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
      gsap.from('.cats .cat', { y: 60, opacity: 0, duration: 1, ease: 'power3.out', stagger: .07, delay: .7 });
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
      gsap.from($$('.sw>span', h), { yPercent: 110, duration: 1.1, ease: 'power4.out', stagger: .045, scrollTrigger: { trigger: h, start: 'top 88%' } });
    });
    ScrollTrigger.batch('[data-reveal]', {
      start: 'top 90%', once: true,
      onEnter: els => gsap.fromTo(els, { y: 50, opacity: 0 }, { y: 0, opacity: 1, duration: 1.1, ease: 'power3.out', stagger: .09, overwrite: true })
    });
    $$('[data-parallax]').forEach(img => gsap.fromTo(img, { yPercent: -8, scale: 1.12 }, { yPercent: 4, ease: 'none', scrollTrigger: { trigger: img.parentElement, start: 'top bottom', end: 'bottom top', scrub: true } }));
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

  /* ---------- Nearest store (home + locations) ---------- */
  const km = (a, b) => { const R = 6371, r = Math.PI / 180, dLa = (b.lat - a.lat) * r, dLo = (b.lng - a.lng) * r; const x = Math.sin(dLa / 2) ** 2 + Math.cos(a.lat * r) * Math.cos(b.lat * r) * Math.sin(dLo / 2) ** 2; return 2 * R * Math.asin(Math.sqrt(x)); };
  const pinIcon = '<svg viewBox="0 0 24 24"><path d="M12 2a7 7 0 0 0-7 7c0 5.2 7 13 7 13s7-7.8 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6.5a2.5 2.5 0 0 1 0 5z"/></svg>';
  let markers = {}, map = null;
  const nearBtn = $$('[data-near]');
  nearBtn.forEach(btn => btn.addEventListener('click', () => {
    const out = $('#nearOut');
    if (!navigator.geolocation) { out && (out.textContent = 'Location is not available in this browser — pick a store from the list.'); return; }
    out && (out.textContent = 'Finding your nearest store…');
    navigator.geolocation.getCurrentPosition(p => {
      const me = { lat: p.coords.latitude, lng: p.coords.longitude };
      const ranked = D.stores.map(s => ({ s, d: km(me, s) })).sort((a, b) => a.d - b.d);
      const best = ranked[0];
      $$('.pin').forEach(x => x.classList.toggle('near', x.dataset.slug === best.s.slug));
      if (out) out.innerHTML = `Your nearest store is <b>iNeeds ${best.s.name}</b>, about ${Math.round(best.d)} km away. <a href="${ROOT}stores/${best.s.slug}/" style="color:var(--red);font-weight:500">Open store page →</a>`;
      if ($('#storeList')) { ranked.forEach(r => { const el = $(`.scard[data-slug="${r.s.slug}"] .dist`); if (el) { el.textContent = Math.round(r.d) + ' km'; el.hidden = false; } }); sortList(ranked.map(r => r.s.slug)); highlight(best.s.slug, true); }
    }, () => { out && (out.textContent = 'We could not get your location. Please choose the store closest to you below.'); }, { timeout: 9000 });
  }));

  /* ---------- Locations page ---------- */
  const list = $('#storeList');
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
        const m = L.marker([s.lat, s.lng], { icon }).addTo(map).bindPopup(`<b>iNeeds ${s.name}</b><br>${s.area}<br><a href="${ROOT}stores/${s.slug}/">Store page →</a> &nbsp; <a href="${s.dir}" target="_blank" rel="noopener">Directions ↗</a>`);
        m.on('click', () => highlight(s.slug, true)); markers[s.slug] = m; pts.push([s.lat, s.lng]);
      });
      map.fitBounds(pts, { padding: [40, 40] });
    }
    const h = location.hash.slice(1); if (bySlug(h)) setTimeout(() => highlight(h, true), 900);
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
    let drag = false;
    t.addEventListener('pointerdown', e => { drag = true; set(e.clientX); });
    addEventListener('pointerup', () => drag = false);
    t.addEventListener('pointermove', e => { if (drag || e.pointerType === 'mouse') set(e.clientX); });
    if (hasGsap && !reduce) { const o = { p: 85 }; gsap.to(o, { p: 30, duration: 1.8, ease: 'power2.inOut', yoyo: true, repeat: 1, scrollTrigger: { trigger: t, start: 'top 70%', once: true }, onUpdate: () => { dk.style.clipPath = `inset(0 0 0 ${o.p}%)`; hd.style.left = o.p + '%'; } }); }
  });

  /* ---------- Cursor ring ---------- */
  const cur = $('#cursor');
  if (cur && fine) {
    cursor = cur; let cx = innerWidth / 2, cy = innerHeight / 2, tx = cx, ty = cy;
    addEventListener('pointermove', e => { tx = e.clientX; ty = e.clientY; });
    (function loop() { cx += (tx - cx) * .22; cy += (ty - cy) * .22; cursor.style.transform = `translate(${cx}px,${cy}px) translate(-50%,-50%)`; requestAnimationFrame(loop); })();
  } else if (cur) cur.remove();
})();
