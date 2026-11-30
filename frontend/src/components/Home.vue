<template>
  <div class="home">

    <!-- Navbar -->
    <nav class="navbar">
      <div class="nav-inner">
        <router-link class="brand" to="/">Park<span>Ease</span></router-link>
        <button class="hamburger" @click="menuOpen = !menuOpen" aria-label="Toggle navigation">
          <span :class="{ open: menuOpen }"></span>
          <span :class="{ open: menuOpen }"></span>
          <span :class="{ open: menuOpen }"></span>
        </button>
        <ul class="nav-links" :class="{ active: menuOpen }">
          <li><router-link to="/register" @click="menuOpen = false">Registration</router-link></li>
          <li><router-link to="/login" @click="menuOpen = false">Login</router-link></li>
          <li><router-link to="/adminlogin" @click="menuOpen = false">Admin</router-link></li>
        </ul>
      </div>
    </nav>

    <!-- Hero -->
    <section class="hero">
      <div class="hero-bg"></div>
      <div class="hero-content">
        <p class="hero-eyebrow">Smart Urban Parking</p>
        <h1 class="hero-title">Welcome to <span>ParkEase</span></h1>
        <p class="hero-sub">
          Your smart solution for hassle-free vehicle parking.<br />
          Find, reserve, and pay for parking easily in real-time.
        </p>
        <div class="hero-actions">
          <router-link to="/register" class="btn-primary">Get Started</router-link>
          <router-link to="/login" class="btn-ghost">Sign In</router-link>
        </div>
      </div>
      <div class="hero-badge">
        <svg viewBox="0 0 100 100" fill="none" xmlns="http://www.w3.org/2000/svg">
          <circle cx="50" cy="50" r="48" stroke="var(--accent)" stroke-width="1.5" stroke-dasharray="6 4"/>
          <text x="50" y="46" text-anchor="middle" fill="var(--accent)" font-size="11" font-family="var(--font-display)" letter-spacing="3">PARK</text>
          <text x="50" y="62" text-anchor="middle" fill="var(--accent)" font-size="11" font-family="var(--font-display)" letter-spacing="3">EASE</text>
        </svg>
      </div>
    </section>

    <!-- Features -->
    <section class="features">
      <div class="features-header">
        <span class="section-tag">Why Choose Us</span>
        <h2>Everything you need,<br /><em>exactly where you need it.</em></h2>
      </div>
      <div class="cards">
        <div
          v-for="(feature, i) in features"
          :key="i"
          class="card"
          :style="{ '--delay': `${i * 120}ms` }"
        >
          <div class="card-icon">{{ feature.icon }}</div>
          <div class="card-img-wrap">
            <img :src="feature.image" :alt="feature.title" />
          </div>
          <div class="card-body">
            <h3>{{ feature.title }}</h3>
            <p>{{ feature.desc }}</p>
          </div>
          <div class="card-number">0{{ i + 1 }}</div>
        </div>
      </div>
    </section>

    <!-- Footer -->
    <footer class="site-footer">
      <div class="footer-inner">
        <div class="footer-brand">
          <p class="f-logo">Park<span>Ease</span></p>
          <p class="f-tagline">Your trusted parking partner in cities across the country.</p>
        </div>
        <div class="footer-contact">
          <p class="f-heading">Contact Us</p>
          <p>support@parkease.com</p>
          <p>+91 95874 77772</p>
        </div>
      </div>
      <div class="footer-bottom">
        <span>&copy; {{ currentYear }} ParkEase. All rights reserved.</span>
      </div>
    </footer>

  </div>
</template>

<script setup>
import { ref } from 'vue'

import easySearch from '@/assets/easy-search.avif'
import realTime from '@/assets/real-time-availability.jpg'
import securePayment from '@/assets/secure-payment.jpg'

const menuOpen = ref(false)
const currentYear = new Date().getFullYear()

const features = [
  {
    icon: '🔍',
    title: 'Easy Search',
    desc: 'Find parking spots near you or at your destination quickly and efficiently.',
    image: easySearch,
  },
  {
    icon: '📡',
    title: 'Real-Time Availability',
    desc: 'See live parking availability and reserve your spot before you arrive.',
    image: realTime,
  },
  {
    icon: '🔒',
    title: 'Secure Payments',
    desc: 'Make fast and secure payments directly from your phone.',
    image: securePayment,
  },
]

