<script setup lang="ts">
import { computed, nextTick, shallowRef, watch } from 'vue'
import { onShow, onUnload } from '@dcloudio/uni-app'

import AssistantChatComposer from '../../components/assistant/AssistantChatComposer.vue'
import AssistantChatFeed from '../../components/assistant/AssistantChatFeed.vue'
import { useAssistantChat } from '../../composables/useAssistantChat'
import { useAssistantVoiceInput } from '../../composables/useAssistantVoiceInput'
import type { AgentDraft } from '../../utils/agent-api'
import { getCurrentUserFromStorage, type AuthUserInfo } from '../../utils/auth-api'

const chat = useAssistantChat()
const voiceInput = useAssistantVoiceInput({
  onRecognized: (text) => {
    chat.updateDraft(text)
  },
})
const currentUser = shallowRef<AuthUserInfo | null>(getCurrentUserFromStorage())

const displayName = computed(() => currentUser.value?.nickname?.trim() || '你')
const composerDisabled = computed(
  () => chat.assistantTyping.value || voiceInput.isRecording.value || voiceInput.isTranscribing.value,
)
const voiceDisabled = computed(
  () => chat.assistantTyping.value || voiceInput.isTranscribing.value,
)
const scrollTargetId = shallowRef('')
let clearScrollTargetTimer: ReturnType<typeof setTimeout> | null = null

function refreshUserState() {
  currentUser.value = getCurrentUserFromStorage()
}

function navigateBack() {
  if (getCurrentPages().length > 1) {
    uni.navigateBack()
    return
  }

  uni.switchTab({ url: '/pages/index/index' })
}

function handleSubmit() {
  chat.submitDraft()
}

async function handleVoiceClick() {
  await voiceInput.handleVoiceClick()
}

function handlePromptClick(prompt: string) {
  chat.sendPrompt(prompt)
}

function handleDraftClick(draft: AgentDraft) {
  uni.setStorageSync('aiTripDraft', JSON.stringify(draft))
  uni.navigateTo({ url: '/pages/trip/create' })
}

function handleResetConversation() {
  voiceInput.cleanup()
  chat.resetConversation()
}

watch(
  [() => chat.messages.value.length, () => chat.assistantTyping.value],
  async ([messageCount, isTyping]) => {
    const targetId = isTyping
      ? 'assistant-typing-anchor'
      : chat.messages.value[messageCount - 1]?.id || ''

    if (!targetId) {
      scrollTargetId.value = ''
      return
    }

    if (clearScrollTargetTimer) {
      clearTimeout(clearScrollTargetTimer)
      clearScrollTargetTimer = null
    }

    scrollTargetId.value = targetId
    await nextTick()
    clearScrollTargetTimer = setTimeout(() => {
      if (scrollTargetId.value === targetId) {
        scrollTargetId.value = ''
      }
      clearScrollTargetTimer = null
    }, 80)
  },
  { flush: 'post' },
)

onShow(() => {
  refreshUserState()
})

onUnload(() => {
  if (clearScrollTargetTimer) {
    clearTimeout(clearScrollTargetTimer)
    clearScrollTargetTimer = null
  }
  voiceInput.cleanup()
  chat.cleanup()
})
</script>

<template>
  <view class="page">
    <view class="page-orb page-orb-left"></view>
    <view class="page-orb page-orb-right"></view>
    <view class="page-grid"></view>

    <view class="page-shell">
      <view class="topbar">
        <view class="topbar-action" @click="navigateBack">
          <view class="topbar-back-arrow"></view>
        </view>

        <view class="topbar-copy">
          <text class="topbar-eyebrow">AI TRIP DESK</text>
          <text class="topbar-title">行程规划对话页</text>
        </view>

        <view class="topbar-action topbar-reset" @click="handleResetConversation">
          <text class="topbar-reset-text">重开</text>
        </view>
      </view>

      <view class="hero-note">
        <text class="hero-note-title">像和一个懂行程安排的人对话一样说需求</text>
        <text class="hero-note-subtitle">
          先说城市、时长和出发点，再补充想快一点还是松一点，不用先指定景点。
        </text>
      </view>

      <view class="chat-panel">
        <view class="chat-panel-glow"></view>
        <AssistantChatFeed
          :messages="chat.messages.value"
          :quick-prompts="chat.quickPrompts"
          :assistant-typing="chat.assistantTyping.value"
          :scroll-target-id="scrollTargetId"
          :user-label="displayName"
          @draft-click="handleDraftClick"
          @prompt-click="handlePromptClick"
        />
      </view>

      <AssistantChatComposer
        :model-value="chat.draftText.value"
        :disabled="composerDisabled"
        :voice-disabled="voiceDisabled"
        :voice-recording="voiceInput.isRecording.value"
        :voice-transcribing="voiceInput.isTranscribing.value"
        :voice-remaining-seconds="voiceInput.remainingSeconds.value"
        @update:model-value="chat.updateDraft"
        @submit="handleSubmit"
        @voice-click="handleVoiceClick"
      />
    </view>
  </view>
