<script setup lang="ts">
import { ref, onMounted, nextTick, onUnmounted } from 'vue'
import AuroraHeroBg from '@/components/ui/AuroraHeroBg.vue'
import WorkspacePreview from '@/components/ui/WorkspacePreview.vue'
import BrandIcon from '@/components/ui/BrandIcon.vue'
import SpotlightCard from '@/components/ui/SpotlightCard.vue'
import BorderBeam from '@/components/ui/BorderBeam.vue'
import ShimmerButton from '@/components/ui/ShimmerButton.vue'
import BlurRevealText from '@/components/ui/BlurRevealText.vue'
import ShinyText from '@/components/ui/ShinyText.vue'
import NumberTicker from '@/components/ui/NumberTicker.vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import LoginModal from '@/components/LoginModal.vue'
import ThemeToggle from '@/components/ThemeToggle.vue'

const router = useRouter()
const authStore = useAuthStore()

const showLoginModal = ref(false)
const initialExperience = ref(false)

function openAuthModal(experience = false) {
  initialExperience.value = experience
  showLoginModal.value = true
}

function navigateToApp() {
  if (authStore.isAuthenticated) {
    router.push(authStore.homePath)
  } else {
    openAuthModal(true)
  }
}

// scroll reveal
onMounted(() => {
  nextTick(() => {
    const reveals = document.querySelectorAll('.scroll-reveal')
    const obs = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add('is-visible')
            obs.unobserve(entry.target)
          }
        })
      },
      { threshold: 0.08 },
    )
    reveals.forEach((el) => obs.observe(el))
  })
})

const features = [
  {
    key: 'practice',
    code: '02',
    title: '模拟实验',
    desc: '描述你的实验需求，让 AI 按需生成交互画布，边调整参数边观察现象。',
    detail: '调参数 · 看变化 · 比方案',
    large: true,
  },
  {
    key: 'opps',
    code: '03',
    title: '校园机会与办事',
    desc: '从一份群通知开始，核资格、问口径，把已确认的截止时间排进日历。',
    detail: '原文核对 · 材料清单 · 行动日程',
    large: true,
  },
  {
    key: 'career',
    code: '05',
    title: '升学就业',
    desc: '让项目经历成为证据，把申请要求变成能力矩阵，再练习一次针对性面试。',
    detail: '能力对标 · 申请陈述 · 模拟面试',
    large: true,
  },
  {
    key: 'learn',
    code: '01',
    title: '学习助手',
    desc: '讲义与问题并排读，核对前提，再用概念自测检查理解。',
    detail: '双栏伴读 · 精读 · 自测',
    large: false,
  },
  {
    key: 'experience',
    code: '04',
    title: '我的项目',
    desc: '在协作中留下个人贡献，把今天的成果沉淀为可复用的经历。',
    detail: '项目协作 · 资料共享 · 成果沉淀',
    large: false,
  },
]

const steps = [
  { num: '01', title: '贴一份群通知', desc: '文字、截图或文件，先核对识别原文。' },
  {
    num: '02',
    title: '核资格，问清口径',
    desc: '红绿灯只是起点，缺失院级文件要带着具体问题问老师。',
  },
  { num: '03', title: '把下一步排进日历', desc: '核对材料包，只把已确认日期导出为本机日程。' },
  {
    num: '04',
    title: '用经历完成报名与面试',
    desc: '从小组项目收录本人贡献，再生成报名陈述和面试追问。',
  },
]

const cases = [
  { icon: 'power', title: '课程学习', desc: '讲义精读、概念自测、课程问答' },
  { icon: 'finance', title: '模拟实验', desc: '实验条件核对、曲线对比、参数解释' },
  { icon: 'education', title: '校园事务', desc: '通知核对、办事材料与行动提醒' },
  { icon: 'manufacture', title: '升学就业', desc: '项目经历、申请要求、证据整理' },
]
</script>

