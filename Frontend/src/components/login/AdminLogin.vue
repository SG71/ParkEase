<template>
  <div class="admin-login">

    <div class="bg-grid"></div>

    <div class="card">
      <div class="card-header">
        <div class="shield-icon">
          <svg viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M20 3L5 9v10c0 9.4 6.4 18.2 15 20.4C29.6 37.2 36 28.4 36 19V9L20 3z" fill="rgba(99,179,237,0.12)" stroke="var(--accent)" stroke-width="1.5"/>
            <path d="M14 20l4 4 8-8" stroke="var(--accent)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </div>
        <h1 class="card-title">Admin Portal</h1>
        <p class="card-sub">Restricted access. Authorised personnel only.</p>
      </div>

      <!-- Alerts -->
      <div v-if="successMsg" class="alert alert-success">{{ successMsg }}</div>
      <div v-if="globalError" class="alert alert-error">{{ globalError }}</div>

      <div class="fields">

        <!-- Username -->
        <div class="field">
          <label>Username</label>
          <div class="input-wrap">
            <span class="input-icon">
              <svg viewBox="0 0 20 20" fill="currentColor"><path d="M10 10a4 4 0 100-8 4 4 0 000 8zm-7 8a7 7 0 1114 0H3z"/></svg>
            </span>
            <input
              v-model="form.username"
              type="text"
              placeholder="admin_username"
              :class="{ invalid: errors.username }"
              @keyup.enter="submitForm"
              autocomplete="username"
            />
          </div>
          <span class="err" v-if="errors.username">{{ errors.username }}</span>
        </div>

        <!-- Password -->
        <div class="field">
          <label>Password</label>
          <div class="input-wrap">
            <span class="input-icon">
              <svg viewBox="0 0 20 20" fill="currentColor"><path fill-rule="evenodd" d="M10 1a4.5 4.5 0 00-4.5 4.5V9H5a2 2 0 00-2 2v6a2 2 0 002 2h10a2 2 0 002-2v-6a2 2 0 00-2-2h-.5V5.5A4.5 4.5 0 0010 1zm3 8V5.5a3 3 0 10-6 0V9h6z" clip-rule="evenodd"/></svg>
            </span>
            <input
              v-model="form.password"
              :type="showPwd ? 'text' : 'password'"
              placeholder="••••••••••"
              :class="{ invalid: errors.password }"
              @keyup.enter="submitForm"
              autocomplete="current-password"
            />
            <button type="button" class="toggle-pwd" @click="showPwd = !showPwd" tabindex="-1">
              {{ showPwd ? '🙈' : '👁️' }}
            </button>
          </div>
          <span class="err" v-if="errors.password">{{ errors.password }}</span>
        </div>

      </div>

      <button class="submit-btn" @click="submitForm" :disabled="loading">
        <span v-if="!loading">
          <svg viewBox="0 0 20 20" fill="currentColor" width="16" height="16"><path fill-rule="evenodd" d="M3 3a1 1 0 011 1v12a1 1 0 11-2 0V4a1 1 0 011-1zm7.707 3.293a1 1 0 010 1.414L9.414 9H17a1 1 0 110 2H9.414l1.293 1.293a1 1 0 01-1.414 1.414l-3-3a1 1 0 010-1.414l3-3a1 1 0 011.414 0z" clip-rule="evenodd"/></svg>
          Access Dashboard
        </span>
        <span v-else class="spinner"></span>
      </button>

      <div class="card-footer">
        <a href="/" class="back-link">← Back to ParkEase</a>
      </div>
    </div>

  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { API_BASE_URL } from '@/services/api'

const router = useRouter()

const API_URL = `${API_BASE_URL}/auth/adminlogin`

const showPwd     = ref(false)
const loading     = ref(false)
const successMsg  = ref('')
const globalError = ref('')

const form = reactive({
  username: '',
  password: '',
})

const errors = reactive({})

function clearErrors() {
  Object.keys(errors).forEach(k => delete errors[k])
  globalError.value = ''
  successMsg.value  = ''
}

