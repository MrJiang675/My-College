import { computed, onMounted, onUnmounted, ref } from 'vue'
import type { AuthSessionResponse } from '@/api/auth'
const version = ref(0)
function read(key: string) {
  try {
    return localStorage.getItem(key) || ''
  } catch {
    return ''
  }
}
export function clearDemoResume() {
  try {
    localStorage.removeItem('demoResumeToken')
    localStorage.removeItem('demoLogoutAt')
  } catch {}
  version.value++
}
export function demoResumeToken() {
  return read('demoResumeToken')
}
export function saveDemoResume(session: AuthSessionResponse) {
  clearDemoResume()
  if (session.demoResumeToken)
    try {
      localStorage.setItem('demoResumeToken', session.demoResumeToken)
    } catch {}
  version.value++
}
export function rememberDemoLogout() {
  if (demoResumeToken())
    try {
      localStorage.setItem('demoLogoutAt', String(Date.now()))
    } catch {}
  version.value++
}
export function useDemoResume() {
  const now = ref(Date.now())
  let timer: ReturnType<typeof setInterval> | undefined
  const remaining = computed(() => {
    void version.value
    const at = Number(read('demoLogoutAt'))
    if (!at || !demoResumeToken()) return 0
    return Math.max(0, Math.min(120, Math.ceil((at + 120000 - now.value) / 1000)))
  })
  const tick = () => {
    now.value = Date.now()
    if (read('demoLogoutAt') && remaining.value === 0) clearDemoResume()
  }
  onMounted(() => {
    tick()
    timer = setInterval(tick, 1000)
    window.addEventListener('storage', tick)
  })
  onUnmounted(() => {
    clearInterval(timer)
    window.removeEventListener('storage', tick)
  })
  return { remaining }
}