<template>
  <div class="landing">
    <!-- ════════ Login Modal ════════ -->
    <LoginModal
      v-model:visible="showLoginModal"
      :initial-experience="initialExperience"
      @success="showLoginModal = false"
    />

    <!-- ════════ Navbar ════════ -->
    <header class="navbar">
      <div class="nav-inner container">
        <a href="/" class="nav-brand">
          <svg width="28" height="28" viewBox="0 0 32 32" fill="none">
            <defs>
              <linearGradient id="navGrad" x1="2" y1="2" x2="30" y2="30">
                <stop stop-color="#4A90D9" />
                <stop offset="1" stop-color="#5CC9C1" />
              </linearGradient>
              <path
                id="navPetal"
                d="M16 3C17.5 6 20 9 22.5 10C20 11 17.5 11.5 16 13C14.5 11.5 12 11 9.5 10C12 9 14.5 6 16 3Z"
                fill="url(#navGrad)"
                opacity="0.7"
              />
            </defs>
            <use href="#navPetal" />
            <use href="#navPetal" transform="rotate(90 16 16)" />
            <use href="#navPetal" transform="rotate(180 16 16)" />
            <use href="#navPetal" transform="rotate(270 16 16)" />
            <circle cx="16" cy="16" r="5.5" fill="url(#navGrad)" />
          </svg>
          <span>格物问津<small class="brand-subtitle">大学生一站式工作台</small></span>
        </a>
        <nav class="nav-links">
          <a href="#features">核心功能</a>
          <a href="#workflow">工作流程</a>
          <a href="#cases">应用场景</a>
        </nav>
        <div class="nav-actions">
          <ThemeToggle />
          <button class="btn-ghost" @click="openAuthModal()">登录</button>
          <button class="btn-nav-cta" @click="openAuthModal(true)">体验用户</button>
        </div>
      </div>
    </header>

    <!-- ════════ Hero ════════ -->
    <section class="hero">
      <AuroraHeroBg/>
      <div class="hero-content container"><div class="hero-copy">
        <div class="hero-badge">
          <span class="badge-pulse"></span>
          大学生一站式工作台 · 五维智能中枢
        </div>
        <h1 class="hero-title">
          <BlurRevealText text="格物问津" /><small
            ><ShinyText><BlurRevealText text="从模拟实验 到校园机遇 与生涯探索"
          /></ShinyText></small>
        </h1>
        <p class="hero-desc">
          让好奇成为实验，让信息成为机会，让每一步大学生活都有据可循。<br />从课堂里的一个问题，到下一段属于你的经历。
        </p>
        <div class="hero-actions">
          <ShimmerButton @click="navigateToApp"
            >进入格物问津 →</ShimmerButton
          ><button class="btn-outline" @click="openAuthModal(true)">
            评委快速体验
          </button>
        </div>

        <!-- Metrics -->
        <div class="hero-metrics">
          <div class="metric">
            <span class="metric-value"><NumberTicker :value="6" suffix=" 例" /></span>
            <span class="metric-label">精选实验提示词</span>
          </div>
          <div class="metric-divider"></div>
          <div class="metric">
            <span class="metric-value"><NumberTicker :value="5" suffix=" 维" /></span>
            <span class="metric-label">学习与成长入口</span>
          </div>
          <div class="metric-divider"></div>
          <div class="metric">
            <span class="metric-value">按组</span>
            <span class="metric-label">课程资料组织</span>
          </div>
        </div>
        <p class="metric-label">提示词与成长入口数量；AI 仿真供原理观察，不替代真实测量。</p>
      </div><WorkspacePreview/></div>
    </section>

    <!-- ════════ Features ════════ -->
    <section class="features" id="features">
      <div class="container">
        <div class="section-header scroll-reveal">
          <span class="section-tag">核心功能</span>
          <h2 class="section-title">你的大学，不只一种可能</h2>
          <p class="section-desc">五个入口，连接学习、实践、校园机遇与个人成长。</p>
        </div>

        <div class="features-grid bento-grid">
          <SpotlightCard
            v-for="f in features"
            :key="f.key"
            class="feature-card"
            :class="{ 'bento-large': f.large }"
          >
            <BorderBeam v-if="f.key === 'practice'" />
            <div class="feature-symbol"><BrandIcon :name="f.key" :size="26"/></div><span class="feature-code">{{ f.code }}</span>
            <h3>{{ f.title }}</h3>
            <p>{{ f.desc }}</p>
            <div class="feature-visual" aria-hidden="true"><span/><span/><span/><i/></div><small>{{ f.detail }}</small
            ><RouterLink :to="'/preview?module=' + f.key"
              >探索{{ f.title }} <span aria-hidden="true">↗</span></RouterLink
            >
          </SpotlightCard>
        </div>
      </div>
    </section>

    <!-- ════════ Workflow ════════ -->
    <section class="workflow" id="workflow">
      <div class="container container-narrow">
        <div class="section-header scroll-reveal">
          <span class="section-tag">工作流程</span>
          <h2 class="section-title">把大学里的信息差，变成行动清单</h2>
          <p class="section-desc">从读懂通知、核对资格，到准备材料与面试</p>
        </div>

        <div class="steps-list">
          <div
            v-for="(s, i) in steps"
            :key="s.num"
            class="step-row scroll-reveal"
            :style="{ transitionDelay: `${i * 0.08}s` }"
          >
            <div class="step-num">{{ s.num }}</div>
            <div class="step-divider-v"></div>
            <div class="step-card">
              <h3>{{ s.title }}</h3>
              <p>{{ s.desc }}</p>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- ════════ Cases ════════ -->
    <section class="cases" id="cases">
      <div class="container">
        <div class="section-header scroll-reveal">
          <span class="section-tag">应用场景</span>
          <h2 class="section-title">服务课程学习与校园成长</h2>
          <p class="section-desc">覆盖课内实验、校园事务与求职升学的完整大学周期</p>
        </div>

        <div class="cases-grid">
          <div
            v-for="(c, i) in cases"
            :key="i"
            class="case-card scroll-reveal"
            :style="{ transitionDelay: `${i * 0.06}s` }"
          >
            <div class="case-icon" v-html="caseIcons[c.icon]"></div>
            <h3>{{ c.title }}</h3>
            <p>{{ c.desc }}</p>
          </div>
        </div>
      </div>
    </section>

    <!-- ════════ CTA ════════ -->
    <section class="cta">
      <div class="container">
        <div class="cta-card scroll-reveal">
          <div class="cta-bg-orb cta-orb-1"></div>
          <div class="cta-bg-orb cta-orb-2"></div>
          <h2>准备好开启你的<br />智能大学工作台了吗？</h2>
          <p>通过评委体验入口，探索模拟实验、通知核验与个人成长工作流。</p>
          <div class="cta-buttons">
            <button class="btn-cta-primary" @click="openAuthModal(true)">体验用户</button>
            <button class="btn-cta-outline" @click="navigateToApp()">进入格物问津</button>
          </div>
        </div>
      </div>
    </section>

    <!-- ════════ Footer ════════ -->
    <footer class="footer">
      <div class="container">
        <div class="footer-grid">
          <div class="footer-brand">
            <div class="footer-logo-row">
              <svg width="24" height="24" viewBox="0 0 32 32" fill="none">
                <defs>
                  <linearGradient id="ftGrad" x1="2" y1="2" x2="30" y2="30">
                    <stop stop-color="#4A90D9" />
                    <stop offset="1" stop-color="#5CC9C1" />
                  </linearGradient>
                  <path
                    id="ftPetal"
                    d="M16 3C17.5 6 20 9 22.5 10C20 11 17.5 11.5 16 13C14.5 11.5 12 11 9.5 10C12 9 14.5 6 16 3Z"
                    fill="url(#ftGrad)"
                    opacity="0.7"
                  />
                </defs>
                <use href="#ftPetal" />
                <use href="#ftPetal" transform="rotate(90 16 16)" />
                <use href="#ftPetal" transform="rotate(180 16 16)" />
                <use href="#ftPetal" transform="rotate(270 16 16)" />
                <circle cx="16" cy="16" r="5.5" fill="url(#ftGrad)" />
              </svg>
              <span>格物问津<small class="brand-subtitle">大学生一站式工作台</small></span>
            </div>
            <p>陪你理解知识、探索实践、看清下一步的大学生成长工作台</p>
          </div>
          <div class="footer-col">
            <h4>产品</h4>
            <a href="#features">核心功能</a>
            <a href="#workflow">工作流程</a>
            <a href="#cases">应用场景</a>
          </div>
          <div class="footer-col">
            <h4>学习与成长</h4>
            <RouterLink to="/preview?module=practice">模拟实验台</RouterLink>
            <RouterLink to="/preview?module=opps">通知防坑指南</RouterLink>
            <RouterLink to="/app/groups">校园协作小组</RouterLink>
          </div>
          <div class="footer-col">
            <h4>关于</h4>
            <a href="#">项目文档</a>
            <a href="#">架构设计</a>
            <a href="#">更新日志</a>
          </div>
        </div>
        <div class="footer-bottom">
          <p>&copy; 2026 格物问津. All rights reserved.</p>
        </div>
      </div>
    </footer>
  </div>
