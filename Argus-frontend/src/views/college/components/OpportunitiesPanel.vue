<script setup lang="ts">
import { onUnmounted, ref } from 'vue'
import http, { extractApiError } from '@/api/http'
type Notice = { id: string; title: string; url: string }
defineProps<{ mod: string; notices: Notice[] }>()
const emit = defineEmits<{
  load: []
  use: [notice: Notice]
  fetched: [body: string, name: string]
}>()
const url = ref(''),
  busy = ref(false),
  message = ref(''),
  expanded = ref(false)
let controller: AbortController | undefined
const failed = ref(false)
onUnmounted(() => controller?.abort())
function cancel() { controller?.abort(); message.value = '已取消抓取，可改为粘贴正文或截图。' }
async function fetchUrl() {
  if (busy.value) return
  controller = new AbortController()
  const request = controller
  failed.value = false
  busy.value = true
  message.value = ''
  try {
    const { data } = await http.post(
      '/college/notices/fetch-url',
      { url: url.value },
      { timeout: 15000, signal: request.signal },
    )
    if (request.signal.aborted) return
    const p = data.data
    emit('fetched', p.body, p.title + ' · ' + p.url + ' · ' + p.publishedAt)
    const homepage = new URL(p.url).pathname.replace(/\//g, '') === ''
    message.value = `已提取 ${p.body.length} 字正文并填入下方分析区。` + (p.body.length > 16000 ? '本轮分析使用前16000字，请检查原网页及附件。' : '') + (homepage ? '如需精准核对通知资格，建议粘贴具体通知详情页链接。' : '')
  } catch (e) {
    if (!request.signal.aborted) { failed.value = true; message.value = extractApiError(e) + ' 可直接复制正文或 Ctrl+V 贴截图。' }
  } finally {
    busy.value = false
  }
}
function example() {
  url.value = 'https://www.cs.tsinghua.edu.cn/index/tzgg.htm'
  expanded.value = true
  emit('load')
}
</script>
<template>
  <section v-if="mod === 'opps'" class="source-panel panel" style="padding: 18px">
    <h2>公共来源</h2>
    <p>公开网页由后端提取；需校内网登录的内容请复制正文或贴截图。</p>
    <form @submit.prevent="fetchUrl" class="source-panel__actions">
      <input
        v-model="url"
        type="url"
        required
        placeholder="官网通知链接（http / https）"
        aria-label="官网通知链接"
        style="flex: 1; min-width: 180px"
      /><button class="btn-primary" :disabled="busy">{{ busy ? '正在抓取…' : '抓取正文' }}</button>
      <button v-if="busy" type="button" class="btn-secondary" @click="cancel">取消</button>
    </form>
    <button type="button" class="btn-secondary" @click="example">
      评委示例：一键填入清华大学计算机系公开公告
    </button>
    <ul v-if="expanded && notices.length" class="notice-list">
      <li v-for="n in notices" :key="n.id">
        <a :href="n.url" target="_blank" rel="noopener">{{ n.title }}</a
        ><button @click="emit('use', n)">引用正文</button>
      </li>
    </ul>
    <p v-if="message" role="status" class="fetch-status" :class="{ failed }">{{ message }}</p>
  </section>
</template>
<style scoped src="../college.css"></style>

<style scoped>
.panel {
  background: var(--card);
  color: var(--card-foreground);
  border: 1px solid var(--border);
  border-radius: var(--radius-xl);
  box-shadow: none;
}
.source-panel__actions {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  align-items: center;
}
.source-panel__actions input {
  flex: 1;
  min-width: 0;
}
.notice-list li {
  padding: 12px 0;
  border-bottom: 1px solid var(--border);
}
.status-badge--warning {
  background: var(--status-warning-bg);
  color: var(--status-warning);
  border-radius: 999px;
  padding: 4px 8px;
  font-size: 12px;
}
</style>

<style scoped>.fetch-status{padding:12px;border-radius:8px;background:var(--status-ready-bg);color:var(--status-ready);line-height:1.7}.fetch-status.failed{background:var(--status-error-bg);color:var(--status-error)}</style>
