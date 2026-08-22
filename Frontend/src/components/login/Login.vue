<template>
  <div class="login-page">

    <!-- Left decorative panel -->
    <div class="left-panel">
      <div class="left-inner">
        <a href="/" class="back-link">← Back to Home</a>
        <div class="brand">Park<span>Ease</span></div>

        <div class="welcome-block">
          <h2 class="panel-title">Welcome<br /><em>back.</em></h2>
          <p class="panel-sub">Sign in to manage your parking, track your history, and access real-time availability.</p>
        </div>

        <div class="stats-row">
          <div class="stat" v-for="s in stats" :key="s.label">
            <span class="stat-val">{{ s.val }}</span>
            <span class="stat-label">{{ s.label }}</span>
          </div>
        </div>

        <div class="panel-badge">
          <svg viewBox="0 0 120 120" fill="none" xmlns="http://www.w3.org/2000/svg">
            <circle cx="60" cy="60" r="58" stroke="var(--accent)" stroke-width="1" stroke-dasharray="5 4"/>
            <text x="60" y="55" text-anchor="middle" fill="var(--accent)" font-size="10" letter-spacing="3" font-family="serif">PARK</text>
            <text x="60" y="72" text-anchor="middle" fill="var(--accent)" font-size="10" letter-spacing="3" font-family="serif">EASE</text>
          </svg>
        </div>
      </div>
    </div>

    <!-- Right: login form -->
    <div class="right-panel">
      <div class="form-wrap">

        <div class="form-header">
          <h1 class="form-title">Sign In</h1>
          <p class="form-sub">Enter your credentials to continue.</p>
        </div>

        <!-- Success -->
        <div v-if="successMsg" class="alert alert-success">{{ successMsg }}</div>
        <!-- Error -->
        <div v-if="globalError" class="alert alert-error">{{ globalError }}</div>

        <div class="fields">

          <!-- Email -->
          <div class="field">
            <label>Email Address</label>
            <input
              v-model="form.email"
              type="email"
              placeholder="john@example.com"
              :class="{ invalid: errors.email }"
              @keyup.enter="submitForm"
            />
            <span class="err" v-if="errors.email">{{ errors.email }}</span>
          </div>

          <!-- Password -->
          <div class="field">
            <div class="label-row">
              <label>Password</label>
              <a href="/forgot-password" class="forgot">Forgot password?</a>
            </div>
            <div class="input-wrap">
              <input
                v-model="form.password"
                :type="showPwd ? 'text' : 'password'"
                placeholder="Your password"
                :class="{ invalid: errors.password }"
                @keyup.enter="submitForm"
              />
              <button type="button" class="toggle-pwd" @click="showPwd = !showPwd">
                {{ showPwd ? '🙈' : '👁️' }}
              </button>
            </div>
            <span class="err" v-if="errors.password">{{ errors.password }}</span>
          </div>

          <!-- GPS location (optional, only sent if previously granted) -->
          <div class="field location-row">
            <label class="checkbox-label">
              <input type="checkbox" v-model="form.sendLocation" @change="handleLocationToggle" />
              <span>Update my location on sign-in</span>
            </label>
            <span class="location-hint" v-if="locationStatus">{{ locationStatus }}</span>
          </div>

        </div>

        <button class="submit-btn" @click="submitForm" :disabled="loading">
          <span v-if="!loading">Sign In →</span>
          <span v-else class="spinner"></span>
        </button>

        <p class="register-link">Don't have an account? <router-link to="/register">Create one</router-link></p>

      </div>
    </div>

  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'

const API_URL = 'http://localhost:5000/auth/userlogin'

const showPwd    = ref(false)
const loading    = ref(false)
const successMsg = ref('')
const globalError = ref('')
const locationStatus = ref('')

const form = reactive({
  email: '',
  password: '',
  sendLocation: false,
  latitude: null,
  longitude: null,
})

const errors = reactive({})

function clearErrors() {
  Object.keys(errors).forEach(k => delete errors[k])
  globalError.value = ''
  successMsg.value = ''
}

function handleLocationToggle() {
  if (!form.sendLocation) {
    form.latitude = null
    form.longitude = null
    locationStatus.value = ''
    return
  }
  if (!navigator.geolocation) {
    locationStatus.value = 'Geolocation not supported by your browser.'
    form.sendLocation = false
    return
  }
  locationStatus.value = 'Detecting location…'
  navigator.geolocation.getCurrentPosition(
    (pos) => {
      form.latitude  = pos.coords.latitude
      form.longitude = pos.coords.longitude
      locationStatus.value = `📍 ${pos.coords.latitude.toFixed(4)}, ${pos.coords.longitude.toFixed(4)}`
    },
    () => {
      locationStatus.value = 'Location access denied.'
      form.sendLocation = false
    }
  )
}