</template>

<script lang="ts">
// SVG icons for case cards (registered separately to avoid reactive overhead)
const caseIcons: Record<string, string> = {
  power: `<svg width="28" height="28" viewBox="0 0 24 24" fill="none"><path d="M13 2L4 14H11L11 22L20 10H13L13 2Z" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg>`,
  finance: `<svg width="28" height="28" viewBox="0 0 24 24" fill="none"><rect x="2" y="4" width="20" height="16" rx="3" stroke="currentColor" stroke-width="1.5"/><path d="M12 9V15M9 12H15" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>`,
  education: `<svg width="28" height="28" viewBox="0 0 24 24" fill="none"><path d="M4 7L12 3L20 7L12 11L4 7Z" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/><path d="M6 10V16C6 16 8 19 12 19C16 19 18 16 18 16V10" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>`,
  manufacture: `<svg width="28" height="28" viewBox="0 0 24 24" fill="none"><rect x="2" y="2" width="20" height="20" rx="3" stroke="currentColor" stroke-width="1.5"/><path d="M8 8H16M8 12H16M8 16H12" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>`,
}
</script>

<style scoped>
/* ════════════ Navbar ════════════ */
.navbar {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 100;
  background: var(--surface-glass);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border-bottom: 1px solid var(--border-default);
}

