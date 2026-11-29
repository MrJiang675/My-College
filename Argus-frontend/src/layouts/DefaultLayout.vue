<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import http from '@/api/http'
import ContextualAssistantDrawer from '@/components/ContextualAssistantDrawer.vue'
import BrandIcon from '@/components/ui/BrandIcon.vue'
import ThemeToggle from '@/components/ThemeToggle.vue'
import { moduleGuides, type ModuleGuideKey } from '@/constants/moduleGuides'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()

const progress = ref({ school: '', major: '', grade: '', complete: 0, documents: 0, entries: 0 })
function updateProgress(event: Event) {
  const detail = (event as CustomEvent).detail
  if (detail) Object.assign(progress.value, detail)
}
onMounted(async () => {
  window.addEventListener('argus:workspace-progress', updateProgress)
  if (!authStore.isUser) return
  try {
    const row = (await http.get('/college/workspace')).data.data
    const state = JSON.parse(row.payload)
    Object.assign(progress.value, {
      school: state.school || '',
      major: state.major || '',
      grade: state.grade || '',
      entries: state.entries?.length || 0,
      complete: [state.school, state.dept, state.major, state.grade].filter(Boolean).length * 25,
    })
    const docs = (await http.get('/documents')).data.data
    progress.value.documents = Array.isArray(docs)
      ? docs.filter((d) => d.status === 'READY').length
      : 0
  } catch {
    /* The work area displays its own load status. */
  }
})
onUnmounted(() => window.removeEventListener('argus:workspace-progress', updateProgress))
const userName = computed(() => authStore.currentUser?.displayName ?? '同学')

const currentTitle = computed(() => {
  if (route.path.startsWith('/app/college/practice')) return '模拟实验'
  if (route.path === '/app/college/mock-interview') return '模拟面试'
  if (route.path === '/app/groups')
    return route.query.tab === 'experience'
      ? '我的项目 · 我的经历'
      : route.query.tab === 'projects'
        ? '我的项目'
        : '协作小组'
  if (route.path.startsWith('/app/college')) {
    const moduleKey = String(route.params.module || 'college') as ModuleGuideKey
    return moduleGuides[moduleKey]?.title ?? '格物总览'
  }
  return (route.meta.title as string) || '格物问津'
})

const assistantVisible = ref(false)
const workspaceExpanded = ref(true)
function askAssistant() {
  assistantVisible.value = true
}

// ── 侧边栏折叠 ──
const immersiveLab = computed(() => route.meta.immersiveLab === true)
const sidebarCollapsed = ref(window.matchMedia('(max-width: 768px)').matches)
const compactMedia = window.matchMedia('(max-width: 768px)')
function syncCompact(event: MediaQueryListEvent) {
  sidebarCollapsed.value = event.matches
}
onMounted(() => compactMedia.addEventListener('change', syncCompact))
onUnmounted(() => compactMedia.removeEventListener('change', syncCompact))
watch(
  () => route.fullPath,
  () => {
    if (compactMedia.matches) sidebarCollapsed.value = true
  },
)
function toggleSidebar() {
  sidebarCollapsed.value = !sidebarCollapsed.value
}

// ── 用户菜单 ──
const showUserMenu = ref(false)

function toggleUserMenu() {
  showUserMenu.value = !showUserMenu.value
}

async function handleLogout() {
  showUserMenu.value = false
  await authStore.logout()
  router.push('/')
}

function onDocumentClick(e: MouseEvent) {
  const target = e.target as HTMLElement
  if (!target.closest('.user-menu-wrapper')) {
    showUserMenu.value = false
  }
}

onMounted(() => {
  document.addEventListener('click', onDocumentClick)
  window.addEventListener('argus:show-assistant', askAssistant)
})
onUnmounted(() => {
  document.removeEventListener('click', onDocumentClick)
  window.removeEventListener('argus:show-assistant', askAssistant)
})

// ── 当前激活菜单 ──
const activeMenu = computed(() => {
  const path = route.path
  if (path.startsWith('/app/college/practice')) return 'college-practice'
  if (path === '/app/college/mock-interview') return 'college-career'
  if (path.startsWith('/app/college/')) return 'college-' + String(route.params.module)
  if (path === '/app/college') return 'college'
  if (path.startsWith('/app/documents')) return 'documents'
  if (path.startsWith('/app/intelligent')) return 'qa'
  if (path.startsWith('/app/qa')) return 'qa'
  if (path.startsWith('/app/assistant')) return 'assistant'
  if (path.startsWith('/app/groups'))
    return route.query.tab === 'members' || route.query.tab === 'documents'
      ? 'groups'
      : 'college-project'
  if (path.startsWith('/app/admin/metrics')) return 'metrics'
  if (path.startsWith('/app/admin')) return 'admin'
  if (path.startsWith('/app/settings')) return 'settings'
  return 'college'
})

