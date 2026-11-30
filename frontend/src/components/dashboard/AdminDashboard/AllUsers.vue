<template>
  <div class="all-users">

    <!-- Toolbar -->
    <div class="toolbar-card">
      <div class="toolbar-left">
        <div class="search-wrap">
          <span class="search-ico">
            <svg viewBox="0 0 20 20" fill="currentColor" width="14" height="14">
              <path fill-rule="evenodd" d="M8 4a4 4 0 100 8 4 4 0 000-8zM2 8a6 6 0 1110.89 3.476l4.817 4.817a1 1 0 01-1.414 1.414l-4.816-4.816A6 6 0 012 8z" clip-rule="evenodd"/>
            </svg>
          </span>
          <input v-model="search" type="text" placeholder="Filter by name, email, city…" class="search-input" />
        </div>
        <select v-model="typeFilter" class="filter-select">
          <option value="">All Types</option>
          <option value="PARKING_USER">User</option>
          <option value="PARKING_MERCHANT">Merchant</option>
        </select>
      </div>
      <div class="toolbar-right">
        <button class="btn-ghost" @click="fetchUsers" :disabled="loading">
          <svg viewBox="0 0 20 20" fill="currentColor" width="14" height="14"><path fill-rule="evenodd" d="M4 2a1 1 0 011 1v2.101a7.002 7.002 0 0111.601 2.566 1 1 0 11-1.885.666A5.002 5.002 0 005.999 7H9a1 1 0 010 2H4a1 1 0 01-1-1V3a1 1 0 011-1zm.008 9.057a1 1 0 011.276.61A5.002 5.002 0 0014.001 13H11a1 1 0 110-2h5a1 1 0 011 1v5a1 1 0 11-2 0v-2.101a7.002 7.002 0 01-11.601-2.566 1 1 0 01.61-1.276z" clip-rule="evenodd"/></svg>
          Refresh
        </button>
      </div>
    </div>

    <!-- Error -->
    <div v-if="error" class="alert-error">
      <svg viewBox="0 0 20 20" fill="currentColor" width="16" height="16"><path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clip-rule="evenodd"/></svg>
      {{ error }}
    </div>

    <!-- Stats bar -->
    <div v-if="allUsers.length" class="stats-bar">
      <div class="stat-pill">
        <span class="sp-val">{{ allUsers.length }}</span>
        <span class="sp-label">Total</span>
      </div>
      <div class="stat-pill">
        <span class="sp-val">{{ countByType('PARKING_USER') }}</span>
        <span class="sp-label">Users</span>
      </div>
      <div class="stat-pill">
        <span class="sp-val">{{ countByType('PARKING_MERCHANT') }}</span>
        <span class="sp-label">Merchants</span>
      </div>
      <div class="stat-pill">
        <span class="sp-val">{{ filteredUsers.length }}</span>
        <span class="sp-label">Showing</span>
      </div>
    </div>

    <!-- Table -->
    <div class="table-wrap">
      <table class="data-table">
        <thead>
          <tr>
            <th @click="sortBy('id')"       class="sortable">ID       <sort-arrow :col="'id'"       :active="sort.col" :dir="sort.dir" /></th>
            <th @click="sortBy('name')"     class="sortable">Name     <sort-arrow :col="'name'"     :active="sort.col" :dir="sort.dir" /></th>
            <th>Email</th>
            <th>Phone</th>
            <th @click="sortBy('user_type')" class="sortable">Type    <sort-arrow :col="'user_type'" :active="sort.col" :dir="sort.dir" /></th>
            <th @click="sortBy('country')"  class="sortable">Country  <sort-arrow :col="'country'"  :active="sort.col" :dir="sort.dir" /></th>
            <th>City</th>
          </tr>
        </thead>
        <tbody>
          <!-- Skeleton rows -->
          <template v-if="loading">
            <tr v-for="i in 8" :key="i" class="skel-row">
              <td><div class="skel short"></div></td>
              <td>
                <div style="display:flex;align-items:center;gap:10px">
                  <div class="skel avatar"></div>
                  <div class="skel" style="width:80px"></div>
                </div>
              </td>
              <td><div class="skel"></div></td>
              <td><div class="skel"></div></td>
              <td><div class="skel short"></div></td>
              <td><div class="skel short"></div></td>
              <td><div class="skel short"></div></td>
            </tr>
          </template>

          <!-- Data rows -->
          <template v-else-if="paginatedUsers.length">
            <tr v-for="u in paginatedUsers" :key="u.id">
              <td class="mono muted">#{{ u.id }}</td>
              <td>
                <div class="user-cell">
                  <div class="av" :class="roleClass(u.user_type)">{{ initials(u.name) }}</div>
                  <span class="user-name">{{ u.name }}</span>
                </div>
              </td>
              <td class="mono">{{ u.email }}</td>
              <td class="mono">{{ u.phone_no }}</td>
              <td><span class="role-badge" :class="roleClass(u.user_type)">{{ roleLabel(u.user_type) }}</span></td>
              <td class="mono upper">{{ u.country }}</td>
              <td class="mono">{{ u.city || '—' }}</td>
            </tr>
          </template>

          <!-- Empty row -->
          <tr v-else-if="!loading">
            <td colspan="7" class="empty-cell">
              {{ allUsers.length ? 'No users match your filter.' : 'Click Refresh to load users.' }}
            </td>
          </tr>
        </tbody>
      </table>

      <!-- Pagination -->
      <div class="table-footer">
        <span class="table-info">
          Showing {{ paginationInfo.from }}–{{ paginationInfo.to }} of {{ filteredUsers.length }}
        </span>
        <div class="pagination">
          <button class="pg-btn" @click="page--" :disabled="page <= 1">‹</button>
          <button
            v-for="p in visiblePages"
            :key="p"
            class="pg-btn"
            :class="{ active: p === page, ellipsis: p === '…' }"
            @click="p !== '…' && (page = p)"
          >{{ p }}</button>
          <button class="pg-btn" @click="page++" :disabled="page >= totalPages">›</button>
        </div>
        <select v-model.number="perPage" class="per-page-select">
          <option :value="10">10 / page</option>
          <option :value="25">25 / page</option>
          <option :value="50">50 / page</option>
        </select>
      </div>
    </div>

  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'

