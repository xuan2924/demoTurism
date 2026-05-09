<script setup lang="ts">
interface OutlineItem {
  localId: string
  displayOrder: number
  spotName: string
}

interface Props {
  items: OutlineItem[]
}

interface Emits {
  select: [reviewLocalId: string]
}

defineProps<Props>()
const emit = defineEmits<Emits>()
</script>

<template>
  <view class="outline-card">
    <view>
      <text class="outline-title">本篇景点</text>
      <text class="outline-subtitle">点开任一站点可跳到对应章节</text>
    </view>

    <view class="outline-grid">
      <view
        v-for="item in items"
        :key="item.localId"
        class="outline-chip"
        @click="emit('select', item.localId)"
      >
        <text class="outline-chip-index">{{ String(item.displayOrder).padStart(2, '0') }}</text>
        <text class="outline-chip-name">{{ item.spotName }}</text>
      </view>
    </view>
  </view>
</template>

<style scoped>
.outline-card {
  margin-top: 24rpx;
  padding: 28rpx;
  border-radius: 30rpx;
  background: rgba(255, 255, 255, 0.78);
  border: 2rpx solid rgba(255, 255, 255, 0.84);
  box-shadow: 0 18rpx 40rpx rgba(76, 101, 134, 0.1);
}

.outline-title {
  display: block;
  font-family: "STZhongsong", "Songti SC", serif;
  font-size: 30rpx;
  color: #213856;
}

.outline-subtitle {
  display: block;
  margin-top: 10rpx;
  font-size: 22rpx;
  line-height: 1.45;
  color: #7d90a7;
}

.outline-grid {
  margin-top: 22rpx;
  display: flex;
  flex-wrap: wrap;
  gap: 12rpx;
}

.outline-chip {
  min-width: 0;
  max-width: 100%;
  padding: 14rpx 18rpx;
  border-radius: 999rpx;
  display: flex;
  align-items: center;
  gap: 10rpx;
  background: rgba(237, 244, 250, 0.94);
}

.outline-chip-index {
  font-size: 20rpx;
  color: #6d84a0;
}

.outline-chip-name {
  font-size: 24rpx;
  line-height: 1.2;
  color: #36587e;
}
</style>
