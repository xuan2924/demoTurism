<script setup lang="ts">
import { computed } from 'vue'

import type { AssistantChatMessage, AssistantQuickPrompt } from '../../composables/useAssistantChat'

interface Props {
  messages: AssistantChatMessage[]
  quickPrompts: AssistantQuickPrompt[]
  assistantTyping?: boolean
  scrollTargetId?: string
  userLabel?: string
}

const props = withDefaults(defineProps<Props>(), {
  assistantTyping: false,
  scrollTargetId: '',
  userLabel: '你',
})

const emit = defineEmits<{
  (e: 'draft-click', draft: NonNullable<AssistantChatMessage['draft']>): void
  (e: 'prompt-click', prompt: string): void
}>()

const userInitial = computed(() => props.userLabel.trim().slice(0, 1).toUpperCase() || '你')
const showEmptyState = computed(() => props.messages.length === 0 && !props.assistantTyping)
const showQuickPrompts = computed(() => showEmptyState.value)

function handleDraftClick(draft: NonNullable<AssistantChatMessage['draft']>) {
  emit('draft-click', draft)
}

function handlePromptClick(prompt: AssistantQuickPrompt) {
  emit('prompt-click', prompt.prompt)
}
</script>

<template>
  <scroll-view
    scroll-y
    show-scrollbar="false"
    class="feed-scroll"
    :scroll-into-view="scrollTargetId"
  >
    <view class="feed-content">
      <view v-if="showEmptyState" id="assistant-chat-top" class="intro-card">
        <view class="intro-badge">
          <text class="intro-badge-text">TRAVEL CONCIERGE</text>
        </view>
        <text class="intro-title">先说想怎么安排，我来帮你把行程收拢</text>
      </view>

      <view v-if="showQuickPrompts" class="prompt-grid">
        <view
          v-for="prompt in quickPrompts"
          :key="prompt.id"
          class="prompt-card"
          :class="`prompt-card-${prompt.accent}`"
          @click="handlePromptClick(prompt)"
        >
          <text class="prompt-label">{{ prompt.label }}</text>
          <text class="prompt-text">{{ prompt.prompt }}</text>
        </view>
      </view>

      <view
        v-for="message in messages"
        :id="message.id"
        :key="message.id"
        class="message-row"
        :class="message.role === 'user' ? 'message-row-user' : 'message-row-assistant'"
      >
        <view v-if="message.role === 'assistant'" class="message-avatar">
          <text class="message-avatar-text">AI</text>
        </view>

        <view
          class="message-body"
          :class="message.role === 'user' ? 'message-body-user' : 'message-body-assistant'"
        >
          <view class="message-bubble" :class="message.role === 'user' ? 'message-bubble-user' : 'message-bubble-assistant'">
            <text class="message-text">{{ message.text }}</text>
            <text class="message-meta">{{ message.timestamp }}</text>
          </view>

          <view
            v-if="message.role === 'assistant' && message.draft"
            class="draft-card"
            @click="handleDraftClick(message.draft!)"
          >
            <view class="draft-card-header">
              <text class="draft-card-badge">AI 行程方案</text>
              <text class="draft-card-arrow">›</text>
            </view>
            <text class="draft-card-title">{{ message.draft.title }}</text>
            <view class="draft-card-segments">
              <view
                v-for="seg in message.draft.segments"
                :key="seg.spotId"
                class="draft-card-seg"
              >
                <text class="draft-card-seg-name">{{ seg.displayOrder }}. {{ seg.spotName }}</text>
                <text class="draft-card-seg-stops">{{ seg.stops.length }} 个小景点</text>
              </view>
            </view>
            <text class="draft-card-cta">点击进入创建页 →</text>
          </view>
        </view>

        <view v-if="message.role === 'user'" class="message-avatar message-avatar-user">
          <text class="message-avatar-text">{{ userInitial }}</text>
        </view>
      </view>

      <view
        v-if="assistantTyping"
        id="assistant-typing-anchor"
        class="message-row message-row-assistant"
      >
        <view class="message-avatar">
          <text class="message-avatar-text">AI</text>
        </view>
        <view class="typing-bubble">
          <view class="typing-dot"></view>
          <view class="typing-dot"></view>
          <view class="typing-dot"></view>
        </view>
      </view>
    </view>
  </scroll-view>
