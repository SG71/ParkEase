<template>
  <div class="merchant-page">
    <header class="topbar">
      <router-link class="brand" to="/">
        <span class="brand-mark">P</span>
        <span>Park<span>Ease</span></span>
      </router-link>
      <div class="topbar-actions">
        <span class="portal-label">Merchant workspace</span>
        <button class="sign-out" type="button" @click="logout">Sign out</button>
      </div>
    </header>

    <main class="content">
      <section class="page-intro">
        <div>
          <p class="eyebrow">PARKING OPERATIONS</p>
          <h1>Your parking network</h1>
          <p class="intro-copy">Create and manage your locations, pricing, floors, and capacity.</p>
        </div>
        <button class="refresh-button" type="button" :disabled="loading" @click="loadLots">
          {{ loading ? 'Refreshing…' : 'Refresh locations' }}
        </button>
      </section>

      <div v-if="notice" class="notice" :class="{ success: noticeType === 'success' }" role="status">
        {{ notice }}
        <button type="button" aria-label="Dismiss message" @click="notice = ''">×</button>
      </div>

      <div class="workspace">
        <section class="panel create-panel">
          <div class="section-heading">
            <div>
              <p class="eyebrow">GET STARTED</p>
              <h2>Add a parking location</h2>
            </div>
            <span class="step-badge">01</span>
          </div>

          <form class="create-form" @submit.prevent="createLot">
            <label class="field wide">
              <span>Location name</span>
              <input v-model.trim="createForm.location_name" required maxlength="120" placeholder="e.g. Central Market Parking" />
            </label>
            <label class="field">
              <span>Hourly rate</span>
              <input v-model.number="createForm.price" required type="number" min="0.01" step="0.01" placeholder="8.50" />
            </label>
            <label class="field">
              <span>Country</span>
              <input v-model.trim="createForm.country" required placeholder="Country name" />
            </label>
            <label class="field">
              <span>City</span>
              <input v-model.trim="createForm.city" required placeholder="City" />
            </label>
            <label class="field">
              <span>State / region</span>
              <input v-model.trim="createForm.state" required placeholder="State or region" />
            </label>
            <label class="field wide">
              <span>Street address</span>
              <input v-model.trim="createForm.address" required maxlength="255" placeholder="Street and building" />
            </label>
            <label class="field">
              <span>Postal code</span>
              <input v-model.trim="createForm.pincode" required placeholder="Postal code" />
            </label>
            <label class="field">
              <span>Latitude</span>
              <input v-model.number="createForm.latitude" required type="number" min="-90" max="90" step="any" placeholder="37.7749" />
            </label>
            <label class="field">
              <span>Longitude</span>
              <input v-model.number="createForm.longitude" required type="number" min="-180" max="180" step="any" placeholder="-122.4194" />
            </label>
            <div class="floor-fields">
              <label class="field">
                <span>First floor number</span>
                <input v-model.number="createForm.floor_number" required type="number" min="-10" max="50" />
              </label>
              <label class="field">
                <span>Initial spots</span>
                <input v-model.number="createForm.total_number_of_spots" required type="number" min="1" max="1000" />
              </label>
            </div>
            <button class="primary-button wide" type="submit" :disabled="saving">
              {{ saving ? 'Creating location…' : 'Create parking location' }}
            </button>
          </form>
        </section>

        <section class="locations-section">
          <div class="section-heading locations-heading">
            <div>
              <p class="eyebrow">YOUR PORTFOLIO</p>
              <h2>Managed locations <span class="count">{{ lots.length }}</span></h2>
            </div>
          </div>

          <div v-if="loading && !lots.length" class="state-card">Loading your locations…</div>
          <div v-else-if="loadError" class="state-card error-state">
            <p>{{ loadError }}</p>
            <button class="text-button" type="button" @click="loadLots">Try again</button>
          </div>
          <div v-else-if="!lots.length" class="state-card">
            Your locations will appear here after you create your first parking lot.
          </div>

          <article v-for="lot in lots" :key="lot.id" class="location-card">
            <div class="location-heading">
              <div>
                <div class="location-title-row">
                  <h3>{{ lot.location_name }}</h3>
                  <span class="status" :class="statusClass(lot.available)">{{ lot.available }}</span>
                </div>
                <p class="location-address">{{ lot.address }}</p>
              </div>
              <div class="rate">
                <strong>{{ lot.price }}</strong>
                <span>/ hour</span>
              </div>
            </div>

            <div class="location-summary">
              <span>{{ lot.floors?.length || 0 }} floors</span>
              <span>{{ spotCount(lot) }} total spaces</span>
            </div>

            <div v-if="lot.floors?.length" class="floor-list">
              <div v-for="floor in lot.floors" :key="floor.id" class="floor-row">
                <span class="floor-name">{{ floor.label }}</span>
                <span>{{ floor.total_spot_count }} spaces</span>
                <span class="status" :class="statusClass(floor.available)">{{ floor.available }}</span>
              </div>
            </div>

            <div v-if="lot.floors?.length" class="maintenance-list">
              <div v-for="floor in lot.floors" :key="`manage-${floor.id}`" class="maintenance-row">
                <div class="maintenance-heading">
                  <strong>{{ floor.label }}</strong>
                  <div class="maintenance-actions">
                    <button
                      v-if="floor.available === 'ACTIVE'"
                      class="text-button"
                      type="button"
                      :disabled="busyLot === lot.id"
                      @click="blockFloor(lot, floor)"
                    >
                      Pause floor
                    </button>
                    <button
                      v-if="floor.available === 'ACTIVE'"
                      class="danger-button"
                      type="button"
                      :disabled="busyLot === lot.id"
                      @click="deleteFloor(lot, floor)"
                    >
                      Delete floor
                    </button>
                  </div>
                </div>
                <div v-if="floor.available === 'ACTIVE' && activeSpots(floor).length" class="inline-controls">
                  <select v-model.number="spotManageInputs[lot.id][floor.floor_id]" :aria-label="`Choose a space on ${floor.label}`">
                    <option disabled :value="null">Choose space</option>
                    <option v-for="spot in activeSpots(floor)" :key="spot.id" :value="spot.spot_id">{{ spot.spot }}</option>
                  </select>
                  <button
                    class="secondary-button"
                    type="button"
                    :disabled="busyLot === lot.id || spotManageInputs[lot.id][floor.floor_id] == null"
                    @click="blockSpot(lot, floor)"
                  >
                    Pause space
                  </button>
                  <button
                    class="danger-button"
                    type="button"
                    :disabled="busyLot === lot.id || spotManageInputs[lot.id][floor.floor_id] == null"
                    @click="deleteSpot(lot, floor)"
                  >
                    Delete space
                  </button>
                </div>
              </div>
            </div>

            <div class="manage-grid">
              <form class="inline-form" @submit.prevent="updatePrice(lot)">
                <label :for="`price-${lot.id}`">Update hourly rate</label>
                <div class="inline-controls">
                  <input :id="`price-${lot.id}`" v-model.number="priceInputs[lot.id]" type="number" min="0.01" step="0.01" required />
                  <button class="secondary-button" type="submit" :disabled="busyLot === lot.id">Save</button>
                </div>
              </form>

              <form class="inline-form" @submit.prevent="addFloor(lot)">
                <label :for="`floor-${lot.id}`">Add a floor</label>
                <div class="inline-controls">
                  <input :id="`floor-${lot.id}`" v-model.number="floorInputs[lot.id].number" type="number" min="-10" max="50" required placeholder="Floor no." />
                  <input v-model.number="floorInputs[lot.id].spots" type="number" min="1" max="1000" required aria-label="Number of spaces for the new floor" placeholder="Spaces" />
                  <button class="secondary-button" type="submit" :disabled="busyLot === lot.id || lot.available !== 'ACTIVE'">Add</button>
                </div>
              </form>

              <form class="inline-form" @submit.prevent="addSpots(lot)">
                <label :for="`spots-${lot.id}`">Add spaces to a floor</label>
                <div class="inline-controls">
                  <select :id="`spots-${lot.id}`" v-model.number="spotInputs[lot.id].floor" required>
                    <option disabled :value="null">Choose floor</option>
                    <option v-for="floor in lot.floors" :key="floor.id" :value="floor.floor_id">{{ floor.label }}</option>
                  </select>
                  <input v-model.number="spotInputs[lot.id].count" type="number" min="1" max="1000" required aria-label="Number of spaces to add" placeholder="Count" />
                  <button class="secondary-button" type="submit" :disabled="busyLot === lot.id || lot.available !== 'ACTIVE'">Add</button>
                </div>
              </form>
            </div>

            <div class="danger-actions">
              <button v-if="lot.available === 'ACTIVE'" class="text-button" type="button" :disabled="busyLot === lot.id" @click="blockLot(lot)">
                Pause location
              </button>
              <button v-if="lot.available === 'ACTIVE'" class="danger-button" type="button" :disabled="busyLot === lot.id" @click="deleteLot(lot)">
                Delete location
              </button>
            </div>
          </article>
        </section>
      </div>
    </main>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { API_BASE_URL } from '@/services/api'

