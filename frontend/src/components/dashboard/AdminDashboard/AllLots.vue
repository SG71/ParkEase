<template>
  <div class="all-lots">

    <!-- Filter toolbar -->
    <div class="filter-card">
      <div class="filter-row">
        <div class="filter-group">
          <label class="filter-label">Country Code</label>
          <input v-model.trim="filters.country_code" type="text" placeholder="e.g. IN, US, GB" class="filter-input" maxlength="2" @keyup.enter="load" />
        </div>
        <div class="filter-group">
          <label class="filter-label">State</label>
          <input v-model.trim="filters.state" type="text" placeholder="Optional" class="filter-input" @keyup.enter="load" />
        </div>
        <div class="filter-group">
          <label class="filter-label">City</label>
          <input v-model.trim="filters.city" type="text" placeholder="Optional" class="filter-input" @keyup.enter="load" />
        </div>
        <button class="btn-primary" @click="load" :disabled="loading || !filters.country_code">
          <span v-if="!loading">Filter</span>
          <span v-else class="spinner"></span>
        </button>
        <button v-if="lots.length || error" class="btn-ghost" @click="clear">Reset</button>
      </div>
      <p class="filter-hint">
        <svg viewBox="0 0 16 16" fill="currentColor" width="12" height="12"><path fill-rule="evenodd" d="M8 1a7 7 0 100 14A7 7 0 008 1zm.75 4.25a.75.75 0 00-1.5 0v3.5a.75.75 0 001.5 0v-3.5zM8 11.5a.75.75 0 100-1.5.75.75 0 000 1.5z" clip-rule="evenodd"/></svg>
        Country code is required (ISO 3166-1 alpha-2). State and city are optional filters.
      </p>
    </div>

    <!-- Error -->
    <div v-if="error" class="alert-error">
      <svg viewBox="0 0 20 20" fill="currentColor" width="16" height="16"><path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clip-rule="evenodd"/></svg>
      {{ error }}
    </div>

    <!-- Results header -->
    <div v-if="lots.length" class="results-header">
      <div class="results-left">
        <span class="results-count">{{ lots.length }} lot{{ lots.length !== 1 ? 's' : '' }} found</span>
        <div class="legend">
          <span class="dot active"></span> Active
          <span class="dot inactive" style="margin-left:10px"></span> Inactive
        </div>
      </div>
      <div class="results-right">
        <input v-model="search" type="text" placeholder="Filter results…" class="inline-search" />
      </div>
    </div>

    <!-- Skeleton -->
    <div v-if="loading" class="lot-grid">
      <div class="lot-card skel-card" v-for="i in 6" :key="i">
        <div class="skel title"></div>
        <div class="skel line"></div>
        <div class="skel line short"></div>
        <div class="skel-stats-row">
          <div class="skel stat" v-for="j in 3" :key="j"></div>
        </div>
      </div>
    </div>

    <!-- Lot cards grid -->
    <div v-if="!loading && filteredLots.length" class="lot-grid">
      <div
        class="lot-card"
        v-for="lot in filteredLots"
        :key="lot.id"
        :class="{ inactive: lot.available !== 'ACTIVE' }"
      >
        <div class="lot-card-top">
          <div class="lot-card-id">#{{ lot.id }}</div>
          <span class="status-dot" :class="lot.available === 'ACTIVE' ? 'active' : 'inactive'"></span>
        </div>
        <div class="lot-card-name">{{ lot.location_name }}</div>
        <div class="lot-card-loc">
          <svg viewBox="0 0 16 16" fill="currentColor" width="11" height="11"><path fill-rule="evenodd" d="M8 1a5 5 0 00-5 5c0 3.5 5 9 5 9s5-5.5 5-9a5 5 0 00-5-5zm0 7a2 2 0 100-4 2 2 0 000 4z" clip-rule="evenodd"/></svg>
          {{ lot.city }}, {{ lot.state }}, {{ lot.country }}
        </div>

        <div class="lot-mini-stats">
          <div class="mini-stat">
            <span class="ms-val">{{ totalSpots(lot) }}</span>
            <span class="ms-label">Total</span>
          </div>
          <div class="mini-stat">
            <span class="ms-val ok">{{ freeSpots(lot) }}</span>
            <span class="ms-label">Free</span>
          </div>
          <div class="mini-stat">
            <span class="ms-val busy">{{ occupiedSpots(lot) }}</span>
            <span class="ms-label">Occupied</span>
          </div>
        </div>

        <!-- Occupancy bar -->
        <div class="occ-bar-wrap">
          <div class="occ-bar">
            <div class="occ-fill" :class="occClass(lot)" :style="{ width: occPct(lot) + '%' }"></div>
          </div>
          <span class="occ-pct">{{ occPct(lot) }}%</span>
        </div>

        <!-- Owner chip -->
        <div v-if="lot.owner" class="owner-chip">
          <div class="owner-av">{{ initials(lot.owner.name) }}</div>
          <div class="owner-info">
            <span class="owner-name">{{ lot.owner.name }}</span>
            <span class="owner-email">{{ lot.owner.email }}</span>
          </div>
        </div>

        <div class="lot-price" v-if="lot.price != null">
          {{ lot.price }} / hr
        </div>
      </div>
    </div>

    <!-- No filtered results -->
    <div v-if="!loading && lots.length && !filteredLots.length" class="empty-state">
      No lots match "{{ search }}".
    </div>

    <!-- Empty placeholder -->
    <div v-if="!lots.length && !loading && !error" class="empty-placeholder">
      <div class="empty-icon">
        <svg viewBox="0 0 48 48" fill="none" width="48" height="48">
          <rect x="4" y="8" width="40" height="32" rx="4" stroke="currentColor" stroke-width="1.5"/>
          <path d="M4 16h40M16 8v8M32 8v8" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
        </svg>
      </div>
      <p>Enter a country code and press Filter to load parking lots.</p>
    </div>

  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

