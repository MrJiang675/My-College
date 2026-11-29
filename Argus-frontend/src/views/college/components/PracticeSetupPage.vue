<script setup lang="ts">
import PageHeroBanner from '@/components/ui/PageHeroBanner.vue'
import SpotlightCard from '@/components/ui/SpotlightCard.vue'
import BrandIcon from '@/components/ui/BrandIcon.vue'
import ShimmerButton from '@/components/ui/ShimmerButton.vue'
import { ref, nextTick, onMounted, onUnmounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { useRouter } from 'vue-router'
import http, { extractApiError } from '@/api/http'
import { usePracticeSession, hasPracticeInput } from '../usePracticeSession'
const props = defineProps<{ preview?: boolean }>()
const errorPanel = ref<HTMLElement>()
async function showError(message: string) {
  error.value = message
  await nextTick()
  errorPanel.value?.scrollIntoView({
    behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth',
    block: 'center',
  })
}
const needsLogin = ref(false),
  auth = useAuthStore()
const state = usePracticeSession(),
  router = useRouter(),
  input = ref<HTMLInputElement>(),
  busy = ref(false),
  error = ref('')
let controller: AbortController | undefined,
  closed = false
onUnmounted(() => {
  closed = true
  controller?.abort()
})
onMounted(async () => {
  state.draft.reasoningMode = 'fast'
  if (props.preview) return
  try {
    const { data } = await http.get('/college/workspace')
    const p = JSON.parse(data.data.payload)
    if (!closed)
      state.draft.campusProfile = {
        school: p.school || '',
        college: p.dept || '',
        major: p.major || '',
        grade: p.grade || '',
      }
  } catch {
    /* 档案是可选背景，不阻塞实验描述。 */
  }
})
async function upload(file?: File) {
  if (!file || busy.value) return
  error.value = ''
  busy.value = true
  controller = new AbortController()
  try {
    const image = file.type.startsWith('image/') || /\.(png|jpe?g|webp)$/i.test(file.name)
    if (file.size > (image ? 10 : 15) * 1024 * 1024)
      throw Error(image ? '原图上限 10MB，请裁剪后再选择' : '材料上限 15MB，大讲义请使用知识库')
    if (image) {
      const bitmap = await createImageBitmap(file)
      try {
        if (bitmap.width * bitmap.height > 40000000) throw Error('图片超过 4000 万像素，请裁剪')
        const ratio = Math.min(1, 1400 / bitmap.width, 6000 / bitmap.height),
          canvas = document.createElement('canvas')
        canvas.width = Math.max(1, Math.round(bitmap.width * ratio))
        canvas.height = Math.max(1, Math.round(bitmap.height * ratio))
        const ctx = canvas.getContext('2d')
        if (!ctx) throw Error('浏览器不支持图片处理')
        ctx.fillStyle = 'white'
        ctx.fillRect(0, 0, canvas.width, canvas.height)
        ctx.drawImage(bitmap, 0, 0, canvas.width, canvas.height)
        const data = canvas.toDataURL('image/jpeg', 0.85)
        if (data.length > 2621440) throw Error('压缩后图片仍大于 2.5MB，请裁剪')
        if (!closed) {
          state.draft.imageDataUrl = data
          state.draft.materialText = undefined
          state.fileName = file.name
        }
      } finally {
        bitmap.close()
      }
    } else {
      if (!/\.(pdf|docx|txt|md)$/i.test(file.name)) throw Error('支持 PDF / DOCX / TXT / MD / 图片')
      if (props.preview) throw Error('预览不提取文件，请登录后使用')
      const form = new FormData()
      form.append('file', file)
      const { data } = await http.post('/college/files/extract-text', form, {
        timeout: 45000,
        signal: controller.signal,
      })
      if (!closed) {
        state.draft.materialText = data.data.extractedText.slice(0, 16000)
        state.draft.imageDataUrl = undefined
        state.fileName = file.name
        if (data.data.truncated || data.data.extractedText.length > 16000)
          error.value = '本轮仅载入前 16000 字，请核对材料。'
      }
    }
  } catch (e) {
    if (!closed) error.value = extractApiError(e)
  } finally {
    busy.value = false
    if (input.value) input.value.value = ''
  }
}
function paste(e: ClipboardEvent) {
  const file = Array.from(e.clipboardData?.items || [])
    .find((i) => i.kind === 'file' && i.type.startsWith('image/'))
    ?.getAsFile()
  if (file) {
    e.preventDefault()
    upload(file)
  }
}
function clear() {
  state.fileName = ''
  state.draft.imageDataUrl = undefined
  state.draft.materialText = undefined
}
async function submit() {
  if (busy.value) return
  error.value = ''
  if (!hasPracticeInput(state.draft)) {
    await showError('请先写下想做的实验，或上传一份实验材料')
    return
  }
  if (props.preview || !auth.isAuthenticated || auth.accessToken === 'local-demo-token') {
    needsLogin.value = true
    await showError('请先登录或使用评委快速登录，再开启 AI 动态生成。')
    return
  }
  state.draft.reasoningMode = 'fast'
  state.mode = 'ai'
  state.result = undefined
  busy.value = true
  try {
    await router.push({ path: '/app/college/practice/lab', query: {} })
  } catch {
    await showError('暂时无法进入实验台，请重试')
  } finally {
    busy.value = false
  }
}
function fillExample(e: { title: string; goal: string }) {
  state.draft.experimentName = e.title
  state.draft.simulationGoal = e.goal
}
const examples = [
  {
    discipline: '大学物理',
    title: '霍尔效应测螺线管磁场',
    goal: '展示可拖动霍尔探头和电流滑块的螺线管磁场动态分布，实时显示磁感应强度 B 与轴向位置关系曲线，并支持记录数据点。',
  },
  {
    discipline: '化学实验',
    title: '酸碱滴定与 pH 动态曲线',
    goal: '展示滴定管逐滴滴加动画、锥形瓶酚酞指示剂实时变色与 pH 随滴定体积变化曲线，标注等当点，支持调节酸碱浓度与体积并记录数据点。',
  },
  {
    discipline: '波动光学',
    title: '杨氏双缝干涉与光强分布',
    goal: '展示双缝干涉光路与屏幕明暗条纹（颜色随波长实时变化），右侧同步绘制光强分布曲线，可调波长、缝距与屏距并记录条纹间距。',
  },
  {
    discipline: '经典力学',
    title: '阻尼受迫单摆与共振曲线',
    goal: '展示单摆实时摆动动画、角位移随时间曲线与振幅-频率共振曲线，可调摆长、阻尼系数与驱动频率，支持暂停重置与记录数据点。',
  },
  {
    discipline: '几何光学',
    title: '光的折射、全反射与临界角',
    goal: '绘制入射光、反射光与折射光实时光路，可拖动光线或滑动调节入射角及两侧折射率，自动计算并高亮全反射临界角，支持记录入射角与折射角数据点。',
  },
  {
    discipline: '概率统计',
    title: '高尔顿板与正态分布演化',
    goal: '模拟小球穿过钉阵随机左右偏转下落的动态过程，底部柱状图实时统计落点频数并叠加理论正态分布曲线，可调层数、向右概率与下落速度并记录均值与方差。',
  },
]
</script>
<template>
  <main class="practice-setup" @paste="paste">
    <PageHeroBanner title="你想做什么模拟实验？" subtitle="描述现象，上传材料，让 AI 按需生成可交互的仿真画布。" icon="practice" eyebrow="02 模拟实验"/>

    <div class="setup-grid">
      <form class="setup-card" @submit.prevent="submit">
        <section>
          <label
            >实验名称（选填）<input
              v-model="state.draft.experimentName"
              maxlength="200"
              placeholder="例如：霍尔效应测螺线管磁场、阻尼单摆共振、酸碱滴定…" /></label
          ><label
            >想要什么模拟效果？<textarea
              v-model="state.draft.simulationGoal"
              maxlength="3000"
              rows="3"
              placeholder="例如：展示可拖动探头和电流滑块的磁场动态分布，实时显示磁感应强度并支持记录数据点…"
            />
          </label>
        </section>
        <section
          class="material"
          @dragover.prevent
          @drop.prevent="upload($event.dataTransfer?.files[0])"
        >
          <b>上传文件 / 截图</b>
          <p>PDF / DOCX / TXT / MD / 图片，支持拖拽与 <kbd class="ui-kbd">Ctrl+V</kbd> 截图</p>
          <input
            ref="input"
            hidden
            type="file"
            accept=".pdf,.docx,.txt,.md,.png,.jpg,.jpeg,.webp"
            @change="upload(($event.target as HTMLInputElement).files?.[0])"
          /><button type="button" :disabled="busy" @click="input?.click()">
            {{ busy ? '正在处理材料…' : '选择文件 / 截图' }}
          </button>
          <div v-if="state.fileName" class="file-pill">
            {{ state.fileName }}<button type="button" @click="clear">移除</button>
          </div>
          <img
            v-if="state.draft.imageDataUrl"
            :src="state.draft.imageDataUrl"
            alt="实验截图缩略图"
          />
          <details v-if="state.draft.materialText">
            <summary>核对已提取正文</summary>
            <textarea
              v-model="state.draft.materialText"
              rows="5"
              maxlength="16000"
              aria-label="实验材料正文"
            />
          </details>
          <small
            >图片在本机压缩后直接发给 DeepSeek 看图；文本文件使用正文提取，不保存到工作台。</small
          >
        </section>
        <p ref="errorPanel" v-if="error" role="alert" class="error">{{ error }}</p>
        <RouterLink v-if="needsLogin" to="/login">前往登录开启 AI 生成 →</RouterLink>
        <footer>
          <ShimmerButton type="submit" class="primary" :disabled="busy">
            {{ busy ? '正在处理，请稍候…' : '生成模拟实验 →' }}
          </ShimmerButton>
        </footer>
      </form>
      <aside class="prompt-gallery" aria-label="精选实验提示词">
        <h2>精选实验提示词 · 点击一键填入</h2>
        <p>选一个灵感，修改需求后再生成。示范卡片仅填入提示词，不是预制实验。</p>
        <SpotlightCard as="button" v-for="e in examples" :key="e.title" type="button" @click="fillExample(e)">
          <i class="prompt-symbol"><BrandIcon :name="e.discipline === '概率统计' ? 'college' : 'practice'" :size="20"/></i><small>{{ e.discipline }}</small
          ><strong>{{ e.title }}</strong
          ><span>{{ e.goal }}</span
          ><b>填入需求 ↗</b>
        </SpotlightCard>
      </aside>
    </div>
  </main>
</template>
<style scoped>
.practice-setup {
  max-width: 760px;
  margin: 22px auto;
  padding: 0 16px 28px;
  color: var(--text-primary);
}
header {
  margin-bottom: 18px;
}
h1 {
  font-size: clamp(26px, 4vw, 34px);
  line-height: 1.4;
  margin: 8px 0;
}
p {
  line-height: 1.7;
  color: var(--text-secondary);
}
header small {
  color: var(--brand-primary);
}
.setup-card {
  display: grid;
  gap: 16px;
  background: var(--surface-white);
  padding: 24px;
  border: 1px solid var(--border-default);
  border-radius: 18px;
}
label {
  display: block;
  font-weight: 550;
}
label + label {
  margin-top: 16px;
}
input:not([type='file']),
textarea,
select {
  width: 100%;
  margin-top: 9px;
  padding: 11px 13px;
  border: 1px solid var(--border-default);
  border-radius: 8px;
  color: inherit;
  background: var(--surface-subtle);
  font: inherit;
}
textarea {
  resize: vertical;
}
.material {
  padding: 16px;
  border: 1px dashed var(--border-default);
  border-radius: 12px;
}
.material p {
  font-size: 13px;
  margin: 8px 0;
}
.material small {
  display: block;
  font-size: 12px;
  color: var(--text-secondary);
  margin-top: 12px;
}
.material img {
  display: block;
  max-width: 180px;
  max-height: 120px;
  object-fit: contain;
  margin: 10px 0;
  border-radius: 6px;
}
.file-pill {
  margin-top: 10px;
  font-size: 13px;
  overflow-wrap: anywhere;
}
button {
  padding: 9px 13px;
  border: 1px solid var(--border-default);
  border-radius: 8px;
  background: var(--surface-subtle);
  color: inherit;
  cursor: pointer;
  font: inherit;
}
button:disabled {
  opacity: 0.5;
  cursor: default;
}
.primary {
  background: var(--brand-primary);
  color: white;
  border-color: var(--brand-primary);
  font-weight: 600;
  padding: 13px 20px;
}
footer {
  display: flex;
  align-items: end;
  justify-content: space-between;
  gap: 12px;
}
.mode {
  font-size: 12px;
  color: var(--text-secondary);
}
.mode select {
  width: auto;
  display: block;
}
.examples {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  align-items: center;
  margin: 18px 0 8px;
}
.examples button {
  font-size: 12px;
  padding: 6px 9px;
}
.examples small {
  color: var(--text-secondary);
}
.text-link {
  border: 0;
  background: transparent;
  color: var(--brand-primary);
  padding-left: 0;
  font-size: 13px;
}
.error {
  color: var(--status-danger, #c34d4d);
  margin: 0;
}
summary {
  cursor: pointer;
  font-size: 13px;
  margin: 12px 0;
}
@media (max-width: 600px) {
  .practice-setup {
    margin: 20px auto;
  }
  .setup-card {
    padding: 18px;
  }
  footer {
    align-items: center;
  }
  .primary {
    padding: 12px;
  }
}
</style>

<style scoped>
.practice-setup {
  max-width: 1440px;
}
.setup-grid {
  display: grid;
  grid-template-columns: minmax(0, 58fr) minmax(0, 42fr);
  gap: 24px;
  align-items: start;
}
.setup-card {
  max-width: none;
  min-width: 0;
}
.prompt-gallery {
  display: grid;
  gap: 12px;
}
.prompt-gallery h2 {
  font-size: 18px;
  margin: 0;
}
.prompt-gallery > p {
  margin: 0 0 4px;
  font-size: 13px;
}
.prompt-gallery button {
  text-align: left;
  display: grid;
  gap: 8px;
  padding: 18px;
  background: var(--card);
  border: 1px solid var(--border);
}
.prompt-gallery small,
.prompt-gallery b {
  color: var(--primary);
  font-size: 12px;
}
.prompt-gallery span {
  line-height: 1.7;
  color: var(--muted-foreground);
  font-size: 13px;
}
.prompt-gallery button:hover {
  border-color: var(--primary);
}
.setup-card footer {
  justify-content: flex-end;
}
@media (max-width: 850px) {
  .setup-grid {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>

<style scoped>
.prompt-gallery { grid-template-columns: repeat(2, minmax(0, 1fr)); }
.prompt-gallery > h2, .prompt-gallery > p { grid-column: 1 / -1; }
.prompt-gallery button { min-width: 0; }
.prompt-gallery button span { display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
.prompt-gallery button:focus-visible { outline: 2px solid var(--primary); outline-offset: 3px; }
@media (max-width: 600px) { .prompt-gallery { grid-template-columns: minmax(0, 1fr); } }
</style>

<style scoped>.practice-setup{margin-top:0}.prompt-symbol{width:36px;height:36px;display:grid;place-items:center;border-radius:11px;background:var(--accent);color:var(--primary)}.prompt-gallery .spotlight-card:nth-of-type(3n) .prompt-symbol{color:#916d29;background:#b89b3d14}.setup-card{box-shadow:var(--shadow-sm);border-color:var(--border)}.practice-setup footer .primary{color:#fff}</style>
