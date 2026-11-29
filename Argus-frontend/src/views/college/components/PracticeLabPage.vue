<script setup lang="ts">
import BorderBeam from '@/components/ui/BorderBeam.vue'
import { computed, ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { simulateStream, repairSimulation } from '@/api/simulation'
import { extractApiError } from '@/api/http'
import { sandboxHtml } from '@/utils/simulationSandbox'
import { downloadBlob } from '@/utils/zipPackager'
import { usePracticeSession, hasPracticeInput } from '../usePracticeSession'
import MarkdownContent from '@/components/MarkdownContent.vue'
import ExperimentStudyNotes from './ExperimentStudyNotes.vue'
import ExperimentTutor from './ExperimentTutor.vue'
import ExperimentComparison from './ExperimentComparison.vue'
import type { StudySnapshot } from '../experimentStudy'
import AiSimulationSandbox from './AiSimulationSandbox.vue'
const props = defineProps<{ preview?: boolean }>()
const state = usePracticeSession(),
  auth = useAuthStore(),
  router = useRouter()
const busy = ref(false),
  repairing = ref(false),
  status = ref('准备生成'),
  received = ref(0),
  error = ref(''),
  runtimeError = ref(''),
  showCode = ref(false),
  feedback = ref(''),
  records = ref<Record<string, string | number>[]>([])
const notesOpen = ref(false),
  tutorOpen = ref(false),
  shots = ref<StudySnapshot[]>([])
const experimentId = computed(
  () => String(state.owner || 'preview') + ':' + (state.draft.experimentName || 'custom'),
)
const currentContext = computed(() =>
  JSON.stringify(
    {
      实验: state.result?.title || state.draft.experimentName,
      最近记录: records.value.at(-1) || '尚未记录，不能推断实时参数',
    },
    null,
    2,
  ),
)
let controller: AbortController | undefined,
  closed = false,
  sequence = 0
function stop() {
  sequence++
  controller?.abort()
  busy.value = false
  repairing.value = false
}
async function generate() {
  stop()
  if (props.preview) {
    error.value = '当前为纯前端预览，请登录后开启 AI 自定义生成'
    return
  }
  if (!hasPracticeInput(state.draft)) {
    error.value = '实验需求暂未保存，请退出实验并填写需求。'
    return
  }
  if (!auth.accessToken || auth.accessToken === 'local-demo-token') {
    error.value = '请先登录后再生成'
    return
  }
  const token = ++sequence
  controller = new AbortController()
  busy.value = true
  state.mode = 'ai'
  state.result = undefined
  runtimeError.value = ''
  error.value = ''
  records.value = []
  received.value = 0
  status.value = '正在理解实验原理与公式…'
  try {
    await simulateStream(
      { ...state.draft, reasoningMode: 'fast' },
      auth.accessToken,
      (e) => {
        if (closed || token !== sequence) return
        if (e.event === 'status') status.value = String(e.data.message || '正在生成…')
        if (e.event === 'delta') {
          received.value = Number(e.data.receivedChars) || 0
          if (received.value > 0) status.value = '正在编写物理引擎与交互画布…'
        }
        if (e.event === 'error') error.value = String(e.data.message || '生成失败')
        if (e.event === 'done') {
          if (typeof e.data.html !== 'string' || e.data.html.length > 150000)
            throw Error('仿真输出未通过长度校验')
          state.result = {
            title: String(e.data.title || state.draft.experimentName || '模拟实验'),
            summary: String(e.data.summary || ''),
            html: sandboxHtml(e.data.html),
            usedModel: String(e.data.usedModel || 'DeepSeek AI'),
            reasoningMode: String(e.data.reasoningMode || 'fast'),
          }
          status.value = '生成完成，请核对默认参数与原理假设'
        }
      },
      controller.signal,
    )
  } catch (e) {
    if (!closed && token === sequence && !controller.signal.aborted)
      error.value = extractApiError(e)
  } finally {
    if (token === sequence) busy.value = false
  }
}
async function repair() {
  if (!state.result || !runtimeError.value || busy.value || repairing.value) return
  controller = new AbortController()
  const token = ++sequence
  repairing.value = true
  error.value = ''
  try {
    const fixed = await repairSimulation(
      {
        experimentName: state.draft.experimentName,
        simulationGoal: state.draft.simulationGoal,
        brokenHtml: state.result.html,
        runtimeError: runtimeError.value,
      },
      controller.signal,
    )
    if (!closed && token === sequence) {
      state.result = { ...fixed, html: sandboxHtml(fixed.html) }
      runtimeError.value = ''
      records.value = []
      status.value = fixed.fixSummary || '修复完成，请核验画布'
    }
  } catch (e) {
    if (!closed && token === sequence) error.value = extractApiError(e)
  } finally {
    if (token === sequence) repairing.value = false
  }
}
function back() {
  stop()
  router.push(props.preview ? '/preview?module=practice' : '/app/college/practice')
}
function snapshot() {
  const row = records.value.at(-1)
  if (!row) {
    error.value = '请先在 AI 画布中记录当前数据点，再保存数值快照'
    return
  }
  shots.value.unshift({
    id: crypto.randomUUID(),
    title: new Date().toLocaleTimeString(),
    kind: 'ai:' + state.draft.experimentName,
    parameters: {},
    metrics: { ...row },
  })
  shots.value = shots.value.slice(0, 30)
}
function exportHtml() {
  if (state.result)
    downloadBlob(
      new Blob([sandboxHtml(state.result.html)], { type: 'text/html;charset=utf-8' }),
      '格物问津-模拟实验.html',
    )
}
async function copyCode() {
  try {
    if (state.result) await navigator.clipboard.writeText(sandboxHtml(state.result.html))
  } catch {
    error.value = '复制失败，请手动选择代码复制'
  }
}
function exportRecords() {
  if (!records.value.length) return
  const keys = [...new Set(records.value.flatMap((r) => Object.keys(r)))].slice(0, 16)
  const cell = (v: unknown) => {
    let s = String(v ?? '')
    if (typeof v === 'string' && /^[=+@-]/.test(s)) s = "'" + s
    return '"' + s.replace(/"/g, '""') + '"'
  }
  const csv =
    '\ufeff' +
    [
      keys.map(cell).join(','),
      ...records.value.map((r) => keys.map((k) => cell(r[k])).join(',')),
    ].join('\r\n')
  downloadBlob(new Blob([csv], { type: 'text/csv;charset=utf-8' }), '格物问津-仿真记录-非实测.csv')
}
function adjust() {
  if (!feedback.value.trim()) return
  const goal = (state.draft.simulationGoal || '') + '\n本次调整：' + feedback.value.trim()
  if (goal.length > 3000) {
    error.value = '累计需求超过 3000 字，请返回整理需求'
    return
  }
  state.draft.simulationGoal = goal
  feedback.value = ''
  generate()
}
onMounted(() => {
  state.draft.reasoningMode = 'fast'
  state.mode = 'ai'
  if (props.preview) {
    error.value = '请登录或使用评委快速登录，开启 AI 动态生成'
    return
  }
  if (!state.result) generate()
})
onUnmounted(() => {
  closed = true
  stop()
})
</script>
<template>
  <main class="practice-lab">
    <header class="lab-toolbar">
      <div class="lab-title">
        <button class="exit-experiment" @click="back">← 退出实验</button>
        <div>
          <strong>{{ state.result?.title || state.draft.experimentName || 'AI 模拟实验台' }}</strong
          ><small>AI 动态原理仿真 · 仅供现象观察，不替代真实测量</small>
        </div>
      </div>
      <div class="tools">
        <button :disabled="busy || repairing" @click="snapshot">保存快照</button>
        <button :disabled="busy || repairing || !!preview" @click="generate">重新生成</button>
        <button :disabled="!state.result" @click="showCode = true">查看代码</button>
        <button :disabled="!state.result" @click="exportHtml">下载 HTML</button>
        <button :disabled="!records.length" @click="exportRecords">
          导出记录{{ records.length ? ' · ' + records.length : '' }}
        </button>
        <button @click="notesOpen = true">实验笔记</button
        ><button @click="tutorOpen = true">AI 助教</button>
      </div>
    </header>
    <p v-if="error && state.result" role="status" class="alert">{{ error }}</p>
    <div v-if="runtimeError" role="alert" class="alert">
      <b>沙盒运行报错</b>
      <p>{{ runtimeError }}</p>
      <button :disabled="repairing || busy" @click="repair">
        {{ repairing ? '正在修复…' : '一键 AI 自动修复' }}</button
      ><button @click="back">退出并修改描述</button>
    </div>
    <section v-if="busy" class="progress-stage" aria-live="polite">
      <BorderBeam :active="busy" /><span class="spinner" />
      <h2>{{ status }}</h2>
      <p>已生成 {{ received.toLocaleString() }} 个字符</p>
      <div class="generation-track" role="progressbar" aria-label="正在生成交互实验" :aria-valuetext="status"><span /></div>
      <small>理解原理 → 构建方程与画布 → 渲染交互</small
      ><button @click="back">取消并退出实验</button>
    </section>
    <section v-else-if="!state.result" class="progress-stage">
      <h2>暂未生成实验画面</h2>
      <p v-if="error" role="alert">{{ error }}</p>
      <button v-if="!preview" :disabled="repairing" @click="generate">重试生成</button
      ><RouterLink v-else to="/login">前往登录</RouterLink>
    </section>
    <AiSimulationSandbox
      v-else
      :html="state.result.html"
      @error="runtimeError = $event"
      @records="records = $event"
    />
    <details v-if="!busy && state.result" class="extension">
      <summary>实验原理摘要与继续微调</summary>
      <MarkdownContent :content="state.result.summary" /><small
        >模型：{{ state.result.usedModel }} · 仿真记录非实测数据</small
      >
      <form @submit.prevent="adjust">
        <label
          >继续微调本次模拟<input
            v-model="feedback"
            maxlength="1200"
            placeholder="描述你希望调整的效果" /></label
        ><button :disabled="repairing">按修改意见重新生成</button>
      </form>
    </details>
    <el-drawer v-model="notesOpen" title="实验笔记与快照" :size="'min(480px, 100vw)'" append-to-body
      ><ExperimentStudyNotes :experiment-id="experimentId" /><ExperimentComparison :shots="shots"
    /></el-drawer>
    <el-drawer v-model="tutorOpen" title="AI 实验助教" :size="'min(480px, 100vw)'" append-to-body
      ><ExperimentTutor
        :context="currentContext"
        :offline="!!preview || !auth.isAuthenticated"
        :principle="state.result?.summary || '尚未生成实验'"
    /></el-drawer>
    <el-dialog v-model="showCode" title="单文件仿真代码" width="min(980px,94vw)" append-to-body
      ><p>代码在隔离沙盒运行；下载后请保留安全策略。</p>
      <textarea
        :value="state.result?.html"
        readonly
        rows="20"
        aria-label="仿真 HTML 代码"
      /><template #footer
        ><button @click="copyCode">复制代码</button
        ><button @click="exportHtml">下载 HTML</button></template
      ></el-dialog
    >
  </main>
</template>
<style scoped>
.generation-track{height:4px;width:min(320px,80%);margin:20px auto;border-radius:8px;background:var(--muted);overflow:hidden}.generation-track span{display:block;width:40%;height:100%;background:var(--primary);animation:generation-progress 2s ease-in-out infinite alternate}@keyframes generation-progress{to{transform:translateX(150%)}}@media(prefers-reduced-motion:reduce){.generation-track span{animation:none}}
.practice-lab {
  width: 100%;
  min-width: 0;
  color: var(--foreground);
  padding: 0 0 24px;
}
.lab-toolbar,
.lab-title,
.tools {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}
.lab-toolbar {
  justify-content: space-between;
  margin-bottom: 16px;
}
.lab-title {
  min-width: 0;
}
.lab-title strong {
  display: block;
  font-size: 16px;
  overflow-wrap: anywhere;
}
.lab-title small {
  display: block;
  font-size: 11px;
  color: var(--muted-foreground);
  margin-top: 4px;
}
.tools {
  gap: 6px;
}
button {
  font: inherit;
  font-size: 12px;
  padding: 9px 12px;
  border: 1px solid var(--border);
  background: var(--card);
  color: var(--card-foreground);
  border-radius: 8px;
  cursor: pointer;
}
button:disabled {
  opacity: 0.45;
  cursor: default;
}
.exit-experiment {
  background: var(--primary);
  color: var(--primary-foreground);
  font-size: 14px;
  font-weight: 600;
  white-space: nowrap;
}
.progress-stage {
  position: relative;
  overflow: hidden;
  min-height: 680px;
  height: calc(100dvh - 128px);
  border: 1px solid var(--border);
  background: var(--card);
  border-radius: 16px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 18px;
  text-align: center;
  padding: 24px;
}
.progress-stage p {
  max-width: 680px;
  line-height: 1.8;
  overflow-wrap: anywhere;
}
.spinner {
  width: 36px;
  height: 36px;
  border: 3px solid var(--border);
  border-top-color: var(--primary);
  border-radius: 50%;
  animation: spin 1s linear infinite;
}
@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}
.alert,
.extension {
  padding: 16px;
  border: 1px solid var(--border);
  border-radius: 12px;
  margin: 14px 0;
  background: var(--card);
  overflow-wrap: anywhere;
}
.alert {
  border-left: 3px solid var(--status-error);
}
summary {
  cursor: pointer;
}
input,
textarea {
  width: 100%;
  padding: 12px;
  background: var(--muted);
  color: var(--foreground);
  border: 1px solid var(--border);
  border-radius: 8px;
}
form {
  display: flex;
  align-items: end;
  gap: 10px;
  margin-top: 16px;
}
form label {
  flex: 1;
}
form input {
  margin-top: 8px;
}
@media (max-width: 650px) {
  form {
    flex-direction: column;
    align-items: stretch;
  }
  .tools {
    width: 100%;
  }
  .lab-title small {
    max-width: 250px;
  }
}
</style>
