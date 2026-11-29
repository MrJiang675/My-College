<!-- Inspired by React Bits ShinyText, implemented independently with CSS. -->
<template><span class="shiny-text"><slot /></span></template>
<style scoped>
.shiny-text{color:#c3f5ee;background:linear-gradient(110deg,#c3f5ee 35%,#fff 48%,#c3f5ee 62%);background-size:240% 100%;background-clip:text;-webkit-background-clip:text;-webkit-text-fill-color:transparent;animation:shine 7s linear infinite}
@keyframes shine{to{background-position:-240% 0}}
@media(prefers-reduced-motion:reduce){.shiny-text{animation:none}}
@media(forced-colors:active){.shiny-text{-webkit-text-fill-color:CanvasText;background:none}}
</style>