// ── 所有菜单项定义（角色无关） ──
interface MenuItem {
  key: string
  label: string
  group?: string
  icon: string
  path: string
  roles: readonly string[]
}

const allMenuItems: MenuItem[] = [
  {
    key: 'college',
    label: '格物总览',
    group: '大学生一站式工作台',
    icon: '⌂',
    path: '/app/college',
    roles: ['USER'],
  },
  ...[
    ['learn', '01 学习助手'],
    ['practice', '02 模拟实验'],
    ['opps', '03 校园机会与办事'],
    ['project', '04 我的项目'],
    ['career', '05 升学就业'],
  ].map(([key, label]) => ({
    key: 'college-' + key,
    label: label!,
    group: '大学生一站式工作台',
    icon: '',
    path: key === 'project' ? '/app/groups?tab=projects' : '/app/college/' + key,
    roles: ['USER'],
  })),
  {
    key: 'documents',
    label: '文档管理',
    group: '资源与协作',
    icon: `<svg width="20" height="20" viewBox="0 0 24 24" fill="none"><path d="M14 2H7C5.89543 2 5 2.89543 5 4V20C5 21.1046 5.89543 22 7 22H17C18.1046 22 19 21.1046 19 20V7L14 2Z" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/><path d="M14 2V7H19" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg>`,
    path: '/app/documents',
    roles: ['USER'] as const,
  },
  {
    key: 'qa',
    label: '智能问答',
    group: '资源与协作',
    icon: `<svg width="20" height="20" viewBox="0 0 24 24" fill="none"><circle cx="11" cy="11" r="7" stroke="currentColor" stroke-width="1.5"/><path d="M19 19L16 16" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>`,
    path: '/app/intelligent',
    roles: ['USER'] as const,
  },
  {
    key: 'groups',
    label: '协作小组',
    group: '资源与协作',
    icon: `<svg width="20" height="20" viewBox="0 0 24 24" fill="none"><circle cx="8" cy="7" r="3" stroke="currentColor" stroke-width="1.5"/><circle cx="16" cy="7" r="3" stroke="currentColor" stroke-width="1.5"/><path d="M2 20V19C2 16.7909 3.79086 15 6 15H10C12.2091 15 14 16.7909 14 19V20" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/><path d="M14 15H16C18.2091 15 20 16.7909 20 19V20" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>`,
    path: '/app/groups?tab=members',
    roles: ['USER'] as const,
  },
]

// ── 按角色过滤后的菜单项 ──
const menuItems = computed(() =>
  allMenuItems.filter((item) => {
    const role = authStore.currentUser?.systemRole
    return role && (item.roles as readonly string[]).includes(role)
  }),
)

const menuGroups = computed(() => {
  const groups: { label: string; items: MenuItem[] }[] = []
  for (const item of menuItems.value) {
    const group = item.group ?? '资源与协作'
    const existing = groups.find((entry) => entry.label === group)
    if (existing) {
      existing.items.push(item)
    } else {
      groups.push({ label: group, items: [item] })
    }
  }
  return groups
})

const allBottomItems: MenuItem[] = [
  {
    key: 'admin',
    label: '用户管理',
    icon: `<svg width="20" height="20" viewBox="0 0 24 24" fill="none"><rect x="3" y="3" width="18" height="18" rx="4" stroke="currentColor" stroke-width="1.5"/><path d="M12 8V12L15 14" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>`,
    path: '/app/admin/users',
    roles: ['ADMIN'] as const,
  },
  {
    key: 'metrics',
    label: '使用统计',
    icon: `<svg width="20" height="20" viewBox="0 0 24 24" fill="none"><path d="M3 3V16C3 17.1046 3.89543 18 5 18H19C20.1046 18 21 17.1046 21 16V8C21 6.89543 20.1046 6 19 6H12L10 3H5C3.89543 3 3 3.89543 3 5V3Z" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/><path d="M7 14L10 10L13 12L17 8" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>`,
    path: '/app/admin/metrics',
    roles: ['ADMIN'] as const,
  },
  {
    key: 'settings',
    label: '系统设置',
    icon: `<svg width="20" height="20" viewBox="0 0 24 24" fill="none"><circle cx="12" cy="12" r="3" stroke="currentColor" stroke-width="1.5"/><path d="M12 2V4M12 20V22M4.22 4.22L5.64 5.64M18.36 18.36L19.78 19.78M2 12H4M20 12H22M4.22 19.78L5.64 18.36M18.36 5.64L19.78 4.22" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>`,
    path: '/app/settings',
    roles: ['ADMIN', 'USER'] as const,
  },
]

