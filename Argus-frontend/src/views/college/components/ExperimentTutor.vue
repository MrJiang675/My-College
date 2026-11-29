<script setup lang="ts">
import { ref, onUnmounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { createAssistantSession, streamAssistantMessage } from '@/api/assistant'
import { extractApiError } from '@/api/http'
import MarkdownContent from '@/components/MarkdownContent.vue'
const props = defineProps<{ context: string; offline: boolean; principle: string }>(),
  auth = useAuthStore(),
  question = ref(''),
  busy = ref(false),
  answer = ref(''),
  error = ref('')
let session: number | undefined, controller: AbortController | undefined
async function ask(q = question.value) {
  if (!q.trim() || busy.value) return
  question.value = q
  if (props.offline || !auth.accessToken) {
    answer.value =
      '**离线原理说明（未调用 AI）**\n\n' +
      props.principle +
      '\n\n当前参数与指标见上方上下文。可以调整一个变量并保存 A/B，登录后可开启自由追问。'
    return
  }
  busy.value = true
  error.value = ''
  answer.value = ''
  controller = new AbortController()
  try {
    session ??= (await createAssistantSession()).sessionId
    let done = false
    await streamAssistantMessage(
      {
        sessionId: session,
        message: ('当前实验（发送时快照）：' + props.context + '\n学生问题：' + q).slice(0, 3900),
        moduleCode: 'PRACTICE',
        toolMode: 'CHAT',
      },
      auth.accessToken,
      {
        signal: controller.signal,
        onEvent: (e) => {
          if (e.event === 'delta') answer.value += e.delta || ''
          if (e.event === 'done') {
            answer.value = e.reply || answer.value
            done = true
          }
          if (e.event === 'error') throw Error(e.error || '助教暂未响应')
        },
      },
    )
    if (!done) throw Error('助教连接中断，可重试')
  } catch (e) {
    error.value = extractApiError(e)
  } finally {
    busy.value = false
  }
}
onUnmounted(() => controller?.abort())
</script>
<template>
  <section>
    <h3>当前实验上下文</h3>
    <pre>{{ context }}</pre>
    <p class="hint">回答基于发送时参数；物理假设仍需核对。</p>
    <div class="chips">
      <button
        v-for="q in [
          '解释当前曲线变化背后的公式',
          '如果把当前主参数调大一倍会怎样',
          '帮我优化实验交互界面',
          '核对这个实验的适用条件',
        ]"
        :key="q"
        :disabled="busy"
        @click="ask(q)"
      >
        {{ q }}
      </button>
    </div>
    <form @submit.prevent="ask()">
      <label
        >问 AI 实验助教<textarea
          v-model="question"
          maxlength="600"
          rows="3"
          placeholder="结合当前参数提问…"
        /></label
      ><button :disabled="busy">
        {{ busy ? '正在解释…' : offline ? '查看离线原理说明' : '发送上下文问题' }}
      </button>
    </form>
    <MarkdownContent :content="answer" />
    <p v-if="error" role="alert">{{ error }}</p>
    <RouterLink v-if="offline" to="/login">登录开启 AI 自由追问 →</RouterLink>
  </section>
</template>
<style scoped>
h3 {
  font-size: 15px;
}
pre {
  font: 12px/1.7 inherit;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
  padding: 12px;
  background: var(--surface-subtle);
  border-radius: 8px;
}
label {
  font-size: 13px;
}
textarea {
  width: 100%;
  margin: 8px 0;
  padding: 9px;
  background: var(--surface-subtle);
  color: var(--text-primary);
  border: 1px solid var(--border-default);
  border-radius: 6px;
}
button {
  padding: 8px;
  border: 1px solid var(--border-default);
  background: var(--surface-subtle);
  color: inherit;
  border-radius: 6px;
  cursor: pointer;
  font-size: 12px;
}
.chips {
  display: grid;
  gap: 7px;
  margin: 12px 0;
}
.hint {
  font-size: 12px;
  color: var(--text-secondary);
}
a {
  font-size: 12px;
  color: var(--brand-primary);
}
</style>