</template>

<style scoped>
.feed-scroll {
  flex: 1;
  min-height: 0;
}

.feed-content {
  padding: 10rpx 0 20rpx;
  display: flex;
  flex-direction: column;
  gap: 20rpx;
}

.intro-card {
  position: relative;
  overflow: hidden;
  padding: 24rpx 24rpx 26rpx;
  border-radius: 28rpx;
  background:
    linear-gradient(135deg, rgba(255, 255, 255, 0.38) 0%, rgba(255, 255, 255, 0.12) 42%, rgba(255, 255, 255, 0.04) 100%),
    linear-gradient(180deg, rgba(237, 245, 255, 0.94) 0%, rgba(229, 240, 250, 0.9) 100%);
  border: 1rpx solid rgba(255, 255, 255, 0.72);
  box-shadow: 0 16rpx 34rpx rgba(53, 90, 128, 0.08);
}

.intro-badge {
  min-height: 44rpx;
  padding: 0 18rpx;
  border-radius: 999rpx;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 255, 255, 0.48);
  box-shadow: inset 0 0 0 1rpx rgba(255, 255, 255, 0.7);
}

.intro-badge-text {
  font-size: 18rpx;
  letter-spacing: 3rpx;
  color: #6d86a2;
}

.intro-title {
  display: block;
  margin-top: 18rpx;
  font-family: "STZhongsong", "Songti SC", serif;
  font-size: 38rpx;
  line-height: 1.24;
  color: #21364d;
}

.prompt-grid {
  display: grid;
  grid-template-columns: repeat(1, minmax(0, 1fr));
  gap: 14rpx;
}

.prompt-card {
  padding: 20rpx 22rpx;
  border-radius: 24rpx;
  border: 1rpx solid rgba(255, 255, 255, 0.74);
  box-shadow: 0 12rpx 28rpx rgba(53, 90, 128, 0.06);
  transition: transform 0.18s ease, box-shadow 0.18s ease;
}

.prompt-card:active {
  transform: scale(0.985);
  box-shadow: 0 8rpx 18rpx rgba(53, 90, 128, 0.08);
}

.prompt-card-ocean {
  background: linear-gradient(135deg, rgba(120, 185, 255, 0.18), rgba(255, 255, 255, 0.88));
}

.prompt-card-gold {
  background: linear-gradient(135deg, rgba(255, 214, 154, 0.24), rgba(255, 255, 255, 0.9));
}

.prompt-card-forest {
  background: linear-gradient(135deg, rgba(151, 218, 195, 0.2), rgba(255, 255, 255, 0.88));
}

.prompt-label,
.prompt-text,
.message-text,
.message-meta {
  display: block;
}

.prompt-label {
  font-size: 19rpx;
  letter-spacing: 2rpx;
  color: #7a8ea6;
}

.prompt-text {
  margin-top: 10rpx;
  font-size: 25rpx;
  line-height: 1.45;
  color: #24394f;
}

.message-row {
  display: flex;
  align-items: flex-start;
  gap: 14rpx;
}

.message-row-user {
  justify-content: flex-end;
}

.message-row-assistant {
  justify-content: flex-start;
}