.nav-inner {
  height: 66px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.nav-brand {
  display: flex;
  align-items: center;
  gap: 10px;
  font-family: 'Poppins', 'Noto Sans SC', sans-serif;
  font-weight: 700;
  font-size: 17px;
  color: var(--text-primary);
  letter-spacing: -0.01em;
}

.nav-links {
  display: flex;
  gap: 36px;
}

.nav-links a {
  font-size: 13.5px;
  font-weight: 500;
  color: var(--text-secondary);
  transition: color 0.2s ease;
}

.nav-links a:hover {
  color: var(--brand-primary);
}

.nav-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}

.btn-ghost {
  padding: 7px 18px;
  border-radius: var(--radius-xs);
  font-size: 13.5px;
  font-weight: 500;
  color: var(--text-secondary);
  background: transparent;
  transition: all 0.2s ease;
}

.btn-ghost:hover {
  color: var(--brand-primary);
  background: rgba(74, 144, 217, 0.06);
}

.btn-nav-cta {
  padding: 7px 20px;
  border-radius: var(--radius-xs);
  font-size: 13.5px;
  font-weight: 600;
  color: #fff;
  background: var(--brand-primary);
  transition: all 0.2s ease;
}

.btn-nav-cta:hover {
  background: var(--brand-primary-dark);
}

/* ════════════ Hero ════════════ */
.hero {
  position: relative;
  min-height: 100vh;
  display: flex;
  align-items: center;
  background: var(--hero-background);
  overflow: hidden;
  padding: 100px 0 80px;
}

.hero-bg {
  position: absolute;
  inset: 0;
  pointer-events: none;
}

.hero-grid {
  position: absolute;
  inset: 0;
  background-image:
    linear-gradient(var(--hero-grid-line) 1px, transparent 1px),
    linear-gradient(90deg, var(--hero-grid-line) 1px, transparent 1px);
  background-size: 56px 56px;
  mask-image: radial-gradient(ellipse 70% 70% at 50% 40%, black 30%, transparent 70%);
}

.hero-glow {
  position: absolute;
  border-radius: 50%;
  filter: blur(120px);
}

.hero-glow-1 {
  width: 500px;
  height: 500px;
  background: var(--hero-glow-blue);
  top: -100px;
  right: -150px;
}

.hero-glow-2 {
  width: 350px;
  height: 350px;
  background: var(--hero-glow-teal);
  bottom: -80px;
  left: -100px;
}

.hero-content {
  text-align: center;
  position: relative;
  z-index: 2;
  max-width: 720px;
}

.hero-badge {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 5px 16px;
  border-radius: 100px;
  background: rgba(74, 144, 217, 0.08);
  border: 1px solid rgba(74, 144, 217, 0.15);
  font-size: 13px;
  font-weight: 500;
  color: var(--brand-primary-dark);
  margin-bottom: 32px;
  animation: fade-in-up 0.5s ease;
}

.badge-pulse {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--brand-accent);
  animation: pulse-ring 2.5s ease-in-out infinite;
}

.hero-title {
  font-family: 'Poppins', 'Noto Sans SC', sans-serif;
  font-size: clamp(42px, 6vw, 68px);
  font-weight: 800;
  line-height: 1.12;
  letter-spacing: -0.03em;
  color: var(--text-primary);
  margin-bottom: 20px;
  animation: fade-in-up 0.5s ease 0.1s both;
}

