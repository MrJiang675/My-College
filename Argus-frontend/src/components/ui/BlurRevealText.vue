<!-- Design inspiration: React Bits BlurText; independent IntersectionObserver/CSS implementation. -->
<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
const props = defineProps<{ text: string }>(),
  root = ref<HTMLElement>(),
  shown = ref(false)
let observer: IntersectionObserver | undefined
onMounted(() => {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) {
    shown.value = true
    return
  }
  observer = new IntersectionObserver(
    (entries) => {
      if (entries.some((e) => e.isIntersecting)) {
        shown.value = true
        observer?.disconnect()
      }
    },
    { threshold: 0.08 },
  )
  if (root.value) observer.observe(root.value)
})
onUnmounted(() => observer?.disconnect())
</script>
<template>
  <span ref="root" class="blur-reveal" :class="{ shown }" :aria-label="props.text"
    ><span
      v-for="(part, i) in props.text.split(' ')"
      :key="i"
      :style="{ '--delay': `${i * 90}ms` }"
      aria-hidden="true"
      >{{ part }}<template v-if="i < props.text.split(' ').length - 1"> </template></span
  ></span>
</template>
<style scoped>
.blur-reveal > span {
  display: inline-block;
  opacity: 0;
  filter: blur(8px);
  transform: translateY(10px);
  transition:
    opacity 0.7s var(--delay),
    filter 0.7s var(--delay),
    transform 0.7s var(--delay);
}
.shown > span {
  opacity: 1;
  filter: blur(0);
  transform: none;
}
@media (prefers-reduced-motion: reduce) {
  .blur-reveal > span {
    opacity: 1;
    filter: none;
    transform: none;
    transition: none;
  }
}
</style>
