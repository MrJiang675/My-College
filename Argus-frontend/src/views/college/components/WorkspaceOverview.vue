<script setup lang="ts">
import { computed } from 'vue'
import { moduleGuides, type ModuleGuideKey } from '@/constants/moduleGuides'
import NumberTicker from '@/components/ui/NumberTicker.vue'
const props = withDefaults(
  defineProps<{ profileCompletion?: number; materialCount?: number; entryCount?: number; guideKey?: ModuleGuideKey }>(),
  { profileCompletion: 0, materialCount: 0, entryCount: 0, guideKey: 'college' },
)
const guide = computed(() => moduleGuides[props.guideKey])
const visible = defineModel<boolean>()
const emit = defineEmits<{ dismiss: [permanent: boolean] }>()
</script>
<template>
  <el-dialog
    v-model="visible"
    title="30 秒看懂 格物问津"
    width="min(560px, calc(100vw - 24px))"
    append-to-body
  >
    <div class="overview">
      <div class="overview-metrics">
        <div><small>档案完善度</small><NumberTicker :value="profileCompletion" suffix="%" /></div>
        <div><small>材料页</small><NumberTicker :value="materialCount" /></div>
        <div><small>个人经历</small><NumberTicker :value="entryCount" /></div>
      </div>
      <p class="overview__intro">不用一次学会所有功能，沿着一条路径就能开始。</p>
      <ol>
        <li>
          <span>1</span>
          <div>
            <strong>先完善校园档案</strong>
            <p>学校、学院、专业和年级会让提醒更贴合你。</p>
          </div>
        </li>
        <li>
          <span>2</span>
          <div>
            <strong>学习或实践时直接问</strong>
            <p>贴讲义、输入实验条件，或粘贴校园通知。</p>
          </div>
        </li>
        <li>
          <span>3</span>
          <div>
            <strong>记得核对依据</strong>
            <p>展开引用、查看实验读数，并处理“需核实”项。</p>
          </div>
        </li>
        <li>
          <span>4</span>
          <div>
            <strong>把成果沉淀成经历</strong>
            <p>项目贡献经本人确认后，可在实习或升学申请中复用。</p>
          </div>
        </li>
      </ol>
    </div>
    <details class="current-module-guide"><summary>{{ guide.title }} · 使用说明与能力边界</summary><ol><li v-for="step in guide.steps" :key="step">{{ step }}</li></ol><p v-if="guide.example">可以这样问：{{ guide.example }}</p><p v-for="item in guide.boundaries" :key="item">{{ item }}</p></details>
    <template #footer>
      <button type="button" class="btn-secondary" @click="emit('dismiss', true)">不再提示</button>
      <button type="button" class="btn-primary" @click="emit('dismiss', false)">开始使用</button>
    </template>
  </el-dialog>
</template>
<style scoped src="../college.css"></style>

<style scoped>.current-module-guide{line-height:1.7;padding:14px;background:var(--muted);border-radius:12px;margin-top:16px}.current-module-guide summary{cursor:pointer;font-weight:600}.current-module-guide li{margin:10px 0}</style>
