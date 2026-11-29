<script setup lang="ts">
import { ScanText, FileText } from 'lucide-vue-next'
import { computed } from 'vue'
const props = defineProps<{ source: string; name: string; group?: number }>()
const outline = computed(() =>
  props.source
    .split('\n')
    .filter((l) => /^#{1,4}\s/.test(l))
    .map((l) => l.replace(/^#+\s*/, '')),
)
const assumptions = computed(() =>
  props.source
    .split(/[。\n]/)
    .filter((l) => /前提|条件|连续|可导|假设|忽略|独立/.test(l))
    .slice(0, 6),
)
</script>
<template>
  <section class="panel context-card">
    <h2><ScanText :size="18" aria-hidden="true" /> 学习上下文检查器</h2>
    <p class="source-badge">{{ name || '尚未载入材料' }}{{ group ? ' · 课程库 ' + group : '' }}</p>
    <div v-if="!source && !group" class="context-empty">
      <FileText :size="24" aria-hidden="true" />
      <p>载入讲义或点击上方示例后，将自动提炼大纲与易错前提</p>
    </div>
    <h3 v-if="source || group">材料大纲</h3>
    <ul v-if="outline.length">
      <li v-for="line in outline" :key="line">{{ line }}</li>
    </ul>
    <p v-else-if="source || group">载入讲义或选择课程知识库，检索结果会随回答显示。</p>
    <h3 v-if="source || group">核心前提与易错假设</h3>
    <details v-for="line in assumptions" :key="line">
      <summary>原文条件</summary>
      <p>{{ line }}</p>
    </details>
    <p v-if="!assumptions.length && (source || group)">
      当前材料尚未提供明确前提，请向助手追问并核对原文。
    </p>
  </section>
</template>
<style scoped src="../college.css"></style>

<style scoped>
.context-card {
  padding: 20px;
  border-radius: 16px;
}
.context-card h2 {
  font-size: 16px;
  display: flex;
  gap: 8px;
  align-items: center;
}
.context-card h2 span {
  color: var(--brand-primary);
}
.source-badge {
  font-size: 11px;
  background: var(--surface-subtle);
  padding: 6px 9px;
  border-radius: 7px;
  overflow-wrap: anywhere;
}
.context-card h3 {
  font-size: 13px;
  border-top: 1px solid var(--border-default);
  padding-top: 16px;
  margin-top: 18px;
}
.context-card li,
.context-card details {
  border-left: 3px solid var(--brand-primary);
  padding: 7px 10px;
  margin: 7px 0;
  font-size: 13px;
  line-height: 1.7;
  background: var(--surface-subtle);
  border-radius: 0 7px 7px 0;
}
.context-card ul {
  list-style: none;
  padding: 0;
}
.context-empty {
  text-align: center;
  padding: 18px 9px;
  color: var(--text-secondary);
  font-size: 13px;
  line-height: 1.8;
}
.context-empty > span {
  font-size: 30px;
  color: var(--brand-primary);
  opacity: 0.55;
}
.context-card p {
  font-size: 13px;
  line-height: 1.8;
}
</style>