.hero-desc {
  font-size: 16px;
  line-height: 1.7;
  color: var(--text-secondary);
  max-width: 560px;
  margin: 0 auto 40px;
  animation: fade-in-up 0.5s ease 0.2s both;
}

.hero-actions {
  display: flex;
  gap: 14px;
  justify-content: center;
  animation: fade-in-up 0.5s ease 0.3s both;
}

.btn-primary {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 14px 32px;
  border-radius: var(--radius-sm);
  background: var(--brand-primary);
  color: #fff;
  font-size: 15px;
  font-weight: 600;
  transition: all 0.2s ease;
  box-shadow: 0 4px 16px rgba(74, 144, 217, 0.3);
  letter-spacing: 0.01em;
}

.btn-primary:hover {
  background: var(--brand-primary-light);
  box-shadow: 0 6px 24px rgba(74, 144, 217, 0.4);
  transform: translateY(-1px);
}

.btn-outline {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 14px 32px;
  border-radius: var(--radius-sm);
  border: 1.5px solid var(--border-default);
  color: var(--text-secondary);
  font-size: 15px;
  font-weight: 600;
  background: transparent;
  transition: all 0.2s ease;
  letter-spacing: 0.01em;
}

.btn-outline:hover {
  border-color: var(--brand-primary);
  color: var(--brand-primary);
  background: rgba(74, 144, 217, 0.04);
}

/* Hero metrics */
.hero-metrics {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 40px;
  margin-top: 80px;
  animation: fade-in-up 0.5s ease 0.4s both;
}

.metric {
  text-align: center;
}

.metric-value {
  display: block;
  font-family: 'Poppins', sans-serif;
  font-size: 32px;
  font-weight: 800;
  color: var(--text-primary);
  line-height: 1;
  margin-bottom: 6px;
}

.metric-unit {
  font-size: 18px;
  color: var(--brand-accent-dark);
}

.metric-label {
  font-size: 12.5px;
  color: var(--text-muted);
  font-weight: 500;
  letter-spacing: 0.02em;
}

.metric-divider {
  width: 1px;
  height: 36px;
  background: var(--border-default);
}

/* ════════════ Section Headers ════════════ */
.section-header {
  text-align: center;
  margin-bottom: 64px;
}

.section-tag {
  display: inline-block;
  padding: 4px 14px;
  border-radius: 100px;
  background: rgba(74, 144, 217, 0.08);
  color: var(--brand-primary-dark);
  font-size: 12.5px;
  font-weight: 600;
  letter-spacing: 0.03em;
  margin-bottom: 16px;
}

.section-title {
  font-family: 'Poppins', 'Noto Sans SC', sans-serif;
  font-size: clamp(26px, 3.5vw, 38px);
  font-weight: 800;
  color: var(--text-primary);
  letter-spacing: -0.02em;
  margin-bottom: 12px;
}

.section-desc {
  font-size: 15px;
  color: var(--text-secondary);
  max-width: 440px;
  margin: 0 auto;
}

/* ════════════ Features ════════════ */
.features {
  padding: 120px 0;
  background: var(--surface-white);
}

.features-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
}

.feature-card {
  padding: 36px 30px;
  border-radius: var(--radius-md);
  border: 1px solid var(--border-subtle);
  background: var(--surface-white);
  transition: all var(--ease-in-out);
  cursor: pointer;
}

.feature-card:hover {
  border-color: rgba(74, 144, 217, 0.15);
  box-shadow: var(--shadow-lg);
  transform: translateY(-2px);
}

.feature-icon {
  width: 42px;
  height: 42px;
  border-radius: 10px;
  background: var(--surface-accent);
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--brand-primary);
  margin-bottom: 20px;
  transition: all var(--ease-in-out);
}

.feature-card:hover .feature-icon {
  background: var(--brand-primary);
  color: #fff;
}

.feature-card h3 {
  font-size: 16px;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 8px;
}

.feature-card p {
  font-size: 13.5px;
  color: var(--text-secondary);
  line-height: 1.65;
  margin: 0;
}

/* ════════════ Workflow ════════════ */
.workflow {
  padding: 120px 0;
  background: var(--surface-subtle);
}

.steps-list {
  display: flex;
  flex-direction: column;
  gap: 0;
}

.step-row {
  display: flex;
  gap: 28px;
  align-items: stretch;
}

