<!-- Design inspiration: Magic UI NumberTicker; independent rAF implementation with cleanup. -->
<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch } from 'vue'
const props = withDefaults(defineProps<{ value: number; decimals?: number; suffix?: string }>(), {
    decimals: 0,
    suffix: '',
  }),
  root = ref<HTMLElement>(),
  display = ref(props.value)
let observer: IntersectionObserver | undefined,
  frame = 0,
  visible = false,
  motion: MediaQueryList | undefined
function reduce() {
  if (motion?.matches) {
    cancelAnimationFrame(frame)
    display.value = props.value
  }
}
function animate() {
  cancelAnimationFrame(frame)
  if (!visible) return
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) {
    display.value = props.value
    return
  }
  const end = props.value,
    start = performance.now()
  display.value = 0
  function tick(now: number) {
    const t = Math.min(1, (now - start) / 900)
    display.value = t === 1 ? end : end * (1 - Math.pow(2, -10 * t))
    if (t < 1) frame = requestAnimationFrame(tick)
  }
  frame = requestAnimationFrame(tick)
}
onMounted(() => {
  motion = matchMedia('(prefers-reduced-motion: reduce)')
  motion.addEventListener('change', reduce)
  observer = new IntersectionObserver(
    (es) => {
      if (es.some((e) => e.isIntersecting)) {
        visible = true
        animate()
        observer?.disconnect()
      }
    },
    { threshold: 0.08 },
  )
  if (root.value) observer.observe(root.value)
})
watch(() => props.value, animate)
onUnmounted(() => {
  observer?.disconnect()
  cancelAnimationFrame(frame)
  motion?.removeEventListener('change', reduce)
})
</script>
<template>
  <span ref="root" :aria-label="value.toFixed(decimals) + suffix"
    ><span aria-hidden="true">{{ display.toFixed(decimals) }}{{ suffix }}</span></span
  >
</template>
