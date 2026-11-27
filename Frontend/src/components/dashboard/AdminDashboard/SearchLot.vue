<template>
  <div class="search-lot">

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
            v-model.trim="lotId"
            type="text"
            placeholder="Enter Parking Lot ID…"
            class="search-input"
            :class="{ invalid: !!error }"
            @keyup.enter="search"
          />
        </div>
        <button class="btn-primary" @click="search" :disabled="loading || !lotId">
          <span v-if="!loading">Search</span>
          <span v-else class="spinner"></span>
        </button>
        <button v-if="result" class="btn-ghost" @click="clear">Clear</button>
      </div>
      <p class="search-hint">
        <svg viewBox="0 0 16 16" fill="currentColor" width="12" height="12"><path fill-rule="evenodd" d="M8 1a7 7 0 100 14A7 7 0 008 1zm.75 4.25a.75.75 0 00-1.5 0v3.5a.75.75 0 001.5 0v-3.5zM8 11.5a.75.75 0 100-1.5.75.75 0 000 1.5z" clip-rule="evenodd"/></svg>
        Searches by lot ID. 
      </p>
    </div>

    <!-- Error state -->
    <div v-if="error" class="alert-error">
      <svg viewBox="0 0 20 20" fill="currentColor" width="16" height="16"><path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clip-rule="evenodd"/></svg>
      {{ error }}
    </div>

    <!-- Loading skeleton -->
    <div v-if="loading" class="result-grid">
      <div class="skel-card" v-for="i in 3" :key="i">
        <div class="skel skel-title"></div>
        <div class="skel skel-line"></div>
        <div class="skel skel-line short"></div>
      </div>
    </div>

    <!-- Result -->
    <div v-if="result && !loading" class="result-wrap">

      <!-- Lot overview -->
      <div class="section-label">Parking Lot</div>
      <div class="lot-header-card">
        <div class="lot-id-badge">#{{ result.parking_lot.id }}</div>
        <div class="lot-main">
          <h2 class="lot-name">{{ result.parking_lot.location_name }}</h2>
          <div class="lot-location">
            <svg viewBox="0 0 20 20" fill="currentColor" width="13" height="13"><path fill-rule="evenodd" d="M5.05 4.05a7 7 0 119.9 9.9L10 18.9l-4.95-4.95a7 7 0 010-9.9zM10 11a2 2 0 100-4 2 2 0 000 4z" clip-rule="evenodd"/></svg>
            {{ result.parking_lot.city }}, {{ result.parking_lot.state }}, {{ result.parking_lot.country }}
          </div>
        </div>
        <div class="lot-status-badge" :class="result.parking_lot.available === 'ACTIVE' ? 'active' : 'inactive'">
          {{ result.parking_lot.available }}
        </div>
      </div>

      <!-- Lot stats -->
      <div class="stats-grid">
        <div class="stat-card" v-for="s in lotStats" :key="s.label">
          <span class="stat-label">{{ s.label }}</span>
          <span class="stat-val">{{ s.value }}</span>
        </div>
      </div>

      <!-- Floors & Spots -->
      <div class="section-label" style="margin-top: 8px;">
        Floors & Spots
        <span class="section-count">{{ result.parking_lot.floors?.length ?? 0 }} floors</span>
      </div>

      <div v-if="result.parking_lot.floors?.length" class="floors-list">
        <div class="floor-card" v-for="floor in result.parking_lot.floors" :key="floor.id">
          <div class="floor-header" @click="toggleFloor(floor.id)">
            <div class="floor-left">
              <span class="floor-name">{{ floor.label ?? `Floor ${floor.floor_id}` }}</span>
              <span class="floor-meta">{{ floor.spots?.length ?? 0 }} spots</span>
            </div>
            <div class="floor-right">
              <div class="mini-bar">
                <div
                  class="mini-bar-fill"
                  :style="{ width: occupancyPct(floor) + '%' }"
                  :class="occupancyClass(floor)"
                ></div>
              </div>
              <span class="floor-available">
                {{ availableSpots(floor) }} / {{ floor.spots?.length ?? 0 }} free
              </span>
              <svg
                viewBox="0 0 20 20" fill="currentColor" width="14" height="14"
                class="chevron" :class="{ open: expandedFloors.includes(floor.id) }"
              >
                <path fill-rule="evenodd" d="M5.293 7.293a1 1 0 011.414 0L10 10.586l3.293-3.293a1 1 0 111.414 1.414l-4 4a1 1 0 01-1.414 0l-4-4a1 1 0 010-1.414z" clip-rule="evenodd"/>
              </svg>
            </div>
          </div>

          <div v-if="expandedFloors.includes(floor.id)" class="spots-grid">
            <div
              v-for="spot in floor.spots"
              :key="spot.id"
              class="spot-chip"
              :class="spot.status === 'SPOT_BOOKED' ? 'occupied' : (spot.available === 'ACTIVE' ? 'free' : 'blocked')"
              :title="`Spot ${spot.spot} — ${spot.status === 'SPOT_BOOKED' ? 'Occupied' : (spot.available === 'ACTIVE' ? 'Free' : 'Unavailable')}`"
            >
              {{ spot.spot }}
            </div>
            <div v-if="!floor.spots?.length" class="no-spots">No spots defined</div>
          </div>
        </div>
      </div>
      <div v-else class="empty-state">No floor data available.</div>

      <!-- Owner -->
      <div class="section-label" style="margin-top: 8px;">Lot Owner</div>
      <div class="user-card">
        <div class="user-avatar">{{ initials(result.user.name) }}</div>
        <div class="user-info">
          <div class="user-name">{{ result.user.name }}</div>
          <div class="user-meta">{{ result.user.email }}</div>
          <div class="user-meta">{{ result.user.phone_no }}</div>
        </div>
        <div class="user-right">
          <span class="role-badge" :class="result.user.user_type === 'PARKING_MERCHANT' ? 'merchant' : 'user'">
            {{ result.user.user_type === 'PARKING_MERCHANT' ? 'Merchant' : 'User' }}
          </span>
          <div class="user-meta muted">{{ result.user.city }}, {{ result.user.country }}</div>
        </div>
      </div>

    </div>

    <!-- Empty state -->
    <div v-if="!result && !loading && !error" class="empty-placeholder">
      <div class="empty-icon">
        <svg viewBox="0 0 48 48" fill="none" width="48" height="48">
          <rect x="4" y="8" width="40" height="32" rx="4" stroke="currentColor" stroke-width="1.5"/>
          <path d="M4 16h40" stroke="currentColor" stroke-width="1.5"/>
          <path d="M14 24h8M14 30h12" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
        </svg>
      </div>
      <p>Enter a lot ID above to look up its details, floors, spots, and owner.</p>
    </div>

  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

