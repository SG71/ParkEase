<template>
  <div class="booking-history">

    <div class="page-header">
      <div>
        <h1 class="page-title">Booking History</h1>
        <p class="page-sub">Your completed parking sessions</p>
      </div>
      <button class="btn-icon" @click="fetchHistory" :disabled="loading" title="Refresh">
        <svg viewBox="0 0 20 20" fill="currentColor" width="16" height="16">
          <path fill-rule="evenodd" d="M4 2a1 1 0 011 1v2.101a7.002 7.002 0 0111.601 2.566 1 1 0 11-1.885.666A5.002 5.002 0 005.999 7H9a1 1 0 010 2H4a1 1 0 01-1-1V3a1 1 0 011-1zm.008 9.057a1 1 0 011.276.61A5.002 5.002 0 0014.001 13H11a1 1 0 110-2h5a1 1 0 011 1v5a1 1 0 11-2 0v-2.101a7.002 7.002 0 01-11.601-2.566 1 1 0 01.61-1.276z" clip-rule="evenodd"/>
        </svg>
      </button>
    </div>

    <!-- Error -->
    <div v-if="error" class="alert-error">
      <svg viewBox="0 0 20 20" fill="currentColor" width="16" height="16"><path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clip-rule="evenodd"/></svg>
      {{ error }}
    </div>

    <!-- Stats bar -->
    <div v-if="records.length" class="stats-bar">
      <div class="stat-pill">
        <span class="sp-val">{{ records.length }}</span>
        <span class="sp-label">Sessions</span>
      </div>
      <div class="stat-pill">
        <span class="sp-val accent">{{ totalSpend }}</span>
        <span class="sp-label">Total Spent</span>
      </div>
      <div class="stat-pill">
        <span class="sp-val">{{ totalHours }}</span>
        <span class="sp-label">Total Hours</span>
      </div>
    </div>

    <!-- Filter row -->
    <div v-if="records.length" class="filter-row">
      <div class="search-wrap">
        <span class="search-ico">
          <svg viewBox="0 0 20 20" fill="currentColor" width="13" height="13"><path fill-rule="evenodd" d="M8 4a4 4 0 100 8 4 4 0 000-8zM2 8a6 6 0 1110.89 3.476l4.817 4.817a1 1 0 01-1.414 1.414l-4.816-4.816A6 6 0 012 8z" clip-rule="evenodd"/></svg>
        </span>
        <input v-model="search" type="text" placeholder="Search by lot, spot, booking ID…" class="search-input" />
      </div>
      <select v-model="sortMode" class="filter-select">
        <option value="newest">Newest First</option>
        <option value="oldest">Oldest First</option>
        <option value="cost-high">Highest Cost</option>
        <option value="cost-low">Lowest Cost</option>
      </select>
    </div>

    <!-- Skeleton -->
    <div v-if="loading" class="records-list">
      <div class="record-skel" v-for="i in 3" :key="i">
        <div class="skel-left"><div class="skel circle"></div></div>
        <div class="skel-right">
          <div class="skel title"></div>
          <div class="skel line"></div>
          <div class="skel line short"></div>
        </div>
      </div>
    </div>

    <!-- Records -->
    <div v-else-if="sortedRecords.length" class="records-list">
      <div class="record-card" v-for="r in sortedRecords" :key="r.id">
        <div class="record-left">
          <div class="record-icon">
            <svg viewBox="0 0 20 20" fill="currentColor" width="18" height="18"><path d="M2 10.5a1.5 1.5 0 113 0v6a1.5 1.5 0 01-3 0v-6zM6 10.333v5.43a2 2 0 001.106 1.79l.05.025A4 4 0 008.943 18h5.416a2 2 0 001.962-1.608l1.2-6A2 2 0 0015.56 8H12V4a2 2 0 00-2-2 1 1 0 00-1 1v.667a4 4 0 01-.8 2.4L6.8 7.933a4 4 0 00-.8 2.4z"/></svg>
          </div>
        </div>

        <div class="record-body">
          <div class="record-top">
            <div class="record-lot">{{ r.lot_name ?? '—' }}</div>
            <span class="record-id mono">#{{ r.id }}</span>
          </div>
          <div class="record-address">{{ r.lot_address ?? '—' }}</div>

          <div class="record-meta-row">
            <span class="meta-chip">
              <svg viewBox="0 0 16 16" fill="currentColor" width="10" height="10"><path d="M6 2a1 1 0 000 2h4a1 1 0 000-2H6zm-2 4a1 1 0 000 2h8a1 1 0 000-2H4zm-1 4a1 1 0 000 2h10a1 1 0 000-2H3z"/></svg>
              Spot {{ r.full_spot_id ?? '—' }}
            </span>
            <span class="meta-chip">
              <svg viewBox="0 0 16 16" fill="currentColor" width="10" height="10"><path fill-rule="evenodd" d="M8 1a7 7 0 100 14A7 7 0 008 1zm.75 4.25a.75.75 0 00-1.5 0v3.5a.75.75 0 001.5 0v-3.5z" clip-rule="evenodd"/></svg>
              {{ formatDuration(r.parking_timestamp, r.leaving_timestamp) }}
            </span>
            <span class="meta-chip cost">
              {{ r.total_cost }} {{ r.currency }}
            </span>
          </div>

          <div class="record-times">
            <div class="time-block">
              <span class="time-label">In</span>
              <span class="time-val mono">{{ formatDate(r.parking_timestamp) }}</span>
            </div>
            <div class="time-sep">→</div>
            <div class="time-block">
              <span class="time-label">Out</span>
              <span class="time-val mono">{{ formatDate(r.leaving_timestamp) }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- No search results -->
    <div v-else-if="!loading && records.length && !sortedRecords.length" class="empty-state">
      No records match "{{ search }}".
    </div>

    <!-- Empty state -->
    <div v-else-if="!loading && !records.length" class="empty-state big">
      <div class="empty-icon">
        <svg viewBox="0 0 48 48" fill="none" width="48" height="48">
          <rect x="6" y="6" width="36" height="36" rx="4" stroke="currentColor" stroke-width="1.5"/>
          <path d="M6 16h36M16 6v10M32 6v10M14 26h8M14 32h14" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
        </svg>
      </div>
      <p>No completed bookings yet.</p>
    </div>

  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'

import { API_BASE_URL } from '@/services/api'

const API_BASE = `${API_BASE_URL}/user`

const loading  = ref(false)
const error    = ref('')
const records  = ref([])
const search   = ref('')
const sortMode = ref('newest')

function authHeaders() {
  return { 'Authorization': `Bearer ${localStorage.getItem('access_token')}` }
}

function formatDate(ts) {
  if (!ts) return '—'
  return new Date(ts).toLocaleString(undefined, { dateStyle: 'short', timeStyle: 'short' })
}

function formatDuration(start, end) {
  if (!start || !end) return '—'
  const diffMs = new Date(end) - new Date(start)
  if (diffMs <= 0) return '—'
  const h = Math.floor(diffMs / 3600000)
  const m = Math.floor((diffMs % 3600000) / 60000)
  return h > 0 ? `${h}h ${m}m` : `${m}m`
}

const totalSpend = computed(() => {
  const sum = records.value.reduce((acc, r) => acc + Number(r.total_cost || 0), 0)
  return sum.toFixed(2)
})

const totalHours = computed(() => {
  let ms = 0
  records.value.forEach(r => {
    if (r.total_hour !== null && r.total_hour !== undefined) {
      ms += Number(r.total_hour) * 3600000
    } else if (r.parking_timestamp && r.leaving_timestamp) {
      ms += new Date(r.leaving_timestamp) - new Date(r.parking_timestamp)
    }
  })
  return (ms / 3600000).toFixed(1)
})

const sortedRecords = computed(() => {
  let list = [...records.value]
  const q = search.value.toLowerCase()
  if (q) list = list.filter(r =>
    r.lot_name?.toLowerCase().includes(q) ||
    r.full_spot_id?.toLowerCase().includes(q) ||
    String(r.id).includes(q)
  )
  if (sortMode.value === 'newest')    list.sort((a,b) => new Date(b.parking_timestamp) - new Date(a.parking_timestamp))
  if (sortMode.value === 'oldest')    list.sort((a,b) => new Date(a.parking_timestamp) - new Date(b.parking_timestamp))
  if (sortMode.value === 'cost-high') list.sort((a,b) => (b.cost_per_unit ?? 0) - (a.cost_per_unit ?? 0))
  if (sortMode.value === 'cost-low')  list.sort((a,b) => (a.cost_per_unit ?? 0) - (b.cost_per_unit ?? 0))
  return list
})

async function fetchHistory() {
  error.value = ''; loading.value = true
  try {
    const res  = await fetch(`${API_BASE}/releasedrecord`, { headers: authHeaders() })
    const data = await res.json()
    if (res.ok) { records.value = data.released_records; return }
    if (res.status === 401) { error.value = 'Session expired.'; return }
    error.value = data.message || 'Failed to load history.'
  } catch { error.value = 'Network error.' }
  finally { loading.value = false }
}

onMounted(fetchHistory)
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500&family=Outfit:wght@300;400;500;600&display=swap');
.booking-history{--surface:#ffffff;--bg:#f4f5f7;--text:#111827;--muted:#6b7280;--border:#e5e7eb;--accent:#c8873a;--danger-col:#dc2626;--font-body:'Outfit','Segoe UI',sans-serif;--font-mono:'JetBrains Mono',monospace;--radius:12px;--radius-sm:6px;}
*{box-sizing:border-box;margin:0;padding:0;}
.booking-history{display:flex;flex-direction:column;gap:18px;font-family:var(--font-body);}

.page-header{display:flex;align-items:flex-start;justify-content:space-between;}
.page-title{font-size:1.5rem;font-weight:600;color:var(--text);}
.page-sub{font-size:.85rem;color:var(--muted);margin-top:2px;}
.btn-icon{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius-sm);padding:8px;cursor:pointer;color:var(--muted);transition:color .2s,background .2s;display:flex;align-items:center;}
.btn-icon:hover:not(:disabled){background:var(--bg);color:var(--text);}
.btn-icon:disabled{opacity:.4;cursor:not-allowed;}

.alert-error{display:flex;align-items:center;gap:8px;background:#fef2f2;border:1px solid #fecaca;color:var(--danger-col);border-radius:var(--radius-sm);padding:12px 16px;font-size:.86rem;}

.stats-bar{display:flex;gap:10px;flex-wrap:wrap;}
.stat-pill{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius-sm);padding:10px 18px;display:flex;flex-direction:column;align-items:center;gap:2px;}
.sp-val{font-size:1.2rem;font-weight:600;color:var(--text);font-family:var(--font-mono);}
.sp-val.accent{color:var(--accent);}
.sp-label{font-size:.65rem;text-transform:uppercase;letter-spacing:.8px;color:var(--muted);}

.filter-row{display:flex;gap:10px;flex-wrap:wrap;align-items:center;}
.search-wrap{position:relative;flex:1;min-width:200px;}
.search-ico{position:absolute;left:10px;top:50%;transform:translateY(-50%);color:var(--muted);display:flex;align-items:center;pointer-events:none;}
.search-input{width:100%;padding:9px 12px 9px 30px;border:1px solid var(--border);border-radius:var(--radius-sm);font-family:var(--font-body);font-size:.88rem;color:var(--text);background:var(--surface);outline:none;transition:border-color .2s;}
.search-input:focus{border-color:var(--accent);}
.filter-select{padding:9px 12px;border:1px solid var(--border);border-radius:var(--radius-sm);font-family:var(--font-body);font-size:.85rem;color:var(--text);background:var(--surface);outline:none;cursor:pointer;}

.records-list{display:flex;flex-direction:column;gap:10px;}
.record-skel{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);padding:18px;display:flex;gap:14px;}
.skel-left{flex-shrink:0;}
.skel{height:12px;background:linear-gradient(90deg,var(--bg) 25%,#e9eaec 50%,var(--bg) 75%);background-size:200% 100%;animation:shimmer 1.4s infinite;border-radius:4px;}
.skel.circle{width:40px;height:40px;border-radius:50%;}
.skel-right{flex:1;display:flex;flex-direction:column;gap:10px;}
.skel.title{height:16px;width:50%;}
.skel.line{width:80%;}
.skel.line.short{width:40%;}
@keyframes shimmer{0%{background-position:200% 0}100%{background-position:-200% 0}}

.record-card{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);padding:16px 18px;display:flex;gap:14px;transition:box-shadow .2s;}
.record-card:hover{box-shadow:0 3px 14px rgba(0,0,0,.06);}
.record-left{flex-shrink:0;}
.record-icon{width:40px;height:40px;border-radius:50%;background:rgba(200,135,58,.1);color:var(--accent);display:flex;align-items:center;justify-content:center;}
.record-body{flex:1;display:flex;flex-direction:column;gap:8px;min-width:0;}
.record-top{display:flex;align-items:center;justify-content:space-between;gap:8px;}
.record-lot{font-size:.95rem;font-weight:600;color:var(--text);}
.record-id{font-size:.72rem;color:var(--muted);}
.record-address{font-size:.75rem;color:var(--muted);}
.record-meta-row{display:flex;gap:6px;flex-wrap:wrap;}
.meta-chip{display:inline-flex;align-items:center;gap:4px;font-size:.72rem;padding:3px 9px;border-radius:100px;background:var(--bg);color:var(--muted);font-family:var(--font-mono);}
.meta-chip.cost{background:rgba(200,135,58,.1);color:var(--accent);font-weight:600;}
.record-times{display:flex;align-items:center;gap:10px;flex-wrap:wrap;}
.time-block{display:flex;flex-direction:column;gap:2px;}
.time-label{font-size:.65rem;text-transform:uppercase;letter-spacing:.8px;color:var(--muted);}
.time-val{font-size:.78rem;color:var(--text);}
.time-sep{color:var(--muted);font-size:.82rem;}
.mono{font-family:var(--font-mono);}

.empty-state{font-size:.85rem;color:var(--muted);}
.empty-state.big{display:flex;flex-direction:column;align-items:center;gap:12px;padding:60px 24px;background:var(--surface);border:1px dashed var(--border);border-radius:var(--radius);text-align:center;}
.empty-icon{color:var(--border);}
</style>