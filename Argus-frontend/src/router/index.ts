import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/preview/practice/lab',
      component: () => import('../views/college/components/PracticeLabPage.vue'),
      props: { preview: true },
      meta: { title: '模拟实验 · 公开预览 - 格物问津', publicPreview: true },
    },
    { path: '/college/mock-interview', redirect: '/app/college/mock-interview' },
    {
      path: '/preview',
      component: () => import('../views/college/PreviewWorkspace.vue'),
      meta: { title: '在线体验 - 格物问津', publicPreview: true },
    },
    // ── 公开页面（无侧边栏布局） ──
    {
      path: '/',
      name: 'home',
      component: () => import('../views/HomeView.vue'),
      meta: { title: '格物问津｜从模拟实验到校园机遇与生涯探索' },
    },
    {
      path: '/login',
      name: 'login',
      component: () => import('../views/LoginView.vue'),
      meta: { title: '登录 - 格物问津' },
    },

    // ── 认证后的工作区（含侧边栏布局） ──
    {
      path: '/app',
      component: () => import('../layouts/DefaultLayout.vue'),
      redirect: '/app/college',
      children: [
        {
          path: 'college/practice',
          component: () => import('../views/college/components/PracticeSetupPage.vue'),
          meta: { title: '模拟实验 · 提问与材料 - 格物问津' },
        },
        {
          path: 'college/practice/lab',
          component: () => import('../views/college/components/PracticeLabPage.vue'),
          meta: { title: '模拟实验 · 模拟实验台 - 格物问津' },
        },
        { path: 'college/campus', redirect: '/app/college/opps?view=affairs' },
        { path: 'college/project', redirect: '/app/groups?tab=projects' },
        { path: 'college/experience', redirect: '/app/groups?tab=experience' },
        {
          path: 'college/mock-interview',
          component: () => import('../views/college/MockInterviewView.vue'),
          meta: { title: '模拟面试 - 格物问津' },
        },
        {
          path: 'intelligent',
          component: () => import('../views/qa/UnifiedQaAssistantView.vue'),
          meta: { title: '智能问答 - 格物问津' },
        },
        {
          path: 'college/:module?',
          name: 'college',
          component: () => import('../views/college/CollegeView.vue'),
          meta: { title: '格物总览 - 格物问津' },
        },

        {
          path: 'documents',
          name: 'documents',
          component: () => import('../views/documents/DocumentListView.vue'),
          meta: { title: '文档管理 - 格物问津' },
        },
        {
          path: 'qa',
          name: 'qa',
          redirect: (to) => ({
            path: '/app/intelligent',
            query: { ...to.query, mode: 'knowledge' },
          }),
          meta: { title: '知识库问答 - 格物问津' },
        },
        {
          path: 'assistant',
          name: 'assistant',
          redirect: (to) => ({
            path: '/app/intelligent',
            query: {
              ...to.query,
              mode: 'assistant',
              ...(to.params.sessionId ? { sessionId: String(to.params.sessionId) } : {}),
            },
          }),
          meta: { title: 'AI 助手 - 格物问津' },
        },
        {
          path: 'assistant/:sessionId',
          name: 'assistant-chat',
          redirect: (to) => ({
            path: '/app/intelligent',
            query: {
              ...to.query,
              mode: 'assistant',
              ...(to.params.sessionId ? { sessionId: String(to.params.sessionId) } : {}),
            },
          }),
          meta: { title: 'AI 助手 - 格物问津' },
        },
        {
          path: 'groups',
          name: 'groups',
          component: () => import('../views/groups/GroupWorkspace.vue'),
          meta: { title: '协作小组 - 格物问津' },
        },
        {
          path: 'admin/users',
          name: 'admin-users',
          component: () => import('../views/admin/UserManagementView.vue'),
          meta: { title: '用户管理 - 格物问津', requireAdmin: true },
        },
        {
          path: 'admin/metrics',
          name: 'admin-metrics',
          component: () => import('../views/admin/MetricsView.vue'),
          meta: { title: '使用统计 - 格物问津', requireAdmin: true },
        },
        {
          path: 'settings',
          name: 'settings',
          component: () => import('../views/settings/SettingsView.vue'),
          meta: { title: '系统设置 - 格物问津' },
        },
      ],
    },

    // ── 404 ──
    {
      path: '/:pathMatch(.*)*',
      name: 'not-found',
      component: () => import('../views/NotFoundView.vue'),
      meta: { title: '页面未找到 - 格物问津' },
    },
  ],
  scrollBehavior() {
    return { top: 0 }
  },
})

// 全局标题守卫
router.afterEach((to) => {
  const modules: Record<string, string> = {
    learn: '学习助手',
    opps: '校园机会与办事',
    career: '升学就业',
    experience: '我的项目',
    practice: '模拟实验',
  }
  const moduleName = to.name === 'college' ? modules[String(to.params.module || '')] : undefined
  document.title = moduleName
    ? `${moduleName} - 格物问津`
    : (to.meta.title as string) || '格物问津｜从模拟实验到校园机遇与生涯探索'
})

// 全局认证守卫
router.beforeEach(async (to, _from, next) => {
  if (to.meta.publicPreview) return next()
  const authStore = useAuthStore()
  const isPublic =
    to.path === '/preview' || to.path === '/' || to.path === '/login' || to.name === 'not-found'

  // 尝试恢复会话（内部有去重，不会重复请求）
  await authStore.bootstrap()

  // 已登录用户访问公开页面 → 跳转到工作区首页
  if (authStore.isAuthenticated && isPublic) {
    return next(authStore.homePath)
  }

  // 未登录用户访问受保护页面 → 跳转到登录页
  if (!authStore.isAuthenticated && !isPublic) {
    return next('/login')
  }

  // 角色/权限检查
  if (authStore.isAuthenticated && !isPublic) {
    const redirect = authStore.resolveRedirectForPath(to.path)
    if (redirect) {
      return next(redirect)
    }
  }

  next()
})

export default router