const router = useRouter()
const lots = ref([])
const loading = ref(false)
const saving = ref(false)
const busyLot = ref(null)
const loadError = ref('')
const notice = ref('')
const noticeType = ref('success')
const priceInputs = reactive({})
const floorInputs = reactive({})
const spotInputs = reactive({})
const spotManageInputs = reactive({})

const createForm = reactive({
  location_name: '',
  price: null,
  country: '',
  city: '',
  state: '',
  address: '',
  pincode: '',
  latitude: null,
  longitude: null,
  floor_number: 0,
  total_number_of_spots: 20,
})

function authHeaders() {
  return {
    Authorization: `Bearer ${localStorage.getItem('access_token')}`,
    'Content-Type': 'application/json',
  }
}

async function request(path, body) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    method: body === undefined ? 'GET' : 'POST',
    headers: authHeaders(),
    ...(body === undefined ? {} : { body: JSON.stringify(body) }),
  })
  const data = await response.json()
  if (!response.ok) {
    const details = data.errors ? Object.values(data.errors).flat().join(', ') : ''
    throw new Error(details || data.message || 'The request could not be completed.')
  }
  return data
}

function showNotice(message, type = 'success') {
  notice.value = message
  noticeType.value = type
}

function syncInputs() {
  for (const lot of lots.value) {
    priceInputs[lot.id] = Number(lot.price)
    if (!floorInputs[lot.id]) floorInputs[lot.id] = { number: 0, spots: 20 }
    if (!spotInputs[lot.id]) spotInputs[lot.id] = { floor: null, count: 10 }
    if (!spotManageInputs[lot.id]) spotManageInputs[lot.id] = {}
    for (const floor of lot.floors || []) {
      if (spotManageInputs[lot.id][floor.floor_id] === undefined) {
        spotManageInputs[lot.id][floor.floor_id] = null
      }
    }
  }
}

