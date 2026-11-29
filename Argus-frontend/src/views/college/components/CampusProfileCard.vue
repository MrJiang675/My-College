<script setup lang="ts">
import { ref } from 'vue'
import { schools, colleges, majorGroups, grades } from '@/constants/campusOptions'
const props = defineProps<{
  visible: boolean
  state: { school: string; dept: string; major: string; grade: string }
}>()
const emit = defineEmits<{ save: []; close: [] }>(),
  error = ref('')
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
          filterable
          allow-create
          default-first-option
          clearable
          popper-class="campus-select-popper"
          placeholder="搜索学校或自行输入"
          ><el-option v-for="s in schools" :key="s" :label="s" :value="s" /></el-select></label
      ><label
        >学院<el-select
          v-model="state.dept"
          aria-label="学院"
          filterable
          allow-create
          default-first-option
          clearable
          popper-class="campus-select-popper"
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
          popper-class="campus-select-popper"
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
          clearable
          popper-class="campus-select-popper"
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
.campus-select-popper .el-select-dropdown__wrap {
  max-height: 240px;
}
.campus-select-popper .el-scrollbar__bar.is-vertical {
  width: 7px;
  opacity: 1;
}
.campus-select-popper .el-scrollbar__thumb {
  background: var(--brand-primary);
  opacity: 0.65;
}
.campus-select-popper {
  --el-bg-color-overlay: var(--surface-white);
  --el-text-color-regular: var(--text-primary);
  --el-border-color-light: var(--border-default);
}
</style>