const bottomItems = computed(() =>
  allBottomItems.filter((item) => {
    const role = authStore.currentUser?.systemRole
    if (!role || !(item.roles as readonly string[]).includes(role)) {
      return false
    }
    return item.key !== 'settings' || authStore.currentUser?.passwordEnabled
  }),
)

function navigateTo(path: string) {
  if (window.matchMedia('(max-width: 768px)').matches) {
    sidebarCollapsed.value = true
  }
  router.push(path)
}
</script>

<template>
  <div class="app-layout" :class="{ collapsed: sidebarCollapsed, 'immersive-lab': immersiveLab }">
    <ContextualAssistantDrawer v-model:open="assistantVisible" />
    <!-- ── 侧边栏 ── -->
    <aside v-show="!immersiveLab" class="sidebar">
      <!-- Logo -->
      <div class="sidebar-brand" @click="navigateTo('/')">
        <div class="sidebar-brand__mark">
          <svg width="22" height="22" viewBox="0 0 32 32" fill="none">
            <defs>
              <linearGradient id="sidebarLogoGrad" x1="2" y1="2" x2="30" y2="30">
                <stop stop-color="#4A90D9" />
                <stop offset="1" stop-color="#5CC9C1" />
              </linearGradient>
              <path
                id="sPetal"
                d="M16 3C17.5 6 20 9 22.5 10C20 11 17.5 11.5 16 13C14.5 11.5 12 11 9.5 10C12 9 14.5 6 16 3Z"
                fill="url(#sidebarLogoGrad)"
                opacity="0.7"
              />
            </defs>
            <use href="#sPetal" />
            <use href="#sPetal" transform="rotate(90 16 16)" />
            <use href="#sPetal" transform="rotate(180 16 16)" />
            <use href="#sPetal" transform="rotate(270 16 16)" />
            <circle cx="16" cy="16" r="5.5" fill="url(#sidebarLogoGrad)" />
          </svg>
        </div>
        <div v-show="!sidebarCollapsed" class="sidebar-brand__text">
          <span class="sidebar-brand__eyebrow">大学生一站式工作台</span>
          <span class="sidebar-brand__title">格物问津</span>
        </div>
      </div>

      <!-- 主导航 -->
      <nav class="sidebar-nav" aria-label="主导航">
        <section v-for="group in menuGroups" :key="group.label">
          <button
            v-if="group.label === '大学生一站式工作台' && !sidebarCollapsed"
            class="sidebar-nav__label tree-toggle"
            :aria-expanded="workspaceExpanded"
            @click="workspaceExpanded = !workspaceExpanded"
          >
            {{ group.label }} {{ workspaceExpanded ? '⌄' : '›' }}
          </button>
          <p v-else-if="!sidebarCollapsed" class="sidebar-nav__label">{{ group.label }}</p>
          <div
            v-show="group.label !== '大学生一站式工作台' || workspaceExpanded"
            :class="{ 'workspace-tree': group.label === '大学生一站式工作台' && !sidebarCollapsed }"
          >
            <a
              v-for="item in group.items"
              :key="item.key"
              :href="item.path"
              class="nav-item"
              :class="{ 'is-active': activeMenu === item.key }"
              :title="item.label"
              @click.prevent="navigateTo(item.path)"
            >
              <span class="nav-icon"><BrandIcon :name="item.key" :size="19"/></span><span v-show="!sidebarCollapsed" class="nav-text">{{ item.label }}</span>
            </a>
          </div>
        </section>
        <section v-if="authStore.isUser && !sidebarCollapsed" class="sidebar-progress">
          <button @click="navigateTo('/app/college?profile=1')">
            {{ progress.school || '完善校园档案' }} · {{ progress.major || '专业待填' }} ·
            {{ progress.grade || '年级待填' }}
          </button>
          <small
            >档案 {{ progress.complete }}% · 讲义 {{ progress.documents }} · 经历
            {{ progress.entries }}</small
          >
        </section>
      </nav>
      <!-- 底部导航 -->
      <div v-if="bottomItems.length" class="sidebar-bottom">
        <span v-show="!sidebarCollapsed" class="sidebar-nav__label">账号与系统</span>
        <button
          v-for="item in bottomItems"
          :key="item.key"
          type="button"
          class="nav-item"
          :class="{ active: activeMenu === item.key }"
          :title="sidebarCollapsed ? item.label : undefined"
          @click="navigateTo(item.path)"
        >
          <span class="nav-item__bar" />
          <span class="nav-icon"><BrandIcon :name="item.key" :size="19"/></span>
          <span v-show="!sidebarCollapsed" class="nav-label">{{ item.label }}</span>
          <span v-show="!sidebarCollapsed && activeMenu === item.key" class="nav-item__dot" />
        </button>
      </div>
    </aside>
    <button
      v-if="!sidebarCollapsed && !immersiveLab"
      type="button"
      class="sidebar-backdrop"
      aria-label="关闭导航菜单"
      @click="sidebarCollapsed = true"
    />

    <!-- ── 主区域 ── -->
    <div class="main-area">
      <!-- 顶栏 -->
      <header class="topbar">
        <div class="topbar-left">
          <button
            v-if="!immersiveLab"
            class="btn-sidebar-toggle"
            :title="sidebarCollapsed ? '展开侧边栏' : '折叠侧边栏'"
            @click="toggleSidebar"
          >
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none">
              <path
                d="M4 6H20M4 12H14M4 18H20"
                stroke="currentColor"
                stroke-width="1.8"
                stroke-linecap="round"
              />
            </svg>
          </button>
          <div class="breadcrumb">
            <span class="breadcrumb-eyebrow">格物问津</span>
            <span class="breadcrumb-sep">/</span>
            <span class="breadcrumb-current">{{ currentTitle }}</span>
          </div>
        </div>
        <div class="topbar-right">
          <ThemeToggle />
          <el-tooltip
            v-if="authStore.isUser"
            :content="
              route.path.startsWith('/app/college')
                ? '带上当前材料、实验参数或任务上下文'
                : '打开独立 AI 助手，管理多轮会话'
            "
            placement="bottom"
          >
            <button type="button" class="ask-assistant-btn" @click="askAssistant">
              <svg width="17" height="17" viewBox="0 0 24 24" fill="none" aria-hidden="true">
                <path
                  d="M8 10h8M8 14h5M21 12a9 9 0 0 1-9 9H5l-3 2 1-5a9 9 0 1 1 18-6Z"
                  stroke="currentColor"
                  stroke-width="1.7"
                  stroke-linecap="round"
                  stroke-linejoin="round"
                />
              </svg>
              <span>问助手</span>
            </button>
          </el-tooltip>
          <div class="user-menu-wrapper">
            <button class="user-chip" :class="{ 'is-open': showUserMenu }" @click="toggleUserMenu">
              <span class="user-chip__avatar">{{ userName.charAt(0).toUpperCase() }}</span>
              <span class="user-chip__text">
                <span class="user-chip__name">{{ userName }}</span>
                <span class="user-chip__role">{{ authStore.isAdmin ? '系统管理员' : '同学' }}</span>
              </span>
              <svg class="user-chip__caret" width="12" height="12" viewBox="0 0 24 24" fill="none">
                <path
                  d="M6 9l6 6 6-6"
                  stroke="currentColor"
                  stroke-width="2"
                  stroke-linecap="round"
                  stroke-linejoin="round"
                />
              </svg>
            </button>
            <!-- 下拉菜单 -->
            <div v-if="showUserMenu" class="user-dropdown">
              <div class="dropdown-header">
                <div class="dropdown-header__avatar">{{ userName.charAt(0).toUpperCase() }}</div>
                <div class="dropdown-header__text">
                  <span class="dropdown-name">{{ userName }}</span>
                  <span class="dropdown-role">{{ authStore.isAdmin ? '系统管理员' : '同学' }}</span>
                </div>
              </div>
              <div class="dropdown-divider"></div>
              <button class="dropdown-item" @click="handleLogout">
                <svg width="15" height="15" viewBox="0 0 24 24" fill="none">
                  <path
                    d="M9 21H5C4.46957 21 3.96086 20.7893 3.58579 20.4142C3.21071 20.0391 3 19.5304 3 19V5C3 4.46957 3.21071 3.96086 3.58579 3.58579C3.96086 3.21071 4.46957 3 5 3H9"
                    stroke="currentColor"
                    stroke-width="1.7"
                    stroke-linecap="round"
                    stroke-linejoin="round"
                  />
                  <path
                    d="M16 17L21 12L16 7"
                    stroke="currentColor"
                    stroke-width="1.7"
                    stroke-linecap="round"
                    stroke-linejoin="round"
                  />
                  <path
                    d="M21 12H9"
                    stroke="currentColor"
                    stroke-width="1.7"
                    stroke-linecap="round"
                  />
                </svg>
                <span>退出登录</span>
              </button>
            </div>
          </div>
        </div>
      </header>

      <!-- 内容区 -->
      <main class="main-content">
        <router-view />
      </main>
    </div>
  </div>