import { API_BASE_URL } from '@/services/api'

const API_BASE = `${API_BASE_URL}/admin/searchlot`

const lotId          = ref('')
const loading        = ref(false)
const error          = ref('')
const result         = ref(null)
const expandedFloors = ref([])

function clear() {
  result.value         = null
  error.value          = ''
  lotId.value          = ''
  expandedFloors.value = []
}

function toggleFloor(id) {
  const idx = expandedFloors.value.indexOf(id)
  if (idx === -1) expandedFloors.value.push(id)
  else expandedFloors.value.splice(idx, 1)
}

function initials(name = '') {
  return name.split(' ').slice(0, 2).map(w => w[0]).join('').toUpperCase()
}

function availableSpots(floor) {
  return floor.spots?.filter(s => s.status === 'SPOT_AVAILABLE' && s.available === 'ACTIVE').length ?? 0
}

function occupancyPct(floor) {
  const total = floor.spots?.length ?? 0
  if (!total) return 0
  const occupied = floor.spots.filter(s => s.status === 'SPOT_BOOKED').length
  return Math.round((occupied / total) * 100)
}

function occupancyClass(floor) {
  const pct = occupancyPct(floor)
  if (pct >= 90) return 'danger'
  if (pct >= 60) return 'warning'
  return 'ok'
}

