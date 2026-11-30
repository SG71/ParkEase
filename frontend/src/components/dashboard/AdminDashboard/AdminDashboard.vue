<template>
  <div class="dashboard">

    <!-- Sidebar -->
    <aside class="sidebar" :class="{ collapsed: sidebarCollapsed }">
      <div class="sidebar-top">
        <div class="sidebar-brand">
          <span class="brand-icon">P</span>
          <span class="brand-text">Park<em>Ease</em></span>
        </div>
        <button class="collapse-btn" @click="sidebarCollapsed = !sidebarCollapsed" title="Toggle sidebar">
          <svg viewBox="0 0 20 20" fill="currentColor" width="16" height="16">
            <path fill-rule="evenodd" d="M3 5a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1zm0 5a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1zm0 5a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1z" clip-rule="evenodd"/>
          </svg>
        </button>
      </div>

      <nav class="sidebar-nav">
        <button
          v-for="item in navItems"
          :key="item.key"
          class="nav-item"
          :class="{ active: activePanel === item.key }"
          @click="activePanel = item.key"
        >
          <span class="nav-icon" v-html="item.icon"></span>
          <span class="nav-label">{{ item.label }}</span>
        </button>
      </nav>

      <div class="sidebar-footer">
        <div class="admin-chip">
          <div class="admin-avatar">A</div>
          <div class="admin-info">
            <span class="admin-name">Admin</span>
            <span class="admin-role">Superuser</span>
          </div>
        </div>
        <button class="logout-btn" @click="logout" title="Logout">
          <svg viewBox="0 0 20 20" fill="currentColor" width="16" height="16">
            <path fill-rule="evenodd" d="M3 3a1 1 0 00-1 1v12a1 1 0 102 0V4a1 1 0 00-1-1zm10.293 9.293a1 1 0 001.414 1.414l3-3a1 1 0 000-1.414l-3-3a1 1 0 10-1.414 1.414L14.586 9H7a1 1 0 100 2h7.586l-1.293 1.293z" clip-rule="evenodd"/>
          </svg>
        </button>
      </div>
    </aside>

    <!-- Main content -->
    <main class="main">

      <!-- Topbar -->
      <header class="topbar">
        <div class="topbar-left">
          <h1 class="page-title">{{ currentNav.label }}</h1>
          <p class="page-sub">{{ currentNav.desc }}</p>
        </div>
        <div class="topbar-right">
          <div class="topbar-badge">Admin Portal</div>
        </div>
      </header>

      <!-- ── Panel: Search Lot ── -->
      <section v-if="activePanel === 'search-lot'" class="panel">
        <SearchLot />
      </section>

      <!-- ── Panel: View All Lots ── -->
      <section v-if="activePanel === 'view-lots'" class="panel">
        <AllLots />
      </section>

      <!-- ── Panel: Search User ── -->
      <section v-if="activePanel === 'search-user'" class="panel">
        <SearchUser />
      </section>

      <!-- ── Panel: View All Users ── -->
      <section v-if="activePanel === 'view-users'" class="panel">
        <AllUsers />
      </section>

    </main>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import SearchLot from './SearchLot.vue'
import SearchUser from './SearchUser.vue'
import AllLots from './AllLots.vue'
import AllUsers from './AllUsers.vue'

const sidebarCollapsed = ref(false)
const activePanel = ref('search-lot')
const router = useRouter()

