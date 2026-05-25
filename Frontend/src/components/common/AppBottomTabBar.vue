<script setup lang="ts">
export interface AppBottomTabBarItem {
  key: string
  label: string
  icon: string
  activeIcon?: string
}

const props = withDefaults(defineProps<{
  items: AppBottomTabBarItem[]
  activeKey: string
  embedded?: boolean
}>(), {
  embedded: false,
})

const emit = defineEmits<{
  (event: 'select', key: string): void
}>()

function handleSelect(key: string) {
  emit('select', key)
}
</script>

<template>
  <view class="tabbar" :class="{ 'tabbar-embedded': embedded }">
    <view class="tabbar-bg"></view>
    <view
      v-for="item in items"
      :key="item.key"
      class="tab-item"
      :class="{ active: item.key === activeKey }"
      @click="handleSelect(item.key)"
    >
      <view class="tab-item-pill"></view>
      <image
        class="tab-icon"
        :src="item.key === activeKey ? (item.activeIcon || item.icon) : item.icon"
        mode="aspectFit"
      />
      <text class="tab-text" :class="{ active: item.key === activeKey }">
        {{ item.label }}
      </text>
    </view>
  </view>
</template>

<style scoped>
.tabbar {
  position: fixed;
  left: 26rpx;
  right: 26rpx;
  bottom: calc(22rpx + env(safe-area-inset-bottom));
  z-index: 100;
  height: 118rpx;
  padding: 8rpx;
  box-sizing: border-box;
  display: flex;
  align-items: center;
  gap: 8rpx;
}

.tabbar-embedded {
  position: relative;
  left: auto;
  right: auto;
  bottom: auto;
  width: 100%;
}

.tabbar-bg {
  position: absolute;
  inset: 0;
  border-radius: 999rpx;
  background:
    linear-gradient(180deg, rgba(255, 255, 255, 0.88), rgba(247, 250, 255, 0.84));
  border: 1rpx solid rgba(255, 255, 255, 0.72);
  box-shadow:
    0 18rpx 34rpx rgba(64, 112, 173, 0.14),
    inset 0 1rpx 0 rgba(255, 255, 255, 0.9),
    inset 0 -1rpx 0 rgba(208, 220, 236, 0.4);
  backdrop-filter: blur(24px);
}

.tab-item {
  position: relative;
  z-index: 1;
  flex: 1;
  height: 100%;
  border-radius: 999rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 6rpx;
  overflow: hidden;
}

.tab-item-pill {
  position: absolute;
  left: 0;
  right: 0;
  top: 0;
  bottom: 0;
  margin: 4rpx;
  border-radius: 999rpx;
  background: transparent;
  transition: background 160ms ease, box-shadow 160ms ease, transform 160ms ease;
}

.tab-item.active .tab-item-pill {
  background:
    linear-gradient(180deg, rgba(241, 247, 255, 0.98), rgba(229, 239, 255, 0.98));
  box-shadow:
    inset 0 1rpx 0 rgba(255, 255, 255, 0.95),
    0 8rpx 16rpx rgba(58, 110, 180, 0.12);
}

.tab-icon {
  position: relative;
  z-index: 1;
  width: 42rpx;
  height: 42rpx;
}

.tab-text {
  position: relative;
  z-index: 1;
  font-size: 20rpx;
  line-height: 1;
  font-weight: 600;
  color: #7e8da3;
  white-space: nowrap;
}

.tab-text.active {
  color: #2677f2;
}
</style>