async function loadLots() {
  loading.value = true
  loadError.value = ''
  try {
    const data = await request('/merchant/merchantdashboard')
    lots.value = data.parking_lots || []
    syncInputs()
  } catch (error) {
    loadError.value = error.message
  } finally {
    loading.value = false
  }
}

async function createLot() {
  saving.value = true
  try {
    await request('/merchant/createlot', {
      location_name: createForm.location_name,
      price: createForm.price,
      country: createForm.country,
      city: createForm.city,
      state: createForm.state,
      address: createForm.address,
      pincode: createForm.pincode,
      latitude: createForm.latitude,
      longitude: createForm.longitude,
      floors: [{
        floor_number: createForm.floor_number,
        total_number_of_spots: createForm.total_number_of_spots,
      }],
    })
    showNotice('Your new parking location is ready.')
    await loadLots()
    Object.assign(createForm, {
      location_name: '', price: null, country: '', city: '', state: '',
      address: '', pincode: '', latitude: null, longitude: null,
      floor_number: 0, total_number_of_spots: 20,
    })
  } catch (error) {
    showNotice(error.message, 'error')
  } finally {
    saving.value = false
  }
}

async function runLotAction(lot, path, body, successMessage) {
  busyLot.value = lot.id
  try {
    const result = await request(path, body)
    showNotice(result.message || successMessage)
    await loadLots()
  } catch (error) {
    showNotice(error.message, 'error')
  } finally {
    busyLot.value = null
  }
}

