<!-- Design inspiration: Magic UI GridPattern/DotPattern; independent Vue/SVG implementation. -->
<script setup lang="ts">
import { useId } from 'vue'
withDefaults(defineProps<{ dots?: boolean; size?: number }>(), { dots: false, size: 32 })
const id = 'grid-' + useId()
</script>
<template>
  <svg class="grid-pattern" aria-hidden="true" width="100%" height="100%">
    <defs>
      <pattern :id="id" :width="size" :height="size" patternUnits="userSpaceOnUse">
        <circle v-if="dots" cx="2" cy="2" r="1" fill="currentColor" />
        <path
          v-else
          :d="`M ${size} 0 L 0 0 0 ${size}`"
          fill="none"
          stroke="currentColor"
          stroke-width=".5"
        />
      </pattern>
    </defs>
    <rect width="100%" height="100%" :fill="`url(#${id})`" />
  </svg>
</template>
<style scoped>
.grid-pattern {
  position: absolute;
  inset: 0;
  pointer-events: none;
  color: var(--muted-foreground);
  opacity: 0.22;
  mask-image: radial-gradient(ellipse at center, white, transparent 78%);
}
</style>
