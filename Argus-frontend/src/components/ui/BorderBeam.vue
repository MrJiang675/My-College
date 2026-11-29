<!-- Design inspiration: Magic UI BorderBeam; independent masked CSS decoration. -->
<script setup lang="ts">
withDefaults(defineProps<{ active?: boolean }>(), { active: true })
</script>
<template><span class="border-beam" :class="{ active }" aria-hidden="true" /></template>
<style scoped>
.border-beam {
  position: absolute;
  inset: 0;
  border-radius: inherit;
  padding: 1px;
  pointer-events: none;
  mask:
    linear-gradient(white 0 0) content-box,
    linear-gradient(white 0 0);
  mask-composite: exclude;
  background: var(--border);
}
.border-beam.active:before {
  content: '';
  position: absolute;
  inset: -150%;
  background: conic-gradient(
    from 0deg,
    transparent 70%,
    var(--primary),
    var(--beam-accent),
    transparent 94%
  );
  animation: beam-turn 9s linear infinite;
}
@keyframes beam-turn {
  to {
    transform: rotate(360deg);
  }
}
@media (prefers-reduced-motion: reduce) {
  .border-beam.active:before {
    animation: none;
  }
}
</style>
