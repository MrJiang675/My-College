<script setup lang="ts">
import { ref, watch } from 'vue'
const props = defineProps<{ experimentId: string }>(),
  note = ref({ guess: '', conclusion: '' }),
  message = ref('')
const key = () => `argus-study-note:${encodeURIComponent(props.experimentId)}`
watch(
  () => props.experimentId,
  () => {
    try {
      const saved = JSON.parse(localStorage.getItem(key()) || '{}')
      note.value = {
        guess: String(saved.guess || '').slice(0, 2000),
        conclusion: String(saved.conclusion || '').slice(0, 2000),
      }
    } catch {
      note.value = { guess: '', conclusion: '' }
    }
  },
  { immediate: true },
)
watch(
  note,
  () => {
    try {
      localStorage.setItem(key(), JSON.stringify(note.value))
      message.value = '笔记已存到此浏览器'
    } catch {
      message.value = '本机存储不可用，笔记暂留本页'
    }
  },
  { deep: true },
)
</script>
<template>
  <section>
    <h3>科学实验三步法</h3>
    <ol>
      <li>写下猜想</li>
      <li>只调一个变量观察</li>
      <li>保存 A/B 快照对比</li>
    </ol>
    <label
      >实验猜想<textarea
        v-model="note.guess"
        maxlength="2000"
        rows="3"
        placeholder="如果改变……，我预测……"
      /></label
    ><label
      >观察与结论<textarea
        v-model="note.conclusion"
        maxlength="2000"
        rows="3"
        placeholder="记录看到的变化、适用条件与疑问"
      /></label
    ><small>{{ message || '笔记按实验保存在此浏览器' }}</small>
  </section>
</template>
<style scoped>
h3 {
  font-size: 16px;
}
ol {
  padding-left: 22px;
  line-height: 2;
  color: var(--text-secondary);
}
label {
  display: block;
  font-size: 13px;
  margin: 14px 0;
}
textarea {
  width: 100%;
  padding: 9px;
  resize: vertical;
  border: 1px solid var(--border-default);
  border-radius: 7px;
  background: var(--surface-subtle);
  color: var(--text-primary);
  margin-top: 7px;
}
small {
  color: var(--text-secondary);
}
</style>