</template>

<style scoped>
/* ════════════ Layout ════════════ */
.app-layout {
  display: flex;
  min-height: 100vh;
  background: var(--surface-subtle);
}

/* ════════════ Sidebar ════════════ */
.sidebar-progress {
  padding: 14px;
  font-size: 12px;
  border-top: 1px solid var(--border-default);
}
.sidebar-progress button {
  border: 0;
  background: transparent;
  color: inherit;
  text-align: left;
}
.sidebar-progress small {
  display: block;
  margin-top: 8px;
}
.sidebar {
  width: 244px;
  flex-shrink: 0;
  background: var(--sidebar-background);
  display: flex;
  flex-direction: column;
  border-right: 1px solid var(--border-default);
  transition: width 0.25s cubic-bezier(0.16, 1, 0.3, 1);
  overflow: hidden;
  position: fixed;
  top: 0;
  left: 0;
  bottom: 0;
  z-index: 50;
}

.sidebar::before {
  content: '';
  position: absolute;
  top: 0;
  right: 0;
  bottom: 0;
  width: 1px;
  background: linear-gradient(to bottom, transparent, rgba(74, 144, 217, 0.15), transparent);
  pointer-events: none;
}

.sidebar-backdrop {
  display: none;
}

.collapsed .sidebar {
  width: 68px;
}

