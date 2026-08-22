<template>
  <div class="user-dashboard">

    <nav class="navbar">
      <div class="nav-left">
        <h2 class="nav-logo">Dashboard</h2>

        <div class="nav-links">
          <button class="nav-link" @click="$emit('go-home')">
            Home
          </button>

          <button class="nav-link" @click="$emit('go-book')">
            Booking Page
          </button>

          <button class="nav-link" @click="$emit('go-records')">
            Released Records
          </button>
        </div>
      </div>

      <button class="logout-btn" @click="logout">
        Logout
      </button>
    </nav>

    <div class="dash-header">
      <div>
        <p class="dash-sub">Your active parking bookings</p>
      </div>

      <button
        class="btn-icon"
        @click="fetchDashboard"
        :disabled="loading"
        title="Refresh"
      >
        <svg viewBox="0 0 20 20" fill="currentColor" width="16" height="16">
          <path
            fill-rule="evenodd"
            d="M4 2a1 1 0 011 1v2.101a7.002 7.002 0 0111.601 2.566 1 1 0 11-1.885.666A5.002 5.002 0 005.999 7H9a1 1 0 010 2H4a1 1 0 01-1-1V3a1 1 0 011-1zm.008 9.057a1 1 0 011.276.61A5.002 5.002 0 0014.001 13H11a1 1 0 110-2h5a1 1 0 011 1v5a1 1 0 11-2 0v-2.101a7.002 7.002 0 01-11.601-2.566 1 1 0 01.61-1.276z"
            clip-rule="evenodd"
          />
        </svg>
      </button>
    </div>

    <div v-if="error" class="alert-error">
      <svg viewBox="0 0 20 20" fill="currentColor" width="16" height="16">
        <path
          fill-rule="evenodd"
          d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z"
          clip-rule="evenodd"
        />
      </svg>
      {{ error }}
    </div>

    <div v-if="loading" class="booking-grid">
      <div class="booking-skel" v-for="i in 2" :key="i">
        <div class="skel title"></div>
        <div class="skel line"></div>
        <div class="skel line short"></div>

        <div class="skel-tags">
          <div class="skel tag" v-for="j in 3" :key="j"></div>
        </div>
      </div>
    </div>

    <div v-else-if="bookings.length" class="booking-grid">
      <div class="booking-card" v-for="b in bookings" :key="b.id">

        <div class="card-top">
          <div class="booking-id">#{{ b.id }}</div>
          <span class="status-badge active">Active</span>
        </div>

        <div class="lot-name">
          {{
            b.spot?.floor?.parking_lot?.location_name ??
            b.spot?.floor?.parking_lot?.name ??
            '—'
          }}
        </div>

        <div class="lot-address">
          {{ b.spot?.floor?.parking_lot?.full_address ?? '—' }}
        </div>

        <div class="info-grid">

          <div class="info-item">
            <span class="info-label">Spot</span>
            <span class="info-val mono">
              {{ b.spot?.full_spot_id ?? b.spot?.spot_number ?? '—' }}
            </span>
          </div>

          <div class="info-item">
            <span class="info-label">Floor</span>
            <span class="info-val mono">
              {{ b.spot?.floor?.floor_number ?? '—' }}
            </span>
          </div>

          <div class="info-item">
            <span class="info-label">Cost/Unit</span>
            <span class="info-val mono accent">
              {{ b.cost_per_unit }} {{ b.currency }}
            </span>
          </div>

          <div class="info-item">
            <span class="info-label">Parked at</span>
            <span class="info-val mono">
              {{ formatDate(b.parking_timestamp) }}
            </span>
          </div>

          <div class="info-item">
            <span class="info-label">Leaving at</span>
            <span class="info-val mono">
              {{ formatDate(b.leaving_timestamp) }}
            </span>
          </div>

          <div class="info-item">
            <span class="info-label">Exchange Rate</span>
            <span class="info-val mono">
              {{ b.exchange_rate ?? '1.0' }}
            </span>
          </div>
        </div>

        <div class="countdown" v-if="b.leaving_timestamp">
          <svg viewBox="0 0 16 16" fill="currentColor" width="12" height="12">
            <path
              fill-rule="evenodd"
              d="M8 1a7 7 0 100 14A7 7 0 008 1zm.75 4.25a.75.75 0 00-1.5 0v3.5a.75.75 0 001.5 0v-3.5zM8 11.5a.75.75 0 100-1.5.75.75 0 000 1.5z"
              clip-rule="evenodd"
            />
          </svg>

          {{ timeRemaining(b.leaving_timestamp) }}
        </div>

        <!-- Actions -->
        <div class="card-actions">
          <button class="btn-extend" @click="openExtend(b)">
            Extend
          </button>

          <button
            class="btn-release"
            @click="openRelease(b)"
            :disabled="releasing === b.id"
          >
            <span v-if="releasing !== b.id">
              Release Spot
            </span>

            <span v-else class="spinner sm"></span>
          </button>
        </div>
      </div>
    </div>

    <div v-else class="empty-state">

      <div class="empty-icon">
        <svg viewBox="0 0 48 48" fill="none" width="48" height="48">
          <rect
            x="6"
            y="10"
            width="36"
            height="28"
            rx="4"
            stroke="currentColor"
            stroke-width="1.5"
          />

          <path
            d="M6 18h36M18 10v8M30 10v8"
            stroke="currentColor"
            stroke-width="1.5"
            stroke-linecap="round"
          />
        </svg>
      </div>

      <p>No active bookings right now.</p>

      <button class="btn-primary" @click="$emit('go-book')">
        Find Parking
      </button>
    </div>

    <div
      v-if="extendModal"
      class="modal-backdrop"
      @click.self="extendModal = false"
    >
      <div class="modal">

        <div class="modal-header">
          <h3>
            Extend Booking
            <span class="mono">#{{ extendTarget?.id }}</span>
          </h3>

          <button class="modal-close" @click="extendModal = false">
            ×
          </button>
        </div>

        <div class="modal-body">

          <div class="field">
            <label>New Leaving Time</label>

            <input
              v-model="extendForm.new_leaving_timestamp"
              type="datetime-local"
              class="modal-input"
            />
          </div>

          <div v-if="extendError" class="alert-error sm">
            {{ extendError }}
          </div>

          <div v-if="extendSuccess" class="alert-success">
            {{ extendSuccess }}
          </div>
        </div>

        <div class="modal-footer">

          <button class="btn-ghost" @click="extendModal = false">
            Cancel
          </button>

          <button
            class="btn-primary"
            @click="submitExtend"
            :disabled="extendLoading"
          >
            <span v-if="!extendLoading">
              Confirm Extension
            </span>

            <span v-else class="spinner sm white"></span>
          </button>
        </div>
      </div>
    </div>

    <div
      v-if="releaseModal"
      class="modal-backdrop"
      @click.self="releaseModal = false"
    >
      <div class="modal">

        <div class="modal-header">
          <h3>Release Spot</h3>

          <button class="modal-close" @click="releaseModal = false">
            ×
          </button>
        </div>

        <div class="modal-body">

          <p class="modal-confirm-text">
            Release spot
            <strong>
              {{
                releaseTarget?.spot?.full_spot_id ??
                releaseTarget?.spot?.spot_number
              }}
            </strong>

            for booking

            <strong>
              #{{ releaseTarget?.id }}
            </strong>
            ?
          </p>

          <p class="modal-confirm-sub">
            This will complete your booking and calculate your final cost.
          </p>

          <div v-if="releaseError" class="alert-error sm">
            {{ releaseError }}
          </div>

          <div v-if="releaseResult" class="release-result">

            <div class="rr-row">
              <span>Booking ID</span>
              <span class="mono">
                #{{ releaseResult.booking_id }}
              </span>
            </div>

            <div class="rr-row">
              <span>Total Cost</span>
              <span class="mono accent">
                {{ releaseResult.total_cost }}
                {{ releaseResult.currency }}
              </span>
            </div>

            <div class="rr-row">
              <span>Total Time</span>
              <span class="mono">
                {{ releaseResult.total_time_in_hours }} hrs
              </span>
            </div>

            <div class="rr-row">
              <span>Exchange Rate</span>
              <span class="mono">
                {{ releaseResult.exchange_rate }}
              </span>
            </div>
          </div>
        </div>

        <div class="modal-footer" v-if="!releaseResult">

          <button class="btn-ghost" @click="releaseModal = false">
            Cancel
          </button>

          <button
            class="btn-release-confirm"
            @click="submitRelease"
            :disabled="releaseLoading"
          >
            <span v-if="!releaseLoading">
              Yes, Release
            </span>

            <span v-else class="spinner sm white"></span>
          </button>
        </div>

        <div class="modal-footer" v-else>
          <button
            class="btn-primary"
            @click="releaseModal = false; fetchDashboard()"
          >
            Done
          </button>
        </div>
      </div>
    </div>

  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'

