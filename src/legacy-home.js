(() => {
  const $ = (s, c=document) => c.querySelector(s), $$ = (s, c=document) => [...c.querySelectorAll(s)];
  const hasGsap = !!window.gsap && !!window.ScrollTrigger;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const fine = matchMedia('(hover:hover) and (pointer:fine)').matches;
  if (!hasGsap || reduce) document.documentElement.classList.add('no-anim');
  $('#yr').textContent = new Date().getFullYear();

  /* ---------- Brands rows ---------- */
  const B = [["Ray-Ban","f1"],["Oakley","f3"],["Vogue","f4"],["Emporio Armani","f5"],["Maui Jim","f1"],["Nike","f2"],["adidas","f2"],["Police","f3"],["Montblanc","f2"],["Silhouette","f1"],["DKNY","f2"],["Tommy Hilfiger","f5"],["Calvin Klein","f5"],["Lacoste","f3"],["Levi's","f2"],["Polaroid","f2"],["ELLE","f4"],["Fossil","f3"],["Lee Cooper","f1"],["fcuk","f5"],["BOSS","f4"],["Carrera","f1"],["Charmant","f3"],["Stepper","f4"],["Esprit","f3"],["Puma","f2"]];
  const row = a => { const h = a.map(([n,c]) => `<span class="bp ${c}">${n}</span>`).join(''); return h + h; };
  $('#row1').innerHTML = row(B.slice(0,13)); $('#row2').innerHTML = row(B.slice(13));

  /* ---------- Smooth scroll ---------- */
  let lenis = null;
  if (hasGsap && !reduce && window.Lenis) {
    lenis = new Lenis({ duration: 1.15, smoothWheel: true });
    lenis.on('scroll', ScrollTrigger.update);
    gsap.ticker.add(t => lenis.raf(t * 1000));
    gsap.ticker.lagSmoothing(0);
    window.lenis = lenis;
  }
  const goTo = id => {
    const el = $(id); if (!el) return;
    const off = -($('#hdr').offsetHeight + 8);
    if (lenis) lenis.scrollTo(el, { offset: off, duration: 1.4 });
    else window.scrollTo({ top: el.getBoundingClientRect().top + scrollY + off, behavior: 'smooth' });
  };
  $$('a[href^="#"]').forEach(a => a.addEventListener('click', e => {
    const id = a.getAttribute('href'); if (id.length < 2) return;
    e.preventDefault(); document.body.classList.remove('menu-open'); lenis && lenis.start(); goTo(id);
  }));

  /* ---------- Header + menu ---------- */
  const hdr = $('#hdr');
  const onScroll = () => hdr.classList.toggle('small', scrollY > 120);
  addEventListener('scroll', onScroll, { passive: true }); onScroll();
  $('#burger').addEventListener('click', () => {
    const open = document.body.classList.toggle('menu-open');
    if (lenis) open ? lenis.stop() : lenis.start();
  });

  /* ---------- Hero slider ---------- */
  const slides = $$('.slide'), bars = $$('.bar'), DUR = 7;
  let idx = 0, tween = null, busy = false;
  const animateIn = (s, first) => {
    if (!hasGsap || reduce) return;
    const d = first ? .5 : 0;
    gsap.fromTo($('.media .fr', s), { clipPath: 'inset(100% 0 0 0 round 26px)' }, { clipPath: 'inset(0% 0 0 0 round 26px)', duration: 1.1, ease: 'power4.inOut', delay: d });
    gsap.fromTo($('.media img', s), { scale: 1.08 }, { scale: 1, duration: 1.6, ease: 'power3.out', delay: d });
    gsap.fromTo($$('.eyebrow, h1, p, .ctas', s), { y: 30, opacity: 0 }, { y: 0, opacity: 1, duration: .9, ease: 'power3.out', stagger: .08, delay: first ? .7 : .15 });
  };
  const runBar = () => {
    bars.forEach((b, i) => { b.classList.toggle('done', i < idx); $('i', b).style.transform = i < idx ? 'scaleX(1)' : 'scaleX(0)'; });
    if (tween) tween.kill();
    const bi = $('i', bars[idx]);
    if (hasGsap && !reduce) tween = gsap.fromTo(bi, { scaleX: 0 }, { scaleX: 1, duration: DUR, ease: 'none', onComplete: () => show((idx + 1) % slides.length) });
    else { bi.style.transform = 'scaleX(1)'; clearTimeout(tween); tween = { kill(){ clearTimeout(this.t); }, t: setTimeout(() => show((idx + 1) % slides.length), DUR * 1000) }; }
  };
  function show(n) {
    if (n === idx) { if (n === idx) runBar(); return; }
    const prev = slides[idx], next = slides[n]; idx = n;
    $('#cnt').textContent = String(n + 1).padStart(2, '0');
    prev.classList.remove('on'); next.classList.add('on');
    animateIn(next); runBar();
  }
  bars.forEach((b, i) => b.addEventListener('click', () => show(i)));
  $('#next').addEventListener('click', () => show((idx + 1) % slides.length));
  $('#prev').addEventListener('click', () => show((idx - 1 + slides.length) % slides.length));
  // swipe
  let sx = 0; const hero = $('#hero');
  hero.addEventListener('touchstart', e => sx = e.touches[0].clientX, { passive: true });
  hero.addEventListener('touchend', e => { const dx = e.changedTouches[0].clientX - sx; if (Math.abs(dx) > 50) show((idx + (dx < 0 ? 1 : -1) + slides.length) % slides.length); });
  // preload other slides
  slides.slice(1).forEach(s => { const i = new Image(); i.src = $('img', s).src; });

  /* ---------- Loader + intro ---------- */
  let started = false;
  const start = () => {
    if (started) return; started = true;
    $('#loader').classList.add('done');
    animateIn(slides[0], true); runBar();
  };
  document.fonts.ready.then(() => setTimeout(start, 1100));
  setTimeout(start, 2600);

  /* ---------- Split headings ---------- */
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

  /* ---------- Scroll animations ---------- */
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
    $$('[data-parallax]').forEach(img => gsap.fromTo(img, { yPercent: -8 }, { yPercent: 0, ease: 'none', scrollTrigger: { trigger: img.parentElement, start: 'top bottom', end: 'bottom top', scrub: true } }));
    // counters
    $$('.num').forEach(n => {
      const to = +n.dataset.to, o = { v: 0 };
      gsap.to(o, { v: to, duration: 2.2, ease: 'power3.out', scrollTrigger: { trigger: n, start: 'top 92%', once: true }, onUpdate: () => n.textContent = Math.round(o.v).toLocaleString('en-IN') });
    });
    // tag float
    gsap.to('.about-media .tag', { y: -30, ease: 'none', scrollTrigger: { trigger: '.about-media', start: 'top bottom', end: 'bottom top', scrub: true } });
  }

  /* ---------- Journey steps ---------- */
  const steps = $$('.step'), jimgs = $$('#jmedia img');
  const so = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return;
    const i = steps.indexOf(e.target);
    steps.forEach((s, k) => s.classList.toggle('on', k === i));
    jimgs.forEach((m, k) => m.classList.toggle('on', k === i));
    $('#jnum').textContent = 'Step 0' + (i + 1);
  }), { rootMargin: '-45% 0px -45% 0px' });
  steps.forEach(s => so.observe(s));

  /* ---------- Active menu link ---------- */
  const mo = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) $$('.menu a').forEach(a => a.classList.toggle('active', a.getAttribute('href') === '#' + e.target.id)); }), { rootMargin: '-45% 0px -50% 0px' });
  ['shop','eye-test','finder','brands','stores'].forEach(id => mo.observe(document.getElementById(id)));

  /* ---------- Focus lens ---------- */
  const box = $('#chartBox'), sharp = $('#sharp'), lens = $('#lens');
  const R = () => lens.offsetWidth / 2 - 10;
  const move = (x, y) => { const r = box.getBoundingClientRect(); const lx = x - r.left, ly = y - r.top; sharp.style.clipPath = `circle(${R()}px at ${lx}px ${ly}px)`; lens.style.left = lx + 'px'; lens.style.top = ly + 'px'; };
  box.addEventListener('pointerenter', e => { box.classList.add('active'); cursor && (cursor.style.opacity = 0); move(e.clientX, e.clientY); });
  box.addEventListener('pointermove', e => move(e.clientX, e.clientY));
  box.addEventListener('pointerleave', e => { if (e.pointerType === 'mouse') { box.classList.remove('active'); sharp.style.clipPath = 'circle(0 at 50% 50%)'; cursor && (cursor.style.opacity = 1); } });
  box.addEventListener('pointerdown', e => { box.classList.add('active'); move(e.clientX, e.clientY); });
  if (!fine) new IntersectionObserver((es, o) => es.forEach(e => { if (e.isIntersecting) { const r = box.getBoundingClientRect(); box.classList.add('active'); move(r.left + r.width / 2, r.top + r.height * .42); o.disconnect(); } }), { threshold: .6 }).observe(box);

  /* ---------- Frame finder ---------- */
  const REC = [
    { face: 'Round', fdesc: 'A round face has soft curves, with similar width and length.', fshape: '<circle cx="50" cy="51.5" r="31.5"/>', fimg: 'assets/face-round.jpg', fp: [0.5, 0.5, 1], title: 'Rectangular', img: 'assets/rec-rectangular.jpg', desc: '', why: 'Adds definition and angles to balance the softness of a round face.', w: 'https://images.unsplash.com/photo-1581915649317-41fc6eb9597d?auto=format&fit=crop&crop=faces&w=500&h=500&q=75', m: 'https://images.unsplash.com/photo-1752486268357-e43b17dbaa23?auto=format&fit=crop&crop=faces&w=500&h=500&q=75' },
    { face: 'Square', fdesc: 'A square face has a strong jawline and broad forehead, with equal width and length.', fshape: '<rect x="27" y="24" width="50" height="63" rx="2"/>', fimg: 'assets/face-square.jpg', fp: [0.5, 0.5, 1], title: 'Round', img: 'assets/rec-round.jpg', desc: '', why: 'Softens angular features and adds balance to a strong jawline.', w: 'https://images.unsplash.com/photo-1554250660-d8ba2d397fed?auto=format&fit=crop&crop=faces&w=500&h=500&q=75', m: 'https://images.unsplash.com/photo-1591258739299-5b65d5cbb235?auto=format&fit=crop&crop=faces&w=500&h=500&q=75' },
    { face: 'Oval', fdesc: 'An oval face is well-balanced, with a slightly wider forehead and a rounded jawline.', fshape: '<ellipse cx="50.5" cy="52" rx="23" ry="34"/>', fimg: 'assets/face-oval.jpg', fp: [0.5, 0.5, 1], title: 'Wayfarer', img: 'assets/rec-wayfarer.jpg', desc: '', why: 'Complements your natural balance and adds character without overwhelming.', w: 'https://images.unsplash.com/photo-1728871228369-0cbc3a23bec4?auto=format&fit=crop&crop=faces&w=500&h=500&q=75', m: 'https://images.unsplash.com/photo-1752486268217-7c925730663b?auto=format&fit=crop&crop=faces&w=500&h=500&q=75' },
    { face: 'Heart', fdesc: 'A heart face has a wider forehead and a narrower chin — the face tapers down.', fshape: '<g transform="translate(11 -8.6) scale(.78 1.03)"><path d="M50 30C44 18 18 16 18 38c0 20 16 38 32 52C66 76 82 58 82 38 82 16 56 18 50 30z"/></g>', fimg: 'assets/face-heart.jpg', fp: [0.5, 0.5, 1], title: 'Aviator', img: 'assets/rec-aviator.jpg', desc: 'Best for heart-shaped faces — a wider forehead with a narrower chin.', why: 'Draws attention downward and balances a wider forehead.', w: 'https://images.unsplash.com/photo-1707664025807-a6c9f7b9749c?auto=format&fit=crop&crop=faces&w=500&h=500&q=75', m: 'https://images.unsplash.com/photo-1578773729191-61366a60b850?auto=format&fit=crop&crop=faces&w=500&h=500&q=75' }
  ];
  REC.forEach(r => [r.img, r.w, r.m].forEach(src => { const i = new Image(); i.src = src; }));
  const stage = $('#stage');
  window.fitFace = (i, fx, fy, sc) => { const ar = i.naturalHeight / i.naturalWidth; i.style.width = sc * 100 + '%'; i.style.left = (50 - fx * sc * 100) + '%'; i.style.top = (50 - fy * sc * ar * 100) + '%'; i.style.opacity = 1; };
  REC.forEach(r => { const i = new Image(); i.src = r.fimg; });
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

  /* ---------- FAQ ---------- */
  $$('.qa button').forEach(b => b.addEventListener('click', () => {
    const qa = b.parentElement, open = !qa.classList.contains('open');
    $$('.qa').forEach(q => { q.classList.remove('open'); $('button', q).setAttribute('aria-expanded', 'false'); });
    if (open) { qa.classList.add('open'); b.setAttribute('aria-expanded', 'true'); }
    setTimeout(() => window.ScrollTrigger && ScrollTrigger.refresh(), 550);
  }));

  /* ---------- Booking form → WhatsApp ---------- */
  /* Each store's WhatsApp number: country code + number, digits only (e.g. '919876543210').
     Leave a store empty ('') and its bookings go to the main number below. */
  const MAIN_WA = '918095428199';
  const STORE_WA = {
    Surathkal: '918095428199',
    Mangaluru: '',
    Manipal:   '',
    Udupi:     '',
    Kundapura: '',
    Padubidri: '',
    Karkala:   '',
    Kalasa:    '',
    Hebri:     ''
  };
  const waFor = store => STORE_WA[store] || MAIN_WA;
  const fmt = n => '+' + n.slice(0, 2) + ' ' + n.slice(2, 7) + ' ' + n.slice(7);
  const bookForm = $('#bookForm');
  const updateNote = () => {
    const st = bookForm.store.value, own = !!STORE_WA[st];
    $('#waNote').textContent = (own ? `Your request goes to i·needs ${st} on WhatsApp (${fmt(waFor(st))}).`
      : `Your request for ${st} goes to our main WhatsApp line (${fmt(MAIN_WA)}) and we'll pass it to the store.`) + ' Nothing is stored on this website.';
  };
  bookForm.store.addEventListener('change', updateNote); updateNote();
  bookForm.addEventListener('submit', e => {
    e.preventDefault();
    const f = e.target, name = f.name.value.trim(), phone = f.phone.value.trim();
    [f.name, f.phone].forEach(i => i.style.borderColor = i.value.trim() ? '' : 'var(--red)');
    if (!name || !phone) return;
    const msg = `Hi i·needs, I'd like to book an appointment.\nName: ${name}\nPhone: ${phone}\nStore: ${f.store.value}\nInterested in: ${f.service.value}` + (f.date.value ? `\nPreferred date: ${f.date.value}` : '');
    window.open(`https://wa.me/${waFor(f.store.value)}?text=` + encodeURIComponent(msg), '_blank', 'noopener');
  });

  /* ---------- Cursor ---------- */
  var cursor = null;
  if (fine) {
    cursor = $('#cursor'); let cx = innerWidth / 2, cy = innerHeight / 2, tx = cx, ty = cy;
    addEventListener('pointermove', e => { tx = e.clientX; ty = e.clientY; });
    (function loop() { cx += (tx - cx) * .22; cy += (ty - cy) * .22; cursor.style.transform = `translate(${cx}px,${cy}px) translate(-50%,-50%)`; requestAnimationFrame(loop); })();
    $$('a, button, .tile, .bp, .pl').forEach(el => { el.addEventListener('mouseenter', () => cursor.classList.add('big')); el.addEventListener('mouseleave', () => cursor.classList.remove('big')); });
  } else { $('#cursor').remove(); }
})();
