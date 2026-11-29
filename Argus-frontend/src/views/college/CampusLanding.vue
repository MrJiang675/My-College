<script setup lang="ts">
import NumberTicker from '@/components/ui/NumberTicker.vue'
import SpotlightCard from '@/components/ui/SpotlightCard.vue'
import { ref } from 'vue'
import LoginModal from '@/components/LoginModal.vue'
const login = ref(false)
</script>
<template>
  <main>
    <header>格物问津<span>●</span></header>
    <section>
      <div>
        <small>大学生一站式工作台</small>
        <p>
          <NumberTicker :value="7" suffix=" 套经典实验" /> ·
          <NumberTicker :value="5" suffix=" 个核心入口" />
        </p>
        <h1>从你的问题，<br />开始今天的实践。</h1>
        <p>
          调一调电阻，观察充电曲线；核对一份学院通知，弄清报名条件。把今天的项目贡献留下，下一次申请就能用上。
        </p>
        <button @click="login = true">进入格物问津 →</button>
      </div>
      <img src="./campus.jpg" alt="校园图书馆" />
    </section>
    <div class="landing-modules">
      <SpotlightCard
        v-for="item in [
          { key: 'practice', name: '模拟实验' },
          { key: 'opps', name: '校园机会与办事' },
          { key: 'career', name: '升学就业' },
          { key: 'learn', name: '学习助手' },
          { key: 'experience', name: '我的项目' },
        ]"
        :key="item.key"
        :interactive="false"
        ><RouterLink :to="'/preview?module=' + item.key"
          >{{ item.name }} ↗</RouterLink
        ></SpotlightCard
      >
    </div>
    <LoginModal v-model:visible="login" />
  </main>
</template>
<style scoped>
main {
  min-height: 100vh;
  background: #f6f5ee;
  color: #203c31;
  padding: 3vw 6vw;
}
header {
  font: bold italic 44px Georgia;
}
header span {
  color: #b85e39;
  font-size: 16px;
}
section {
  margin: 6vh auto;
  max-width: 1200px;
  display: grid;
  grid-template-columns: 1fr 1fr;
  background: #204239;
  color: #fff9ef;
  border-radius: 18px;
  overflow: hidden;
}
section div {
  padding: clamp(22px, 5vw, 80px);
}
h1 {
  font-size: clamp(30px, 4.5vw, 70px);
  line-height: 1.2;
  margin: 20px 0;
}
p {
  line-height: 1.9;
}
img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}
button {
  background: #f3cc9e;
  border: 0;
  border-radius: 6px;
  padding: 12px 20px;
  cursor: pointer;
}
@media (max-width: 700px) {
  section {
    grid-template-columns: 1fr;
  }
  img {
    max-height: 28vh;
  }
}
</style>

<style scoped>
main {
  background: var(--background);
  color: var(--foreground);
}
section {
  background: var(--primary);
  color: var(--primary-foreground);
}
header {
  font-family: inherit;
  font-style: normal;
}
button {
  background: var(--card);
  color: var(--card-foreground);
}
.landing-modules {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 12px;
}
.landing-modules a {
  display: block;
  padding: 20px;
  color: var(--card-foreground);
}
@media (max-width: 700px) {
  .landing-modules {
    grid-template-columns: 1fr;
  }
}
</style>