const API_BASE = 'http://localhost:5000/user'

const emit = defineEmits([
  'go-book',
  'go-home',
  'go-records',
  'logout'
])

const loading   = ref(false)
const error     = ref('')
const bookings  = ref([])
const releasing = ref(null)

const extendModal   = ref(false)
const extendTarget  = ref(null)
const extendLoading = ref(false)
const extendError   = ref('')
const extendSuccess = ref('')
const extendForm    = ref({
  new_leaving_timestamp: ''
})

const releaseModal   = ref(false)
const releaseTarget  = ref(null)
const releaseLoading = ref(false)
const releaseError   = ref('')
const releaseResult  = ref(null)

function logout() {
  localStorage.removeItem('access_token')
  emit('logout')
}

function authHeaders() {
  return {
    'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
    'Content-Type': 'application/json'
  }
}

function formatDate(ts) {
  if (!ts) return '—'

  return new Date(ts).toLocaleString(undefined, {
    dateStyle: 'medium',
    timeStyle: 'short'
  })
}

function timeRemaining(ts) {
  const diff = new Date(ts) - new Date()

  if (diff <= 0) return 'Overdue'

  const h = Math.floor(diff / 3600000)
  const m = Math.floor((diff % 3600000) / 60000)

  return h > 0
    ? `${h}h ${m}m remaining`
    : `${m}m remaining`
}