import { API_BASE_URL } from '@/services/api'

const API_BASE = `${API_BASE_URL}/admin/lotlist`

const loading = ref(false)
const error   = ref('')
const lots    = ref([])
const search  = ref('')
const filters = ref({ country_code: '', state: '', city: '' })

function clear() { lots.value = []; error.value = ''; search.value = ''; filters.value = { country_code: '', state: '', city: '' } }
function initials(name = '') { return name.split(' ').slice(0,2).map(w => w[0]).join('').toUpperCase() }

function allSpots(lot)      { return (lot.floors ?? []).flatMap(f => f.spots ?? []) }
function totalSpots(lot)    { return allSpots(lot).length }
function freeSpots(lot)     { return allSpots(lot).filter(s => s.status === 'SPOT_AVAILABLE' && s.available === 'ACTIVE').length }
function occupiedSpots(lot) { return allSpots(lot).filter(s => s.status === 'SPOT_BOOKED').length }
function occPct(lot) {
  const t = totalSpots(lot)
  return t ? Math.round((occupiedSpots(lot) / t) * 100) : 0
}
function occClass(lot) {
  const p = occPct(lot)
  if (p >= 90) return 'danger'
  if (p >= 60) return 'warning'
  return 'ok'
}

const filteredLots = computed(() => {
  const q = search.value.toLowerCase()
  if (!q) return lots.value
  return lots.value.filter(l =>
    l.location_name?.toLowerCase().includes(q) ||
    l.address?.toLowerCase().includes(q) ||
    l.city?.toLowerCase().includes(q) ||
    String(l.id).includes(q)
  )
})