const lotStats = computed(() => {
  if (!result.value) return []
  const lot = result.value.parking_lot
  const floors = lot.floors ?? []
  const allSpots = floors.flatMap(f => f.spots ?? [])
  const totalSpots = allSpots.length
  const occupied   = allSpots.filter(s => s.status === 'SPOT_BOOKED').length
  const available  = allSpots.filter(s => s.status === 'SPOT_AVAILABLE' && s.available === 'ACTIVE').length
  return [
    { label: 'Floors',          value: floors.length },
    { label: 'Total Spots',     value: totalSpots },
    { label: 'Available Spots', value: available },
    { label: 'Occupied Spots',  value: occupied },
    { label: 'Price / Hour',    value: lot.price != null ? lot.price : '—' },
    { label: 'Lot ID',          value: `#${lot.id}` },
  ]
})

async function search() {
  if (!lotId.value) return
  error.value          = ''
  result.value         = null
  expandedFloors.value = []
  loading.value        = true

  try {
    const token = localStorage.getItem('access_token')
    const res = await fetch(
      `${API_BASE}?lot_id=${encodeURIComponent(lotId.value)}`,
      {
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json',
        },
      }
    )
    const data = await res.json()

    if (res.status === 200) {
      result.value = data
      // Auto-expand first floor
      if (data.parking_lot?.floors?.length) {
        expandedFloors.value = [data.parking_lot.floors[0].id]
      }
      return
    }

    if (res.status === 400) { error.value = data.errors ? Object.values(data.errors).flat().join(', ') : data.message; return }
    if (res.status === 401) { error.value = 'Unauthorised. Please log in again.'; return }
    if (res.status === 404) { error.value = `No parking lot found with ID "${lotId.value}".`; return }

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

.search-lot {
  --surface: #ffffff;
  --bg: #f4f5f7;
  --text: #111827;
  --muted: #6b7280;
  --border: #e5e7eb;
  --accent: #c8873a;
  --danger-col: #dc2626;
  --ok-col: #16a34a;
  --warning-col: #d97706;
  --font-body: 'Outfit', 'Segoe UI', sans-serif;
  --font-mono: 'JetBrains Mono', monospace;
  --radius: 10px;
  --radius-sm: 6px;
}

* { box-sizing: border-box; margin: 0; padding: 0; }

.search-lot {
  display: flex;
  flex-direction: column;
  gap: 16px;
  font-family: var(--font-body);
}

/* Search card */
.search-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 20px 24px 16px;
}
.search-row {
  display: flex;
  gap: 10px;
  align-items: center;
  flex-wrap: wrap;
}
.search-input-wrap {
  position: relative;
  flex: 1;
  min-width: 200px;
}
.search-ico {
  position: absolute;
  left: 12px; top: 50%;
  transform: translateY(-50%);
  color: var(--muted);
  display: flex; align-items: center;
  pointer-events: none;
}
.search-input {
  width: 100%;
  padding: 10px 14px 10px 38px;
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  font-family: var(--font-mono);
  font-size: 0.88rem;
  color: var(--text);
  background: var(--bg);
  outline: none;
  transition: border-color 0.2s, box-shadow 0.2s;
}
.search-input:focus {
  border-color: var(--accent);
  box-shadow: 0 0 0 3px rgba(200,135,58,0.1);
  background: var(--surface);
}
.search-input.invalid { border-color: var(--danger-col); }

.search-hint {
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 0.75rem;
  color: var(--muted);
  margin-top: 10px;
  font-family: var(--font-mono);
}