function openExtend(b) {
  extendTarget.value  = b
  extendError.value   = ''
  extendSuccess.value = ''

  const d = b.leaving_timestamp
    ? new Date(b.leaving_timestamp)
    : new Date()

  d.setHours(d.getHours() + 1)

  extendForm.value.new_leaving_timestamp =
    d.toISOString().slice(0, 16)

  extendModal.value = true
}

function openRelease(b) {
  releaseTarget.value = b
  releaseError.value  = ''
  releaseResult.value = null
  releaseModal.value  = true
}

async function fetchDashboard() {
  error.value = ''
  loading.value = true

  try {
    const res = await fetch(
      `${API_BASE}/userdashboard`,
      {
        headers: authHeaders()
      }
    )

    const data = await res.json()

    if (res.ok) {
      bookings.value = data.active_bookings
      return
    }

    if (res.status === 401) {
      error.value = 'Session expired. Please log in again.'
      return
    }

    error.value =
      data.message || 'Failed to load dashboard.'

  } catch {
    error.value = 'Network error.'
  }

  finally {
    loading.value = false
  }
}

async function submitExtend() {

  extendError.value = ''
  extendSuccess.value = ''

  if (!extendForm.value.new_leaving_timestamp) {
    extendError.value =
      'Please select a new leaving time.'
    return
  }

  extendLoading.value = true

  const b = extendTarget.value

  try {

    const res = await fetch(
      `${API_BASE}/extension`,
      {
        method: 'POST',

        headers: authHeaders(),

        body: JSON.stringify({
          lot_id:
            b.spot?.floor?.parking_lot?.id,

          floor_id:
            b.spot?.floor?.floor_id,

          spot_id:
            b.spot?.spot_id,

          new_leaving_timestamp:
            new Date(
              extendForm.value.new_leaving_timestamp
            ).toISOString(),
        }),
      }
    )

    const data = await res.json()

    if (res.ok) {

      extendSuccess.value =
        `Extended! New leaving: ${formatDate(data.new_leaving_timestamp)}`

      setTimeout(() => {
        extendModal.value = false
        fetchDashboard()
      }, 1800)

      return
    }

    extendError.value =
      data.message ||
      (
        data.errors
          ? Object.values(data.errors).flat().join(', ')
          : 'Extension failed.'
      )

  } catch {
    extendError.value = 'Network error.'
  }

  finally {
    extendLoading.value = false
  }
}

