<script setup lang="ts">
import { useRoute } from 'vue-router'
import CollegeView from './CollegeView.vue'
import ThemeToggle from '@/components/ThemeToggle.vue'
const route = useRoute()
</script>
<template>
  <main class="preview">
    <header>
      <b>格物问津 · 前端样例预览</b><ThemeToggle /><RouterLink to="/login"
        >登录真实工作台</RouterLink
      >
    </header>
    <p>
      当前为纯前端离线演示模式，内置 7 套模拟实验与样例功能可直接体验；AI 自由生成需要后端与登录态。
    </p>
    <nav>
      <RouterLink
        v-for="item in [
          { key: 'learn', name: '学习助手' },
          { key: 'practice', name: '模拟实验' },
          { key: 'opps', name: '校园机会与办事' },
          { key: 'experience', name: '我的项目' },
          { key: 'career', name: '升学就业' },
        ]"
        :key="item.key"
        :class="{ active: (route.query.module || 'learn') === item.key }"
        :to="'/preview?module=' + item.key"
        >{{ item.name }}</RouterLink
      >
    </nav>
    <CollegeView :module-override="String(route.query.module || 'learn')" preview-mode />
  </main>
</template>
<style scoped>
.preview {
  padding: 20px;
  background: var(--bg-page);
  color: var(--text-primary);
  min-height: 100vh;
}
header,
nav {
  display: flex;
  gap: 16px;
  flex-wrap: wrap;
  align-items: center;
  margin-bottom: 16px;
}
nav a {
  padding: 8px;
  border: 1px solid var(--border-default);
  border-radius: 8px;
  color: var(--text-primary);
}
nav a.active {
  background: var(--primary);
  color: var(--primary-foreground);
  border-color: var(--primary);
  font-weight: 700;
}
</style>