async function load() {
  if (!filters.value.country_code) return
  error.value = ''; lots.value = []; search.value = ''
  loading.value = true
  try {
    const token  = localStorage.getItem('access_token')
    const params = new URLSearchParams({ country_code: filters.value.country_code.toUpperCase() })
    if (filters.value.state) params.append('state', filters.value.state)
    if (filters.value.city)  params.append('city',  filters.value.city)
    
    const res = await fetch(`${API_BASE}?${params}`, {
      headers: {'Authorization': `Bearer ${token}`,},
    })
    const data = await res.json()
    if (res.status === 200) { lots.value = data.parking_lots; return }
    if (res.status === 404) { error.value = 'No parking lots found for the given filters.'; return }
    if (res.status === 400) { error.value = data.errors ? Object.values(data.errors).flat().join(', ') : data.message; return }
    if (res.status === 401) { error.value = 'Unauthorised. Please log in again.'; return }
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
.all-lots {
  --surface:#ffffff; --bg:#f4f5f7; --text:#111827; --muted:#6b7280;
  --border:#e5e7eb; --accent:#c8873a; --danger-col:#dc2626;
  --ok-col:#16a34a; --warn-col:#d97706;
  --font-body:'Outfit','Segoe UI',sans-serif; --font-mono:'JetBrains Mono',monospace;
  --radius:10px; --radius-sm:6px;
}
* { box-sizing:border-box; margin:0; padding:0; }
.all-lots { display:flex; flex-direction:column; gap:16px; font-family:var(--font-body); }

.filter-card { background:var(--surface); border:1px solid var(--border); border-radius:var(--radius); padding:20px 24px 16px; }
.filter-row  { display:flex; gap:10px; align-items:flex-end; flex-wrap:wrap; }
.filter-group { display:flex; flex-direction:column; gap:5px; }
.filter-label { font-size:.7rem; font-weight:600; letter-spacing:1px; text-transform:uppercase; color:var(--muted); }
.filter-input { padding:10px 12px; border:1px solid var(--border); border-radius:var(--radius-sm); font-family:var(--font-mono); font-size:.88rem; color:var(--text); background:var(--bg); outline:none; transition:border-color .2s,box-shadow .2s; width:140px; }
.filter-input:focus { border-color:var(--accent); box-shadow:0 0 0 3px rgba(200,135,58,.1); background:var(--surface); }
.filter-hint { display:flex; align-items:center; gap:5px; font-size:.72rem; color:var(--muted); margin-top:10px; font-family:var(--font-mono); }

.btn-primary { padding:10px 20px; background:var(--text); color:#fff; border:none; border-radius:var(--radius-sm); font-family:var(--font-body); font-size:.9rem; font-weight:500; cursor:pointer; transition:background .2s,transform .15s; min-width:80px; display:flex; align-items:center; justify-content:center; align-self:flex-end; }
.btn-primary:hover:not(:disabled) { background:var(--accent); transform:translateY(-1px); }
.btn-primary:disabled { opacity:.45; cursor:not-allowed; }
.btn-ghost { padding:10px 16px; background:transparent; border:1px solid var(--border); border-radius:var(--radius-sm); font-family:var(--font-body); font-size:.88rem; color:var(--text); cursor:pointer; transition:background .15s; align-self:flex-end; }
.btn-ghost:hover { background:var(--bg); }

.spinner { width:16px; height:16px; border:2px solid rgba(255,255,255,.3); border-top-color:#fff; border-radius:50%; animation:spin .7s linear infinite; display:inline-block; }
@keyframes spin { to { transform:rotate(360deg); } }

.alert-error { display:flex; align-items:center; gap:8px; background:#fef2f2; border:1px solid #fecaca; color:var(--danger-col); border-radius:var(--radius-sm); padding:12px 16px; font-size:.86rem; }

.results-header { display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:10px; }
.results-left  { display:flex; align-items:center; gap:16px; }
.results-count { font-size:.82rem; font-weight:500; color:var(--text); font-family:var(--font-mono); }
.legend        { display:flex; align-items:center; font-size:.75rem; color:var(--muted); gap:4px; }
.dot           { width:8px; height:8px; border-radius:50%; display:inline-block; }
.dot.active    { background:var(--ok-col); }
.dot.inactive  { background:var(--border); }
.inline-search { padding:8px 12px; border:1px solid var(--border); border-radius:var(--radius-sm); font-family:var(--font-body); font-size:.85rem; color:var(--text); background:var(--surface); outline:none; transition:border-color .2s; width:200px; }
.inline-search:focus { border-color:var(--accent); }

.lot-grid { display:grid; grid-template-columns:repeat(auto-fill,minmax(260px,1fr)); gap:14px; }

.lot-card { background:var(--surface); border:1px solid var(--border); border-radius:var(--radius); padding:18px; display:flex; flex-direction:column; gap:10px; transition:box-shadow .2s,transform .2s; }
.lot-card:hover { box-shadow:0 4px 20px rgba(0,0,0,.07); transform:translateY(-2px); }
.lot-card.inactive { opacity:.6; }

.lot-card-top  { display:flex; align-items:center; justify-content:space-between; }
.lot-card-id   { font-family:var(--font-mono); font-size:.75rem; color:var(--muted); }
.status-dot    { width:8px; height:8px; border-radius:50%; }
.status-dot.active   { background:var(--ok-col); }
.status-dot.inactive { background:var(--border); }
.lot-card-name { font-size:.95rem; font-weight:600; color:var(--text); line-height:1.3; }
.lot-card-loc  { display:flex; align-items:center; gap:5px; font-size:.78rem; color:var(--muted); }

.lot-mini-stats { display:flex; gap:12px; }
.mini-stat { display:flex; flex-direction:column; align-items:center; gap:2px; }
.ms-val    { font-size:1rem; font-weight:600; color:var(--text); font-family:var(--font-mono); }
.ms-val.ok { color:var(--ok-col); }
.ms-val.busy { color:var(--danger-col); }
.ms-label  { font-size:.65rem; text-transform:uppercase; letter-spacing:.8px; color:var(--muted); }

.occ-bar-wrap { display:flex; align-items:center; gap:8px; }
.occ-bar  { flex:1; height:6px; background:var(--bg); border-radius:3px; overflow:hidden; }
.occ-fill { height:100%; border-radius:3px; transition:width .4s ease; }
.occ-fill.ok      { background:var(--ok-col); }
.occ-fill.warning { background:var(--warn-col); }
.occ-fill.danger  { background:var(--danger-col); }
.occ-pct { font-size:.72rem; color:var(--muted); font-family:var(--font-mono); white-space:nowrap; min-width:30px; }

.owner-chip { display:flex; align-items:center; gap:8px; padding:8px 10px; background:var(--bg); border-radius:var(--radius-sm); }
.owner-av   { width:28px; height:28px; border-radius:50%; background:rgba(200,135,58,.15); color:var(--accent); display:flex; align-items:center; justify-content:center; font-size:.72rem; font-weight:600; flex-shrink:0; }
.owner-info { display:flex; flex-direction:column; gap:1px; overflow:hidden; }
.owner-name  { font-size:.78rem; font-weight:500; color:var(--text); white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.owner-email { font-size:.7rem; color:var(--muted); font-family:var(--font-mono); white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }

.lot-price { font-size:.78rem; font-weight:600; color:var(--accent); font-family:var(--font-mono); }

/* Skeleton */
.skel-card { background:var(--surface); border:1px solid var(--border); border-radius:var(--radius); padding:18px; display:flex; flex-direction:column; gap:10px; }
.skel { height:12px; background:linear-gradient(90deg,var(--bg) 25%,#e9eaec 50%,var(--bg) 75%); background-size:200% 100%; animation:shimmer 1.4s infinite; border-radius:4px; }
.skel.title { height:18px; width:55%; }
.skel.line  { width:80%; }
.skel.line.short { width:40%; }
.skel-stats-row { display:flex; gap:8px; }
.skel.stat { flex:1; height:36px; }
@keyframes shimmer { 0%{background-position:200% 0} 100%{background-position:-200% 0} }

.empty-state { font-size:.85rem; color:var(--muted); padding:12px 0; }
.empty-placeholder { background:var(--surface); border:1px dashed var(--border); border-radius:var(--radius); padding:48px 24px; display:flex; flex-direction:column; align-items:center; gap:12px; text-align:center; color:var(--muted); font-size:.88rem; line-height:1.6; }
.empty-icon { color:var(--border); }
</style>