/* Buttons */
.btn-primary {
  padding: 10px 20px;
  background: var(--text);
  color: #fff;
  border: none;
  border-radius: var(--radius-sm);
  font-family: var(--font-body);
  font-size: 0.9rem;
  font-weight: 500;
  cursor: pointer;
  transition: background 0.2s, transform 0.15s;
  display: flex; align-items: center; gap: 6px;
  white-space: nowrap;
  min-width: 88px;
  justify-content: center;
}
.btn-primary:hover:not(:disabled) { background: var(--accent); transform: translateY(-1px); }
.btn-primary:disabled { opacity: 0.45; cursor: not-allowed; }

.btn-ghost {
  padding: 10px 16px;
  background: transparent;
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  font-family: var(--font-body);
  font-size: 0.88rem;
  color: var(--text);
  cursor: pointer;
  transition: background 0.15s;
  white-space: nowrap;
}
.btn-ghost:hover { background: var(--bg); }

/* Spinner */
.spinner {
  width: 16px; height: 16px;
  border: 2px solid rgba(255,255,255,0.3);
  border-top-color: #fff;
  border-radius: 50%;
  animation: spin 0.7s linear infinite;
  display: inline-block;
}
@keyframes spin { to { transform: rotate(360deg); } }

/* Error alert */
.alert-error {
  display: flex;
  align-items: center;
  gap: 8px;
  background: #fef2f2;
  border: 1px solid #fecaca;
  color: var(--danger-col);
  border-radius: var(--radius-sm);
  padding: 12px 16px;
  font-size: 0.86rem;
}

/* Skeleton */
.skel-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.result-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 12px;
}
.skel {
  height: 12px;
  background: linear-gradient(90deg, var(--bg) 25%, #e9eaec 50%, var(--bg) 75%);
  background-size: 200% 100%;
  animation: shimmer 1.4s infinite;
  border-radius: 4px;
}
.skel-title { height: 18px; width: 60%; }
.skel-line  { height: 12px; width: 85%; }
.skel-line.short { width: 50%; }
@keyframes shimmer {
  0%   { background-position: 200% 0; }
  100% { background-position: -200% 0; }
}

/* Section labels */
.section-label {
  font-size: 0.7rem;
  font-weight: 600;
  letter-spacing: 1.5px;
  text-transform: uppercase;
  color: var(--muted);
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 2px;
}
.section-count {
  background: var(--bg);
  border: 1px solid var(--border);
  color: var(--muted);
  font-size: 0.68rem;
  padding: 2px 8px;
  border-radius: 100px;
  letter-spacing: 0;
  text-transform: none;
  font-weight: 400;
}

/* Result wrap */
.result-wrap { display: flex; flex-direction: column; gap: 12px; }

/* Lot header */
.lot-header-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 18px 22px;
  display: flex;
  align-items: center;
  gap: 16px;
  flex-wrap: wrap;
}
.lot-id-badge {
  background: var(--bg);
  border: 1px solid var(--border);
  color: var(--muted);
  font-family: var(--font-mono);
  font-size: 0.82rem;
  padding: 6px 12px;
  border-radius: var(--radius-sm);
  white-space: nowrap;
}
.lot-main { flex: 1; }
.lot-name {
  font-size: 1.15rem;
  font-weight: 600;
  color: var(--text);
  margin-bottom: 4px;
}
.lot-location {
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 0.83rem;
  color: var(--muted);
}
.lot-status-badge {
  padding: 5px 14px;
  border-radius: 100px;
  font-size: 0.75rem;
  font-weight: 600;
  white-space: nowrap;
}
.lot-status-badge.active   { background: #dcfce7; color: #15803d; }
.lot-status-badge.inactive { background: #fee2e2; color: #b91c1c; }

/* Stats grid */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
  gap: 10px;
}
.stat-card {
  background: var(--bg);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 14px 16px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.stat-label {
  font-size: 0.7rem;
  color: var(--muted);
  text-transform: uppercase;
  letter-spacing: 0.8px;
  font-weight: 500;
}
.stat-val {
  font-size: 1.3rem;
  font-weight: 600;
  color: var(--text);
  font-family: var(--font-mono);
}

/* Floors */
.floors-list { display: flex; flex-direction: column; gap: 8px; }
.floor-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  overflow: hidden;
}
.floor-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 14px 18px;
  cursor: pointer;
  user-select: none;
  transition: background 0.15s;
  gap: 12px;
}
.floor-header:hover { background: var(--bg); }
.floor-left { display: flex; align-items: center; gap: 10px; }
.floor-name { font-size: 0.9rem; font-weight: 500; color: var(--text); }
.floor-meta { font-size: 0.75rem; color: var(--muted); font-family: var(--font-mono); }
.floor-right {
  display: flex;
  align-items: center;
  gap: 12px;
}
.mini-bar {
  width: 60px; height: 6px;
  background: var(--bg);
  border-radius: 3px;
  overflow: hidden;
}
.mini-bar-fill {
  height: 100%;
  border-radius: 3px;
  transition: width 0.4s ease;
}
.mini-bar-fill.ok      { background: var(--ok-col); }
.mini-bar-fill.warning { background: var(--warning-col); }
.mini-bar-fill.danger  { background: var(--danger-col); }
.floor-available { font-size: 0.75rem; color: var(--muted); font-family: var(--font-mono); white-space: nowrap; }
.chevron { color: var(--muted); transition: transform 0.2s; }
.chevron.open { transform: rotate(180deg); }