async function submitForm() {
  clearErrors()

  if (!form.username.trim()) { errors.username = 'Username is required.'; return }
  if (!form.password.trim()) { errors.password = 'Password is required.'; return }

  loading.value = true

  try {
    const res  = await fetch(API_URL, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        username: form.username.trim(),
        password: form.password.trim(),
      }),
    })
    const data = await res.json()

    if (res.status === 200) {
      localStorage.setItem('access_token',  data.access_token)
      localStorage.setItem('refresh_token', data.refresh_token)
      localStorage.setItem('user', JSON.stringify(data.user))

      successMsg.value = 'Authentication successful. Redirecting…'
      setTimeout(() => {router.push('/admindashboard') }, 1500)
      return
    }

    if (res.status === 401) { globalError.value = data.message; return }
    if (res.status === 400) { globalError.value = data.message; return }

    globalError.value = data.message || 'Something went wrong.'

  } catch {
    globalError.value = 'Network error. Please check your connection.'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@300;400;500&family=Outfit:wght@300;400;500;600&display=swap');

.admin-login {
  --bg: #080c14;
  --surface: #0d1320;
  --surface2: #131b2e;
  --accent: #63b3ed;
  --accent-glow: rgba(99,179,237,0.18);
  --border: rgba(99,179,237,0.15);
  --border2: rgba(255,255,255,0.06);
  --text: #e2e8f0;
  --muted: #64748b;
  --err: #fc8181;
  --ok: #68d391;
  --font-mono: 'JetBrains Mono', 'Courier New', monospace;
  --font-body: 'Outfit', 'Segoe UI', sans-serif;
  --radius: 14px;
}

* { box-sizing: border-box; margin: 0; padding: 0; }

.admin-login {
  min-height: 100vh;
  background: var(--bg);
  display: flex;
  align-items: center;
  justify-content: center;
  font-family: var(--font-body);
  position: relative;
  overflow: hidden;
  padding: 24px;
}

/* Subtle grid background */
.bg-grid {
  position: absolute;
  inset: 0;
  background-image:
    linear-gradient(rgba(99,179,237,0.04) 1px, transparent 1px),
    linear-gradient(90deg, rgba(99,179,237,0.04) 1px, transparent 1px);
  background-size: 40px 40px;
  pointer-events: none;
}
.bg-grid::after {
  content: '';
  position: absolute;
  inset: 0;
  background: radial-gradient(ellipse 70% 70% at 50% 50%, transparent 30%, var(--bg) 100%);
}

/* Card */
.card {
  position: relative;
  z-index: 2;
  width: 100%;
  max-width: 420px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 44px 40px 36px;
  box-shadow:
    0 0 0 1px var(--border2),
    0 24px 60px rgba(0,0,0,0.6),
    0 0 80px var(--accent-glow);
  animation: fadeUp 0.4s ease both;
}
@keyframes fadeUp {
  from { opacity: 0; transform: translateY(20px); }
  to   { opacity: 1; transform: translateY(0); }
}

/* Header */
.card-header {
  text-align: center;
  margin-bottom: 32px;
}
.shield-icon {
  width: 56px; height: 56px;
  margin: 0 auto 16px;
}
.shield-icon svg { width: 100%; height: 100%; }

.card-title {
  font-size: 1.7rem;
  font-weight: 600;
  color: var(--text);
  letter-spacing: -0.3px;
  margin-bottom: 6px;
}
.card-sub {
  font-size: 0.8rem;
  color: var(--muted);
  letter-spacing: 0.5px;
  font-family: var(--font-mono);
}

/* Alerts */
.alert {
  padding: 12px 16px;
  border-radius: 8px;
  font-size: 0.83rem;
  margin-bottom: 20px;
  line-height: 1.5;
  font-family: var(--font-mono);
}
.alert-success { background: rgba(104,211,145,0.1); color: var(--ok);  border: 1px solid rgba(104,211,145,0.25); }
.alert-error   { background: rgba(252,129,129,0.1); color: var(--err); border: 1px solid rgba(252,129,129,0.25); }

/* Fields */
.fields {
  display: flex;
  flex-direction: column;
  gap: 18px;
  margin-bottom: 24px;
}
.field { display: flex; flex-direction: column; gap: 7px; }

label {
  font-size: 0.7rem;
  font-weight: 500;
  letter-spacing: 2px;
  text-transform: uppercase;
  color: var(--accent);
  font-family: var(--font-mono);
}

.input-wrap {
  position: relative;
  display: flex;
  align-items: center;
}
.input-icon {
  position: absolute;
  left: 14px;
  width: 16px; height: 16px;
  color: var(--muted);
  display: flex; align-items: center;
  pointer-events: none;
}
.input-icon svg { width: 100%; height: 100%; }

input[type="text"],
input[type="password"] {
  width: 100%;
  padding: 12px 16px 12px 42px;
  background: var(--surface2);
  border: 1px solid var(--border);
  border-radius: 8px;
  font-family: var(--font-mono);
  font-size: 0.88rem;
  color: var(--text);
  outline: none;
  transition: border-color 0.2s, box-shadow 0.2s;
  letter-spacing: 0.5px;
}
input::placeholder { color: var(--muted); }
input:focus {
  border-color: var(--accent);
  box-shadow: 0 0 0 3px var(--accent-glow);
}
input.invalid {
  border-color: var(--err);
  box-shadow: 0 0 0 3px rgba(252,129,129,0.12);
}

.toggle-pwd {
  position: absolute;
  right: 12px;
  background: none; border: none;
  cursor: pointer; font-size: 0.95rem; line-height: 1;
  color: var(--muted);
  padding: 4px;
}

.err {
  font-size: 0.75rem;
  color: var(--err);
  font-family: var(--font-mono);
}

/* Submit */
.submit-btn {
  width: 100%;
  padding: 14px;
  background: var(--accent);
  color: var(--bg);
  border: none;
  border-radius: 8px;
  font-family: var(--font-body);
  font-size: 0.95rem;
  font-weight: 600;
  letter-spacing: 0.3px;
  cursor: pointer;
  transition: opacity 0.2s, transform 0.15s, box-shadow 0.2s;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  min-height: 50px;
  box-shadow: 0 4px 20px rgba(99,179,237,0.3);
}
.submit-btn:hover:not(:disabled) {
  opacity: 0.92;
  transform: translateY(-1px);
  box-shadow: 0 6px 28px rgba(99,179,237,0.4);
}
.submit-btn:disabled { opacity: 0.5; cursor: not-allowed; }

.spinner {
  width: 18px; height: 18px;
  border: 2px solid rgba(8,12,20,0.3);
  border-top-color: var(--bg);
  border-radius: 50%;
  animation: spin 0.7s linear infinite;
  display: inline-block;
}
@keyframes spin { to { transform: rotate(360deg); } }

/* Footer */
.card-footer {
  text-align: center;
  margin-top: 20px;
}
.back-link {
  font-size: 0.78rem;
  color: var(--muted);
  text-decoration: none;
  font-family: var(--font-mono);
  transition: color 0.2s;
}
.back-link:hover { color: var(--accent); }

@media (max-width: 480px) {
  .card { padding: 32px 24px 28px; }
}
</style>