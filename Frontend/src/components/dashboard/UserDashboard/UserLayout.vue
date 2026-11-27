<template>
  <div class="user-layout">
    <header class="user-nav">
      <router-link class="brand" to="/userdashboard" aria-label="ParkEase dashboard">
        <span class="brand-mark">P</span>
        <span>Park<span class="brand-accent">Ease</span></span>
      </router-link>

      <nav class="nav-links" aria-label="User navigation">
        <router-link to="/userdashboard" exact-active-class="active">My parking</router-link>
        <router-link to="/booking" active-class="active">Find a spot</router-link>
        <router-link to="/releasedrecord" active-class="active">History</router-link>
      </nav>

      <button class="sign-out" type="button" @click="logout">Sign out</button>
    </header>

    <main class="user-content">
      <router-view />
    </main>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'

const router = useRouter()

function logout() {
  localStorage.removeItem('access_token')
  localStorage.removeItem('refresh_token')
  localStorage.removeItem('user')
  router.replace('/login')
}
</script>

<style scoped>
.user-layout {
  min-height: 100vh;
  background: #f4f6f8;
  color: #17212b;
  font-family: 'Outfit', 'Segoe UI', sans-serif;
}

.user-nav {
  position: sticky;
  top: 0;
  z-index: 20;
  display: flex;
  min-height: 72px;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
  padding: 0 clamp(20px, 5vw, 72px);
  border-bottom: 1px solid #e6eaee;
  background: rgba(255, 255, 255, .94);
  backdrop-filter: blur(14px);
}

.brand {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  color: #18232d;
  font-size: 1.1rem;
  font-weight: 700;
  text-decoration: none;
}

.brand-mark {
  display: grid;
  width: 34px;
  height: 34px;
  place-items: center;
  border-radius: 10px;
  background: #c8873a;
  color: #fff;
}

.brand-accent { color: #c8873a; }

.nav-links {
  display: flex;
  align-items: center;
  gap: 8px;
}

.nav-links a {
  padding: 9px 13px;
  border-radius: 9px;
  color: #687581;
  font-size: .9rem;
  font-weight: 500;
  text-decoration: none;
  transition: background .2s, color .2s;
}

.nav-links a:hover,
.nav-links a.active {
  background: #f8f1e8;
  color: #9c6021;
}

.sign-out {
  padding: 9px 14px;
  border: 1px solid #e1e6ea;
  border-radius: 9px;
  background: #fff;
  color: #44515d;
  font: inherit;
  cursor: pointer;
}

.sign-out:hover {
  border-color: #d7b58d;
  color: #8c5722;
}

.user-content {
  width: min(1120px, 100%);
  margin: 0 auto;
  padding: 36px 24px 64px;
}

@media (max-width: 640px) {
  .user-nav { flex-wrap: wrap; gap: 10px; padding: 12px 16px; }
  .nav-links { order: 3; width: 100%; justify-content: space-between; }
  .nav-links a { padding: 8px; font-size: .82rem; }
  .user-content { padding: 24px 16px 48px; }
}
</style>