async function submitRelease() {

  releaseError.value = ''
  releaseLoading.value = true

  const b = releaseTarget.value

  try {

    const res = await fetch(
      `${API_BASE}/release`,
      {
        method: 'POST',

        headers: authHeaders(),

        body: JSON.stringify({
          lot_id:
            b.spot?.floor?.parking_lot?.id,

          floor_id:
            b.spot?.floor?.floor_id,

          spot_id:
            b.spot?.spot_id,
        }),
      }
    )

    const data = await res.json()

    if (res.ok) {
      releaseResult.value = data
      return
    }

    releaseError.value =
      data.message || 'Release failed.'

  } catch (e) {

    console.error(e)

    releaseError.value =
      e.message || 'Network error'
  }

  finally {
    releaseLoading.value = false
  }
}

onMounted(fetchDashboard)
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500&family=Outfit:wght@300;400;500;600&display=swap');

:root{
  --surface:#ffffff;
  --bg:#f4f5f7;
  --text:#111827;
  --muted:#6b7280;
  --border:#e5e7eb;
  --accent:#c8873a;
  --danger-col:#dc2626;
  --ok-col:#16a34a;

  --font-body:'Outfit','Segoe UI',sans-serif;
  --font-mono:'JetBrains Mono',monospace;

  --radius:12px;
  --radius-sm:6px;
}

*{
  box-sizing:border-box;
  margin:0;
  padding:0;
}

.user-dashboard{
  display:flex;
  flex-direction:column;
  gap:20px;
  font-family:var(--font-body);
}

.navbar{
  width:100%;
  display:flex;
  align-items:center;
  justify-content:space-between;
  padding:16px 22px;
  background:var(--surface);
  border:1px solid var(--border);
  border-radius:var(--radius);
}

.nav-left{
  display:flex;
  align-items:center;
  gap:28px;
}

.nav-logo{
  font-size:1.15rem;
  font-weight:600;
  color:var(--text);
}

.nav-links{
  display:flex;
  align-items:center;
  gap:10px;
}

.nav-link{
  border:none;
  background:transparent;
  padding:9px 14px;
  border-radius:var(--radius-sm);
  font-family:var(--font-body);
  font-size:.9rem;
  color:var(--muted);
  cursor:pointer;
  transition:all .2s ease;
}

.nav-link:hover{
  background:var(--bg);
  color:var(--text);
}

.logout-btn{
  border:none;
  background:var(--text);
  color:#fff;
  padding:10px 18px;
  border-radius:var(--radius-sm);
  font-family:var(--font-body);
  font-size:.88rem;
  font-weight:500;
  cursor:pointer;
  transition:all .2s ease;
}

.logout-btn:hover{
  background:var(--danger-col);
}

.dash-header{
  display:flex;
  align-items:flex-start;
  justify-content:space-between;
}

.dash-title{
  font-size:1.5rem;
  font-weight:600;
  color:var(--text);
}

.dash-sub{
  font-size:.85rem;
  color:var(--muted);
  margin-top:2px;
}

.btn-icon{
  background:var(--surface);
  border:1px solid var(--border);
  border-radius:var(--radius-sm);
  padding:8px;
  cursor:pointer;
  color:var(--muted);
  transition:color .2s,background .2s;
  display:flex;
  align-items:center;
}

.btn-icon:hover:not(:disabled){
  background:var(--bg);
  color:var(--text);
}

.btn-icon:disabled{
  opacity:.4;
  cursor:not-allowed;
}