.spots-grid {
  padding: 12px 18px 16px;
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  border-top: 1px solid var(--border);
}
.spot-chip {
  padding: 4px 10px;
  border-radius: var(--radius-sm);
  font-size: 0.75rem;
  font-family: var(--font-mono);
  font-weight: 500;
  cursor: default;
}
.spot-chip.free     { background: #dcfce7; color: #15803d; }
.spot-chip.occupied { background: #fee2e2; color: #b91c1c; }
.spot-chip.blocked  { background: #f1f3f5; color: #64707a; }
.no-spots { font-size: 0.82rem; color: var(--muted); }

/* Owner card */
.user-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 16px 20px;
  display: flex;
  align-items: center;
  gap: 16px;
  flex-wrap: wrap;
}
.user-avatar {
  width: 42px; height: 42px;
  border-radius: 50%;
  background: rgba(200,135,58,0.15);
  color: var(--accent);
  display: flex; align-items: center; justify-content: center;
  font-weight: 600;
  font-size: 0.9rem;
  flex-shrink: 0;
}
.user-info { flex: 1; min-width: 140px; display: flex; flex-direction: column; gap: 3px; }
.user-name { font-size: 0.95rem; font-weight: 500; color: var(--text); }
.user-meta { font-size: 0.8rem; color: var(--muted); font-family: var(--font-mono); }
.user-right { display: flex; flex-direction: column; align-items: flex-end; gap: 6px; }
.role-badge {
  font-size: 0.72rem;
  font-weight: 600;
  padding: 3px 10px;
  border-radius: 100px;
}
.role-badge.merchant { background: #ede9fe; color: #6d28d9; }
.role-badge.user     { background: #dbeafe; color: #1d4ed8; }
.user-meta.muted { font-size: 0.75rem; color: var(--muted); }

/* Empty state */
.empty-state { font-size: 0.85rem; color: var(--muted); padding: 20px 0; }
.empty-placeholder {
  background: var(--surface);
  border: 1px dashed var(--border);
  border-radius: var(--radius);
  padding: 48px 24px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  text-align: center;
  color: var(--muted);
  font-size: 0.88rem;
  line-height: 1.6;
}
.empty-icon { color: var(--border); }

@media (max-width: 600px) {
  .stats-grid { grid-template-columns: repeat(2, 1fr); }
  .lot-header-card { flex-direction: column; align-items: flex-start; }
  .floor-right { gap: 8px; }
  .mini-bar { display: none; }
}
</style>