/* Brand */
.sidebar-brand {
  display: flex;
  align-items: center;
  gap: 11px;
  padding: 20px 16px;
  cursor: pointer;
  border-bottom: 1px dashed var(--border-default);
  flex-shrink: 0;
  position: relative;
}

.sidebar-brand__mark {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  border-radius: 10px;
  background: var(--surface-white);
  box-shadow: 0 2px 8px rgba(74, 144, 217, 0.1);
  flex-shrink: 0;
  transition: transform 0.25s ease;
}

.sidebar-brand:hover .sidebar-brand__mark {
  transform: rotate(6deg) scale(1.05);
}

.sidebar-brand__text {
  display: flex;
  flex-direction: column;
  gap: 1px;
  min-width: 0;
}

.sidebar-brand__eyebrow {
  font-family: 'Poppins', sans-serif;
  font-size: 0.6rem;
  font-weight: 600;
  letter-spacing: 0.18em;
  text-transform: uppercase;
  color: var(--text-muted);
}

.sidebar-brand__title {
  font-family: 'Poppins', 'Noto Sans SC', sans-serif;
  font-weight: 700;
  font-size: 0.95rem;
  color: var(--text-primary);
  white-space: nowrap;
  letter-spacing: -0.01em;
}

.sidebar-nav {
  flex: 1;
  padding: 14px 10px 8px;
  overflow-y: auto;
  scrollbar-width: thin;
  scrollbar-color: var(--border-default) transparent;
}

.sidebar-nav::-webkit-scrollbar {
  width: 4px;
}

.sidebar-nav::-webkit-scrollbar-thumb {
  background: var(--border-default);
  border-radius: 2px;
}

.sidebar-nav__label {
  display: block;
  padding: 4px 12px 8px;
  font-family: 'Poppins', sans-serif;
  font-size: 0.66rem;
  font-weight: 700;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  color: var(--text-muted);
}

.sidebar-bottom {
  padding: 10px 10px 16px;
  border-top: 1px dashed var(--border-default);
}

.brand-text {
  display: none;
}

/* Collapsed tweaks */
.collapsed .sidebar-brand {
  justify-content: center;
  padding: 20px 0;
}

.collapsed .sidebar-nav {
  padding: 14px 8px 8px;
}

.collapsed .sidebar-bottom {
  padding: 10px 8px 16px;
}

.collapsed .sidebar-nav__label {
  display: none;
}

/* ════════════ Nav items ════════════ */
.nav-item {
  position: relative;
  width: 100%;
  display: flex;
  align-items: center;
  gap: 11px;
  padding: 9px 11px 9px 13px;
  margin-bottom: 2px;
  border-radius: 9px;
  color: var(--text-secondary);
  cursor: pointer;
  transition: all 0.15s ease;
  font-size: 0.88rem;
  font-weight: 500;
  white-space: nowrap;
  background: transparent;
  text-align: left;
}

.nav-item:hover {
  background: rgba(74, 144, 217, 0.06);
  color: var(--text-primary);
}

.nav-item.active {
  background: var(--surface-accent);
  color: var(--brand-primary-dark);
  font-weight: 600;
}

.nav-item__bar {
  position: absolute;
  left: 4px;
  top: 50%;
  transform: translateY(-50%);
  width: 3px;
  height: 20px;
  border-radius: 2px;
  background: transparent;
  transition: background 0.2s ease;
}

.nav-item.active .nav-item__bar {
  background: linear-gradient(to bottom, var(--brand-primary), var(--brand-accent));
}