.alert-error{
  display:flex;
  align-items:center;
  gap:8px;
  background:#fef2f2;
  border:1px solid #fecaca;
  color:var(--danger-col);
  border-radius:var(--radius-sm);
  padding:12px 16px;
  font-size:.86rem;
}

.alert-error.sm{
  font-size:.82rem;
  padding:10px 12px;
}

.alert-success{
  background:#f0fdf4;
  border:1px solid #bbf7d0;
  color:var(--ok-col);
  border-radius:var(--radius-sm);
  padding:10px 12px;
  font-size:.82rem;
}

.booking-grid{
  display:grid;
  grid-template-columns:
    repeat(auto-fill,minmax(320px,1fr));
  gap:16px;
}

.booking-skel{
  background:var(--surface);
  border:1px solid var(--border);
  border-radius:var(--radius);
  padding:20px;
  display:flex;
  flex-direction:column;
  gap:10px;
}

.skel{
  height:12px;
  background:
    linear-gradient(
      90deg,
      var(--bg) 25%,
      #e9eaec 50%,
      var(--bg) 75%
    );

  background-size:200% 100%;
  animation:shimmer 1.4s infinite;
  border-radius:4px;
}

.skel.title{
  height:18px;
  width:55%;
}

.skel.line{
  width:80%;
}

.skel.line.short{
  width:40%;
}

.skel-tags{
  display:flex;
  gap:8px;
}

.skel.tag{
  height:24px;
  width:70px;
  border-radius:100px;
}

@keyframes shimmer{
  0%{
    background-position:200% 0;
  }
  100%{
    background-position:-200% 0;
  }
}

.booking-card{
  background:var(--surface);
  border:1px solid var(--border);
  border-radius:var(--radius);
  padding:20px;
  display:flex;
  flex-direction:column;
  gap:14px;
  transition:box-shadow .2s;
}

.booking-card:hover{
  box-shadow:0 4px 20px rgba(0,0,0,.07);
}

.card-top{
  display:flex;
  align-items:center;
  justify-content:space-between;
}

.booking-id{
  font-family:var(--font-mono);
  font-size:.75rem;
  color:var(--muted);
}

.status-badge{
  font-size:.7rem;
  font-weight:600;
  padding:3px 9px;
  border-radius:100px;
}

.status-badge.active{
  background:#dcfce7;
  color:#15803d;
}

.lot-name{
  font-size:1rem;
  font-weight:600;
  color:var(--text);
}

.lot-address{
  font-size:.78rem;
  color:var(--muted);
}

.info-grid{
  display:grid;
  grid-template-columns:1fr 1fr;
  gap:8px 12px;
}

.info-item{
  display:flex;
  flex-direction:column;
  gap:3px;
}

.info-label{
  font-size:.65rem;
  text-transform:uppercase;
  letter-spacing:.8px;
  color:var(--muted);
  font-weight:500;
}

.info-val{
  font-size:.82rem;
  color:var(--text);
}

.info-val.mono{
  font-family:var(--font-mono);
}

.info-val.accent{
  color:var(--accent);
  font-weight:600;
}

.countdown{
  display:flex;
  align-items:center;
  gap:6px;
  font-size:.75rem;
  color:var(--muted);
  font-family:var(--font-mono);
  background:var(--bg);
  padding:7px 12px;
  border-radius:var(--radius-sm);
}

.card-actions{
  display:flex;
  gap:10px;
  margin-top:4px;
}

.btn-extend{
  flex:1;
  padding:10px;
  background:transparent;
  border:1px solid var(--border);
  border-radius:var(--radius-sm);
  font-family:var(--font-body);
  font-size:.88rem;
  font-weight:500;
  color:var(--text);
  cursor:pointer;
}

.btn-extend:hover{
  background:var(--bg);
}

.btn-release{
  flex:1;
  padding:10px;
  background:var(--text);
  color:#fff;
  border:none;
  border-radius:var(--radius-sm);
  font-family:var(--font-body);
  font-size:.88rem;
  font-weight:500;
  cursor:pointer;
  display:flex;
  align-items:center;
  justify-content:center;
}

.btn-release:hover:not(:disabled){
  background:var(--danger-col);
}