const navItems = [
  {
    key: 'search-lot',
    label: 'Search Lot',
    desc: 'Find a parking lot by name, city, or ID.',
    icon: `<svg viewBox="0 0 20 20" fill="currentColor" width="16" height="16"><path fill-rule="evenodd" d="M8 4a4 4 0 100 8 4 4 0 000-8zM2 8a6 6 0 1110.89 3.476l4.817 4.817a1 1 0 01-1.414 1.414l-4.816-4.816A6 6 0 012 8z" clip-rule="evenodd"/></svg>`,
  },
  {
    key: 'view-lots',
    label: 'View All Lots',
    desc: 'Browse, manage, and delete parking lots.',
    icon: `<svg viewBox="0 0 20 20" fill="currentColor" width="16" height="16"><path d="M2 6a2 2 0 012-2h12a2 2 0 012 2v2a2 2 0 01-2 2H4a2 2 0 01-2-2V6zm0 6a2 2 0 012-2h12a2 2 0 012 2v2a2 2 0 01-2 2H4a2 2 0 01-2-2v-2z"/></svg>`,
  },
  {
    key: 'search-user',
    label: 'Search User',
    desc: 'Find a user by name, email, or phone number.',
    icon: `<svg viewBox="0 0 20 20" fill="currentColor" width="16" height="16"><path d="M9 6a3 3 0 11-6 0 3 3 0 016 0zM17 6a3 3 0 11-6 0 3 3 0 016 0zM12.93 17c.046-.327.07-.66.07-1a6.97 6.97 0 00-1.5-4.33A5 5 0 0119 16v1h-6.07zM6 11a5 5 0 015 5v1H1v-1a5 5 0 015-5z"/></svg>`,
  },
  {
    key: 'view-users',
    label: 'View All Users',
    desc: 'Browse all registered users and merchants.',
    icon: `<svg viewBox="0 0 20 20" fill="currentColor" width="16" height="16"><path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-6-3a2 2 0 11-4 0 2 2 0 014 0zm-2 4a5 5 0 00-4.546 2.916A5.986 5.986 0 0010 16a5.986 5.986 0 004.546-2.084A5 5 0 0010 11z" clip-rule="evenodd"/></svg>`,
  },
]

const currentNav = computed(() => navItems.find(n => n.key === activePanel.value) || navItems[0])

function logout() {
  localStorage.removeItem('access_token')
  localStorage.removeItem('refresh_token')
  localStorage.removeItem('user')
  router.replace('/adminlogin')
}
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500&family=Outfit:wght@300;400;500;600&display=swap');

.dashboard {
  --bg: #f4f5f7;
  --surface: #ffffff;
  --sidebar-bg: #111118;
  --sidebar-w: 220px;
  --sidebar-w-collapsed: 64px;
  --accent: #c8873a;
  --accent-blue: #2a5c8f;
  --text: #111827;
  --muted: #6b7280;
  --border: #e5e7eb;
  --danger: #dc2626;
  --font-body: 'Outfit', 'Segoe UI', sans-serif;
  --font-mono: 'JetBrains Mono', monospace;
  --radius: 10px;
  --radius-sm: 6px;
  --transition: 0.22s ease;
}

* { box-sizing: border-box; margin: 0; padding: 0; }

.dashboard {
  display: flex;
  min-height: 100vh;
  background: var(--bg);
  font-family: var(--font-body);
}

/* ── Sidebar ── */
.sidebar {
  width: var(--sidebar-w);
  background: var(--sidebar-bg);
  display: flex;
  flex-direction: column;
  position: sticky;
  top: 0;
  height: 100vh;
  overflow: hidden;
  transition: width var(--transition);
  flex-shrink: 0;
}
.sidebar.collapsed { width: var(--sidebar-w-collapsed); }

.sidebar-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 20px 16px 16px;
  border-bottom: 1px solid rgba(255,255,255,0.07);
  min-height: 64px;
}
.sidebar-brand {
  display: flex;
  align-items: center;
  gap: 10px;
  overflow: hidden;
}
.brand-icon {
  width: 32px; height: 32px;
  background: var(--accent);
  color: #fff;
  border-radius: 8px;
  display: flex; align-items: center; justify-content: center;
  font-weight: 700;
  font-size: 1rem;
  flex-shrink: 0;
}
.brand-text {
  font-size: 1.05rem;
  font-weight: 600;
  color: #fff;
  white-space: nowrap;
  overflow: hidden;
}
.brand-text em { color: var(--accent); font-style: normal; }
.sidebar.collapsed .brand-text { display: none; }

