<template>
  <div class="booking-view">

    <!-- Header -->
    <div class="dash-header">
      <div>
        <h1 class="dash-title">Find Parking</h1>
        <p class="dash-sub">Available spots near you</p>
      </div>
      <button class="btn-icon" @click="searchNearby" :disabled="loading" title="Search">
        <svg viewBox="0 0 20 20" fill="currentColor" width="16" height="16">
          <path fill-rule="evenodd" d="M8 4a4 4 0 100 8 4 4 0 000-8zM2 8a6 6 0 1110.89 3.476l4.817 4.817a1 1 0 01-1.414 1.414l-4.816-4.816A6 6 0 012 8z" clip-rule="evenodd"/>
        </svg>
      </button>
    </div>

    <!-- Search filters -->
    <div class="search-panel">
      <div class="field-row">
        <div class="field">
          <label>Search Radius (km)</label>
          <input v-model.number="searchForm.radius_km" type="number" min="1" max="50" class="input-field" />
        </div>
        <button class="btn-search" @click="searchNearby" :disabled="loading">
          <span v-if="!loading">Search</span>
          <span v-else class="spinner sm white"></span>
        </button>
      </div>
    </div>

    <!-- Error -->
    <div v-if="error" class="alert-error">
      <svg viewBox="0 0 20 20" fill="currentColor" width="16" height="16"><path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clip-rule="evenodd"/></svg>
      {{ error }}
    </div>

    <!-- Skeleton -->
    <div v-if="loading" class="lot-grid">
      <div class="lot-skel" v-for="i in 3" :key="i">
        <div class="skel title"></div>
        <div class="skel line"></div>
        <div class="skel line short"></div>
        <div class="skel-tags"><div class="skel tag" v-for="j in 4" :key="j"></div></div>
      </div>
    </div>

    <!-- Results -->
    <div v-else-if="lots.length" class="results-section">
      <div class="results-header">
        <p class="results-count">{{ lots.length }} parking lot{{ lots.length !== 1 ? 's' : '' }} found</p>
        <p v-if="conversionApplied" class="conversion-note">
          <svg viewBox="0 0 16 16" fill="currentColor" width="12" height="12"><path d="M8 2a.5.5 0 01.5.5v5h5a.5.5 0 010 1h-5v5a.5.5 0 01-1 0v-5h-5a.5.5 0 010-1h5v-5A.5.5 0 018 2z"/></svg>
          Prices converted to your currency
        </p>
      </div>

      <div class="lot-grid">
        <div class="lot-card" v-for="lot in lots" :key="lot.lot_id">
          <div class="lot-header">
            <div class="lot-title">{{ lot.location_name }}</div>
            <div class="price-badge">
              <span class="price-val">{{ lot.converted_price }}</span>
              <span class="price-unit">{{ lot.user_currency }}/hr</span>
            </div>
          </div>

          <div class="lot-address">{{ lot.address }}</div>

          <div class="lot-stats">
            <div class="stat-pill">
              <svg viewBox="0 0 16 16" fill="currentColor" width="12" height="12"><path fill-rule="evenodd" d="M8 1a4.5 4.5 0 100 9 4.5 4.5 0 000-9zM2 5.5a6 6 0 1110.89 3.476l4.817 4.817a1 1 0 01-1.414 1.414l-4.816-4.816A6 6 0 012 5.5z" clip-rule="evenodd"/></svg>
              {{ lot.distance_km }} km
            </div>
            <div class="stat-pill">
              <svg viewBox="0 0 16 16" fill="currentColor" width="12" height="12"><path fill-rule="evenodd" d="M8 1a7 7 0 100 14A7 7 0 008 1zm.75 4.25a.75.75 0 00-1.5 0v3.5a.75.75 0 001.5 0v-3.5zM8 11.5a.75.75 0 100-1.5.75.75 0 000 1.5z" clip-rule="evenodd"/></svg>
              {{ lot.eta_minutes }} min
            </div>
            <div class="stat-pill success">
              <svg viewBox="0 0 16 16" fill="currentColor" width="12" height="12"><path d="M2 4a2 2 0 012-2h8a2 2 0 012 2v8a2 2 0 01-2 2H4a2 2 0 01-2-2V4zm2-1a1 1 0 00-1 1v8a1 1 0 001 1h8a1 1 0 001-1V4a1 1 0 00-1-1H4z"/></svg>
              {{ lot.available_spots }} spot{{ lot.available_spots !== 1 ? 's' : '' }}
            </div>
          </div>

          <div v-if="lot.exchange_rate !== 1" class="exchange-info">
            <span class="ex-label">Original price:</span>
            <span class="ex-val mono">{{ lot.original_price }} {{ lot.original_currency }}</span>
            <span class="ex-rate">({{ lot.exchange_rate }}x)</span>
          </div>

          <button class="btn-book" @click="selectLot(lot)">View Floors & Book</button>
        </div>
      </div>
    </div>

    <!-- Empty -->
    <div v-else-if="!loading && searchPerformed" class="empty-state">
      <div class="empty-icon">
        <svg viewBox="0 0 48 48" fill="none" width="48" height="48">
          <circle cx="20" cy="20" r="10" stroke="currentColor" stroke-width="1.5"/>
          <path d="M27 27l8 8" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
        </svg>
      </div>
      <p>No parking lots found within {{ searchForm.radius_km }} km.</p>
      <button class="btn-ghost" @click="searchForm.radius_km += 5; searchNearby()">Expand Search Radius</button>
    </div>

    <!-- Lot detail modal -->
    <div v-if="selectedLot" class="modal-backdrop" @click.self="selectedLot = null">
      <div class="modal large">
        <div class="modal-header">
          <h3>{{ selectedLot.location_name }}</h3>
          <button class="modal-close" @click="selectedLot = null">×</button>
        </div>
        <div class="modal-body">
          <div class="lot-detail-info">
            <p class="detail-address">{{ selectedLot.address }}</p>
            <div class="detail-stats">
              <div class="detail-stat">
                <span class="ds-label">Distance</span>
                <span class="ds-val mono">{{ selectedLot.distance_km }} km</span>
              </div>
              <div class="detail-stat">
                <span class="ds-label">ETA</span>
                <span class="ds-val mono">{{ selectedLot.eta_minutes }} min</span>
              </div>
              <div class="detail-stat">
                <span class="ds-label">Price</span>
                <span class="ds-val mono accent">{{ selectedLot.converted_price }} {{ selectedLot.user_currency }}/hr</span>
              </div>
            </div>
          </div>

          <div v-if="loadingFloors" class="floors-loading">
            <div class="spinner sm"></div>
            <span>Loading floors...</span>
          </div>

          <div v-else-if="floorsError" class="alert-error sm">{{ floorsError }}</div>

          <div v-else-if="floors.length" class="floors-list">
            <h4 class="floors-title">Select Floor & Spot</h4>
            <div class="floor-item" v-for="floor in floors" :key="floor.floor_id">
              <div class="floor-info">
                <div class="floor-name">Floor {{ floor.floor_number }}</div>
                <div class="floor-available">{{ floor.available_spots }} available</div>
              </div>
              <button class="btn-select-floor" @click="selectFloor(floor)" :disabled="floor.available_spots === 0">
                {{ floor.available_spots > 0 ? 'Select' : 'Full' }}
              </button>
            </div>
          </div>

          <div v-else class="empty-state sm">
            <p>No floors available</p>
          </div>
        </div>
      </div>
    </div>

    <!-- Spot selection modal -->
    <div v-if="selectedFloor" class="modal-backdrop" @click.self="selectedFloor = null">
      <div class="modal large">
        <div class="modal-header">
          <h3>Floor {{ selectedFloor.floor_number }} – Select Spot</h3>
          <button class="modal-close" @click="selectedFloor = null">×</button>
        </div>
        <div class="modal-body">

          <div v-if="loadingSpots" class="floors-loading">
            <div class="spinner sm"></div>
            <span>Loading spots...</span>
          </div>

          <div v-else-if="spotsError" class="alert-error sm">{{ spotsError }}</div>

          <div v-else-if="spots.length" class="spots-grid">
            <button 
              v-for="spot in spots" 
              :key="spot.spot_id"
              class="spot-button"
              :class="{ booked: spot.status === 'BOOKED', selected: selectedSpot?.spot_id === spot.spot_id }"
              @click="selectSpot(spot)"
              :disabled="spot.status === 'BOOKED'"
            >
              <div class="spot-number">{{ spot.spot_number }}</div>
              <div class="spot-status">{{ spot.status === 'AVAILABLE' ? 'Free' : 'Taken' }}</div>
            </button>
          </div>

          <div v-else class="empty-state sm">
            <p>No spots available</p>
          </div>

          <div v-if="selectedSpot" class="booking-form">
            <h4 class="form-title">Booking Details</h4>
            <div class="field-row">
              <div class="field">
                <label>Parking Time</label>
                <input v-model="bookingForm.parking_timestamp" type="datetime-local" class="modal-input" />
              </div>
              <div class="field">
                <label>Leaving Time</label>
                <input v-model="bookingForm.leaving_timestamp" type="datetime-local" class="modal-input" />
              </div>
            </div>
            <div v-if="bookingError" class="alert-error sm">{{ bookingError }}</div>
            <div v-if="bookingSuccess" class="alert-success">{{ bookingSuccess }}</div>
            <button class="btn-primary full" @click="confirmBooking" :disabled="bookingLoading">
              <span v-if="!bookingLoading">Confirm Booking</span>
              <span v-else class="spinner sm white"></span>
            </button>
          </div>

        </div>
      </div>
    </div>

  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'

