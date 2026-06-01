import { computed, ref, shallowRef } from 'vue'
import { requestAgentPlan, type AgentDraft, type AgentPlanResult } from '../utils/agent-api'

export interface AssistantQuickPrompt {
  id: string
  label: string
  prompt: string
  accent: 'ocean' | 'gold' | 'forest'
}

export interface AssistantChatMessage {
  id: string
  role: 'assistant' | 'user'
  text: string
  timestamp: string
  draft?: AgentDraft | null
}

const QUICK_PROMPTS: AssistantQuickPrompt[] = [
  {
    id: 'beijing-halfday',
    label: '北京半天',
    prompt: '我在北京，有半天时间，帮我做一份经典行程',
    accent: 'ocean',
  },
  {
    id: 'shanghai-oneday',
    label: '上海一天',
    prompt: '我在上海，有一天时间，从市中心出发，帮我安排一个顺路的行程',
    accent: 'gold',
  },
  {
    id: 'hangzhou-night',
    label: '杭州今晚',
    prompt: '我在杭州，今晚有 3 小时，想轻松逛一逛，帮我出个行程安排',
    accent: 'forest',
  },
]

function formatMessageTime(date: Date): string {
  const hours = `${date.getHours()}`.padStart(2, '0')
  const minutes = `${date.getMinutes()}`.padStart(2, '0')
  return `${hours}:${minutes}`
}

export function useAssistantChat() {
  let messageSequence = 0

  const nextMessageId = () => {
    messageSequence += 1
    return `assistant-chat-message-${messageSequence}`
  }

  const messages = ref<AssistantChatMessage[]>([])
  const draftText = shallowRef('')
  const assistantTyping = shallowRef(false)
  const quickPrompts = QUICK_PROMPTS

  const canSubmit = computed(() => Boolean(draftText.value.trim()) && !assistantTyping.value)

  function appendMessage(role: AssistantChatMessage['role'], text: string, draft?: AgentDraft | null) {
    messages.value = [
      ...messages.value,
      {
        id: nextMessageId(),
        role,
        text,
        timestamp: formatMessageTime(new Date()),
        draft: draft ?? undefined,
      },
    ]
  }

  async function processUserMessage(prompt: string) {
    assistantTyping.value = true
    try {
      const result: AgentPlanResult = await requestAgentPlan(prompt)
      appendMessage('assistant', result.message, result.draft)
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : '请求失败，请稍后再试'
      appendMessage('assistant', `抱歉，${errorMessage}`)
    } finally {
      assistantTyping.value = false
    }
  }

  function sendPrompt(prompt: string) {
    const normalized = prompt.trim()
    if (!normalized || assistantTyping.value) {
      return
    }
    appendMessage('user', normalized)
    void processUserMessage(normalized)
  }

  function submitDraft() {
    const normalized = draftText.value.trim()
    if (!normalized || assistantTyping.value) {
      return
    }
    draftText.value = ''
    appendMessage('user', normalized)
    void processUserMessage(normalized)
  }

  function updateDraft(value: string) {
    draftText.value = value
  }

  function resetConversation() {
    assistantTyping.value = false
    draftText.value = ''
    messages.value = []
  }

  function cleanup() {
    // no-op: no timers to clear
  }

  return {
    messages,
    draftText,
    assistantTyping,
    quickPrompts,
    canSubmit,
    sendPrompt,
    submitDraft,
    updateDraft,
    resetConversation,
    cleanup,
  }
}
