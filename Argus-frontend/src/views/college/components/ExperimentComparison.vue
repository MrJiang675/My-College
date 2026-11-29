<script setup lang="ts">
import { ref, watch, computed } from 'vue'
import { comparable, type StudySnapshot } from '../experimentStudy'
const props = defineProps<{ shots: StudySnapshot[] }>(),
  a = ref(''),
  b = ref('')
watch(
  () => props.shots.length,
  () => {
    if (!props.shots.some((s) => s.id === a.value))
      a.value = props.shots[props.shots.length - 1]?.id || ''
    b.value = props.shots[0]?.id || ''
  },
)
const first = computed(() => props.shots.find((s) => s.id === a.value)),
  second = computed(() => props.shots.find((s) => s.id === b.value))
const rows = computed(() => {
  if (!first.value || !second.value || !comparable(first.value, second.value)) return []
  const av = { ...first.value.parameters, ...first.value.metrics },
    bv = { ...second.value.parameters, ...second.value.metrics }
  return Object.keys(av).map((k) => ({
    key: k,
    a: av[k],
    b: bv[k],
    delta:
      typeof av[k] === 'number' && typeof bv[k] === 'number'
        ? Number((bv[k] - av[k]).toPrecision(5))
        : undefined,
  }))
})
</script>
<template>
  <section class="comparison">
    <h3>
      A/B 快照对照 <small>{{ shots.length }} / 30</small>
    </h3>
    <p v-if="!shots.length">先保存方案 A，调整一个变量，再保存方案 B。</p>
    <div v-else>
      <div class="selectors">
        <label
          >方案 A<select v-model="a" aria-label="方案 A">
            <option v-for="s in shots" :key="s.id" :value="s.id">
              {{ s.title }} · {{ s.kind }}
            </option>
          </select></label
        ><label
          >方案 B<select v-model="b" aria-label="方案 B">
            <option v-for="s in shots" :key="s.id" :value="s.id">
              {{ s.title }} · {{ s.kind }}
            </option>
          </select></label
        >
      </div>
      <p v-if="first && second && !comparable(first, second)" role="status">
        请选择同一模型与公式的快照；跨模型数值不能直接相减。
      </p>
      <div class="table-scroll" v-else>
        <table>
          <thead>
            <tr>
              <th>参数 / 指标</th>
              <th>A</th>
              <th>B</th>
              <th>差值 B − A</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="r in rows" :key="r.key">
              <th>{{ r.key }}</th>
              <td>{{ r.a }}</td>
              <td>{{ r.b ?? '—' }}</td>
              <td>{{ r.delta ?? '—' }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </section>
</template>
<style scoped>
.comparison {
  padding: 14px;
  border: 1px solid var(--border-default);
  border-radius: 10px;
  background: var(--surface-white);
  margin-top: 14px;
  font-size: 12px;
}
h3 {
  font-size: 15px;
  margin: 0 0 12px;
}
small {
  color: var(--text-secondary);
}
.selectors {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}
label {
  min-width: 0;
}
select {
  width: 100%;
  margin: 6px 0;
  padding: 8px;
  background: var(--surface-subtle);
  color: inherit;
  border: 1px solid var(--border-default);
  border-radius: 6px;
}
.table-scroll {
  overflow: auto;
}
table {
  width: 100%;
  border-collapse: collapse;
  text-align: left;
}
th,
td {
  padding: 8px;
  border-bottom: 1px solid var(--border-default);
  overflow-wrap: anywhere;
}
p {
  color: var(--text-secondary);
  line-height: 1.7;
}
</style>