.step-num {
  width: 52px;
  height: 52px;
  border-radius: 14px;
  background: linear-gradient(135deg, rgba(74, 144, 217, 0.1), rgba(92, 201, 193, 0.08));
  display: flex;
  align-items: center;
  justify-content: center;
  font-family: 'Poppins', sans-serif;
  font-size: 20px;
  font-weight: 800;
  color: var(--brand-primary);
  flex-shrink: 0;
}

.step-divider-v {
  width: 2px;
  background: linear-gradient(to bottom, var(--brand-primary), var(--brand-accent));
  border-radius: 1px;
  flex-shrink: 0;
  opacity: 0.2;
  margin: 4px 0;
}

.step-row:last-child .step-divider-v {
  opacity: 0;
}

.step-card {
  flex: 1;
  padding: 18px 0 36px;
}

.step-card h3 {
  font-size: 18px;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 6px;
}

.step-card p {
  font-size: 14px;
  color: var(--text-secondary);
  line-height: 1.6;
  margin: 0;
}

/* ════════════ Cases ════════════ */
.cases {
  padding: 120px 0;
  background: var(--surface-white);
}

.cases-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
}

.case-card {
  padding: 32px 20px;
  border-radius: var(--radius-md);
  border: 1px solid var(--border-subtle);
  background: var(--surface-white);
  text-align: center;
  transition: all var(--ease-in-out);
  cursor: pointer;
}

.case-card:hover {
  border-color: rgba(74, 144, 217, 0.15);
  box-shadow: var(--shadow-md);
  transform: translateY(-2px);
}

.case-icon {
  width: 52px;
  height: 52px;
  border-radius: 12px;
  background: var(--surface-accent);
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--brand-primary);
  margin: 0 auto 14px;
  transition: all var(--ease-in-out);
}

.case-card:hover .case-icon {
  background: var(--brand-primary);
  color: #fff;
}

.case-card h3 {
  font-size: 16px;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 6px;
}

.case-card p {
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.6;
  margin: 0;
}

/* ════════════ CTA ════════════ */
.cta {
  padding: 100px 0;
  background: var(--surface-subtle);
}

.cta-card {
  position: relative;
  text-align: center;
  padding: 80px 48px;
  border-radius: var(--radius-xl);
  background: linear-gradient(135deg, var(--brand-primary), var(--brand-primary-dark), #2a6cb6);
  overflow: hidden;
}

.cta-bg-orb {
  position: absolute;
  border-radius: 50%;
  filter: blur(80px);
  pointer-events: none;
}

.cta-orb-1 {
  width: 280px;
  height: 280px;
  background: rgba(92, 201, 193, 0.2);
  top: -100px;
  right: -60px;
}

.cta-orb-2 {
  width: 200px;
  height: 200px;
  background: rgba(255, 255, 255, 0.1);
  bottom: -80px;
  left: -40px;
}

.cta-card h2 {
  font-family: 'Poppins', 'Noto Sans SC', sans-serif;
  font-size: clamp(26px, 3.5vw, 38px);
  font-weight: 800;
  color: #fff;
  position: relative;
  z-index: 1;
  margin-bottom: 16px;
  letter-spacing: -0.02em;
}

.cta-card p {
  font-size: 15px;
  color: rgba(255, 255, 255, 0.75);
  position: relative;
  z-index: 1;
  margin-bottom: 36px;
}

.cta-buttons {
  display: flex;
  gap: 14px;
  justify-content: center;
  position: relative;
  z-index: 1;
}

.btn-cta-primary {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 14px 32px;
  border-radius: var(--radius-sm);
  background: var(--bg-surface);
  color: var(--brand-primary-dark);
  font-size: 15px;
  font-weight: 600;
  transition: all 0.2s ease;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.12);
}
.btn-cta-primary:hover {
  transform: translateY(-1px);
  box-shadow: 0 6px 24px rgba(0, 0, 0, 0.18);
}

.btn-cta-outline {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 14px 32px;
  border-radius: var(--radius-sm);
  border: 1.5px solid rgba(255, 255, 255, 0.4);
  color: #fff;
  font-size: 15px;
  font-weight: 600;
  background: transparent;
  transition: all 0.2s ease;
}
.btn-cta-outline:hover {
  background: rgba(255, 255, 255, 0.1);
  border-color: rgba(255, 255, 255, 0.7);
}

/* ════════════ Footer ════════════ */
.footer {
  background: var(--surface-footer);
  padding: 72px 0 32px;
}

.footer-grid {
  display: grid;
  grid-template-columns: 2fr 1fr 1fr 1fr;
  gap: 48px;
  margin-bottom: 48px;
}

