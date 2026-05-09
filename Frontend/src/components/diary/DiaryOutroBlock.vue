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
  background: rgba(244, 248, 252, 0.86);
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
  background: rgba(213, 227, 241, 0.92);
  font-size: 22rpx;
  color: #6f87a1;
}

.outro-tip {
  font-size: 22rpx;
  line-height: 1.45;
  color: #90a0b4;
}

.outro-textarea {
  width: 100%;
  min-height: 168rpx;
  margin-top: 18rpx;
  font-size: 28rpx;
  line-height: 1.8;
  color: #2f4664;
}

.outro-placeholder {
  color: #8b9caf;
}
</style>