import { API_BASE_URL } from '@/services/api'

const API_BASE = `${API_BASE_URL}/user`

const emit = defineEmits(['booking-success'])

const loading = ref(false)
const error = ref('')
const lots = ref([])
const conversionApplied = ref(false)
const searchPerformed = ref(false)

const searchForm = ref({ radius_km: 5 })

const selectedLot = ref(null)
const loadingFloors = ref(false)
const floorsError = ref('')
const floors = ref([])

const selectedFloor = ref(null)
const loadingSpots = ref(false)
const spotsError = ref('')
const spots = ref([])

const selectedSpot = ref(null)
const bookingForm = ref({
  parking_timestamp: '',
  leaving_timestamp: ''
})
const bookingLoading = ref(false)
const bookingError = ref('')
const bookingSuccess = ref('')

function authHeaders() {
  return { 
    'Authorization': `Bearer ${localStorage.getItem('access_token')}`, 
    'Content-Type': 'application/json' 
  }
}

async function searchNearby() {
  error.value = ''
  loading.value = true
  searchPerformed.value = true

  try {
    const params = new URLSearchParams({ radius_km: String(searchForm.value.radius_km) })
    const res = await fetch(`${API_BASE}/booking?${params}`, {
      headers: authHeaders()
    })
    const data = await res.json()

    if (res.ok) {
      lots.value = data.parking_lots || []
      conversionApplied.value = Boolean(data.conversion)
      return
    }

    if (res.status === 401) {
      error.value = 'Session expired. Please log in again.'
      return
    }

    error.value = data.message || 'Search failed.'
  } catch {
    error.value = 'Network error.'
  } finally {
    loading.value = false
  }
}

