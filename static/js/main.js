/* ─── NAV SCROLL BEHAVIOR ───────────────────────────────────────────────────── */
const navbar = document.getElementById('navbar');
let lastScroll = 0;

function handleScroll() {
  const currentScroll = window.scrollY;
  if (currentScroll > 60) {
    navbar.classList.add('scrolled');
  } else {
    navbar.classList.remove('scrolled');
  }
  lastScroll = currentScroll;
}

window.addEventListener('scroll', handleScroll, { passive: true });
handleScroll(); // run on load

/* ─── HAMBURGER MENU ────────────────────────────────────────────────────────── */
const hamburger = document.getElementById('hamburger');
const mobileMenu = document.getElementById('mobile-menu');

if (hamburger && mobileMenu) {
  hamburger.addEventListener('click', () => {
    mobileMenu.classList.toggle('open');
    navbar.classList.add('scrolled');
  });
}

/* ─── REVEAL ON SCROLL ──────────────────────────────────────────────────────── */
const revealEls = document.querySelectorAll('.reveal');

const revealObserver = new IntersectionObserver((entries) => {
  entries.forEach((entry, i) => {
    if (entry.isIntersecting) {
      // Staggered delay for siblings
      const siblings = Array.from(entry.target.parentElement.children);
      const idx = siblings.indexOf(entry.target);
      const delay = Math.min(idx * 80, 400);
      setTimeout(() => {
        entry.target.classList.add('visible');
      }, delay);
      revealObserver.unobserve(entry.target);
    }
  });
}, { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });

revealEls.forEach(el => revealObserver.observe(el));

/* ─── PAYMENT OPTION TOGGLE ─────────────────────────────────────────────────── */
const paymentOptions = document.querySelectorAll('.payment-option');
paymentOptions.forEach(opt => {
  opt.addEventListener('click', () => {
    paymentOptions.forEach(o => o.classList.remove('selected'));
    opt.classList.add('selected');
    opt.querySelector('input').checked = true;
  });
});

/* ─── FLASH AUTO HIDE ───────────────────────────────────────────────────────── */
const flashMessages = document.querySelectorAll('.flash');
flashMessages.forEach(el => {
  setTimeout(() => {
    el.style.opacity = '0';
    el.style.transform = 'translateX(10px)';
    el.style.transition = 'all 0.5s ease';
    setTimeout(() => el.remove(), 500);
  }, 3000);
});

/* ─── SMOOTH IMAGES ─────────────────────────────────────────────────────────── */
document.querySelectorAll('img').forEach(img => {
  img.style.opacity = img.complete ? '1' : '0';
  img.style.transition = 'opacity 0.4s ease';
  if (!img.complete) {
    img.addEventListener('load', () => { img.style.opacity = '1'; });
  }
});

/* ─── CURSOR EFFECT (desktop) ───────────────────────────────────────────────── */
if (window.innerWidth > 900) {
  const productCards = document.querySelectorAll('.product-card, .cat-card');
  productCards.forEach(card => {
    card.addEventListener('mousemove', (e) => {
      const rect = card.getBoundingClientRect();
      const x = ((e.clientX - rect.left) / rect.width - 0.5) * 12;
      const y = ((e.clientY - rect.top) / rect.height - 0.5) * 8;
      const img = card.querySelector('img');
      if (img) {
        img.style.transform = `scale(1.05) translate(${x * 0.3}px, ${y * 0.3}px)`;
      }
    });
    card.addEventListener('mouseleave', () => {
      const img = card.querySelector('img');
      if (img) {
        img.style.transform = '';
      }
    });
  });
}
