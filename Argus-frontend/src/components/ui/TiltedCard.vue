<!-- Inspired by React Bits TiltedCard, implemented independently for Vue. -->
<script setup lang="ts">
import { ref } from 'vue'
const transform = ref('')
function move(event: PointerEvent) {
  if (event.pointerType !== 'mouse' || matchMedia('(prefers-reduced-motion: reduce)').matches) return
  const rect = (event.currentTarget as HTMLElement).getBoundingClientRect()
  const x = (event.clientX - rect.left) / rect.width - 0.5
  const y = (event.clientY - rect.top) / rect.height - 0.5
  transform.value = `perspective(1200px) rotateX(${-y * 10}deg) rotateY(${x * 10}deg)`
}
</script>
<template><div class="tilted-card" :style="{ transform }" @pointermove="move" @pointerleave="transform = ''"><slot /></div></template>
<style scoped>
.tilted-card{min-width:0;transition:transform .2s ease;transform-style:preserve-3d}
@media(prefers-reduced-motion:reduce){.tilted-card{transform:none!important;transition:none}}
</style>