async function selectLot(lot) {
  selectedLot.value = lot
  floorsError.value = ''
  loadingFloors.value = true
  floors.value = []

  try {
    const res = await fetch(`${API_BASE}/lots/${lot.lot_id}/floors`, {
      headers: authHeaders()
    })
    const data = await res.json()

    if (res.ok) {
      floors.value = data.floors || []
      return
    }

    floorsError.value = data.message || 'Failed to load floors.'
  } catch {
    floorsError.value = 'Network error.'
  } finally {
    loadingFloors.value = false
  }
}

async function selectFloor(floor) {
  selectedFloor.value = floor
  spotsError.value = ''
  loadingSpots.value = true
  spots.value = []

  try {
    const res = await fetch(`${API_BASE}/lots/${selectedLot.value.lot_id}/floors/${floor.floor_id}/spots`, {
      headers: authHeaders()
    })
    const data = await res.json()

    if (res.ok) {
      spots.value = data.spots || []
      return
    }

    spotsError.value = data.message || 'Failed to load spots.'
  } catch {
    spotsError.value = 'Network error.'
  } finally {
    loadingSpots.value = false
  }
}

function selectSpot(spot) {
  if (spot.status === 'BOOKED') return
  selectedSpot.value = spot

  const now = new Date()
  now.setSeconds(0, 0)
  now.setMinutes(now.getMinutes() + 1)
  const leaving = new Date(now.getTime() + 2 * 60 * 60 * 1000) // +2hrs default

  bookingForm.value.parking_timestamp = toLocalDateTimeInput(now)
  bookingForm.value.leaving_timestamp = toLocalDateTimeInput(leaving)
}