.btn-release:disabled{
  opacity:.5;
  cursor:not-allowed;
}

.empty-state{
  display:flex;
  flex-direction:column;
  align-items:center;
  gap:14px;
  padding:60px 24px;
  background:var(--surface);
  border:1px dashed var(--border);
  border-radius:var(--radius);
  text-align:center;
  color:var(--muted);
}

.empty-icon{
  color:var(--border);
}

.modal-backdrop{
  position:fixed;
  inset:0;
  background:rgba(0,0,0,.4);
  display:flex;
  align-items:center;
  justify-content:center;
  z-index:200;
  padding:16px;
}

.modal{
  background:var(--surface);
  border-radius:var(--radius);
  width:100%;
  max-width:440px;
  overflow:hidden;
}

.modal-header{
  display:flex;
  align-items:center;
  justify-content:space-between;
  padding:18px 22px;
  border-bottom:1px solid var(--border);
}

.modal-header h3{
  font-size:1rem;
  font-weight:600;
  color:var(--text);
}

.modal-close{
  background:none;
  border:none;
  font-size:1.4rem;
  color:var(--muted);
  cursor:pointer;
}

.modal-body{
  padding:20px 22px;
  display:flex;
  flex-direction:column;
  gap:14px;
}

.modal-footer{
  padding:16px 22px;
  border-top:1px solid var(--border);
  display:flex;
  gap:10px;
  justify-content:flex-end;
}

.field{
  display:flex;
  flex-direction:column;
  gap:6px;
}

.field label{
  font-size:.72rem;
  font-weight:600;
  letter-spacing:1px;
  text-transform:uppercase;
  color:var(--muted);
}

.modal-input{
  padding:10px 12px;
  border:1px solid var(--border);
  border-radius:var(--radius-sm);
  font-family:var(--font-body);
  background:var(--bg);
  outline:none;
}

.modal-input:focus{
  border-color:var(--accent);
}

.release-result{
  background:var(--bg);
  border:1px solid var(--border);
  border-radius:var(--radius-sm);
  overflow:hidden;
}

.rr-row{
  display:flex;
  justify-content:space-between;
  padding:10px 14px;
  border-bottom:1px solid var(--border);
}

.rr-row:last-child{
  border-bottom:none;
}

.mono{
  font-family:var(--font-mono);
}

.accent{
  color:var(--accent);
  font-weight:600;
}

.btn-primary{
  padding:10px 22px;
  background:var(--text);
  color:#fff;
  border:none;
  border-radius:var(--radius-sm);
  font-family:var(--font-body);
  font-size:.9rem;
  font-weight:500;
  cursor:pointer;
}

.btn-primary:hover:not(:disabled){
  background:var(--accent);
}

.btn-ghost{
  padding:10px 16px;
  background:transparent;
  border:1px solid var(--border);
  border-radius:var(--radius-sm);
  cursor:pointer;
}

.btn-ghost:hover{
  background:var(--bg);
}

.btn-release-confirm{
  padding:10px 20px;
  background:var(--danger-col);
  color:#fff;
  border:none;
  border-radius:var(--radius-sm);
  cursor:pointer;
}

.spinner{
  display:inline-block;
  border-radius:50%;
  animation:spin .7s linear infinite;
}

.spinner.sm{
  width:14px;
  height:14px;
  border:2px solid rgba(0,0,0,.2);
  border-top-color:var(--text);
}

.spinner.sm.white{
  border-color:rgba(255,255,255,.3);
  border-top-color:#fff;
}

@keyframes spin{
  to{
    transform:rotate(360deg);
  }
}

@media (max-width:768px){

  .navbar{
    flex-direction:column;
    align-items:flex-start;
    gap:16px;
  }

  .nav-left{
    width:100%;
    flex-direction:column;
    align-items:flex-start;
    gap:14px;
  }

  .nav-links{
    flex-wrap:wrap;
  }

  .logout-btn{
    width:100%;
  }

  .info-grid{
    grid-template-columns:1fr;
  }

  .card-actions{
    flex-direction:column;
  }
}
</style>