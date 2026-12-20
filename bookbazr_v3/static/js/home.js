// ===================== HERO SLIDER =====================
(function () {
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const slides = document.querySelectorAll('.slide');
  if (!slides.length) return;
  const dots = document.querySelectorAll('.dot');
  let current = 0;
  let timer;

  function goTo(index) {
    slides[current].classList.remove('active');
    dots[current].classList.remove('active');
    current = (index + slides.length) % slides.length;
    slides[current].classList.add('active');
    dots[current].classList.add('active');
    // Re-trigger slide content animation
    const content = slides[current].querySelector('.slide-content');
    if (content) {
      content.style.animation = 'none';
      void content.offsetWidth;
      content.style.animation = '';
    }
  }

  function startAuto() {
    if (reduce) return;
    timer = setInterval(() => goTo(current + 1), 5000);
  }
  function resetAuto() {
    clearInterval(timer);
    startAuto();
  }

  document.getElementById('sliderNext')?.addEventListener('click', () => { goTo(current + 1); resetAuto(); });
  document.getElementById('sliderPrev')?.addEventListener('click', () => { goTo(current - 1); resetAuto(); });
  dots.forEach(dot => {
    dot.addEventListener('click', () => { goTo(+dot.dataset.index); resetAuto(); });
  });

  // Swipe support
  let touchStart = 0;
  const slider = document.getElementById('heroSlider');
  slider?.addEventListener('touchstart', e => { touchStart = e.touches[0].clientX; }, { passive: true });
  slider?.addEventListener('touchend', e => {
    const dx = e.changedTouches[0].clientX - touchStart;
    if (Math.abs(dx) > 40) { goTo(current + (dx < 0 ? 1 : -1)); resetAuto(); }
  }, { passive: true });

  slider?.addEventListener('mouseenter', () => clearInterval(timer));
  slider?.addEventListener('mouseleave', () => { clearInterval(timer); startAuto(); });
  slider?.addEventListener('focusin', () => clearInterval(timer));
  startAuto();
})();

// ===================== ANIMATED COUNT-UP =====================
(function () {
  const nums = document.querySelectorAll('.stat-num[data-target]');
  if (!nums.length) return;

  function countUp(el) {
    const target = +el.dataset.target;
    const duration = 1400;
    const start = performance.now();
    function step(now) {
      const pct = Math.min((now - start) / duration, 1);
      const eased = 1 - Math.pow(1 - pct, 3);
      el.textContent = Math.round(eased * target);
    if (pct === 1) el.textContent = target;
      if (pct < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }

  const obs = new IntersectionObserver(entries => {
    entries.forEach(e => {
      if (e.isIntersecting) { countUp(e.target); obs.unobserve(e.target); }
    });
  }, { threshold: 0.5 });

  nums.forEach(n => obs.observe(n));
})();

// ===================== FEATURED BOOKS SLIDER =====================
(function () {
  const track = document.getElementById('featuredTrack');
  const prevBtn = document.getElementById('featPrev');
  const nextBtn = document.getElementById('featNext');
  if (!track) return;

  const firstCard = track.firstElementChild;
  const cardWidth = (firstCard ? firstCard.offsetWidth : 200) + 18; // width + gap
  let position = 0;
  const visibleWidth = () => track.parentElement.offsetWidth;
  const maxScroll = () => track.scrollWidth - visibleWidth();

  function slide(dir) {
    position += dir * cardWidth * 2;
    position = Math.max(0, Math.min(position, maxScroll()));
    track.style.transform = `translateX(-${position}px)`;
  }

  prevBtn?.addEventListener('click', () => slide(-1));
  nextBtn?.addEventListener('click', () => slide(1));

  // Touch drag for mobile
  let startX = 0;
  track.addEventListener('touchstart', e => { startX = e.touches[0].clientX; }, { passive: true });
  track.addEventListener('touchend', e => {
    const dx = e.changedTouches[0].clientX - startX;
    if (Math.abs(dx) > 30) slide(dx < 0 ? 1 : -1);
  }, { passive: true });

  // Auto-scroll
  const featReduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  let autoFeat = featReduce ? null : setInterval(() => slide(1), 3200);
  track.parentElement.addEventListener('mouseenter', () => clearInterval(autoFeat));
  track.parentElement.addEventListener('mouseleave', () => {
    if (!featReduce) autoFeat = setInterval(() => slide(1), 3200);
  });
})();

// ===================== SCROLL REVEAL =====================
(function () {
  const els = document.querySelectorAll('.reveal');
  const obs = new IntersectionObserver(entries => {
    entries.forEach(e => { if (e.isIntersecting) { e.target.classList.add('visible'); obs.unobserve(e.target); } });
  }, { threshold: 0.12 });
  els.forEach(el => obs.observe(el));
})();