import { API_BASE_URL } from '@/services/api'

const API_BASE = `${API_BASE_URL}/admin/viewusers`

const loading    = ref(false)
const error      = ref('')
const allUsers   = ref([])
const search     = ref('')
const typeFilter = ref('')
const page       = ref(1)
const perPage    = ref(10)
const sort       = ref({ col: 'id', dir: 'asc' })

watch([search, typeFilter], () => { page.value = 1 })
watch(perPage, () => { page.value = 1 })

function initials(name = '') { return name.split(' ').slice(0,2).map(w => w[0]).join('').toUpperCase() }
function roleLabel(type) { return type === 'PARKING_MERCHANT' ? 'Merchant' : 'User' }
function roleClass(type) { return type === 'PARKING_MERCHANT' ? 'merchant' : 'user' }
function countByType(type) { return allUsers.value.filter(u => u.user_type === type).length }

function sortBy(col) {
  if (sort.value.col === col) sort.value.dir = sort.value.dir === 'asc' ? 'desc' : 'asc'
  else { sort.value.col = col; sort.value.dir = 'asc' }
}

const filteredUsers = computed(() => {
  let list = [...allUsers.value]
  const q = search.value.toLowerCase()
  if (q) list = list.filter(u =>
    u.name?.toLowerCase().includes(q) ||
    u.email?.toLowerCase().includes(q) ||
    u.city?.toLowerCase().includes(q) ||
    u.phone_no?.includes(q)
  )
  if (typeFilter.value) list = list.filter(u => u.user_type === typeFilter.value)

  const { col, dir } = sort.value
  list.sort((a, b) => {
    const va = String(a[col] ?? '').toLowerCase()
    const vb = String(b[col] ?? '').toLowerCase()
    return dir === 'asc' ? va.localeCompare(vb) : vb.localeCompare(va)
  })
  return list
})

const totalPages = computed(() => Math.max(1, Math.ceil(filteredUsers.value.length / perPage.value)))

