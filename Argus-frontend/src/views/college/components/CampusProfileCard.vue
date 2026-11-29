<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { colleges, majorGroups, grades } from '@/constants/campusDict'
import type { University } from '@/constants/chinaUniversities'
const props = defineProps<{
  visible: boolean
  state: { school: string; dept: string; major: string; grade: string }
}>()
const emit = defineEmits<{ save: []; close: [] }>(),
  error = ref('')
const universities = ref<University[]>([])
const schoolsLoading = ref(false)
const schoolsError = ref('')
const schoolQuery = ref('')
const normalize = (value: string) => value.normalize('NFKC').replace(/\s+/g, '').toLocaleLowerCase()
const matchingSchools = computed(() => {
  const query = normalize(schoolQuery.value)
  return query
    ? universities.value.filter((s) => normalize(s.name + s.province).includes(query))
    : universities.value
})
const visibleSchools = computed(() => {
  const limit = schoolQuery.value.trim() ? 80 : 60
  const options = matchingSchools.value.slice(0, limit)
  if (
    !schoolQuery.value.trim() &&
    props.state.school &&
    !options.some((s) => s.name === props.state.school)
  ) {
    const selected = universities.value.find((s) => s.name === props.state.school)
    if (selected) return [selected, ...options].slice(0, limit)
  }
  return options
})
function onSchoolVisible(open: boolean) {
  if (open) {
    schoolQuery.value = ''
    void loadSchools()
  }
}
function filterSchools(query: string) {
  schoolQuery.value = query
}
async function loadSchools() {
  if (universities.value.length || schoolsLoading.value) return
  schoolsLoading.value = true
  schoolsError.value = ''
  try {
    universities.value = (await import('@/constants/chinaUniversities')).universities
  } catch {
    schoolsError.value = '学校词典加载失败，仍可输入后回车填写。'
  } finally {
    schoolsLoading.value = false
  }
}
watch(
  () => props.visible,
  (visible) => {
    if (visible) {
      schoolQuery.value = ''
      void loadSchools()
    }
  },
  { immediate: true },
)
function save() {
  if (!props.state.school.trim() || !props.state.major.trim()) {
    error.value = '请填写学校和专业，可输入后回车创建'
    return
  }
  error.value = ''
  emit('save')
}
</script>
<template>
  <form v-if="visible" class="profile-card panel" @submit.prevent="save">
    <header>
      <div>
        <h2>校园档案</h2>
        <p>搜索选择或输入后回车创建；用于个性化提醒，不限制其他专业功能。</p>
      </div>
      <button type="button" class="btn-secondary" @click="emit('close')">收起</button>
    </header>
    <div class="profile-grid">
      <label
        >学校（必填）<el-select
          v-model="state.school"
          aria-label="学校"
          :filter-method="filterSchools"
          :loading="schoolsLoading"
          @visible-change="onSchoolVisible"
          filterable
          allow-create
          default-first-option
          clearable
          popper-class="campus-profile-select-popper"
          placeholder="搜索学校或自行输入"
          ><el-option v-for="s in visibleSchools" :key="s.name" :label="s.name" :value="s.name"
            ><span class="school-name">{{ s.name }}</span
            ><small class="school-province">{{ s.province }}</small></el-option
          >
          <template #footer
            ><p class="school-hint" role="status">
              {{
                schoolsError ||
                `共收录 ${universities.length} 所本科院校，匹配 ${matchingSchools.length} 所，显示前 ${visibleSchools.length} 所；输入校名或省份搜索全部。未收录可输入后回车。`
              }}
            </p>
            <button v-if="schoolsError" type="button" class="btn-secondary" @click="loadSchools">
              重试加载
            </button></template
          ></el-select
        ></label
      ><label
        >学院<el-select
          v-model="state.dept"
          aria-label="学院"
          filterable
          allow-create
          default-first-option
          clearable
          popper-class="campus-profile-select-popper"
          placeholder="选择或输入学院"
          ><el-option v-for="s in colleges" :key="s" :label="s" :value="s" /></el-select></label
      ><label
        >专业（必填）<el-select
          v-model="state.major"
          aria-label="专业"
          filterable
          allow-create
          default-first-option
          clearable
          popper-class="campus-profile-select-popper"
          placeholder="搜索专业或自行输入"
          ><el-option-group v-for="group in majorGroups" :key="group.label" :label="group.label"
            ><el-option
              v-for="s in group.options"
              :key="s"
              :label="s"
              :value="s" /></el-option-group></el-select></label
      ><label
        >年级<el-select
          v-model="state.grade"
          aria-label="年级"
          filterable
          clearable
          popper-class="campus-profile-select-popper"
          placeholder="选择年级"
          ><el-option v-for="s in grades" :key="s" :label="s" :value="s" /></el-select
      ></label>
    </div>
    <p v-if="error" role="alert">{{ error }}</p>
    <button class="btn-primary" type="submit">保存档案</button>
  </form>
</template>
<style scoped src="../college.css"></style>
<style scoped>
.profile-card {
  max-height: 360px;
  overflow-y: auto;
  scrollbar-width: thin;
  scrollbar-color: var(--brand-primary) var(--surface-muted);
}
header {
  display: flex;
  gap: 12px;
  justify-content: space-between;
  align-items: start;
}
.el-select {
  width: 100%;
  margin-top: 8px;
}
.profile-grid {
  grid-template-columns: repeat(2, minmax(0, 1fr));
}
@media (max-width: 560px) {
  .profile-grid {
    grid-template-columns: 1fr;
  }
}
</style>
<style>
.campus-profile-select-popper .el-select-dropdown__wrap {
  max-height: 260px;
}
.campus-profile-select-popper .el-scrollbar__bar.is-vertical {
  /* Element Plus 默认离开鼠标即隐藏；档案长列表保持拖动条可见。 */
  display: block !important;
  width: 7px;
  opacity: 1;
}
.campus-profile-select-popper .el-scrollbar__thumb {
  background: var(--brand-primary);
  opacity: 0.65;
}
.campus-profile-select-popper {
  --el-bg-color-overlay: var(--surface-white);
  --el-text-color-regular: var(--text-primary);
  --el-border-color-light: var(--border-default);
}
</style>

<style>
.campus-profile-select-popper .el-select-dropdown__item {
  display: flex;
  align-items: center;
  gap: 12px;
}
.campus-profile-select-popper .school-name {
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
}
.campus-profile-select-popper .school-province {
  color: var(--text-secondary);
  font-size: 12px;
  flex-shrink: 0;
}
.campus-profile-select-popper .school-hint {
  margin: 0;
  max-width: min(360px, calc(100vw - 96px));
  white-space: normal;
  color: var(--text-secondary);
  font-size: 12px;
  line-height: 1.6;
}
.campus-profile-select-popper {
  max-width: calc(100vw - 24px);
  --el-fill-color-light: var(--surface-muted);
  --el-color-primary: var(--brand-primary);
}
.campus-profile-select-popper .el-select-dropdown__item.is-selected {
  color: var(--brand-primary);
  font-weight: 700;
}
</style>
