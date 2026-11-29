<script setup lang="ts">
import AuroraHeroBg from '@/components/ui/AuroraHeroBg.vue'
import BrandIcon from '@/components/ui/BrandIcon.vue'
import { User, Lock } from 'lucide-vue-next'
import SpotlightCard from '@/components/ui/SpotlightCard.vue'
import DemoGuestButton from '@/components/DemoGuestButton.vue'
import { ref, reactive, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { extractApiError } from '@/api/http'
import type { LoginPayload } from '@/api/auth'
import ThemeToggle from '@/components/ThemeToggle.vue'

const router = useRouter()
const authStore = useAuthStore()

const form = reactive<LoginPayload>({
  loginId: '',
  password: '',
})
const experienceForm = reactive({
  username: '',
})
const showExperience = ref(false)
const passwordInput = ref<HTMLInputElement | null>(null)
const experienceInput = ref<HTMLInputElement | null>(null)

const loading = ref(false)
const errorMsg = ref('')
const experienceError = ref('')

function openExperienceForm() {
  showExperience.value = true
  errorMsg.value = ''
  experienceError.value = ''
  nextTick(() => experienceInput.value?.focus())
}

async function handleLogin() {
  if (!form.loginId.trim() || !form.password?.trim()) {
    errorMsg.value = '请输入登录标识和密码'
    return
  }
  errorMsg.value = ''
  loading.value = true
  try {
    await authStore.login({
      loginId: form.loginId.trim(),
      password: form.password,
    })
    router.push(authStore.resolveLandingPath())
  } catch (err) {
    errorMsg.value = extractApiError(err, '登录失败')
  } finally {
    loading.value = false
  }
}

async function handleExperienceLogin() {
  if (!experienceForm.username.trim()) {
    experienceError.value = '请输入用户名'
    return
  }

  const username = experienceForm.username.trim()
  experienceError.value = ''
  loading.value = true
  try {
    await authStore.login({ loginId: username })
    router.push(authStore.resolveLandingPath())
  } catch (err) {
    const message = extractApiError(err, '登录失败')
    if (message === '该账号需要密码登录') {
      form.loginId = username
      form.password = ''
      showExperience.value = false
      errorMsg.value = '该账号需要密码，请在登录表单中输入密码'
      await nextTick()
      passwordInput.value?.focus()
    } else {
      experienceError.value = message
    }
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="login-page">
    <div class="login-theme-toggle">
      <ThemeToggle />
    </div>
    <aside class="login-brand"><AuroraHeroBg/><div class="login-compass"><BrandIcon name="college" :size="42"/></div>
      <b>格物问津</b>
      <h2>让大学里的每一个问题<br />都有下一步。</h2>
      <p>专为大学生打造的 AI 模拟实验与校园效率工作台</p>
      <SpotlightCard :interactive="false"
        ><BrandIcon name="practice"/><strong>模拟实验工作台</strong>
        <p>从一个实验问题出发，由 AI 按需生成交互画布。</p></SpotlightCard
      ><SpotlightCard :interactive="false"
        ><BrandIcon name="opps"/><strong>群通知防坑闭环</strong>
        <p>贴入通知，核对校园档案，拆清要求与行动日程。</p></SpotlightCard
      ><SpotlightCard :interactive="false"
        ><BrandIcon name="career"/><strong>校园协作与面试</strong>
        <p>小组共享资料，整理个人贡献，带着经历练习面试。</p></SpotlightCard
      >
    </aside>
    <section class="auth-zone">
      <RouterLink class="back-home" to="/">← 返回首页</RouterLink>
      <div class="login-card">
        <a href="/" class="login-logo">
          <svg width="32" height="32" viewBox="0 0 32 32" fill="none">
            <defs>
              <linearGradient id="loginPageGrad" x1="2" y1="2" x2="30" y2="30">
                <stop stop-color="#4A90D9" />
                <stop offset="1" stop-color="#5CC9C1" />
              </linearGradient>
              <path
                id="lpPetal"
                d="M16 3C17.5 6 20 9 22.5 10C20 11 17.5 11.5 16 13C14.5 11.5 12 11 9.5 10C12 9 14.5 6 16 3Z"
                fill="url(#loginPageGrad)"
                opacity="0.7"
              />
            </defs>
            <use href="#lpPetal" />
            <use href="#lpPetal" transform="rotate(90 16 16)" />
            <use href="#lpPetal" transform="rotate(180 16 16)" />
            <use href="#lpPetal" transform="rotate(270 16 16)" />
            <circle cx="16" cy="16" r="5.5" fill="url(#loginPageGrad)" />
          </svg>
          <span>格物问津<small class="auth-brand-subtitle">大学生一站式工作台</small></span>
        </a>

        <h1>登录</h1>
        <p class="subtitle">登录已有账号，或创建自己的体验空间</p>

        <form class="login-form" @submit.prevent="handleLogin">
          <div class="input-group">
            <label>登录标识</label><User class="field-icon" :size="17"/>
            <input
              v-model="form.loginId"
              type="text"
              placeholder="用户名或邮箱"
              autocomplete="username"
            />
          </div>

          <div class="input-group">
            <label>密码</label><Lock class="field-icon" :size="17"/>
            <input
              ref="passwordInput"
              v-model="form.password"
              type="password"
              placeholder="输入密码"
              autocomplete="current-password"
            />
          </div>

          <p v-if="errorMsg" class="form-error">{{ errorMsg }}</p>

          <button type="submit" class="btn-login" :disabled="loading">
            <span v-if="!loading">登录</span>
            <span v-else>登录中...</span>
          </button>
        </form>

        <button
          type="button"
          class="btn-experience"
          :disabled="loading"
          @click="openExperienceForm"
        >
          使用用户名自动注册 / 体验
        </button>

        <form
          v-if="showExperience"
          class="login-form experience-form"
          @submit.prevent="handleExperienceLogin"
        >
          <div class="input-group">
            <label>体验用户名</label>
            <input
              ref="experienceInput"
              v-model="experienceForm.username"
              type="text"
              placeholder="输入一个用户名"
              autocomplete="username"
            />
          </div>
          <p class="experience-hint">无需注册和密码，输入用户名即可直接进入。</p>
          <p v-if="experienceError" class="form-error">{{ experienceError }}</p>
          <button type="submit" class="btn-login" :disabled="loading">
            <span v-if="!loading">进入体验</span>
            <span v-else>登录中...</span>
          </button>
        </form>

        <DemoGuestButton />
        <p class="form-footer">体验账号会自动创建，管理员账号仍需密码验证。</p>
      </div>
    </section>
  </div>
</template>

<style scoped>
.login-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--hero-background);
  padding: 40px 24px;
}

.login-theme-toggle {
  position: fixed;
  top: 20px;
  right: 24px;
  z-index: 10;
}

.login-card {
  width: 100%;
  max-width: 420px;
  background: var(--surface-white);
  border-radius: var(--radius-lg);
  padding: 44px 40px;
  box-shadow: var(--shadow-xl);
  border: 1px solid var(--border-default);
}

.login-logo {
  display: flex;
  align-items: center;
  gap: 10px;
  font-family: 'Poppins', 'Noto Sans SC', sans-serif;
  font-weight: 700;
  font-size: 17px;
  color: var(--text-primary);
  margin-bottom: 28px;
}

.login-card h1 {
  font-family: 'Poppins', 'Noto Sans SC', sans-serif;
  font-size: 24px;
  font-weight: 800;
  color: var(--text-primary);
  margin-bottom: 6px;
}

.subtitle {
  font-size: 14px;
  color: var(--text-secondary);
  margin-bottom: 28px;
}

.login-form {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.input-group {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.input-group label {
  font-size: 13px;
  font-weight: 600;
  color: var(--text-primary);
}

.input-group input {
  padding: 11px 14px;
  border: 1.5px solid var(--border-default);
  border-radius: var(--radius-sm);
  font-size: 14px;
  font-family: inherit;
  color: var(--text-primary);
  background: var(--surface-white);
  transition:
    border-color 0.2s ease,
    box-shadow 0.2s ease;
  outline: none;
}

.input-group input::placeholder {
  color: var(--text-muted);
}

.input-group input:focus {
  border-color: var(--brand-primary);
  box-shadow: 0 0 0 3px rgba(74, 144, 217, 0.1);
}

.form-error {
  font-size: 13px;
  color: var(--el-color-danger);
  margin: 0;
}

.btn-login {
  padding: 12px 24px;
  border-radius: var(--radius-sm);
  background: linear-gradient(135deg, var(--brand-primary), var(--brand-primary-dark));
  color: #fff;
  font-size: 15px;
  font-weight: 600;
  transition: all 0.2s ease;
  box-shadow: 0 4px 14px rgba(74, 144, 217, 0.25);
  margin-top: 4px;
}

.btn-login:hover:not(:disabled) {
  box-shadow: 0 6px 20px rgba(74, 144, 217, 0.35);
  transform: translateY(-1px);
}

.btn-login:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.btn-experience {
  width: 100%;
  margin-top: 12px;
  padding: 11px 24px;
  border: 1.5px solid rgba(74, 144, 217, 0.35);
  border-radius: var(--radius-sm);
  background: var(--surface-accent);
  color: var(--brand-primary-dark);
  font-size: 14px;
  font-weight: 600;
  transition: all 0.2s ease;
}

.btn-experience:hover:not(:disabled) {
  border-color: var(--brand-primary);
  background: var(--surface-accent-strong);
}

.btn-experience:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.experience-form {
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px dashed var(--border-default);
}

.experience-hint {
  color: var(--text-secondary);
  font-size: 13px;
  line-height: 1.6;
}

.form-footer {
  margin-top: 24px;
  text-align: center;
  font-size: 14px;
  color: var(--text-secondary);
}
</style>

<style scoped>
.login-page {
  display: grid;
  grid-template-columns: 52% 48%;
  padding: 0;
  background: var(--page-background);
  align-items: stretch;
}
.login-brand {
  padding: clamp(36px, 6vw, 90px);
  display: flex;
  flex-direction: column;
  justify-content: center;
  background:
    radial-gradient(ellipse at top left, #17657466, transparent 70%),
    linear-gradient(135deg, #102f39, #11212d);
  color: #fff;
  min-height: 100vh;
}
.login-brand > b {
  font-size: 20px;
  color: var(--story-foreground);
}
.login-brand h2 {
  font-size: clamp(28px, 3vw, 44px);
  line-height: 1.4;
  margin: 30px 0 18px;
}
.login-brand > p {
  color: #d0e4e7;
  line-height: 1.8;
  margin-bottom: 22px;
}
.login-brand article {
  padding: 15px 18px;
  margin: 7px 0;
  border: 1px solid #ffffff30;
  border-radius: 12px;
  background: #ffffff08;
}
.login-brand article p {
  font-size: 13px;
  line-height: 1.7;
  color: #d0e4e7;
  margin: 6px 0 0;
}
.login-brand > a {
  color: #a7e2d9;
  margin-top: 22px;
  font-size: 14px;
}
.auth-zone {
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  padding: 90px 32px 40px;
  position: relative;
  min-width: 0;
}
.back-home {
  position: absolute;
  left: 32px;
  top: 32px;
  font-size: 13px;
  color: var(--text-secondary);
}
.login-card {
  max-width: 440px;
  padding: 32px;
}
.subtitle {
  line-height: 1.7;
  text-wrap: pretty;
  word-break: normal;
}
.btn-login {
  background: var(--primary) !important;
  color: var(--primary-foreground) !important;
}
.btn-login:hover {
  background: var(--primary) !important;
}
.login-theme-toggle {
  z-index: 20;
}
.login-brand strong {
  color: var(--story-foreground);
}
@media (max-width: 800px) {
  .login-page {
    grid-template-columns: 1fr;
  }
  .login-brand {
    display: none;
  }
  .auth-zone {
    padding: 90px 16px 28px;
    min-height: 100dvh;
  }
  .login-card {
    padding: 26px 22px;
  }
  .back-home {
    left: 20px;
    top: 28px;
  }
  .login-theme-toggle {
    right: 16px;
  }
}
</style>

<style scoped>
.login-brand {
  position: relative;
  overflow: hidden;
  background: var(--story);
  color: var(--story-foreground);
}
.login-brand > *:not(svg) {
  position: relative;
}
.login-brand .spotlight-card {
  padding: 18px;
  margin: 14px 0;
  background: var(--story-card);
  color: var(--story-foreground);
  border-color: var(--story-border);
}
.login-brand p {
  color: inherit;
  opacity: 0.85;
}
.login-card {
  background: var(--card);
  color: var(--card-foreground);
  border: 1px solid var(--border);
  box-shadow: var(--shadow-sm);
}
.login-brand a {
  color: var(--story-foreground);
}
.btn-login {
  background: var(--primary) !important;
  color: var(--primary-foreground) !important;
}
</style>

<style scoped>.auth-brand-subtitle{display:block;font-size:10px;font-weight:400;color:var(--muted-foreground);margin-top:4px}</style>

<style scoped>
.login-page{grid-template-columns:minmax(0,54fr) minmax(0,46fr);background:var(--background)}.login-brand{position:relative;isolation:isolate;background:var(--hero-bg);color:#f3fcff;overflow:hidden}.login-brand>:not(.aurora-bg){position:relative;z-index:1}.login-brand h2,.login-brand>b{color:#fff}.login-brand>p{color:#bcd8e4}.login-brand .spotlight-card{background:#ffffff08;border:1px solid #a5f3fc26;box-shadow:0 6px 22px #0000000d;backdrop-filter:blur(12px);padding:18px 20px}.login-brand article svg{color:#78e3ce;margin-bottom:12px}.login-brand article strong{color:#f2fbff}.login-brand article p{color:#bbd7e4}.login-compass{display:grid;place-items:center;width:68px;height:68px;border-radius:21px;border:1px solid #7dd3fc32;background:#2dd4bf0b;color:#8cead8;box-shadow:0 0 50px #2dd4bf10;margin-bottom:24px}.auth-zone{background:var(--background);min-width:0}.login-card{background:var(--card);box-shadow:0 24px 70px -20px #103b4a22;border:1px solid var(--border);border-radius:24px;padding:38px}.input-group{position:relative}.field-icon{position:absolute;left:14px;top:43px;color:var(--muted-foreground);pointer-events:none}.login-form .input-group input{padding-left:42px}.login-brand>.aurora-bg{position:absolute;z-index:0}.login-card .subtitle{color:var(--muted-foreground)}@media(max-width:900px){.login-page{display:block}.login-brand{display:none}.auth-zone{min-height:100dvh}.login-card{padding:28px;max-width:460px;width:100%}}@media(max-width:450px){.login-card{padding:24px}}
</style>