async function submitForm() {
  clearErrors()

  // Basic client-side validation
  if (!form.email.trim()) { errors.email = 'Email is required.'; return }
  if (!form.password.trim()) { errors.password = 'Password is required.'; return }

  loading.value = true

  try {
    const payload = {
      email:    form.email.trim(),
      password: form.password.trim(),
    }
    // Only include lat/lng if user opted in and GPS resolved
    if (form.sendLocation && form.latitude && form.longitude) {
      payload.latitude  = form.latitude
      payload.longitude = form.longitude
    }

    const res  = await fetch(API_URL, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    })
    const data = await res.json()

    if (res.status === 200) {
      // Persist tokens in localStorage for subsequent API calls
      localStorage.setItem('access_token',  data.access_token)
      localStorage.setItem('refresh_token', data.refresh_token)
      localStorage.setItem('user', JSON.stringify(data.user))

      successMsg.value = `Welcome back, ${data.user.name}! Redirecting…`

      // Redirect based on role
      setTimeout(() => {
        if (data.user.role === 'PARKING_MERCHANT') {
          window.location.href = '/merchant/dashboard'
        } else {
          window.location.href = '/userdashboard'
        }
      }, 1500)
      return
    }

    if (res.status === 401) {
      globalError.value = data.message  // "Invalid email or password"
      return
    }

    if (res.status === 400) {
      globalError.value = data.message
      return
    }

    globalError.value = data.message || 'Something went wrong. Please try again.'

  } catch (e) {
    globalError.value = 'Network error. Please check your connection.'
  } finally {
    loading.value = false
  }
}

const stats = [
  { val: '50K+', label: 'Registered Users' },
  { val: '1.2K', label: 'Parking Locations' },
  { val: '99%',  label: 'Uptime' },
]
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,600;1,400&family=Syne:wght@300;400;500;600&display=swap');

:root {
  --bg: #f7f4ef;
  --surface: #ffffff;
  --dark: #111118;
  --accent: #c8873a;
  --accent2: #2a5c8f;
  --muted: #7a7a85;
  --border: #ddd9d0;
  --err: #c0392b;
  --ok: #1a7a4a;
  --font-display: 'Cormorant Garamond', Georgia, serif;
  --font-body: 'Syne', 'Segoe UI', sans-serif;
  --radius: 12px;
}

* { box-sizing: border-box; margin: 0; padding: 0; }

.login-page {
  min-height: 100vh;
  display: grid;
  grid-template-columns: 400px 1fr;
  font-family: var(--font-body);
  background: var(--bg);
}

/* ── Left Panel ── */
.left-panel {
  background: var(--dark);
  position: sticky;
  top: 0;
  height: 100vh;
  overflow: hidden;
}
.left-inner {
  padding: 40px 36px;
  display: flex;
  flex-direction: column;
  height: 100%;
  position: relative;
}
.back-link {
  color: rgba(255,255,255,0.35);
  text-decoration: none;
  font-size: 0.78rem;
  letter-spacing: 1px;
  transition: color 0.2s;
  margin-bottom: 40px;
  display: inline-block;
}
.back-link:hover { color: var(--accent); }

.brand {
  font-family: var(--font-display);
  font-size: 2rem;
  font-weight: 600;
  color: #fff;
  margin-bottom: 48px;
}
.brand span { color: var(--accent); }

.welcome-block { margin-bottom: 48px; }
.panel-title {
  font-family: var(--font-display);
  font-size: 3rem;
  font-weight: 600;
  line-height: 1.1;
  color: #fff;
  margin-bottom: 16px;
}
.panel-title em { font-style: italic; color: var(--accent); }
.panel-sub {
  font-size: 0.88rem;
  color: rgba(255,255,255,0.45);
  line-height: 1.7;
  max-width: 280px;
}

