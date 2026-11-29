<!-- Design inspiration: Magic UI ShimmerButton; independent Vue/CSS implementation. -->
<script setup lang="ts">
withDefaults(
  defineProps<{ loading?: boolean; disabled?: boolean; type?: 'button' | 'submit' | 'reset' }>(),
  { type: 'button' },
)
</script>
<template>
  <button class="shimmer-button" :type="type" :disabled="disabled || loading" :aria-busy="loading">
    <span><slot /></span>
  </button>
</template>
<style scoped>
.shimmer-button {
  position: relative;
  overflow: hidden;
  isolation: isolate;
  border: 1px solid var(--primary);
  border-radius: var(--radius-lg);
  padding: 12px 20px;
  background: linear-gradient(#00000020, #00000020), linear-gradient(135deg, #0f4c5c, #0d9488) !important;
  color: #fff !important;
  font-weight: 650;
  cursor: pointer;
  transition:
    transform 0.2s,
    box-shadow 0.2s;
}
.shimmer-button:before {
  content: '';
  position: absolute;
  inset: -100%;
  background: linear-gradient(110deg, transparent 42%, var(--shimmer) 50%, transparent 58%);
  animation: shimmer-slide 7s ease-in-out infinite;
  pointer-events: none;
}
.shimmer-button > span {
  position: relative;
}
.shimmer-button:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: var(--shadow-md);
}
.shimmer-button:disabled {
  opacity: 0.65;
  cursor: wait;
}
.shimmer-button:disabled:before {
  animation: none;
}
@keyframes shimmer-slide {
  0%,
  45% {
    transform: translateX(-65%);
  }
  75%,
  100% {
    transform: translateX(65%);
  }
}
@media (prefers-reduced-motion: reduce) {
  .shimmer-button,
  .shimmer-button:before {
    animation: none;
    transition: none;
    transform: none !important;
  }
}
</style>
