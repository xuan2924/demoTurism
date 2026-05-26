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
  left: 66rpx;
  right: 66rpx;
  bottom: calc(36rpx + env(safe-area-inset-bottom));
  z-index: 100;
  height: 92rpx;
  padding: 5rpx;
  box-sizing: border-box;
  display: flex;
  align-items: center;
  gap: 6rpx;
}

.tabbar-embedded {
  position: relative;
  left: auto;
  right: auto;
  bottom: auto;
  width: auto;
  margin: 0 38rpx;
}

.tabbar-bg {
  position: absolute;
  inset: 0;
  border-radius: 999rpx;
  background:
    linear-gradient(180deg, rgba(255, 255, 255, 0.12), rgba(244, 248, 255, 0.08)),
    linear-gradient(180deg, var(--app-surface-overlay), var(--app-surface));
  border: 1rpx solid var(--app-border);
  box-shadow:
    0 12rpx 28rpx var(--app-shadow-color),
    inset 0 1rpx 0 rgba(255, 255, 255, 0.14),
    inset 0 -1rpx 0 rgba(208, 220, 236, 0.14);
  backdrop-filter: blur(28px) saturate(1.35);
  -webkit-backdrop-filter: blur(28px) saturate(1.35);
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
  gap: 4rpx;
  overflow: hidden;
}

.tab-item-pill {
  position: absolute;
  left: 0;
  right: 0;
  top: 0;
  bottom: 0;
  margin: 4rpx 3rpx;
  border-radius: 999rpx;
  background: transparent;
  transition: background 160ms ease, box-shadow 160ms ease, transform 160ms ease;
}

.tab-item.active .tab-item-pill {
  background:
    linear-gradient(180deg, var(--app-primary-soft), rgba(228, 238, 255, 0.08));
  box-shadow:
    inset 0 1rpx 0 rgba(255, 255, 255, 0.18),
    0 6rpx 14rpx var(--app-shadow-color);
}

.tab-icon {
  position: relative;
  z-index: 1;
  width: 36rpx;
  height: 36rpx;
}

.tab-text {
  position: relative;
  z-index: 1;
  font-size: 18rpx;
  line-height: 1;
  font-weight: 600;
  color: var(--app-text-soft);
  white-space: nowrap;
}

.tab-text.active {
  color: var(--app-primary);
}
</style>