const paginatedUsers = computed(() => {
  const start = (page.value - 1) * perPage.value
  return filteredUsers.value.slice(start, start + perPage.value)
})

const paginationInfo = computed(() => {
  const total = filteredUsers.value.length
  if (!total) return { from: 0, to: 0 }
  const from = (page.value - 1) * perPage.value + 1
  const to   = Math.min(page.value * perPage.value, total)
  return { from, to }
})

const visiblePages = computed(() => {
  const t = totalPages.value, p = page.value
  if (t <= 7) return Array.from({ length: t }, (_, i) => i + 1)
  if (p <= 4) return [1, 2, 3, 4, 5, '…', t]
  if (p >= t - 3) return [1, '…', t-4, t-3, t-2, t-1, t]
  return [1, '…', p-1, p, p+1, '…', t]
})

async function fetchUsers() {
  error.value = ''; loading.value = true; page.value = 1
  try {
    const token = localStorage.getItem('access_token')
    const res = await fetch(API_BASE, {
      headers: {'Authorization': `Bearer ${token}`,},
    })
    const data  = await res.json()
    if (res.status === 200) { allUsers.value = data.user_details; return }
    if (res.status === 401) { error.value = 'Unauthorised. Please log in again.'; return }
    error.value = data.message || 'Something went wrong.'
  } catch (e) {
    error.value = e.message || 'Network error. Please check your connection.'
  } finally {
    loading.value = false
  }
}

onMounted(fetchUsers)
</script>

<!-- Inline sort-arrow component -->
<script>
export default {
  components: {
    SortArrow: {
      props: ['col', 'active', 'dir'],
      template: `
        <span style="margin-left:4px;opacity:0.4;font-size:10px;">
          <span :style="{ opacity: active===col && dir==='asc'  ? 1 : 0.3 }">▲</span>
          <span :style="{ opacity: active===col && dir==='desc' ? 1 : 0.3 }">▼</span>
        </span>
      `
    }
  }
}
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500&family=Outfit:wght@300;400;500;600&display=swap');
.all-users {
  --surface:#ffffff; --bg:#f4f5f7; --text:#111827; --muted:#6b7280;
  --border:#e5e7eb; --accent:#c8873a; --danger-col:#dc2626;
  --font-body:'Outfit','Segoe UI',sans-serif; --font-mono:'JetBrains Mono',monospace;
  --radius:10px; --radius-sm:6px;
}
* { box-sizing:border-box; margin:0; padding:0; }
.all-users { display:flex; flex-direction:column; gap:16px; font-family:var(--font-body); }

.toolbar-card { background:var(--surface); border:1px solid var(--border); border-radius:var(--radius); padding:14px 18px; display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:10px; }
.toolbar-left { display:flex; align-items:center; gap:10px; flex-wrap:wrap; }
.toolbar-right { display:flex; gap:8px; }
.search-wrap { position:relative; }
.search-ico  { position:absolute; left:10px; top:50%; transform:translateY(-50%); color:var(--muted); display:flex; align-items:center; pointer-events:none; }
.search-input { padding:9px 12px 9px 32px; border:1px solid var(--border); border-radius:var(--radius-sm); font-family:var(--font-body); font-size:.88rem; color:var(--text); background:var(--bg); outline:none; transition:border-color .2s; width:240px; }
.search-input:focus { border-color:var(--accent); }
.filter-select { padding:9px 12px; border:1px solid var(--border); border-radius:var(--radius-sm); font-family:var(--font-body); font-size:.85rem; color:var(--text); background:var(--bg); outline:none; cursor:pointer; }
.filter-select:focus { border-color:var(--accent); }

.btn-ghost { padding:9px 14px; background:transparent; border:1px solid var(--border); border-radius:var(--radius-sm); font-family:var(--font-body); font-size:.85rem; color:var(--text); cursor:pointer; transition:background .15s; display:flex; align-items:center; gap:6px; }
.btn-ghost:hover:not(:disabled) { background:var(--bg); }
.btn-ghost:disabled { opacity:.45; cursor:not-allowed; }

