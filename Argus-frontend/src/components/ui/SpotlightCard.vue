<!-- Design inspiration: React Bits SpotlightCard; independent zero-dependency Vue implementation. -->
<script setup lang="ts">
withDefaults(defineProps<{ as?: string; interactive?: boolean }>(), {
  as: 'article',
  interactive: true,
})
function move(event: PointerEvent) {
  if (event.pointerType === 'touch' || matchMedia('(prefers-reduced-motion: reduce)').matches)
    return
  const el = event.currentTarget as HTMLElement,
    rect = el.getBoundingClientRect()
  el.style.setProperty('--mouse-x', `${event.clientX - rect.left}px`)
  el.style.setProperty('--mouse-y', `${event.clientY - rect.top}px`)
}
</script>
<template>
  <component
    :is="as"
    class="spotlight-card"
    :class="{ 'spotlight-enabled': interactive }"
    @pointermove="move"
    ><slot
  /></component>
</template>
<style scoped>
.spotlight-card {
  position: relative;
  overflow: hidden;
  border: 1px solid var(--border);
  border-radius: var(--radius-xl);
  background: var(--card);
  color: var(--card-foreground);
}
.spotlight-enabled:before {
  content: '';
  position: absolute;
  inset: 0;
  pointer-events: none;
  opacity: 0;
  background: radial-gradient(
    380px circle at var(--mouse-x, 50%) var(--mouse-y, 50%),
    var(--spotlight),
    transparent 75%
  );
  transition: opacity 0.25s;
}
.spotlight-enabled:hover:before {
  opacity: 1;
}
@media (prefers-reduced-motion: reduce) {
  .spotlight-enabled:before {
    display: none;
  }
}
</style>