function updatePrice(lot) {
  return runLotAction(lot, '/merchant/updateprice', {
    lot_id: lot.id,
    new_price: priceInputs[lot.id],
  }, 'Hourly rate updated.')
}

function addFloor(lot) {
  return runLotAction(lot, '/merchant/addfloor', {
    lot_id: lot.id,
    floor: [{
      floor_number: floorInputs[lot.id].number,
      total_number_of_spots: floorInputs[lot.id].spots,
    }],
  }, 'Floor added.')
}

function addSpots(lot) {
  return runLotAction(lot, '/merchant/addspots', {
    lot_id: lot.id,
    floor: [{
      floor_number: spotInputs[lot.id].floor,
      new_spots: spotInputs[lot.id].count,
    }],
  }, 'Spaces added.')
}

function blockFloor(lot, floor) {
  if (!window.confirm(`Pause ${floor.label} at ${lot.location_name}?`)) return
  return runLotAction(lot, '/merchant/blockfloor', {
    lot_id: lot.id,
    floor_id: floor.floor_id,
  }, 'Floor pause requested.')
}

function deleteFloor(lot, floor) {
  if (!window.confirm(`Delete ${floor.label} at ${lot.location_name}?`)) return
  return runLotAction(lot, '/merchant/deletefloor', {
    lot_id: lot.id,
    floor_id: floor.floor_id,
  }, 'Floor deletion requested.')
}

function blockSpot(lot, floor) {
  const spotId = spotManageInputs[lot.id][floor.floor_id]
  if (!window.confirm(`Pause space ${floor.label}-${spotId}?`)) return
  return runLotAction(lot, '/merchant/blockspot', {
    lot_id: lot.id,
    floor_id: floor.floor_id,
    spot_id: spotId,
  }, 'Space pause requested.')
}

function deleteSpot(lot, floor) {
  const spotId = spotManageInputs[lot.id][floor.floor_id]
  if (!window.confirm(`Delete space ${floor.label}-${spotId}?`)) return
  return runLotAction(lot, '/merchant/deletespot', {
    lot_id: lot.id,
    floor_id: floor.floor_id,
    spot_id: spotId,
  }, 'Space deletion requested.')
}

function blockLot(lot) {
  if (!window.confirm(`Pause ${lot.location_name}?`)) return
  return runLotAction(lot, '/merchant/blocklot', { lot_id: lot.id }, 'Location pause requested.')
}

function deleteLot(lot) {
  if (!window.confirm(`Delete ${lot.location_name}? This cannot be undone.`)) return
  return runLotAction(lot, '/merchant/deletelot', { lot_id: lot.id }, 'Location deletion requested.')
}

function spotCount(lot) {
  return (lot.floors || []).reduce((total, floor) => total + (floor.total_spot_count || 0), 0)
}

function activeSpots(floor) {
  return (floor.spots || []).filter((spot) => spot.available === 'ACTIVE')
}

function statusClass(status) {
  return String(status).toLowerCase() === 'active' ? 'status-active' : 'status-paused'
}

function logout() {
  localStorage.removeItem('access_token')
  localStorage.removeItem('refresh_token')
  localStorage.removeItem('user')
  router.replace('/login')
}

onMounted(loadLots)
</script>

<style scoped>
.merchant-page {
  min-height: 100vh;
  background: #f4f6f8;
  color: #17212b;
  font-family: 'Outfit', 'Segoe UI', sans-serif;
}

.topbar {
  display: flex;
  min-height: 72px;
  align-items: center;
  justify-content: space-between;
  padding: 0 clamp(20px, 5vw, 72px);
  border-bottom: 1px solid #e6eaee;
  background: #fff;
}

