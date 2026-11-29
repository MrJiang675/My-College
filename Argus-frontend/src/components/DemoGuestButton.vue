<script setup lang="ts">
import ShimmerButton from '@/components/ui/ShimmerButton.vue'
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import http, { extractApiError } from '@/api/http'
import { useAuthStore } from '@/stores/auth'
import type { AuthSessionResponse } from '@/api/auth'
const router = useRouter()
const auth = useAuthStore()
const busy = ref(false)
const error = ref('')
async function enter() {
  busy.value = true
  error.value = ''
  try {
    const { data } = await http.post<{ data: AuthSessionResponse }>('/auth/demo-guest', undefined, {
      timeout: 3000,
    })
    auth.setSession(data.data.accessToken, data.data.currentUser)
    await router.push(auth.resolveLandingPath())
  } catch (cause) {
    const status = (cause as { response?: { status: number } }).response?.status
    if (!status || status >= 500) {
      await router.push('/preview?module=practice&offline=1')
    } else error.value = extractApiError(cause, '体验入口暂时不可用，请重试或打开内置实验预览')
  } finally {
    busy.value = false
  }
}
</script>
<template>
  <div class="demo-guest">
    <ShimmerButton :loading="busy" @click="enter">
      {{ busy ? '正在分配空间…' : '评委免密一键体验（3 秒直达）' }}
    </ShimmerButton>
    <p>优先创建独立体验空间；连接不可用时自动进入标识清晰的离线预览</p>
    <p v-if="error" role="alert">{{ error }}</p>
  </div>
</template>
<style scoped>
.demo-guest {
  margin: 16px 0;
}
.demo-guest button {
  width: 100%;
  padding: 12px;
  background: var(--primary);
  color: var(--primary-foreground);
  border: 0;
  border-radius: 8px;
  cursor: pointer;
}
.demo-guest p {
  font-size: 12px;
  margin: 8px 0;
}
</style>