function toLocalDateTimeInput(date) {
  return new Date(date.getTime() - date.getTimezoneOffset() * 60000)
    .toISOString()
    .slice(0, 16)
}

async function confirmBooking() {
  bookingError.value = ''
  bookingSuccess.value = ''

  if (!bookingForm.value.parking_timestamp || !bookingForm.value.leaving_timestamp) {
    bookingError.value = 'Please select both parking and leaving times.'
    return
  }

  const parkingTime = new Date(bookingForm.value.parking_timestamp)
  const leavingTime = new Date(bookingForm.value.leaving_timestamp)
  if (parkingTime < new Date() || leavingTime <= parkingTime) {
    bookingError.value = 'Choose a future parking time and a later leaving time.'
    return
  }

  bookingLoading.value = true

  try {
    const res = await fetch(`${API_BASE}/booking`, {
      method: 'POST',
      headers: authHeaders(),
      body: JSON.stringify({
        lot_id: selectedLot.value.lot_id,
        floor_id: selectedFloor.value.floor_id,
        spot_id: selectedSpot.value.spot_id,
        parking_timestamp: new Date(bookingForm.value.parking_timestamp).toISOString(),
        leaving_timestamp: new Date(bookingForm.value.leaving_timestamp).toISOString(),
        timezone: Intl.DateTimeFormat().resolvedOptions().timeZone
      })
    })
    const data = await res.json()

    if (res.ok) {
      bookingSuccess.value = `Booking confirmed! Spot ${data.booking.spot}`
      setTimeout(() => {
        selectedSpot.value = null
        selectedFloor.value = null
        selectedLot.value = null
        emit('booking-success')
      }, 2000)
      return
    }

    bookingError.value = data.message || (data.errors ? Object.values(data.errors).flat().join(', ') : 'Booking failed.')
  } catch {
    bookingError.value = 'Network error.'
  } finally {
    bookingLoading.value = false
  }
}

onMounted(() => {
  // Auto-search on mount with default radius
  searchNearby()
})
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500&family=Outfit:wght@300;400;500;600&display=swap');
.booking-view {
  --surface:#ffffff; --bg:#f4f5f7; --text:#111827; --muted:#6b7280;
  --border:#e5e7eb; --accent:#c8873a; --danger-col:#dc2626; --ok-col:#16a34a;
  --font-body:'Outfit','Segoe UI',sans-serif; --font-mono:'JetBrains Mono',monospace;
  --radius:12px; --radius-sm:6px;
}
*{box-sizing:border-box;margin:0;padding:0;}
.booking-view{display:flex;flex-direction:column;gap:20px;font-family:var(--font-body);}

.dash-header{display:flex;align-items:flex-start;justify-content:space-between;}
.dash-title{font-size:1.5rem;font-weight:600;color:var(--text);}
.dash-sub{font-size:.85rem;color:var(--muted);margin-top:2px;}
.btn-icon{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius-sm);padding:8px;cursor:pointer;color:var(--muted);transition:color .2s,background .2s;display:flex;align-items:center;}
.btn-icon:hover:not(:disabled){background:var(--bg);color:var(--text);}
.btn-icon:disabled{opacity:.4;cursor:not-allowed;}

