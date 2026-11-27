<template>
  <div class="search-user">

    <!-- Search bar -->
    <div class="search-card">
      <div class="search-row">
        <div class="search-input-wrap">
          <span class="search-ico">
            <svg viewBox="0 0 20 20" fill="currentColor" width="16" height="16">
              <path fill-rule="evenodd" d="M8 4a4 4 0 100 8 4 4 0 000-8zM2 8a6 6 0 1110.89 3.476l4.817 4.817a1 1 0 01-1.414 1.414l-4.816-4.816A6 6 0 012 8z" clip-rule="evenodd"/>
            </svg>
          </span>
          <input
            v-model.trim="userId"
            type="text"
            placeholder="Enter User ID…"
            class="search-input"
            :class="{ invalid: !!error }"
            @keyup.enter="search"
          />
        </div>
        <button class="btn-primary" @click="search" :disabled="loading || !userId">
          <span v-if="!loading">Search</span>
          <span v-else class="spinner"></span>
        </button>
        <button v-if="result" class="btn-ghost" @click="clear">Clear</button>
      </div>
      <p class="search-hint">
        <svg viewBox="0 0 16 16" fill="currentColor" width="12" height="12"><path fill-rule="evenodd" d="M8 1a7 7 0 100 14A7 7 0 008 1zm.75 4.25a.75.75 0 00-1.5 0v3.5a.75.75 0 001.5 0v-3.5zM8 11.5a.75.75 0 100-1.5.75.75 0 000 1.5z" clip-rule="evenodd"/></svg>
        Searches by user ID. Returns user profile and full booking history. 
      </p>
    </div>

    <!-- Error -->
    <div v-if="error" class="alert-error">
      <svg viewBox="0 0 20 20" fill="currentColor" width="16" height="16"><path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clip-rule="evenodd"/></svg>
      {{ error }}
    </div>

    <!-- Skeleton -->
    <div v-if="loading" class="skel-wrap">
      <div class="skel-card tall">
        <div class="skel-row"><div class="skel-avatar"></div><div class="skel-lines"><div class="skel title"></div><div class="skel line"></div></div></div>
      </div>
      <div class="skel-card" v-for="i in 2" :key="i">
        <div class="skel title"></div>
        <div class="skel line"></div>
        <div class="skel line short"></div>
      </div>
    </div>

    <!-- Result -->
    <div v-if="result && !loading" class="result-wrap">

      <!-- User profile card -->
      <div class="section-label">User Profile</div>
      <div class="profile-card">
        <div class="profile-left">
          <div class="avatar">{{ initials(result.user_data.name) }}</div>
          <div class="profile-info">
            <div class="profile-name">{{ result.user_data.name }}</div>
            <div class="profile-id">#{{ result.user_data.id }}</div>
          </div>
        </div>
        <span class="role-badge" :class="roleClass(result.user_data.user_type)">
          {{ roleLabel(result.user_data.user_type) }}
        </span>
      </div>

      <div class="detail-grid">
        <div class="detail-item" v-for="d in userDetails" :key="d.label">
          <span class="detail-label">{{ d.label }}</span>
          <span class="detail-val">{{ d.value || '—' }}</span>
        </div>
      </div>

      <!-- Active bookings -->
      <div class="section-label" style="margin-top:8px">
        Active Bookings
        <span class="section-count">{{ result.active_booking.length }}</span>
      </div>
      <div v-if="result.active_booking.length" class="bookings-list">
        <div class="booking-card active" v-for="b in result.active_booking" :key="b.id">
          <div class="booking-top">
            <div class="booking-id">#{{ b.id }}</div>
            <span class="booking-status active">Active</span>
          </div>
          <div class="booking-lot">{{ b.lot_name ?? '—' }}</div>
          <div class="booking-meta-row">
            <span class="booking-meta">
              <svg viewBox="0 0 16 16" fill="currentColor" width="11" height="11"><path fill-rule="evenodd" d="M8 1a7 7 0 100 14A7 7 0 008 1zm.75 4.25a.75.75 0 00-1.5 0v3.5a.75.75 0 001.5 0v-3.5z" clip-rule="evenodd"/></svg>
              Parked: {{ formatDate(b.parking_timestamp) }}
            </span>
            <span class="booking-meta" v-if="b.full_spot_id">
              Spot {{ b.full_spot_id }}
            </span>
            <span class="booking-meta" v-if="b.cost_per_unit != null">
              {{ b.cost_per_unit }} {{ b.currency }}
            </span>
          </div>
        </div>
      </div>
      <div v-else class="empty-state">No active bookings.</div>

      <!-- Completed bookings -->
      <div class="section-label" style="margin-top:8px">
        Completed Bookings
        <span class="section-count">{{ result.completed_booking.length }}</span>
      </div>
      <div v-if="result.completed_booking.length" class="bookings-list">
        <div class="booking-card" v-for="b in result.completed_booking" :key="b.id">
          <div class="booking-top">
            <div class="booking-id">#{{ b.id }}</div>
            <span class="booking-status completed">Completed</span>
          </div>
          <div class="booking-lot">{{ b.lot_name ?? '—' }}</div>
          <div class="booking-meta-row">
            <span class="booking-meta">In: {{ formatDate(b.parking_timestamp) }}</span>
            <span class="booking-meta" v-if="b.leaving_timestamp">Out: {{ formatDate(b.leaving_timestamp) }}</span>
            <span class="booking-meta" v-if="b.total_cost != null">{{ b.total_cost }} {{ b.currency }}</span>
          </div>
        </div>
      </div>
      <div v-else class="empty-state">No completed bookings.</div>

    </div>

    <!-- Empty placeholder -->
    <div v-if="!result && !loading && !error" class="empty-placeholder">
      <div class="empty-icon">
        <svg viewBox="0 0 48 48" fill="none" width="48" height="48">
          <circle cx="24" cy="16" r="8" stroke="currentColor" stroke-width="1.5"/>
          <path d="M8 40c0-8.837 7.163-16 16-16s16 7.163 16 16" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
        </svg>
      </div>
      <p>Enter a user ID above to view their profile and booking history.</p>
    </div>

  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