.stats-row {
  display: flex;
  gap: 24px;
  flex-wrap: wrap;
}
.stat {
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.stat-val {
  font-family: var(--font-display);
  font-size: 1.6rem;
  font-weight: 600;
  color: var(--accent);
  line-height: 1;
}
.stat-label {
  font-size: 0.72rem;
  letter-spacing: 1px;
  text-transform: uppercase;
  color: rgba(255,255,255,0.35);
}

.panel-badge {
  position: absolute;
  bottom: 36px; right: 30px;
  width: 90px; height: 90px;
  opacity: 0.18;
  animation: spin 22s linear infinite;
}
@keyframes spin { to { transform: rotate(360deg); } }

/* ── Right Panel ── */
.right-panel {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 60px 48px;
  background: var(--bg);
}
.form-wrap {
  width: 100%;
  max-width: 440px;
}
.form-header { margin-bottom: 36px; }
.form-title {
  font-family: var(--font-display);
  font-size: 2.8rem;
  font-weight: 600;
  color: var(--dark);
  margin-bottom: 6px;
}
.form-sub {
  color: var(--muted);
  font-size: 0.9rem;
}

/* Alerts */
.alert {
  padding: 14px 18px;
  border-radius: var(--radius);
  font-size: 0.88rem;
  margin-bottom: 24px;
  line-height: 1.5;
}
.alert-success { background: #e6f4ed; color: var(--ok);  border: 1px solid #b6ddc8; }
.alert-error   { background: #fdecea; color: var(--err); border: 1px solid #f5c6c2; }

/* Fields */
.fields {
  display: flex;
  flex-direction: column;
  gap: 22px;
  margin-bottom: 28px;
}
.field { display: flex; flex-direction: column; gap: 6px; }

label {
  font-size: 0.75rem;
  font-weight: 600;
  letter-spacing: 1px;
  text-transform: uppercase;
  color: var(--muted);
}
.label-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.forgot {
  font-size: 0.75rem;
  color: var(--accent);
  text-decoration: none;
  letter-spacing: 0;
  text-transform: none;
  font-weight: 500;
}
.forgot:hover { text-decoration: underline; }

input[type="email"],
input[type="text"],
input[type="password"] {
  width: 100%;
  padding: 13px 16px;
  border: 1.5px solid var(--border);
  border-radius: 8px;
  font-family: var(--font-body);
  font-size: 0.93rem;
  color: var(--dark);
  background: var(--surface);
  outline: none;
  transition: border-color 0.2s, box-shadow 0.2s;
}
input:focus {
  border-color: var(--accent);
  box-shadow: 0 0 0 3px rgba(200,135,58,0.12);
}
input.invalid {
  border-color: var(--err);
  box-shadow: 0 0 0 3px rgba(192,57,43,0.08);
}

.input-wrap { position: relative; }
.input-wrap input { padding-right: 46px; }
.toggle-pwd {
  position: absolute;
  right: 13px; top: 50%;
  transform: translateY(-50%);
  background: none; border: none;
  cursor: pointer; font-size: 1rem; line-height: 1;
}

.err {
  font-size: 0.78rem;
  color: var(--err);
}

/* Location */
.location-row { gap: 8px; }
.checkbox-label {
  display: flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
  font-size: 0.88rem;
  color: var(--dark);
  text-transform: none;
  letter-spacing: 0;
  font-weight: 400;
}
.checkbox-label input[type="checkbox"] {
  width: 16px; height: 16px;
  accent-color: var(--accent);
  cursor: pointer;
}
.location-hint {
  font-size: 0.78rem;
  color: var(--accent2);
}

/* Submit */
.submit-btn {
  width: 100%;
  padding: 16px;
  background: var(--dark);
  color: #fff;
  border: none;
  border-radius: var(--radius);
  font-family: var(--font-body);
  font-size: 1rem;
  font-weight: 600;
  letter-spacing: 0.5px;
  cursor: pointer;
  transition: background 0.2s, transform 0.15s;
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 54px;
}
.submit-btn:hover:not(:disabled) {
  background: var(--accent);
  transform: translateY(-2px);
}
.submit-btn:disabled { opacity: 0.6; cursor: not-allowed; }

.spinner {
  width: 20px; height: 20px;
  border: 2px solid rgba(255,255,255,0.3);
  border-top-color: #fff;
  border-radius: 50%;
  animation: spin 0.7s linear infinite;
  display: inline-block;
}

.register-link {
  text-align: center;
  margin-top: 20px;
  font-size: 0.88rem;
  color: var(--muted);
}
.register-link a {
  color: var(--accent);
  text-decoration: none;
  font-weight: 600;
}
.register-link a:hover { text-decoration: underline; }

/* ── Responsive ── */
@media (max-width: 860px) {
  .login-page { grid-template-columns: 1fr; }
  .left-panel {
    position: static;
    height: auto;
    min-height: unset;
  }
  .left-inner { padding: 32px 24px; }
  .panel-badge { display: none; }
  .right-panel {
    padding: 40px 24px;
    align-items: flex-start;
  }
}
</style>