.footer-logo-row {
  display: flex;
  align-items: center;
  gap: 10px;
  font-family: 'Poppins', 'Noto Sans SC', sans-serif;
  font-weight: 700;
  font-size: 16px;
  color: var(--text-on-dark);
  margin-bottom: 10px;
}

.footer-brand p {
  font-size: 13.5px;
  color: var(--text-on-dark-muted);
  line-height: 1.7;
  margin: 0;
}

.footer-col h4 {
  font-size: 12px;
  font-weight: 700;
  color: var(--text-on-dark-muted);
  text-transform: uppercase;
  letter-spacing: 0.05em;
  margin-bottom: 16px;
}

.footer-col a {
  display: block;
  font-size: 13.5px;
  color: var(--text-on-dark-muted);
  padding: 3px 0;
  transition: color 0.2s ease;
}

.footer-col a:hover {
  color: var(--text-on-dark);
}

.footer-bottom {
  padding-top: 28px;
  border-top: 1px solid var(--border-on-dark);
  text-align: center;
}

.footer-bottom p {
  font-size: 13px;
  color: var(--text-on-dark-muted);
  margin: 0;
}

/* ════════════ Responsive ════════════ */
@media (max-width: 1024px) {
  .features-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  .cases-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  .footer-grid {
    grid-template-columns: 1fr 1fr;
  }
}

@media (max-width: 768px) {
  .nav-links {
    display: none;
  }
  .hero {
    padding: 140px 0 60px;
  }
  .hero-title {
    font-size: 36px;
  }
  .hero-actions {
    flex-direction: column;
    align-items: center;
  }
  .hero-metrics {
    gap: 24px;
  }
  .metric-value {
    font-size: 26px;
  }
  .features-grid {
    grid-template-columns: 1fr;
  }
  .cases-grid {
    grid-template-columns: 1fr 1fr;
  }
  .cta-card {
    padding: 48px 24px;
  }
  .cta-buttons {
    flex-direction: column;
    align-items: center;
  }
  .footer-grid {
    grid-template-columns: 1fr;
    gap: 32px;
  }
}
</style>

<style scoped>
.hero {
  position: relative;
  overflow: hidden;
  background: var(--background);
}
.hero-title {
  font-size: clamp(50px, 7vw, 88px);
  letter-spacing: -0.055em;
  color: var(--foreground);
}
.hero-title small {
  display: block;
  font-size: clamp(19px, 2.7vw, 32px);
  letter-spacing: -0.02em;
  margin-top: 24px;
  line-height: 1.6;
}
.hero-desc {
  color: var(--muted-foreground);
}
.brand-subtitle {
  display: block;
  font-size: 10px;
  letter-spacing: 0.08em;
  font-weight: 400;
  color: var(--muted-foreground);
  margin-top: 4px;
}
.navbar {
  backdrop-filter: blur(12px);
  background: color-mix(in srgb, var(--background) 94%, transparent);
  border-color: var(--border);
}
.bento-grid {
  display: grid;
  grid-template-columns: repeat(12, minmax(0, 1fr));
  gap: 18px;
}
.bento-grid .feature-card {
  grid-column: span 3;
  text-align: left;
  padding: 30px;
  background: var(--card);
  color: var(--card-foreground);
  border: 1px solid var(--border);
  box-shadow: none;
}
.bento-grid .bento-large {
  grid-column: span 6;
  min-height: 290px;
}
.bento-grid .bento-large:first-child {
  grid-column: span 7;
}
.bento-grid .bento-large:nth-child(2) {
  grid-column: span 5;
}
.bento-grid h3 {
  font-size: 24px;
  margin: 28px 0 14px;
}
.bento-grid p {
  color: var(--muted-foreground);
  line-height: 1.9;
}
.bento-grid small {
  display: block;
  color: var(--muted-foreground);
  font-size: 11px;
  margin: 22px 0;
}
.bento-grid a {
  display: flex;
  justify-content: space-between;
  color: var(--primary);
  font-size: 13px;
  font-weight: 650;
}
.hero-badge {
  background: var(--accent);
  color: var(--accent-foreground);
  border-color: var(--border);
}
.hero-actions .btn-outline,
.btn-cta-primary {
  background: var(--card);
  color: var(--card-foreground);
  border-color: var(--border);
}
.cta-card {
  background: var(--primary);
  color: var(--primary-foreground);
}
.cta-card h2,
.cta-card p {
  color: inherit;
}
.btn-cta-outline {
  color: var(--primary-foreground);
  border-color: currentColor;
}
.metric-value {
  color: var(--foreground);
}
@media (max-width: 800px) {
  .bento-grid {
    grid-template-columns: minmax(0, 1fr);
  }
  .bento-grid .feature-card,
  .bento-grid .bento-large,
  .bento-grid .bento-large:first-child,
  .bento-grid .bento-large:nth-child(2) {
    grid-column: auto;
    min-height: 0;
  }
  .hero-actions {
    align-items: stretch;
  }
  .hero-actions > * {
    width: 100%;
    justify-content: center;
  }
  .hero-title small {
    font-size: 20px;
  }
  .nav-brand .brand-subtitle {
    display: none;
  }
}
@media (prefers-reduced-motion: reduce) {
  .scroll-reveal {
    opacity: 1;
    transform: none;
  }
  .badge-pulse {
    animation: none;
  }
}
</style>