.collapse-btn {
  background: none; border: none; cursor: pointer;
  color: rgba(255,255,255,0.35);
  padding: 4px; border-radius: 4px;
  transition: color var(--transition);
  flex-shrink: 0;
}
.collapse-btn:hover { color: #fff; }

.sidebar-nav {
  flex: 1;
  padding: 12px 8px;
  display: flex;
  flex-direction: column;
  gap: 2px;
  overflow-y: auto;
}
.nav-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 12px;
  border-radius: var(--radius-sm);
  background: none;
  border: none;
  cursor: pointer;
  color: rgba(255,255,255,0.5);
  font-family: var(--font-body);
  font-size: 0.875rem;
  font-weight: 400;
  text-align: left;
  transition: background var(--transition), color var(--transition);
  white-space: nowrap;
  width: 100%;
}
.nav-item:hover { background: rgba(255,255,255,0.07); color: rgba(255,255,255,0.85); }
.nav-item.active { background: rgba(200,135,58,0.18); color: var(--accent); font-weight: 500; }
.nav-icon { flex-shrink: 0; display: flex; align-items: center; }
.nav-label { overflow: hidden; }
.sidebar.collapsed .nav-label { display: none; }

.sidebar-footer {
  padding: 12px 8px;
  border-top: 1px solid rgba(255,255,255,0.07);
  display: flex;
  align-items: center;
  gap: 8px;
}
.admin-chip {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 10px;
  overflow: hidden;
}
.admin-avatar {
  width: 32px; height: 32px;
  border-radius: 50%;
  background: rgba(200,135,58,0.25);
  color: var(--accent);
  display: flex; align-items: center; justify-content: center;
  font-size: 0.85rem;
  font-weight: 600;
  flex-shrink: 0;
}
.admin-info {
  display: flex;
  flex-direction: column;
  overflow: hidden;
}
.admin-name {
  font-size: 0.82rem;
  font-weight: 500;
  color: #fff;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.admin-role {
  font-size: 0.72rem;
  color: rgba(255,255,255,0.35);
  font-family: var(--font-mono);
}
.sidebar.collapsed .admin-info { display: none; }

.logout-btn {
  background: none; border: none; cursor: pointer;
  color: rgba(255,255,255,0.3);
  padding: 6px; border-radius: 6px;
  transition: color var(--transition), background var(--transition);
  flex-shrink: 0;
}
.logout-btn:hover { color: #fc8181; background: rgba(252,129,129,0.1); }
.sidebar.collapsed .logout-btn { margin: 0 auto; }

/* ── Main ── */
.main {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
}

/* Topbar */
.topbar {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  padding: 28px 32px 0;
  margin-bottom: 24px;
}
.page-title {
  font-size: 1.5rem;
  font-weight: 600;
  color: var(--text);
  margin-bottom: 4px;
}
.page-sub {
  font-size: 0.85rem;
  color: var(--muted);
}
.topbar-badge {
  background: rgba(17,17,24,0.06);
  color: var(--muted);
  font-size: 0.72rem;
  font-family: var(--font-mono);
  letter-spacing: 1.5px;
  text-transform: uppercase;
  padding: 5px 12px;
  border-radius: 100px;
  border: 1px solid var(--border);
  white-space: nowrap;
}

/* Panel */
.panel {
  padding: 0 32px 40px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

/* Search card */
.search-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 20px 24px;
}
.search-row {
  display: flex;
  gap: 12px;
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
  font-family: var(--font-body);
  font-size: 0.9rem;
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

.filter-select {
  padding: 10px 12px;
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  font-family: var(--font-body);
  font-size: 0.88rem;
  color: var(--text);
  background: var(--bg);
  outline: none;
  cursor: pointer;
  transition: border-color 0.2s;
}
.filter-select:focus { border-color: var(--accent); }
.filter-select.sm { padding: 8px 10px; font-size: 0.82rem; }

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
  white-space: nowrap;
}
.btn-primary:hover:not(:disabled) { background: var(--accent); transform: translateY(-1px); }
.btn-primary:disabled { opacity: 0.45; cursor: not-allowed; }

.btn-ghost {
  padding: 9px 16px;
  background: transparent;
  color: var(--text);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  font-family: var(--font-body);
  font-size: 0.88rem;
  font-weight: 500;
  cursor: pointer;
  transition: background 0.2s;
  white-space: nowrap;
}
.btn-ghost:hover:not(:disabled) { background: var(--bg); }
.btn-ghost:disabled { opacity: 0.45; cursor: not-allowed; }

/* Placeholder */
.placeholder-result {
  background: var(--surface);
  border: 1px dashed var(--border);
  border-radius: var(--radius);
  padding: 48px 24px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  text-align: center;
}
.placeholder-icon { color: var(--border); }
.placeholder-text {
  font-size: 0.88rem;
  color: var(--muted);
  max-width: 340px;
  line-height: 1.6;
}
.placeholder-cols {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  justify-content: center;
  margin-top: 8px;
}
.col-pill {
  background: var(--bg);
  border: 1px solid var(--border);
  color: var(--muted);
  font-size: 0.72rem;
  font-family: var(--font-mono);
  padding: 3px 10px;
  border-radius: 100px;
}

/* Panel toolbar */
.panel-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
}
.toolbar-left {
  display: flex;
  gap: 10px;
  align-items: center;
}
.toolbar-right { display: flex; gap: 10px; }
.filter-input {
  padding: 9px 14px;
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  font-family: var(--font-body);
  font-size: 0.88rem;
  color: var(--text);
  background: var(--surface);
  outline: none;
  transition: border-color 0.2s;
  width: 220px;
}
.filter-input:focus { border-color: var(--accent); }

