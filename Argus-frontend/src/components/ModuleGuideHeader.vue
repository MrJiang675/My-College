<script setup lang="ts">
import { computed } from 'vue'
import { moduleGuides, type ModuleGuideKey } from '@/constants/moduleGuides'
import PageHeroBanner from './ui/PageHeroBanner.vue'
import NumberTicker from './ui/NumberTicker.vue'
import ModuleGuidePopover from './ModuleGuidePopover.vue'

const props = defineProps<{
  guideKey: ModuleGuideKey
  eyebrow?: string
  hideGuide?: boolean
  metrics?: { label: string; value: number; suffix?: string }[]
}>()

const guide = computed(() => moduleGuides[props.guideKey])
</script>

<template>
  <PageHeroBanner class="module-guide-header" :title="guideKey === 'college' ? '你好，今天从哪件事开始？' : guide.title" :subtitle="guide.subtitle" :icon="guideKey" :eyebrow="eyebrow">
    <div v-if="metrics?.length" class="hero-kpis"><div v-for="metric in metrics" :key="metric.label"><strong><NumberTicker :value="metric.value" :suffix="metric.suffix || ''"/></strong><small>{{metric.label}}</small></div></div>
    <div class="module-guide-header__actions"><slot name="actions"/><ModuleGuidePopover v-if="!hideGuide" :guide-key="guideKey"/></div>
  </PageHeroBanner>
</template>

<style scoped>
.module-guide-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 20px;
  margin-bottom: 24px;
}

.module-guide-header__copy { min-width: 0; }
.module-guide-header__eyebrow {
  margin: 0 0 5px;
  color: var(--brand-primary);
  font-size: 0.72rem;
  font-weight: 700;
  letter-spacing: 0.14em;
  text-transform: uppercase;
}
.module-guide-header h1 {
  margin: 0;
  color: var(--text-primary);
  font-size: clamp(1.55rem, 2.2vw, 2rem);
  line-height: 1.25;
}
.module-guide-header__subtitle {
  margin: 7px 0 0;
  color: var(--text-secondary);
  font-size: 0.92rem;
  line-height: 1.65;
}
.module-guide-header__actions {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  flex-wrap: wrap;
  gap: 10px;
  flex-shrink: 0;
}

@media (max-width: 640px) {
  .module-guide-header { flex-direction: column; gap: 14px; }
  .module-guide-header__actions { width: 100%; justify-content: flex-start; }
}
</style>

<style scoped>.hero-kpis{display:flex;gap:8px}.hero-kpis>div{padding:10px 14px;background:#ffffff0d;border:1px solid #a5f3fc26;border-radius:12px;min-width:80px}.hero-kpis strong,.hero-kpis small{display:block}.hero-kpis strong{font-size:22px;color:#fff}.hero-kpis small{font-size:10px;color:#c1dbe6;margin-top:4px}.module-guide-header__actions{display:flex;gap:8px;flex-wrap:wrap}</style>