<style scoped>
.btn-nav-cta {
  background: var(--primary);
  color: var(--primary-foreground);
}
</style>

<style scoped>
.hero{background:var(--hero-bg);min-height:740px;padding:120px 0 80px}.hero-content{max-width:1280px;display:grid;grid-template-columns:minmax(0,54fr) minmax(0,46fr);gap:28px;text-align:left;align-items:center}.hero-copy{min-width:0}.hero-title{font-size:clamp(54px,5vw,76px);color:#fff;letter-spacing:-3px}.hero-title small{color:#bcf3e9;background:linear-gradient(100deg,#fff,#7bdccc);background-clip:text;-webkit-text-fill-color:transparent;font-size:clamp(19px,2vw,27px);line-height:1.65;letter-spacing:-.5px}.hero-desc{color:#c1d8e3;font-size:15px;line-height:1.9}.hero-badge{background:#ffffff0c;border-color:#9aede332;color:#c8f2ee;font-size:11px}.hero-actions{justify-content:flex-start}.hero-actions .btn-outline{background:#ffffff0a;border-color:#afd7e238;color:#e7f7fc}.hero-metrics{justify-content:flex-start}.hero .metric-value{color:#f3fcff}.hero .metric-label{color:#b4cfda;font-size:10px}.hero .metric-divider{background:#b9dfe524}.feature-symbol{width:54px;height:54px;border:1px solid #2dd4bf30;background:linear-gradient(135deg,var(--accent),var(--card));border-radius:16px;display:grid;place-items:center;color:var(--primary);margin-bottom:20px}.feature-code{position:absolute;right:26px;top:28px;color:var(--muted-foreground);font-size:10px;letter-spacing:2px}.feature-visual{display:flex;gap:6px;align-items:flex-end;height:60px;margin:18px 0;position:relative;border-bottom:1px solid var(--border)}.feature-visual span{width:18%;background:linear-gradient(0deg,#2dd4bf0a,#2dd4bf38);height:55%;border-radius:5px 5px 0 0}.feature-visual span:nth-child(2){height:90%}.feature-visual span:nth-child(3){height:70%}.feature-visual i{width:35%;height:2px;background:#439da5;transform:rotate(-18deg);margin-bottom:20px}.feature-card:nth-child(3n) .feature-symbol{color:#94762c;background:linear-gradient(130deg,#cbb46415,var(--card))}.cta-card{background:var(--hero-bg);border-color:#2dd4bf30}.cta-card h2{color:#fff}.cta-card p{color:#c1dce6}@media(max-width:900px){.hero-content{grid-template-columns:minmax(0,1fr);gap:20px;max-width:700px}.hero{padding:110px 0 50px}.hero-title{font-size:56px}.hero-copy{max-width:620px}}@media(max-width:450px){.hero-title{font-size:49px;letter-spacing:-2px}.hero-title small{font-size:19px}.hero-actions{align-items:stretch;flex-direction:column}.hero-desc{font-size:13px}.hero-content{gap:8px}.hero .metric-value{font-size:24px}}
</style>

<style scoped>.scroll-reveal{opacity:1!important;transform:none!important}.footer{background:#081f28}.footer p,.footer a,.footer h4,.footer .brand-subtitle{color:#bfd3df}.features{background:var(--background)}.hero-copy .hero-desc{margin-left:0;margin-right:0}.hero-copy .hero-metrics{margin-left:0;margin-right:0}</style>

<style scoped>.cta-card .btn-cta-outline{color:#ecf7fb;background:#ffffff0a;border-color:#b0dae035}.footer .brand-text>span:first-child{color:#f0fbff}</style>