.brand, .topbar-actions { display: flex; align-items: center; gap: 12px; }
.brand { color: #18232d; font-size: 1.1rem; font-weight: 700; text-decoration: none; }
.brand > span:last-child > span { color: #c8873a; }
.brand-mark { display: grid; width: 34px; height: 34px; place-items: center; border-radius: 10px; background: #c8873a; color: white; }
.portal-label { color: #76828c; font-size: .88rem; }
.sign-out, .refresh-button, .secondary-button, .text-button, .danger-button, .primary-button {
  font: inherit;
  cursor: pointer;
  transition: background .2s, border-color .2s, transform .2s;
}
.sign-out, .refresh-button, .secondary-button {
  border: 1px solid #e0e6ea;
  border-radius: 9px;
  background: white;
  color: #46545f;
}
.sign-out { padding: 9px 14px; }
.sign-out:hover, .refresh-button:hover, .secondary-button:hover { border-color: #c8873a; color: #995f24; }
.content { width: min(1320px, 100%); margin: 0 auto; padding: 44px 28px 72px; }
.page-intro, .section-heading, .location-heading, .location-title-row, .inline-controls, .danger-actions {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}
.page-intro { margin-bottom: 30px; }
.eyebrow { margin: 0 0 8px; color: #a76d31; font-size: .7rem; font-weight: 700; letter-spacing: .14em; }
h1, h2, h3, p { margin-top: 0; }
h1 { margin-bottom: 8px; font-size: clamp(1.8rem, 3vw, 2.45rem); letter-spacing: -.04em; }
.intro-copy { margin-bottom: 0; color: #75818b; }
.refresh-button { padding: 10px 14px; }
.refresh-button:disabled, button:disabled { opacity: .55; cursor: not-allowed; }
.workspace { display: grid; grid-template-columns: minmax(290px, .75fr) minmax(0, 1.45fr); align-items: start; gap: 24px; }
.panel, .location-card, .state-card { border: 1px solid #e7ebee; border-radius: 16px; background: #fff; box-shadow: 0 12px 32px rgba(24, 35, 45, .045); }
.create-panel { padding: 24px; }
.section-heading { align-items: flex-start; margin-bottom: 22px; }
.section-heading h2 { margin: 0; font-size: 1.2rem; letter-spacing: -.02em; }
.step-badge { display: grid; width: 34px; height: 34px; place-items: center; border-radius: 10px; background: #f9f1e7; color: #a76d31; font-size: .78rem; font-weight: 700; }
.create-form { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; }
.field { display: flex; min-width: 0; flex-direction: column; gap: 7px; color: #5b6872; font-size: .78rem; font-weight: 600; }
.field input, .inline-controls input, .inline-controls select {
  width: 100%;
  min-width: 0;
  height: 40px;
  padding: 0 11px;
  border: 1px solid #e0e6ea;
  border-radius: 8px;
  outline: none;
  background: #fff;
  color: #1d2a34;
  font: 400 .86rem 'Outfit', 'Segoe UI', sans-serif;
}
.field input:focus, .inline-controls input:focus, .inline-controls select:focus { border-color: #c8873a; box-shadow: 0 0 0 3px rgba(200, 135, 58, .12); }
.wide { grid-column: 1 / -1; }
.floor-fields { display: grid; grid-column: 1 / -1; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; padding: 14px; border-radius: 11px; background: #f7f8f9; }
.primary-button { min-height: 44px; border: 0; border-radius: 9px; background: #ba7832; color: #fff; font-weight: 600; }
.primary-button:hover:not(:disabled) { background: #a96a29; transform: translateY(-1px); }
.locations-section { min-width: 0; }
.locations-heading { padding: 2px 2px 3px; }
.locations-heading h2 { display: flex; align-items: center; gap: 10px; }
.count { display: inline-grid; min-width: 24px; height: 24px; place-items: center; padding: 0 7px; border-radius: 20px; background: #f0f2f4; color: #60707c; font-size: .75rem; }
.location-card { margin-bottom: 16px; padding: 22px; }
.location-heading { align-items: flex-start; }
.location-title-row { justify-content: flex-start; flex-wrap: wrap; }
.location-title-row h3 { margin: 0; font-size: 1.08rem; }
.location-address { margin: 6px 0 0; color: #75818b; font-size: .84rem; }
.rate { flex-shrink: 0; color: #74808a; font-size: .75rem; }
.rate strong { color: #26333e; font-size: 1.1rem; }
.status { display: inline-flex; align-items: center; padding: 4px 8px; border-radius: 20px; font-size: .65rem; font-weight: 700; text-transform: capitalize; }
.status-active { background: #e8f5ed; color: #287348; }
.status-paused { background: #fff2df; color: #9a6523; }
.location-summary { display: flex; gap: 18px; margin: 18px 0 12px; color: #75818b; font-size: .78rem; }
.floor-list { overflow: hidden; border: 1px solid #edf0f2; border-radius: 10px; }
.floor-row { display: grid; grid-template-columns: 1fr 1fr auto; align-items: center; gap: 10px; padding: 10px 12px; color: #75818b; font-size: .78rem; }
.floor-row + .floor-row { border-top: 1px solid #edf0f2; }
.floor-name { color: #34424c; font-weight: 600; }
.maintenance-list { display: flex; flex-direction: column; gap: 8px; margin-top: 10px; }
.maintenance-row { display: flex; flex-direction: column; gap: 9px; padding: 11px 12px; border: 1px solid #edf0f2; border-radius: 10px; }
.maintenance-heading, .maintenance-actions { display: flex; align-items: center; justify-content: space-between; gap: 10px; }
.maintenance-heading strong { color: #34424c; font-size: .79rem; }
.manage-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; margin-top: 18px; }
.inline-form { min-width: 0; }
.inline-form > label { display: block; margin-bottom: 7px; color: #5b6872; font-size: .73rem; font-weight: 600; }
.inline-controls { gap: 6px; }
.inline-controls input, .inline-controls select { height: 36px; font-size: .78rem; }
.secondary-button { flex-shrink: 0; height: 36px; padding: 0 11px; font-size: .78rem; }
.danger-actions { justify-content: flex-end; gap: 10px; margin-top: 17px; padding-top: 13px; border-top: 1px solid #edf0f2; }
.text-button, .danger-button { padding: 6px 8px; border: 0; background: transparent; color: #73808a; font-size: .77rem; }
.text-button:hover { color: #a76d31; }
.danger-button { color: #b44949; }
.danger-button:hover { color: #8e2929; }
.state-card { padding: 24px; color: #74808a; font-size: .9rem; }
.error-state { border-color: #f2cccc; color: #a74646; }
.notice { display: flex; align-items: center; justify-content: space-between; gap: 12px; margin-bottom: 18px; padding: 12px 15px; border: 1px solid #f0caca; border-radius: 10px; background: #fff4f3; color: #a74646; font-size: .88rem; }
.notice.success { border-color: #cce8d5; background: #f0faf3; color: #287348; }
.notice button { border: 0; background: transparent; color: inherit; font-size: 1.2rem; cursor: pointer; }

@media (max-width: 980px) {
  .workspace { grid-template-columns: 1fr; }
  .create-panel { order: 2; }
  .locations-section { order: 1; }
}
@media (max-width: 640px) {
  .topbar { min-height: 64px; padding: 0 16px; }
  .portal-label { display: none; }
  .content { padding: 28px 16px 48px; }
  .page-intro { align-items: flex-start; flex-direction: column; }
  .create-form, .manage-grid { grid-template-columns: 1fr; }
  .wide, .floor-fields { grid-column: auto; }
  .floor-fields { grid-template-columns: 1fr; }
  .create-panel, .location-card { padding: 18px; }
  .location-heading { flex-direction: column; }
  .rate { align-self: flex-start; }
  .inline-controls { flex-wrap: wrap; }
  .inline-controls > * { flex: 1 1 70px; }
  .floor-row { grid-template-columns: 1fr auto; }
  .floor-row .status { grid-column: 2; }
}
</style>