.message-avatar {
  width: 56rpx;
  height: 56rpx;
  border-radius: 20rpx;
  background: linear-gradient(145deg, rgba(255, 255, 255, 0.7), rgba(171, 211, 245, 0.32));
  box-shadow: inset 0 0 0 1rpx rgba(255, 255, 255, 0.78);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.message-avatar-user {
  background: linear-gradient(145deg, rgba(84, 137, 197, 0.96), rgba(61, 110, 160, 0.94));
}

.message-avatar-text {
  font-size: 20rpx;
  color: #ffffff;
  font-weight: 700;
}

.message-body {
  display: flex;
  flex-direction: column;
  gap: 12rpx;
  min-width: 0;
  max-width: 500rpx;
}

.message-body-user {
  align-items: flex-end;
}

.message-body-assistant {
  align-items: flex-start;
}

.message-bubble {
  max-width: 100%;
  padding: 18rpx 20rpx 16rpx;
  border-radius: 24rpx;
  box-sizing: border-box;
}

.message-bubble-assistant {
  background: rgba(255, 255, 255, 0.86);
  border: 1rpx solid rgba(255, 255, 255, 0.84);
  box-shadow: 0 12rpx 30rpx rgba(53, 90, 128, 0.06);
}

.message-bubble-user {
  background: linear-gradient(135deg, #4b86c2 0%, #2f679d 100%);
  box-shadow: 0 14rpx 32rpx rgba(53, 90, 128, 0.14);
}

.message-text {
  font-size: 24rpx;
  line-height: 1.6;
  white-space: pre-wrap;
  color: #23384f;
}

.message-bubble-user .message-text,
.message-bubble-user .message-meta {
  color: #ffffff;
}

.message-meta {
  margin-top: 12rpx;
  font-size: 18rpx;
  opacity: 0.7;
}

/* ── Draft card ── */

.draft-card {
  width: 100%;
  padding: 24rpx;
  border-radius: 24rpx;
  background: linear-gradient(135deg, rgba(75, 134, 194, 0.12), rgba(255, 255, 255, 0.92));
  border: 1rpx solid rgba(75, 134, 194, 0.28);
  box-shadow: 0 12rpx 30rpx rgba(53, 90, 128, 0.1);
  box-sizing: border-box;
}

.draft-card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 14rpx;
}

.draft-card-badge {
  font-size: 19rpx;
  letter-spacing: 2rpx;
  color: #3d7fc0;
  font-weight: 600;
}

.draft-card-arrow {
  font-size: 28rpx;
  color: #3d7fc0;
}

.draft-card-title {
  display: block;
  font-family: "STZhongsong", "Songti SC", serif;
  font-size: 30rpx;
  line-height: 1.3;
  color: #21364d;
  margin-bottom: 16rpx;
}

.draft-card-segments {
  display: flex;
  flex-direction: column;
  gap: 8rpx;
  margin-bottom: 16rpx;
}

.draft-card-seg {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10rpx 14rpx;
  border-radius: 14rpx;
  background: rgba(255, 255, 255, 0.6);
}

.draft-card-seg-name {
  font-size: 23rpx;
  color: #24394f;
}

.draft-card-seg-stops {
  font-size: 20rpx;
  color: #7a8ea6;
}

.draft-card-cta {
  display: block;
  text-align: center;
  font-size: 22rpx;
  color: #3d7fc0;
  font-weight: 600;
}

/* ── Typing animation ── */

.typing-bubble {
  min-width: 124rpx;
  min-height: 56rpx;
  padding: 0 20rpx;
  border-radius: 22rpx;
  background: rgba(255, 255, 255, 0.84);
  border: 1rpx solid rgba(255, 255, 255, 0.84);
  display: flex;
  align-items: center;
  gap: 10rpx;
  box-shadow: 0 12rpx 30rpx rgba(53, 90, 128, 0.06);
}

.typing-dot {
  width: 12rpx;
  height: 12rpx;
  border-radius: 999rpx;
  background: #79a8d6;
  animation: typingPulse 1.2s ease-in-out infinite;
}

.typing-dot:nth-child(2) {
  animation-delay: 0.15s;
}

.typing-dot:nth-child(3) {
  animation-delay: 0.3s;
}

@keyframes typingPulse {
  0%,
  80%,
  100% {
    opacity: 0.35;
    transform: translateY(0);
  }

  40% {
    opacity: 1;
    transform: translateY(-4rpx);
  }
}
</style>
