<script setup lang="ts">
interface Props {
  outro: string
}

interface Emits {
  'update:outro': [value: string]
}

defineProps<Props>()
const emit = defineEmits<Emits>()
</script>

<template>
  <view class="outro-block">
    <view class="outro-head">
      <text class="outro-badge">结语</text>
      <text class="outro-tip">收住整篇路线的情绪和最后印象</text>
    </view>
    <textarea
      class="outro-textarea"
      :value="outro"
      maxlength="300"
      auto-height
      placeholder="等前面的景点段落都写完，再用几句话把这一程收尾。"
      placeholder-class="outro-placeholder"
      @input="emit('update:outro', $event.detail.value)"
    />
  </view>
</template>

<style scoped>
.outro-block {
  margin-top: 24rpx;
  padding: 24rpx;
  border-radius: 28rpx;
  background: var(--app-surface-panel);
}

.outro-head {
  display: flex;
  flex-direction: column;
  gap: 10rpx;
}

.outro-badge {
  align-self: flex-start;
  padding: 6rpx 16rpx;
  border-radius: 999rpx;
  background: var(--app-primary-soft);
  font-size: 22rpx;
  color: var(--app-primary);
}

.outro-tip {
  font-size: 22rpx;
  line-height: 1.45;
  color: var(--app-text-soft);
}

.outro-textarea {
  width: 100%;
  min-height: 168rpx;
  margin-top: 18rpx;
  font-size: 28rpx;
  line-height: 1.8;
  color: var(--app-text);
}

.outro-placeholder {
  color: var(--app-text-soft);
}
</style>
