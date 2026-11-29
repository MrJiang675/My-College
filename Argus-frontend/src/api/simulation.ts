import http, { authenticatedFetch } from './http'
import type { CampusProfile } from '@/types/notice'
export type PracticeSimulateRequest = {
  experimentName?: string
  simulationGoal?: string
  materialText?: string
  imageDataUrl?: string
  reasoningMode: 'fast' | 'deep'
  campusProfile?: CampusProfile
}
export type SimulationResult = {
  title: string
  summary: string
  html: string
  usedModel: string
  reasoningMode: string
  fixSummary?: string
}
export type SimulationEvent = {
  event: 'status' | 'delta' | 'done' | 'error'
  data: Record<string, unknown>
}
export async function simulateStream(
  payload: PracticeSimulateRequest,
  token: string,
  onEvent: (e: SimulationEvent) => void,
  signal: AbortSignal,
  timeoutMs = 210000,
) {
  const connection = new AbortController()
  let timedOut = false
  const abort = () => connection.abort()
  signal.addEventListener('abort', abort, { once: true })
  if (signal.aborted) abort()
  const timer = setTimeout(() => {
    timedOut = true
    connection.abort()
  }, timeoutMs)
  let reader: ReadableStreamDefaultReader<Uint8Array> | undefined
  try {
    const response = await authenticatedFetch('/college/practice/simulate-stream', token, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
      signal: connection.signal,
    })
    if (!response.ok || !response.headers.get('Content-Type')?.includes('text/event-stream')) {
      let message =
        response.status === 401 || response.status === 403
          ? '登录状态失效或没有访问权限，请重新登录'
          : '请检查后端服务、模型配置及反向代理，或稍后重试'
      try {
        const data = await response.json()
        if (typeof data.message === 'string') message = data.message.slice(0, 500)
      } catch {
        /* HTML 502/504 is not a JSON error response. */
      }
      throw Error(
        `AI 实验生成失败（HTTP ${response.status}）：${message}${response.ok ? '；服务未返回 text/event-stream' : ''}`,
      )
    }
    if (!response.body) throw Error('未收到流式响应，请检查后端与反向代理')
    reader = response.body.getReader()
    const decoder = new TextDecoder()
    let buffer = '',
      terminal = false
    function frame(raw: string) {
      let event = '',
        data = ''
      for (const line of raw.split('\n')) {
        if (line.startsWith('event:')) event = line.slice(6).trim()
        if (line.startsWith('data:')) data += line.slice(5).trimStart() + '\n'
      }
      if (!data.trim() || !['status', 'delta', 'done', 'error'].includes(event)) return
      let parsed: Record<string, unknown>
      try {
        parsed = JSON.parse(data)
        if (!parsed || typeof parsed !== 'object' || Array.isArray(parsed)) throw Error()
      } catch {
        console.warn('AI 模拟实验收到格式错误的流式事件，已停止连接')
        throw Error('AI 实验流式数据格式异常，请重试；若持续发生，请检查代理与服务端 SSE 输出')
      }
      if (event === 'done' || event === 'error') terminal = true
      onEvent({ event: event as SimulationEvent['event'], data: parsed })
    }
    while (!terminal) {
      const { done, value } = await reader.read()
      buffer += decoder.decode(value, { stream: !done }).replace(/\r/g, '')
      if (buffer.length > 600000) throw Error('仿真响应过大，请简化实验')
      let index
      while ((index = buffer.indexOf('\n\n')) >= 0) {
        frame(buffer.slice(0, index))
        buffer = buffer.slice(index + 2)
        if (terminal) break
      }
      if (done) {
        if (buffer.trim()) frame(buffer)
        break
      }
    }
    if (!terminal && !signal.aborted) throw Error('连接提前中断，请重新生成或使用内置模型')
  } catch (cause) {
    if (timedOut) throw Error('AI 实验生成超时，连接已停止。请简化描述后重试，或使用内置实验')
    const status = (cause as { response?: { status?: number } })?.response?.status
    if (status)
      throw Error(`AI 实验生成失败（HTTP ${status}）：登录验证或服务请求失败，请重新登录后重试`)
    if (cause instanceof TypeError)
      throw Error('无法连接 AI 实验服务，请检查网络、后端地址和代理配置后重试')
    throw cause
  } finally {
    clearTimeout(timer)
    signal.removeEventListener('abort', abort)
    await reader?.cancel().catch(() => {})
    reader?.releaseLock()
    connection.abort()
  }
}
export async function repairSimulation(
  request: {
    experimentName?: string
    simulationGoal?: string
    brokenHtml: string
    runtimeError: string
  },
  signal?: AbortSignal,
) {
  const { data } = await http.post('/college/practice/repair-simulation', request, {
    timeout: 210000,
    signal,
  })
  return data.data as SimulationResult
}