.alert-error { display:flex; align-items:center; gap:8px; background:#fef2f2; border:1px solid #fecaca; color:var(--danger-col); border-radius:var(--radius-sm); padding:12px 16px; font-size:.86rem; }

.stats-bar { display:flex; gap:10px; flex-wrap:wrap; }
.stat-pill { background:var(--surface); border:1px solid var(--border); border-radius:var(--radius-sm); padding:10px 18px; display:flex; flex-direction:column; align-items:center; gap:2px; }
.sp-val   { font-size:1.2rem; font-weight:600; color:var(--text); font-family:var(--font-mono); }
.sp-label { font-size:.65rem; text-transform:uppercase; letter-spacing:.8px; color:var(--muted); }

.table-wrap { background:var(--surface); border:1px solid var(--border); border-radius:var(--radius); overflow:hidden; }
.data-table { width:100%; border-collapse:collapse; font-size:.875rem; }
.data-table thead tr { background:var(--bg); border-bottom:1px solid var(--border); }
.data-table th { padding:11px 14px; text-align:left; font-size:.7rem; font-weight:600; letter-spacing:.8px; text-transform:uppercase; color:var(--muted); white-space:nowrap; }
.data-table th.sortable { cursor:pointer; user-select:none; transition:color .15s; }
.data-table th.sortable:hover { color:var(--text); }
.data-table td { padding:11px 14px; color:var(--text); border-bottom:1px solid var(--border); vertical-align:middle; }
.data-table tbody tr:last-child td { border-bottom:none; }
.data-table tbody tr:hover td { background:#fafafa; }

.user-cell { display:flex; align-items:center; gap:10px; }
.av { width:28px; height:28px; border-radius:50%; display:flex; align-items:center; justify-content:center; font-size:.7rem; font-weight:600; flex-shrink:0; }
.av.user     { background:#dbeafe; color:#1d4ed8; }
.av.merchant { background:#ede9fe; color:#6d28d9; }
.user-name { font-size:.88rem; font-weight:500; color:var(--text); }
.role-badge { font-size:.7rem; font-weight:600; padding:3px 9px; border-radius:100px; }
.role-badge.user     { background:#dbeafe; color:#1d4ed8; }
.role-badge.merchant { background:#ede9fe; color:#6d28d9; }
.mono  { font-family:var(--font-mono); font-size:.82rem; }
.muted { color:var(--muted); }
.upper { text-transform:uppercase; }

/* Skeleton */
.skel { height:12px; background:linear-gradient(90deg,var(--bg) 25%,#e9eaec 50%,var(--bg) 75%); background-size:200% 100%; animation:shimmer 1.4s infinite; border-radius:4px; width:70%; }
.skel.short  { width:40%; }
.skel.avatar { width:28px; height:28px; border-radius:50%; flex-shrink:0; }
@keyframes shimmer { 0%{background-position:200% 0} 100%{background-position:-200% 0} }
.skel-row td { padding:14px; }

.empty-cell { text-align:center; padding:40px; color:var(--muted); font-size:.88rem; }

.table-footer { display:flex; align-items:center; justify-content:space-between; padding:12px 16px; border-top:1px solid var(--border); background:var(--bg); flex-wrap:wrap; gap:10px; }
.table-info   { font-size:.78rem; color:var(--muted); font-family:var(--font-mono); }
.pagination   { display:flex; gap:4px; }
.pg-btn { width:30px; height:30px; border-radius:var(--radius-sm); border:1px solid var(--border); background:var(--surface); font-size:.82rem; color:var(--text); cursor:pointer; transition:background .15s; display:flex; align-items:center; justify-content:center; }
.pg-btn:hover:not(:disabled) { background:#f9fafb; }
.pg-btn.active { background:var(--text); color:#fff; border-color:var(--text); }
.pg-btn.ellipsis { border:none; background:none; cursor:default; }
.pg-btn:disabled { opacity:.4; cursor:not-allowed; }
.per-page-select { padding:6px 10px; border:1px solid var(--border); border-radius:var(--radius-sm); font-family:var(--font-body); font-size:.8rem; color:var(--text); background:var(--surface); outline:none; cursor:pointer; }
</style>