.nav-icon {
  width: 20px;
  height: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.nav-label {
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
}

.nav-item__dot {
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: var(--brand-accent);
  flex-shrink: 0;
  box-shadow: 0 0 6px rgba(92, 201, 193, 0.5);
}

.college-nav-item {
  gap: 0;
  padding: 0;
}

.college-nav-item__link {
  display: flex;
  align-items: center;
  gap: 11px;
  flex: 1;
  min-width: 0;
  padding: 9px 0 9px 13px;
  background: transparent;
  color: inherit;
  font: inherit;
  text-align: left;
  cursor: pointer;
}

.college-nav-item__toggle {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 32px;
  flex-shrink: 0;
  margin-right: 6px;
  padding: 0;
  border-radius: 7px;
  background: transparent;
  color: var(--text-muted);
  cursor: pointer;
  transition:
    color 0.15s ease,
    background 0.15s ease;
}

.college-nav-item__toggle:hover {
  background: var(--surface-subtle);
  color: var(--brand-primary);
}

.college-nav-item__toggle svg {
  transition: transform 0.18s ease;
}

.college-nav-item__toggle svg.rotated {
  transform: rotate(90deg);
}

.college-submenu {
  display: flex;
  flex-direction: column;
  gap: 2px;
  margin: 2px 0 8px 22px;
  padding: 4px 0 4px 10px;
  border-left: 1px solid var(--border-default);
  transform-origin: top;
}

.college-submenu__item {
  display: flex;
  align-items: center;
  gap: 8px;
  width: 100%;
  padding: 7px 8px;
  border-radius: 7px;
  background: transparent;
  color: var(--text-secondary);
  font-size: 0.8rem;
  text-align: left;
  cursor: pointer;
  transition:
    color 0.15s ease,
    background 0.15s ease;
}

.college-submenu__item:hover {
  background: var(--surface-subtle);
  color: var(--text-primary);
}

.college-submenu__item.active {
  background: var(--surface-accent);
  color: var(--brand-primary-dark);
  font-weight: 600;
}

.college-submenu__index {
  width: 18px;
  flex-shrink: 0;
  color: var(--text-muted);
  font-family: 'Poppins', sans-serif;
  font-size: 0.62rem;
  letter-spacing: 0.04em;
}

.college-submenu__label {
  flex: 1;
}

.college-submenu__dot {
  width: 5px;
  height: 5px;
  flex-shrink: 0;
  border-radius: 50%;
  background: var(--brand-accent);
}

.college-submenu-enter-active,
.college-submenu-leave-active {
  transition:
    opacity 0.16s ease,
    transform 0.16s ease;
}

.college-submenu-enter-from,
.college-submenu-leave-to {
  opacity: 0;
  transform: translateY(-4px);
}

.collapsed .nav-item {
  padding: 9px;
  justify-content: center;
}

.collapsed .college-nav-item {
  padding: 0;
}

.collapsed .college-nav-item__link {
  justify-content: center;
  padding: 9px;
}

.collapsed .nav-item__bar {
  left: 0;
}

/* ════════════ Main Area ════════════ */
.main-area {
  flex: 1;
  margin-left: 244px;
  display: flex;
  flex-direction: column;
  min-height: 100vh;
  transition: margin-left 0.25s cubic-bezier(0.16, 1, 0.3, 1);
}

.collapsed .main-area {
  margin-left: 68px;
}

/* ════════════ Topbar ════════════ */
.topbar {
  height: 64px;
  background: var(--surface-glass);
  backdrop-filter: saturate(180%) blur(12px);
  border-bottom: 1px solid var(--border-default);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 28px;
  position: sticky;
  top: 0;
  z-index: 40;
  flex-shrink: 0;
}

.topbar-left {
  display: flex;
  align-items: center;
  gap: 14px;
}

.btn-sidebar-toggle {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 34px;
  height: 34px;
  border-radius: 9px;
  background: transparent;
  border: 1px solid transparent;
  color: var(--text-secondary);
  cursor: pointer;
  transition: all 0.15s ease;
}

.btn-sidebar-toggle:hover {
  background: var(--surface-subtle);
  border-color: var(--border-default);
  color: var(--brand-primary);
}

.breadcrumb {
  display: flex;
  align-items: baseline;
  gap: 7px;
}

.breadcrumb-eyebrow {
  font-family: 'Poppins', sans-serif;
  font-size: 0.68rem;
  font-weight: 700;
  letter-spacing: 0.18em;
  text-transform: uppercase;
  color: var(--text-muted);
}

.breadcrumb-sep {
  color: var(--text-muted);
  font-size: 0.86rem;
  font-weight: 300;
}

.breadcrumb-current {
  font-family: 'Poppins', 'Noto Sans SC', sans-serif;
  font-size: 0.95rem;
  font-weight: 700;
  color: var(--text-primary);
  letter-spacing: -0.01em;
}

.topbar-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.ask-assistant-btn {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  min-height: 36px;
  padding: 7px 13px;
  border: 1px solid rgba(74, 144, 217, 0.2);
  border-radius: var(--radius-sm);
  background: var(--surface-accent);
  color: var(--brand-primary-dark);
  font-size: 0.82rem;
  font-weight: 700;
  transition: all 0.18s ease;
}
.ask-assistant-btn:hover {
  background: var(--surface-accent-strong);
  border-color: var(--brand-primary);
}

/* User chip */
.user-chip {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 5px 10px 5px 5px;
  background: var(--surface-white);
  border: 1px solid var(--border-default);
  border-radius: 100px;
  cursor: pointer;
  font-family: inherit;
  transition: all 0.18s ease;
}

.user-chip:hover {
  border-color: var(--brand-primary);
  box-shadow: 0 2px 8px rgba(74, 144, 217, 0.12);
}

.user-chip.is-open {
  border-color: var(--brand-primary);
  box-shadow: 0 0 0 3px rgba(74, 144, 217, 0.12);
}

.user-chip__avatar {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 28px;
  border-radius: 50%;
  background: linear-gradient(135deg, var(--brand-primary), var(--brand-accent));
  color: #fff;
  font-size: 0.76rem;
  font-weight: 700;
  flex-shrink: 0;
  box-shadow: 0 2px 6px rgba(74, 144, 217, 0.25);
}

.user-chip__text {
  display: flex;
  flex-direction: column;
  line-height: 1.2;
  text-align: left;
}

.user-chip__name {
  font-size: 0.82rem;
  font-weight: 600;
  color: var(--text-primary);
}

.user-chip__role {
  font-family: 'Poppins', sans-serif;
  font-size: 0.62rem;
  font-weight: 600;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: var(--text-muted);
}

.user-chip__caret {
  color: var(--text-muted);
  transition: transform 0.2s ease;
  flex-shrink: 0;
}

.user-chip.is-open .user-chip__caret {
  transform: rotate(180deg);
  color: var(--brand-primary);
}

/* Hide extra text when very narrow */
@media (max-width: 640px) {
  .ask-assistant-btn span {
    display: none;
  }
  .ask-assistant-btn {
    padding: 7px 9px;
  }
  .user-chip__text {
    display: none;
  }

  .user-chip {
    padding: 5px;
  }
}

/* ── 用户下拉菜单 ── */
.user-menu-wrapper {
  position: relative;
}

.user-dropdown {
  position: absolute;
  top: calc(100% + 10px);
  right: 0;
  width: 240px;
  background: var(--surface-white);
  border: 1px solid var(--border-default);
  border-radius: 14px;
  box-shadow: 0 12px 32px rgba(15, 23, 42, 0.1);
  z-index: 100;
  animation: dropdown-in 0.18s cubic-bezier(0.16, 1, 0.3, 1);
  overflow: hidden;
}

@keyframes dropdown-in {
  from {
    opacity: 0;
    transform: translateY(-6px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.dropdown-header {
  display: flex;
  align-items: center;
  gap: 11px;
  padding: 14px 16px 12px;
  background: linear-gradient(135deg, rgba(74, 144, 217, 0.04), rgba(92, 201, 193, 0.04));
  border-bottom: 1px dashed var(--border-default);
}

.dropdown-header__avatar {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  border-radius: 10px;
  background: linear-gradient(135deg, var(--brand-primary), var(--brand-accent));
  color: #fff;
  font-size: 0.92rem;
  font-weight: 700;
  box-shadow: 0 4px 12px rgba(74, 144, 217, 0.25);
  flex-shrink: 0;
}

.dropdown-header__text {
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
}

.dropdown-name {
  display: block;
  font-size: 0.9rem;
  font-weight: 700;
  color: var(--text-primary);
  line-height: 1.25;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.dropdown-role {
  display: block;
  font-family: 'Poppins', sans-serif;
  font-size: 0.62rem;
  font-weight: 600;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: var(--brand-primary);
}

.dropdown-divider {
  display: none;
}

.dropdown-item {
  display: flex;
  align-items: center;
  gap: 10px;
  width: 100%;
  padding: 11px 16px;
  font-family: inherit;
  font-size: 0.85rem;
  font-weight: 500;
  color: var(--text-secondary);
  background: transparent;
  border: none;
  cursor: pointer;
  transition: all 0.15s ease;
}

.dropdown-item:hover {
  background: rgba(239, 68, 68, 0.06);
  color: var(--el-color-danger);
}

/* ════════════ Content ════════════ */
.main-content {
  flex: 1;
  padding: 28px 32px;
}

/* ════════════ Responsive ════════════ */
@media (max-width: 768px) {
  .sidebar-backdrop {
    position: fixed;
    inset: 0;
    z-index: 45;
    display: block;
    border: 0;
    background: rgba(15, 23, 42, 0.28);
    cursor: pointer;
  }

  .sidebar {
    width: 0;
  }

  .app-layout:not(.collapsed) .sidebar {
    width: 244px;
  }

  .main-area,
  .collapsed .main-area {
    min-width: 0;
    margin-left: 0;
  }

  .collapsed .sidebar {
    width: 0;
  }

  .main-content {
    padding: 20px 16px;
  }
}
</style>

<style scoped>
.tree-toggle {
  border: 0;
  background: none;
  cursor: pointer;
  width: 100%;
  text-align: left;
  color: var(--text-secondary);
}
.workspace-tree {
  margin-left: 14px;
  padding-left: 12px;
  border-left: 1px solid var(--border-default);
}
.workspace-tree .nav-item {
  font-size: 13px;
  color: var(--text-secondary);
  position: relative;
}
.workspace-tree .nav-item.is-active {
  background: var(--accent-soft);
  color: var(--accent-primary);
  border-radius: 10px;
}
.workspace-tree .nav-item.is-active::before {
  content: '';
  position: absolute;
  left: -13px;
  top: 10px;
  bottom: 10px;
  width: 3px;
  background: var(--accent-primary);
  border-radius: 3px;
}
</style>

<style scoped>
@media (max-width: 600px) {
  .breadcrumb {
    display: none;
  }
  .topbar-left {
    flex: 0 0 auto;
  }
  .topbar-right {
    gap: 8px;
  }
  .topbar {
    padding: 10px 12px;
  }
  .theme-segment {
    flex-shrink: 0;
  }
}
</style>

<style scoped>
.sidebar {
  background: var(--sidebar);
  color: var(--sidebar-foreground);
  border-color: var(--sidebar-border);
}
.sidebar-brand__title {
  color: var(--sidebar-foreground);
  font-size: 21px;
  letter-spacing: 0.08em;
}
.sidebar-brand__eyebrow {
  color: var(--muted-foreground);
  font-size: 10px;
}
.nav-item {
  border-radius: var(--radius-md);
  color: var(--sidebar-foreground);
}
.nav-item.is-active,
.workspace-tree .nav-item.is-active {
  background: var(--sidebar-accent);
  color: var(--sidebar-accent-foreground);
}
.nav-item.is-active:before {
  content: '';
  position: absolute;
  left: 0;
  top: 10px;
  bottom: 10px;
  width: 3px;
  background: var(--sidebar-accent-foreground);
  border-radius: 3px;
}
.sidebar-footer {
  border-color: var(--sidebar-border);
  background: var(--sidebar);
}
.topbar {
  background: var(--card);
  border-color: var(--border);
  color: var(--card-foreground);
}
</style>

<style scoped>.app-layout.immersive-lab .main-area{margin-left:0;width:100%;min-width:0}.app-layout.immersive-lab .main-content{padding:16px 24px;min-width:0}.app-layout.immersive-lab .topbar{display:none}@media(max-width:650px){.app-layout.immersive-lab .main-content{padding:16px}}</style>

<style scoped>
.app-layout .sidebar{background:var(--sidebar-bg);border-right:1px solid #2dd4bf24;color:#d3e3ec;box-shadow:8px 0 28px #0623260a}
.app-layout .sidebar .sidebar-brand__title{color:#fff}.app-layout .sidebar .sidebar-brand__subtitle,.app-layout .sidebar .sidebar-nav__label{color:#9ebbc9}.app-layout .sidebar .nav-item{color:#bed2df;border-radius:11px}.app-layout .sidebar .nav-item:hover{background:#ffffff08;color:#fff}.app-layout .sidebar .nav-item.is-active{background:#2dd4bf24;color:#fff;font-weight:650}.app-layout .sidebar .nav-item.is-active::before{background:#2dd4bf;box-shadow:0 0 10px #2dd4bf80;width:3px}.app-layout .sidebar .sidebar-progress{background:#ffffff0f;border:1px solid #ffffff14;border-radius:14px;color:#c4dce7}.app-layout .sidebar .sidebar-progress small,.app-layout .sidebar .sidebar-progress p{color:#afcbd9}.app-layout .sidebar .sidebar-brand__mark{background:#2dd4bf12;box-shadow:0 0 25px #2dd4bf17;border-radius:13px}.app-layout .sidebar .workspace-tree{border-left-color:#ffffff14}.app-layout .sidebar .sidebar-progress progress{accent-color:#2dd4bf}.app-layout .sidebar .workspace-tree .nav-text{color:inherit}
</style>

<style scoped>.app-layout .sidebar .sidebar-progress button{background:transparent;color:#dbeaf2}.app-layout .sidebar .sidebar-progress strong{color:#f1fbff}.app-layout .sidebar .nav-label{color:inherit}</style>

<style scoped>.app-layout .sidebar .sidebar-brand__eyebrow{color:#a8c5d3}.app-layout .user-chip__avatar{background:#0f4c5c;color:#fff}</style>
