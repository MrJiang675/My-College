<script setup lang="ts">
import { onUnmounted, ref } from 'vue'
import http, { extractApiError } from '@/api/http'
type Notice = { title: string; url: string }
defineProps<{ mod: string }>()
const emit = defineEmits<{ fetched: [body: string, name: string]; manual: [] }>()
const url = ref(''),
  busy = ref(false),
  message = ref(''),
  failed = ref(false),
  links = ref<Notice[]>([])
const failureHint =
  '抓取失败，请去下方“读通知，写要求”处自行提交（支持复制正文或 Ctrl+V 粘贴截图）。'
let controller: AbortController | undefined
onUnmounted(() => controller?.abort())
function cancel() {
  controller?.abort()
  message.value = '已取消抓取，可去下方提交正文或截图。'
}
async function fetchUrl(target = url.value) {
  if (busy.value) return
  controller = new AbortController()
  const request = controller
  failed.value = false
  busy.value = true
  message.value = ''
  try {
    const { data } = await http.post(
      '/college/notices/fetch-url',
      { url: target },
      { timeout: 15000, signal: request.signal },
    )
    if (request.signal.aborted) return
    const page = data.data
    const valid = (Array.isArray(page.links) ? page.links : [])
      .filter((item: Notice) => {
        try {
          const parsed = new URL(item.url)
          return (
            typeof item.title === 'string' &&
            ['http:', 'https:'].includes(parsed.protocol) &&
            parsed.host === new URL(page.url).host &&
            !parsed.username &&
            !parsed.password
          )
        } catch {
          return false
        }
      })
      .slice(0, 15)
    if (valid.length >= 2) {
      links.value = valid
      message.value = `已找到 ${valid.length} 条公告，请点击“引用正文”读取具体通知。`
    } else {
      if (typeof page.body !== 'string' || !page.body.trim()) throw Error('网页未返回可用正文')
      emit('fetched', page.body, page.title + ' · ' + page.url + ' · ' + page.publishedAt)
      message.value =
        '已成功抓取并填入下方“读通知，写要求”分析区。' +
        `已提取 ${page.body.length} 字。` +
        (page.body.length > 16000 ? '本轮分析使用前16000字，请检查原网页及附件。' : '')
    }
  } catch (e) {
    if (!request.signal.aborted) {
      failed.value = true
      message.value = failureHint + ' 原因：' + extractApiError(e)
    }
  } finally {
    busy.value = false
  }
}
function example() {
  url.value = 'https://www.cs.tsinghua.edu.cn/index/tzgg.htm'
  void fetchUrl()
}
</script>
<template>
  <section v-if="mod === 'opps'" class="source-panel panel" style="padding: 18px">
    <h2>公共来源</h2>
    <p>公开网页由后端提取；需校内网登录的内容请复制正文或贴截图。</p>
    <form @submit.prevent="fetchUrl()" class="source-panel__actions">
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
    <ul v-if="links.length" class="notice-list">
      <li v-for="n in links" :key="n.url">
        <a :href="n.url" target="_blank" rel="noopener">{{ n.title }}</a
        ><button type="button" :disabled="busy" @click="fetchUrl(n.url)">引用正文</button>
      </li>
    </ul>
    <div v-if="message" role="status" class="fetch-status" :class="{ failed }">
      {{ message
      }}<button v-if="failed" type="button" class="btn-secondary" @click="emit('manual')">
        前往下方提交 ↓
      </button>
    </div>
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

<style scoped>
.fetch-status {
  padding: 12px;
  border-radius: 8px;
  background: var(--status-ready-bg);
  color: var(--status-ready);
  line-height: 1.7;
}
.fetch-status.failed {
  background: var(--status-error-bg);
  color: var(--status-error);
}
</style>

<style scoped>
.notice-list {
  padding: 0;
  list-style: none;
}
.notice-list li {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}
.notice-list a {
  min-width: 0;
  overflow-wrap: anywhere;
  line-height: 1.7;
}
.notice-list button {
  white-space: nowrap;
  background: var(--accent);
  color: var(--accent-foreground);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 8px 12px;
}
.fetch-status button {
  display: block;
  margin-top: 12px;
}
</style>