</template>

<style scoped>
.page {
  position: relative;
  min-height: 100vh;
  background:
    radial-gradient(circle at top left, rgba(168, 214, 255, 0.34), transparent 30%),
    radial-gradient(circle at bottom right, rgba(171, 205, 255, 0.24), transparent 28%),
    linear-gradient(180deg, #edf4f8 0%, #e7edf1 40%, #e4edf4 100%);
  overflow: hidden;
}

.page-orb,
.page-grid {
  position: absolute;
  pointer-events: none;
}

.page-orb {
  border-radius: 999rpx;
  filter: blur(14rpx);
}

.page-orb-left {
  left: -120rpx;
  top: 160rpx;
  width: 360rpx;
  height: 360rpx;
  background: radial-gradient(circle, rgba(255, 255, 255, 0.64) 0%, rgba(255, 255, 255, 0) 72%);
}

.page-orb-right {
  right: -140rpx;
  bottom: 180rpx;
  width: 360rpx;
  height: 360rpx;
  background: radial-gradient(circle, rgba(127, 186, 245, 0.26) 0%, rgba(127, 186, 245, 0) 72%);
}

.page-grid {
  inset: 0;
  opacity: 0.24;
  background-image:
    linear-gradient(rgba(109, 145, 183, 0.08) 1rpx, transparent 1rpx),
    linear-gradient(90deg, rgba(109, 145, 183, 0.08) 1rpx, transparent 1rpx);
  background-size: 40rpx 40rpx;
  mask-image: linear-gradient(180deg, rgba(0, 0, 0, 0.2) 0%, transparent 72%);
}

.page-shell {
  position: relative;
  z-index: 1;
  min-height: 100vh;
  padding:
    calc(var(--status-bar-height) + 18rpx)
    22rpx
    calc(24rpx + env(safe-area-inset-bottom));
  box-sizing: border-box;
  display: grid;
  grid-template-rows: auto auto minmax(0, 1fr) auto;
  gap: 18rpx;
}

.topbar {
  display: grid;
  grid-template-columns: 96rpx minmax(0, 1fr) 120rpx;
  align-items: center;
  gap: 14rpx;
}

.topbar-action {
  width: 96rpx;
  height: 64rpx;
  border-radius: 22rpx;
  background: rgba(255, 255, 255, 0.56);
  border: 1rpx solid rgba(255, 255, 255, 0.74);
  box-shadow: 0 12rpx 28rpx rgba(54, 87, 120, 0.08);
  display: flex;
  align-items: center;
  justify-content: center;
}

.topbar-copy {
  min-width: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6rpx;
}

.topbar-eyebrow {
  font-size: 18rpx;
  letter-spacing: 4rpx;
  color: #7a8ea6;
}

.topbar-title {
  font-family: "STZhongsong", "Songti SC", serif;
  font-size: 34rpx;
  line-height: 1.12;
  color: #22384d;
}

.topbar-back-arrow {
  width: 18rpx;
  height: 18rpx;
  border-left: 4rpx solid #22384d;
  border-bottom: 4rpx solid #22384d;
  transform: rotate(45deg);
}

.topbar-reset-text {
  font-size: 24rpx;
  color: #3d7fc0;
  font-weight: 600;
}

.hero-note {
  padding: 0 8rpx;
}

.hero-note-title,
.hero-note-subtitle {
  display: block;
}

.hero-note-title {
  font-family: "STZhongsong", "Songti SC", serif;
  font-size: 42rpx;
  line-height: 1.24;
  color: #21364d;
}

.hero-note-subtitle {
  margin-top: 12rpx;
  font-size: 23rpx;
  line-height: 1.65;
  color: #6d8197;
}

.chat-panel {
  position: relative;
  min-height: 0;
  padding: 16rpx;
  border-radius: 34rpx;
  background:
    linear-gradient(135deg, rgba(255, 255, 255, 0.3) 0%, rgba(255, 255, 255, 0.14) 44%, rgba(255, 255, 255, 0.06) 100%),
    rgba(245, 249, 253, 0.88);
  border: 1rpx solid rgba(255, 255, 255, 0.84);
  box-shadow:
    0 20rpx 48rpx rgba(54, 87, 120, 0.12),
    inset 0 1rpx 0 rgba(255, 255, 255, 0.78);
  overflow: hidden;
}

.chat-panel-glow {
  position: absolute;
  right: -60rpx;
  top: -80rpx;
  width: 240rpx;
  height: 240rpx;
  border-radius: 999rpx;
  background: radial-gradient(circle, rgba(182, 226, 255, 0.4) 0%, rgba(182, 226, 255, 0) 72%);
  filter: blur(12rpx);
  pointer-events: none;
}
</style>
