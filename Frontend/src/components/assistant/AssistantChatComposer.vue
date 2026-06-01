<script setup lang="ts">
interface Props {
  modelValue: string
  disabled?: boolean
  voiceDisabled?: boolean
  voiceRecording?: boolean
  voiceTranscribing?: boolean
  voiceRemainingSeconds?: number
  placeholder?: string
}

withDefaults(defineProps<Props>(), {
  disabled: false,
  voiceDisabled: false,
  voiceRecording: false,
  voiceTranscribing: false,
  voiceRemainingSeconds: 15,
  placeholder: '例如：我在上海，有半天时间，从市中心出发，想轻松一点',
})

const emit = defineEmits<{
  (event: 'update:modelValue', value: string): void
  (event: 'submit'): void
  (event: 'voice-click'): void
}>()

function handleInput(event: { detail?: { value?: string } }) {
  emit('update:modelValue', event.detail?.value ?? '')
}
</script>

<template>
  <view class="composer-shell">
    <view class="composer">
      <textarea
        :value="modelValue"
        class="composer-input"
        :disabled="disabled"
        :placeholder="placeholder"
        maxlength="240"
        cursor-spacing="24"
        @input="handleInput"
        @confirm="emit('submit')"
      />

      <view class="composer-actions">
        <view
          class="composer-voice"
          :class="{
            'composer-voice-disabled': voiceDisabled,
            'composer-voice-recording': voiceRecording,
            'composer-voice-transcribing': voiceTranscribing,
          }"
          @click="!voiceDisabled && emit('voice-click')"
        >
          <text v-if="voiceTranscribing" class="composer-voice-text">识别中</text>
          <text v-else-if="voiceRecording" class="composer-voice-text">{{ voiceRemainingSeconds }}s</text>
          <image v-else class="composer-voice-icon" src="/static/icons/mic.svg" mode="aspectFit" />
        </view>

        <view
          class="composer-send"
          :class="{ 'composer-send-disabled': disabled || !modelValue.trim() }"
          @click="!disabled && modelValue.trim() && emit('submit')"
        >
          <text class="composer-send-text">发送</text>
        </view>
      </view>
    </view>
  </view>
</template>

<style scoped>
.composer-shell {
  position: relative;
  z-index: 2;
}

.composer {
  padding: 18rpx;
  border-radius: 30rpx;
  background:
    linear-gradient(180deg, rgba(255, 255, 255, 0.98) 0%, rgba(244, 248, 252, 0.98) 100%);
  border: 1rpx solid rgba(219, 230, 241, 0.94);
  box-shadow:
    0 18rpx 42rpx rgba(53, 90, 128, 0.12),
    inset 0 1rpx 0 rgba(255, 255, 255, 0.9);
  display: grid;
  grid-template-columns: minmax(0, 1fr) 118rpx;
  gap: 12rpx;
  align-items: stretch;
}

.composer-input {
  height: 108rpx;
  min-height: 108rpx;
  padding: 24rpx 22rpx;
  border-radius: 22rpx;
  background: #ffffff;
  border: 1rpx solid rgba(179, 197, 216, 0.58);
  box-shadow:
    inset 0 1rpx 0 rgba(255, 255, 255, 0.92),
    0 4rpx 10rpx rgba(96, 129, 164, 0.06);
  box-sizing: border-box;
  font-size: 25rpx;
  line-height: 1.55;
  color: var(--app-text);
}

.composer-actions {
  display: flex;
  flex-direction: column;
  height: 108rpx;
  gap: 10rpx;
}

.composer-send {
  width: 100%;
  flex: 1;
  min-height: 0;
  border-radius: 18rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.composer-voice {
  width: 100%;
  flex: 1;
  min-height: 0;
  border-radius: 18rpx;
  background: linear-gradient(180deg, #ffffff 0%, #eef4fa 100%);
  border: 1rpx solid rgba(182, 199, 217, 0.72);
  box-shadow:
    inset 0 1rpx 0 rgba(255, 255, 255, 0.94),
    0 10rpx 24rpx rgba(96, 129, 164, 0.08);
  display: flex;
  align-items: center;
  justify-content: center;
}

.composer-voice-recording {
  background: linear-gradient(180deg, #ffe8e6 0%, #ffd5d1 100%);
  border-color: rgba(232, 99, 89, 0.52);
}

.composer-voice-transcribing {
  background: linear-gradient(180deg, #eef4fa 0%, #dfeaf6 100%);
}

.composer-send {
  background: linear-gradient(135deg, #4a86c2 0%, #2f679d 100%);
  box-shadow: 0 14rpx 30rpx rgba(52, 92, 136, 0.18);
}

.composer-voice-disabled,
.composer-send-disabled {
  opacity: 0.46;
}

.composer-voice-icon {
  width: 24rpx;
  height: 24rpx;
  filter: none;
}

.composer-voice-text {
  font-size: 20rpx;
  font-weight: 700;
  color: #3d7fc0;
}

.composer-send-text {
  font-size: 22rpx;
  color: #ffffff;
  font-weight: 700;
}
</style>