import { API_BASE_URL } from '@/services/api'

const API_BASE = `${API_BASE_URL}/admin/searchuser`

const userId  = ref('')
const loading = ref(false)
const error   = ref('')
const result  = ref(null)

function clear() { result.value = null; error.value = ''; userId.value = '' }

function initials(name = '') {
  return name.split(' ').slice(0, 2).map(w => w[0]).join('').toUpperCase()
}

function roleLabel(type) {
  if (type === 'PARKING_MERCHANT') return 'Merchant'
  if (type === 'PARKING_USER')     return 'User'
  return type ?? '—'
}
function roleClass(type) {
  if (type === 'PARKING_MERCHANT') return 'merchant'
  return 'user'
}

function formatDate(ts) {
  if (!ts) return '—'
  return new Date(ts).toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' })
}

const userDetails = computed(() => {
  if (!result.value) return []
  const u = result.value.user_data
  return [
    { label: 'Email',    value: u.email },
    { label: 'Phone',    value: u.phone_no },
    { label: 'Country',  value: u.country },
    { label: 'State',    value: u.state },
    { label: 'City',     value: u.city },
    { label: 'Address',  value: u.address },
    { label: 'Pincode',  value: u.pincode },
  ]
})

async function search() {
  if (!userId.value) return
  error.value = ''; result.value = null
  loading.value = true
  try {
    const token = localStorage.getItem('access_token')
    const res = await fetch(
      `${API_BASE}?user_id=${encodeURIComponent(userId.value)}`,
      {
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      }
    )
    const data = await res.json()
    if (res.status === 200) { result.value = data; return }
    if (res.status === 400) { error.value = data.errors ? Object.values(data.errors).flat().join(', ') : data.message; return }
    if (res.status === 401) { error.value = 'Unauthorised. Please log in again.'; return }
    if (res.status === 404) { error.value = `No user found with ID "${userId.value}".`; return }
    error.value = data.message || 'Something went wrong.'
  } catch {
    error.value = 'Network error. Please check your connection.'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500&family=Outfit:wght@300;400;500;600&display=swap');
.search-user {
  --surface:#ffffff; --bg:#f4f5f7; --text:#111827; --muted:#6b7280;
  --border:#e5e7eb; --accent:#c8873a; --danger-col:#dc2626;
  --font-body:'Outfit','Segoe UI',sans-serif; --font-mono:'JetBrains Mono',monospace;
  --radius:10px; --radius-sm:6px;
}
* { box-sizing:border-box; margin:0; padding:0; }
.search-user { display:flex; flex-direction:column; gap:16px; font-family:var(--font-body); }

.search-card { background:var(--surface); border:1px solid var(--border); border-radius:var(--radius); padding:20px 24px 16px; }
.search-row  { display:flex; gap:10px; align-items:center; flex-wrap:wrap; }
.search-input-wrap { position:relative; flex:1; min-width:200px; }
.search-ico  { position:absolute; left:12px; top:50%; transform:translateY(-50%); color:var(--muted); display:flex; align-items:center; pointer-events:none; }
.search-input { width:100%; padding:10px 14px 10px 38px; border:1px solid var(--border); border-radius:var(--radius-sm); font-family:var(--font-mono); font-size:0.88rem; color:var(--text); background:var(--bg); outline:none; transition:border-color .2s,box-shadow .2s; }
.search-input:focus { border-color:var(--accent); box-shadow:0 0 0 3px rgba(200,135,58,.1); background:var(--surface); }
.search-input.invalid { border-color:var(--danger-col); }
.search-hint { display:flex; align-items:center; gap:5px; font-size:.75rem; color:var(--muted); margin-top:10px; font-family:var(--font-mono); }

.btn-primary { padding:10px 20px; background:var(--text); color:#fff; border:none; border-radius:var(--radius-sm); font-family:var(--font-body); font-size:.9rem; font-weight:500; cursor:pointer; transition:background .2s,transform .15s; min-width:88px; display:flex; align-items:center; justify-content:center; }
.btn-primary:hover:not(:disabled) { background:var(--accent); transform:translateY(-1px); }
.btn-primary:disabled { opacity:.45; cursor:not-allowed; }
.btn-ghost   { padding:10px 16px; background:transparent; border:1px solid var(--border); border-radius:var(--radius-sm); font-family:var(--font-body); font-size:.88rem; color:var(--text); cursor:pointer; transition:background .15s; }
.btn-ghost:hover { background:var(--bg); }

.spinner { width:16px; height:16px; border:2px solid rgba(255,255,255,.3); border-top-color:#fff; border-radius:50%; animation:spin .7s linear infinite; display:inline-block; }
@keyframes spin { to { transform:rotate(360deg); } }

.alert-error { display:flex; align-items:center; gap:8px; background:#fef2f2; border:1px solid #fecaca; color:var(--danger-col); border-radius:var(--radius-sm); padding:12px 16px; font-size:.86rem; }

.skel-wrap { display:flex; flex-direction:column; gap:12px; }
.skel-card { background:var(--surface); border:1px solid var(--border); border-radius:var(--radius); padding:20px; display:flex; flex-direction:column; gap:10px; }
.skel-card.tall { padding:24px; }
.skel-row { display:flex; align-items:center; gap:14px; }
.skel-avatar { width:44px; height:44px; border-radius:50%; background:linear-gradient(90deg,var(--bg) 25%,#e9eaec 50%,var(--bg) 75%); background-size:200% 100%; animation:shimmer 1.4s infinite; flex-shrink:0; }
.skel-lines { flex:1; display:flex; flex-direction:column; gap:8px; }
.skel { height:12px; background:linear-gradient(90deg,var(--bg) 25%,#e9eaec 50%,var(--bg) 75%); background-size:200% 100%; animation:shimmer 1.4s infinite; border-radius:4px; }
.skel.title { height:18px; width:50%; }
.skel.line  { width:85%; }
.skel.line.short { width:45%; }
@keyframes shimmer { 0%{background-position:200% 0} 100%{background-position:-200% 0} }

.section-label { font-size:.7rem; font-weight:600; letter-spacing:1.5px; text-transform:uppercase; color:var(--muted); display:flex; align-items:center; gap:8px; margin-bottom:2px; }
.section-count { background:var(--bg); border:1px solid var(--border); color:var(--muted); font-size:.68rem; padding:2px 8px; border-radius:100px; letter-spacing:0; text-transform:none; font-weight:400; }
.result-wrap { display:flex; flex-direction:column; gap:12px; }

.profile-card { background:var(--surface); border:1px solid var(--border); border-radius:var(--radius); padding:16px 20px; display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:12px; }
.profile-left { display:flex; align-items:center; gap:14px; }
.avatar { width:44px; height:44px; border-radius:50%; background:rgba(200,135,58,.15); color:var(--accent); display:flex; align-items:center; justify-content:center; font-weight:600; font-size:.9rem; flex-shrink:0; }
.profile-name { font-size:1rem; font-weight:600; color:var(--text); }
.profile-id   { font-size:.75rem; color:var(--muted); font-family:var(--font-mono); margin-top:2px; }

.role-badge { font-size:.72rem; font-weight:600; padding:3px 10px; border-radius:100px; }
.role-badge.merchant { background:#ede9fe; color:#6d28d9; }
.role-badge.user     { background:#dbeafe; color:#1d4ed8; }

.detail-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(160px,1fr)); gap:10px; }
.detail-item { background:var(--bg); border:1px solid var(--border); border-radius:var(--radius-sm); padding:12px 14px; display:flex; flex-direction:column; gap:4px; }
.detail-label { font-size:.68rem; text-transform:uppercase; letter-spacing:.8px; color:var(--muted); font-weight:500; }
.detail-val   { font-size:.88rem; color:var(--text); font-family:var(--font-mono); word-break:break-word; }

.bookings-list { display:flex; flex-direction:column; gap:8px; }
.booking-card { background:var(--surface); border:1px solid var(--border); border-radius:var(--radius); padding:14px 18px; }
.booking-card.active { border-left:3px solid #16a34a; }
.booking-top  { display:flex; align-items:center; justify-content:space-between; margin-bottom:6px; }
.booking-id   { font-family:var(--font-mono); font-size:.78rem; color:var(--muted); }
.booking-status { font-size:.7rem; font-weight:600; padding:3px 9px; border-radius:100px; }
.booking-status.active    { background:#dcfce7; color:#15803d; }
.booking-status.completed { background:#f3f4f6; color:var(--muted); }
.booking-lot  { font-size:.92rem; font-weight:500; color:var(--text); margin-bottom:8px; }
.booking-meta-row { display:flex; gap:14px; flex-wrap:wrap; }
.booking-meta { display:flex; align-items:center; gap:4px; font-size:.75rem; color:var(--muted); font-family:var(--font-mono); }

.empty-state { font-size:.85rem; color:var(--muted); padding:12px 0; }
.empty-placeholder { background:var(--surface); border:1px dashed var(--border); border-radius:var(--radius); padding:48px 24px; display:flex; flex-direction:column; align-items:center; gap:12px; text-align:center; color:var(--muted); font-size:.88rem; line-height:1.6; }
.empty-icon { color:var(--border); }
</style>