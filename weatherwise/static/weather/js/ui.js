// ============================================================
// WeatherWise – PREMIUM UI/UX Effects
// Dynamic animations, smooth interactions, modern polish
// ============================================================

document.addEventListener('DOMContentLoaded', () => {
    console.log('✨ WeatherWise UI Enhancements Loaded');

    // ── Reveal on Scroll with Stagger ──────────────────────────
    const revealEls = document.querySelectorAll('.reveal-up:not(.reveal-visible)');
    if (revealEls.length) {
        const observer = new IntersectionObserver((entries) => {
            entries.forEach((entry, idx) => {
                if (entry.isIntersecting) {
                    entry.target.style.animationDelay = `${idx * 0.1}s`;
                    entry.target.classList.add('reveal-visible');
                    observer.unobserve(entry.target);
                }
            });
        }, { threshold: 0.12, rootMargin: '0px 0px -50px 0px' });

        revealEls.forEach(el => observer.observe(el));
    }

    // ── Sticky Nav with Enhanced Shadow ────────────────────────
    const nav = document.querySelector('.weather-nav');
    if (nav) {
        const onScroll = () => {
            nav.classList.toggle('weather-nav--scrolled', window.scrollY > 10);
        };
        window.addEventListener('scroll', onScroll, { passive: true });
    }

    // ── Premium Card Tilt Effect ───────────────────────────────
    const tiltCards = document.querySelectorAll('.wx-card, .feature-tile, .auth-panel, .forecast-card');
    tiltCards.forEach(card => {
        card.addEventListener('mousemove', e => {
            const r = card.getBoundingClientRect();
            const x = ((e.clientX - r.left) / r.width  - 0.5) * 2;
            const y = ((e.clientY - r.top)  / r.height - 0.5) * 2;
            card.style.transform = `perspective(1200px) rotateX(${y * -4}deg) rotateY(${x * 4}deg) scale(1.02)`;
            card.style.boxShadow = `0 30px 60px rgba(124, 58, 237, ${0.2 + Math.abs(x) * 0.1})`;
        });
        card.addEventListener('mouseleave', () => {
            card.style.transform = '';
            card.style.boxShadow = '';
            card.style.transition = 'all 0.5s cubic-bezier(0.4, 0, 0.2, 1)';
        });
        card.addEventListener('mouseenter', () => {
            card.style.transition = 'all 0.15s ease-out';
        });
    });

    // ── Hour chip active state ────────────────────────────────
    document.querySelectorAll('.hour-item').forEach(item => {
        item.addEventListener('click', () => {
            document.querySelectorAll('.hour-item').forEach(i => i.classList.remove('active'));
            item.classList.add('active');
        });
    });

});