</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,700;1,400&family=DM+Sans:wght@300;400;500&display=swap');

/* ── Tokens ── */
.home {
  --bg: #0a0b0f;
  --surface: #13151c;
  --surface2: #1c1f2b;
  --accent: #f5c842;
  --accent2: #e07b39;
  --text: #edeef2;
  --muted: #8a8fa8;
  --font-display: 'Playfair Display', Georgia, serif;
  --font-body: 'DM Sans', 'Segoe UI', sans-serif;
  --radius: 16px;
  --shadow: 0 8px 40px rgba(0,0,0,0.45);
}

.home {
  background: var(--bg);
  color: var(--text);
  font-family: var(--font-body);
  min-height: 100vh;
}

/* ── Navbar ── */
.navbar {
  position: sticky;
  top: 0;
  z-index: 100;
  background: rgba(10, 11, 15, 0.85);
  backdrop-filter: blur(14px);
  border-bottom: 1px solid rgba(255,255,255,0.06);
}
.nav-inner {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 24px;
  height: 64px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.brand {
  font-family: var(--font-display);
  font-size: 1.5rem;
  font-weight: 700;
  color: var(--text);
  text-decoration: none;
  letter-spacing: -0.5px;
}
.brand span { color: var(--accent); }

.nav-links {
  list-style: none;
  display: flex;
  gap: 32px;
  margin: 0; padding: 0;
}
.nav-links a {
  color: var(--muted);
  text-decoration: none;
  font-size: 0.9rem;
  font-weight: 500;
  letter-spacing: 0.3px;
  transition: color 0.2s;
}
.nav-links a:hover { color: var(--accent); }

/* Hamburger */
.hamburger {
  display: none;
  flex-direction: column;
  gap: 5px;
  background: none;
  border: none;
  cursor: pointer;
  padding: 4px;
}
.hamburger span {
  display: block;
  width: 22px;
  height: 2px;
  background: var(--text);
  border-radius: 2px;
  transition: transform 0.25s, opacity 0.25s;
}

@media (max-width: 640px) {
  .hamburger { display: flex; }
  .nav-links {
    position: absolute;
    top: 64px; left: 0; right: 0;
    flex-direction: column;
    background: var(--surface);
    padding: 16px 24px;
    gap: 16px;
    display: none;
  }
  .nav-links.active { display: flex; }
}

/* ── Hero ── */
.hero {
  position: relative;
  min-height: 90vh;
  display: flex;
  align-items: center;
  overflow: hidden;
}
.hero-bg {
  position: absolute;
  inset: 0;
  background:
    radial-gradient(ellipse 70% 60% at 60% 40%, rgba(245,200,66,0.10) 0%, transparent 65%),
    radial-gradient(ellipse 50% 50% at 20% 80%, rgba(224,123,57,0.08) 0%, transparent 60%);
}
.hero-content {
  position: relative;
  max-width: 1200px;
  margin: 0 auto;
  padding: 80px 24px;
  z-index: 2;
}
.hero-eyebrow {
  font-size: 0.75rem;
  letter-spacing: 3px;
  text-transform: uppercase;
  color: var(--accent);
  margin-bottom: 16px;
  font-weight: 500;
}
.hero-title {
  font-family: var(--font-display);
  font-size: clamp(2.8rem, 7vw, 5.5rem);
  font-weight: 700;
  line-height: 1.08;
  margin: 0 0 24px;
  color: var(--text);
}
.hero-title span { color: var(--accent); }
.hero-sub {
  font-size: 1.15rem;
  color: var(--muted);
  line-height: 1.7;
  max-width: 480px;
  margin-bottom: 40px;
}
.hero-actions {
  display: flex;
  gap: 16px;
  flex-wrap: wrap;
}
.btn-primary {
  background: var(--accent);
  color: #0a0b0f;
  padding: 14px 32px;
  border-radius: 8px;
  font-weight: 600;
  font-size: 0.95rem;
  text-decoration: none;
  letter-spacing: 0.3px;
  transition: background 0.2s, transform 0.15s;
}
.btn-primary:hover {
  background: #ffd84d;
  transform: translateY(-2px);
}
.btn-ghost {
  border: 1px solid rgba(255,255,255,0.18);
  color: var(--text);
  padding: 14px 32px;
  border-radius: 8px;
  font-weight: 500;
  font-size: 0.95rem;
  text-decoration: none;
  transition: border-color 0.2s, transform 0.15s;
}
.btn-ghost:hover {
  border-color: var(--accent);
  color: var(--accent);
  transform: translateY(-2px);
}
.hero-badge {
  position: absolute;
  right: 8%;
  top: 50%;
  transform: translateY(-50%);
  width: 140px;
  height: 140px;
  opacity: 0.35;
  animation: spin 18s linear infinite;
  z-index: 1;
}
@keyframes spin { to { transform: translateY(-50%) rotate(360deg); } }

/* ── Features ── */
.features {
  max-width: 1200px;
  margin: 0 auto;
  padding: 80px 24px 100px;
}
.features-header {
  margin-bottom: 56px;
}
.section-tag {
  font-size: 0.72rem;
  letter-spacing: 3px;
  text-transform: uppercase;
  color: var(--accent2);
  font-weight: 500;
}
.features-header h2 {
  font-family: var(--font-display);
  font-size: clamp(2rem, 4vw, 3rem);
  font-weight: 700;
  margin: 12px 0 0;
  line-height: 1.2;
  color: var(--text);
}
.features-header h2 em {
  font-style: italic;
  color: var(--accent);
}

.cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 24px;
}
.card {
  position: relative;
  background: var(--surface);
  border: 1px solid rgba(255,255,255,0.07);
  border-radius: var(--radius);
  overflow: hidden;
  transition: transform 0.3s, box-shadow 0.3s;
  animation: fadeUp 0.5s ease both;
  animation-delay: var(--delay);
}
@keyframes fadeUp {
  from { opacity: 0; transform: translateY(28px); }
  to   { opacity: 1; transform: translateY(0); }
}
.card:hover {
  transform: translateY(-6px);
  box-shadow: 0 20px 50px rgba(0,0,0,0.5), 0 0 0 1px rgba(245,200,66,0.12);
}
.card-icon {
  position: absolute;
  top: 16px; left: 16px;
  font-size: 1.5rem;
  z-index: 3;
  background: rgba(0,0,0,0.45);
  width: 42px; height: 42px;
  display: flex; align-items: center; justify-content: center;
  border-radius: 10px;
  backdrop-filter: blur(6px);
}
.card-img-wrap {
  height: 200px;
  overflow: hidden;
}
.card-img-wrap img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.4s ease;
  display: block;
}
.card:hover .card-img-wrap img {
  transform: scale(1.06);
}
.card-body {
  padding: 20px 20px 24px;
}
.card-body h3 {
  font-family: var(--font-display);
  font-size: 1.2rem;
  font-weight: 700;
  margin: 0 0 10px;
  color: var(--text);
}
.card-body p {
  font-size: 0.9rem;
  color: var(--muted);
  line-height: 1.65;
  margin: 0;
}
.card-number {
  position: absolute;
  bottom: 16px; right: 18px;
  font-family: var(--font-display);
  font-size: 2.5rem;
  font-weight: 700;
  color: rgba(255,255,255,0.04);
  line-height: 1;
  pointer-events: none;
}