/* Table */
.table-wrap {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  overflow: hidden;
}
.data-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.875rem;
}
.data-table thead tr {
  background: var(--bg);
  border-bottom: 1px solid var(--border);
}
.data-table th {
  padding: 11px 16px;
  text-align: left;
  font-size: 0.72rem;
  font-weight: 600;
  letter-spacing: 0.8px;
  text-transform: uppercase;
  color: var(--muted);
  white-space: nowrap;
}
.data-table td {
  padding: 13px 16px;
  color: var(--text);
  border-bottom: 1px solid var(--border);
  vertical-align: middle;
}
.skeleton-row:last-child td { border-bottom: none; }

/* Skeleton loader */
.skel {
  height: 13px;
  background: linear-gradient(90deg, var(--bg) 25%, #e9eaec 50%, var(--bg) 75%);
  background-size: 200% 100%;
  animation: shimmer 1.4s infinite;
  border-radius: 4px;
  width: 70%;
}
.avatar-skel {
  width: 30px; height: 30px;
  border-radius: 50%;
  background: linear-gradient(90deg, var(--bg) 25%, #e9eaec 50%, var(--bg) 75%);
  background-size: 200% 100%;
  animation: shimmer 1.4s infinite;
  flex-shrink: 0;
}
@keyframes shimmer {
  0%   { background-position: 200% 0; }
  100% { background-position: -200% 0; }
}

.action-btns { display: flex; gap: 6px; }
.btn-ghost-sm {
  padding: 5px 11px;
  background: transparent;
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  font-family: var(--font-body);
  font-size: 0.78rem;
  font-weight: 500;
  color: var(--text);
  cursor: pointer;
  transition: background 0.15s, border-color 0.15s;
}
.btn-ghost-sm:hover:not(:disabled) { background: var(--bg); }
.btn-ghost-sm.danger { color: var(--danger); border-color: rgba(220,38,38,0.2); }
.btn-ghost-sm.danger:hover:not(:disabled) { background: rgba(220,38,38,0.05); }
.btn-ghost-sm:disabled { opacity: 0.4; cursor: not-allowed; }

.table-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 16px;
  border-top: 1px solid var(--border);
  background: var(--bg);
}
.table-info { font-size: 0.8rem; color: var(--muted); font-family: var(--font-mono); }
.pagination { display: flex; gap: 4px; }
.pg-btn {
  width: 30px; height: 30px;
  border-radius: var(--radius-sm);
  border: 1px solid var(--border);
  background: var(--surface);
  font-size: 0.82rem;
  color: var(--text);
  cursor: pointer;
  transition: background 0.15s;
  display: flex; align-items: center; justify-content: center;
}
.pg-btn:hover:not(:disabled) { background: var(--bg); }
.pg-btn.active { background: var(--text); color: #fff; border-color: var(--text); }
.pg-btn:disabled { opacity: 0.4; cursor: not-allowed; }

/* Responsive */
@media (max-width: 768px) {
  .sidebar { width: var(--sidebar-w-collapsed); }
  .sidebar .brand-text,
  .sidebar .nav-label,
  .sidebar .admin-info { display: none; }
  .topbar { padding: 20px 16px 0; }
  .panel { padding: 0 16px 32px; }
  .topbar-badge { display: none; }
}
</style>