.search-panel{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);padding:20px;}
.field-row{display:flex;gap:12px;align-items:flex-end;}
.field{flex:1;display:flex;flex-direction:column;gap:6px;}
.field label{font-size:.72rem;font-weight:600;letter-spacing:1px;text-transform:uppercase;color:var(--muted);}
.input-field{padding:10px 12px;border:1px solid var(--border);border-radius:var(--radius-sm);font-family:var(--font-body);font-size:.9rem;color:var(--text);background:var(--bg);outline:none;transition:border-color .2s;}
.input-field:focus{border-color:var(--accent);}
.btn-search{padding:10px 24px;background:var(--text);color:#fff;border:none;border-radius:var(--radius-sm);font-family:var(--font-body);font-size:.9rem;font-weight:500;cursor:pointer;transition:background .2s;display:flex;align-items:center;justify-content:center;min-width:100px;}
.btn-search:hover:not(:disabled){background:var(--accent);}
.btn-search:disabled{opacity:.5;cursor:not-allowed;}

.alert-error{display:flex;align-items:center;gap:8px;background:#fef2f2;border:1px solid #fecaca;color:var(--danger-col);border-radius:var(--radius-sm);padding:12px 16px;font-size:.86rem;}
.alert-error.sm{font-size:.82rem;padding:10px 12px;}
.alert-success{background:#f0fdf4;border:1px solid #bbf7d0;color:var(--ok-col);border-radius:var(--radius-sm);padding:10px 12px;font-size:.82rem;}

.results-section{display:flex;flex-direction:column;gap:16px;}
.results-header{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px;}
.results-count{font-size:.88rem;font-weight:500;color:var(--text);}
.conversion-note{display:flex;align-items:center;gap:6px;font-size:.75rem;color:var(--muted);background:var(--bg);padding:4px 10px;border-radius:100px;}

.lot-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:16px;}
.lot-skel{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);padding:20px;display:flex;flex-direction:column;gap:10px;}
.skel{height:12px;background:linear-gradient(90deg,var(--bg) 25%,#e9eaec 50%,var(--bg) 75%);background-size:200% 100%;animation:shimmer 1.4s infinite;border-radius:4px;}
.skel.title{height:18px;width:60%;}
.skel.line{width:80%;}
.skel.line.short{width:45%;}
.skel-tags{display:flex;gap:8px;}
.skel.tag{height:26px;width:80px;border-radius:100px;}
@keyframes shimmer{0%{background-position:200% 0}100%{background-position:-200% 0}}

.lot-card{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);padding:20px;display:flex;flex-direction:column;gap:14px;transition:box-shadow .2s,border-color .2s;}
.lot-card:hover{box-shadow:0 4px 20px rgba(0,0,0,.07);border-color:var(--accent);}

.lot-header{display:flex;align-items:flex-start;justify-content:space-between;gap:12px;}
.lot-title{font-size:1rem;font-weight:600;color:var(--text);line-height:1.3;}
.price-badge{display:flex;flex-direction:column;align-items:flex-end;background:linear-gradient(135deg,var(--accent),#d4a05a);padding:8px 12px;border-radius:var(--radius-sm);color:#fff;}
.price-val{font-size:1.1rem;font-weight:600;font-family:var(--font-mono);}
.price-unit{font-size:.68rem;text-transform:uppercase;letter-spacing:.5px;opacity:.9;}

.lot-address{font-size:.78rem;color:var(--muted);line-height:1.4;}

.lot-stats{display:flex;gap:8px;flex-wrap:wrap;}
.stat-pill{display:flex;align-items:center;gap:5px;background:var(--bg);padding:6px 10px;border-radius:100px;font-size:.75rem;color:var(--muted);font-weight:500;}
.stat-pill.success{background:#dcfce7;color:#15803d;}

.exchange-info{display:flex;align-items:center;gap:6px;font-size:.75rem;background:var(--bg);padding:8px 12px;border-radius:var(--radius-sm);}
.ex-label{color:var(--muted);}
.ex-val{color:var(--text);}
.ex-rate{color:var(--muted);font-style:italic;}

.btn-book{width:100%;padding:11px;background:var(--text);color:#fff;border:none;border-radius:var(--radius-sm);font-family:var(--font-body);font-size:.9rem;font-weight:500;cursor:pointer;transition:background .2s;}
.btn-book:hover{background:var(--accent);}

.empty-state{display:flex;flex-direction:column;align-items:center;gap:14px;padding:60px 24px;background:var(--surface);border:1px dashed var(--border);border-radius:var(--radius);text-align:center;color:var(--muted);font-size:.88rem;}
.empty-state.sm{padding:40px 20px;}
.empty-icon{color:var(--border);}
.btn-primary{padding:10px 22px;background:var(--text);color:#fff;border:none;border-radius:var(--radius-sm);font-family:var(--font-body);font-size:.9rem;font-weight:500;cursor:pointer;transition:background .2s;}
.btn-primary:hover:not(:disabled){background:var(--accent);}
.btn-primary:disabled{opacity:.5;cursor:not-allowed;}
.btn-primary.full{width:100%;}
.btn-ghost{padding:10px 16px;background:transparent;border:1px solid var(--border);border-radius:var(--radius-sm);font-family:var(--font-body);font-size:.88rem;color:var(--text);cursor:pointer;transition:background .15s;}
.btn-ghost:hover{background:var(--bg);}

/* Modal */
.modal-backdrop{position:fixed;inset:0;background:rgba(0,0,0,.4);display:flex;align-items:center;justify-content:center;z-index:200;padding:16px;}
.modal{background:var(--surface);border-radius:var(--radius);width:100%;max-width:440px;box-shadow:0 20px 60px rgba(0,0,0,.15);overflow:hidden;max-height:90vh;display:flex;flex-direction:column;}
.modal.large{max-width:600px;}
.modal-header{display:flex;align-items:center;justify-content:space-between;padding:18px 22px;border-bottom:1px solid var(--border);}
.modal-header h3{font-size:1rem;font-weight:600;color:var(--text);}
.modal-close{background:none;border:none;font-size:1.4rem;color:var(--muted);cursor:pointer;line-height:1;padding:2px 6px;}
.modal-close:hover{color:var(--text);}
.modal-body{padding:20px 22px;display:flex;flex-direction:column;gap:16px;overflow-y:auto;}

.lot-detail-info{display:flex;flex-direction:column;gap:12px;}
.detail-address{font-size:.88rem;color:var(--text);line-height:1.5;}
.detail-stats{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;}
.detail-stat{display:flex;flex-direction:column;gap:4px;background:var(--bg);padding:10px;border-radius:var(--radius-sm);}
.ds-label{font-size:.7rem;text-transform:uppercase;letter-spacing:.6px;color:var(--muted);font-weight:500;}
.ds-val{font-size:.88rem;color:var(--text);font-weight:500;}

.floors-loading{display:flex;align-items:center;justify-content:center;gap:10px;padding:30px;color:var(--muted);font-size:.88rem;}

.floors-list{display:flex;flex-direction:column;gap:10px;}
.floors-title{font-size:.9rem;font-weight:600;color:var(--text);margin-bottom:4px;}
.floor-item{display:flex;align-items:center;justify-content:space-between;background:var(--bg);border:1px solid var(--border);padding:14px 16px;border-radius:var(--radius-sm);transition:border-color .2s;}
.floor-item:hover{border-color:var(--accent);}
.floor-info{display:flex;flex-direction:column;gap:3px;}
.floor-name{font-size:.88rem;font-weight:500;color:var(--text);}
.floor-available{font-size:.75rem;color:var(--muted);}
.btn-select-floor{padding:8px 16px;background:var(--text);color:#fff;border:none;border-radius:var(--radius-sm);font-family:var(--font-body);font-size:.82rem;font-weight:500;cursor:pointer;transition:background .2s;}
.btn-select-floor:hover:not(:disabled){background:var(--accent);}
.btn-select-floor:disabled{opacity:.4;cursor:not-allowed;background:var(--muted);}

.spots-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(90px,1fr));gap:10px;max-height:300px;overflow-y:auto;padding:4px;}
.spot-button{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px;background:var(--bg);border:2px solid var(--border);padding:16px 10px;border-radius:var(--radius-sm);cursor:pointer;transition:all .2s;}
.spot-button:hover:not(:disabled):not(.booked){border-color:var(--accent);background:#fff;}
.spot-button.selected{border-color:var(--accent);background:#fffbf5;box-shadow:0 0 0 3px rgba(200,135,58,.1);}
.spot-button.booked{opacity:.4;cursor:not-allowed;background:#f9fafb;}
.spot-number{font-family:var(--font-mono);font-size:.9rem;font-weight:600;color:var(--text);}
.spot-status{font-size:.68rem;text-transform:uppercase;letter-spacing:.5px;color:var(--muted);}

.booking-form{display:flex;flex-direction:column;gap:14px;background:var(--bg);padding:16px;border-radius:var(--radius);border:1px solid var(--border);}
.form-title{font-size:.88rem;font-weight:600;color:var(--text);}
.modal-input{padding:10px 12px;border:1px solid var(--border);border-radius:var(--radius-sm);font-family:var(--font-body);font-size:.9rem;color:var(--text);background:var(--surface);outline:none;transition:border-color .2s;}
.modal-input:focus{border-color:var(--accent);}

.mono{font-family:var(--font-mono);}
.accent{color:var(--accent);font-weight:600;}

.spinner{display:inline-block;border-radius:50%;animation:spin .7s linear infinite;}
.spinner.sm{width:14px;height:14px;border:2px solid rgba(0,0,0,.2);border-top-color:var(--text);}
.spinner.sm.white{border-color:rgba(255,255,255,.3);border-top-color:#fff;}
@keyframes spin{to{transform:rotate(360deg)}}
</style>