/* ── Footer ── */
.site-footer {
  background: var(--surface);
  border-top: 1px solid rgba(255,255,255,0.07);
}
.footer-inner {
  max-width: 1200px;
  margin: 0 auto;
  padding: 48px 24px 32px;
  display: flex;
  gap: 48px;
  flex-wrap: wrap;
}
.f-logo {
  font-family: var(--font-display);
  font-size: 1.4rem;
  font-weight: 700;
  margin: 0 0 10px;
  color: var(--text);
}
.f-logo span { color: var(--accent); }
.f-tagline {
  color: var(--muted);
  font-size: 0.88rem;
  max-width: 260px;
  line-height: 1.6;
  margin: 0;
}
.footer-contact .f-heading {
  font-weight: 600;
  font-size: 0.82rem;
  letter-spacing: 1.5px;
  text-transform: uppercase;
  color: var(--accent2);
  margin: 0 0 12px;
}
.footer-contact p {
  color: var(--muted);
  font-size: 0.88rem;
  margin: 0 0 6px;
}
.footer-bottom {
  max-width: 1200px;
  margin: 0 auto;
  padding: 18px 24px;
  border-top: 1px solid rgba(255,255,255,0.06);
  text-align: center;
  font-size: 0.8rem;
  color: var(--muted);
}

</style>
