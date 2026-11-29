<script setup lang="ts">
import { demoResumeToken, saveDemoResume, clearDemoResume, useDemoResume } from '@/composables/useDemoResume'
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
const { remaining } = useDemoResume()
async function resume(){busy.value=true;error.value='';try{const {data}=await http.post<{data:AuthSessionResponse}>('/auth/demo-guest/resume',{resumeToken:demoResumeToken()});saveDemoResume(data.data);auth.setSession(data.data.accessToken,data.data.currentUser);await router.push(auth.resolveLandingPath())}catch(e){error.value=extractApiError(e,'恢复失败，请在倒计时内重试');const status=(e as {response?:{status:number}}).response?.status;if(status && status>=400 && status<500)clearDemoResume()}finally{busy.value=false}}
async function enter() {
  busy.value = true
  error.value = ''
  try {
    const { data } = await http.post<{ data: AuthSessionResponse }>('/auth/demo-guest', {previousResumeToken:demoResumeToken()||undefined}, {
      timeout: 3000,
    })
    saveDemoResume(data.data)
    auth.setSession(data.data.accessToken, data.data.currentUser)
    await router.push(auth.resolveLandingPath())
  } catch (cause) {
    const status = (cause as { response?: { status: number } }).response?.status
    if (!status || status >= 500) {
      await router.push('/preview?module=practice&offline=1')
    } else error.value = extractApiError(cause, '体验入口暂时不可用，请重试或查看实验提示词预览')
  } finally {
    busy.value = false
  }
}
</script>
<template>
  <div class="demo-guest"><button v-if="remaining > 0" class="continue-demo" type="button" :disabled="busy" @click="resume">继续上次演示（剩余 {{remaining}} 秒）</button>
    <ShimmerButton :loading="busy" @click="enter">
      {{ busy ? '正在分配空间…' : '开启新演示（评委快速登录）' }}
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

<style scoped>.continue-demo{margin-bottom:10px;background:var(--accent)!important;color:var(--accent-foreground)!important;border:1px solid var(--primary)!important}</style>
