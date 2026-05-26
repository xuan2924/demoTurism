<script setup lang="ts">
import AppAvatarBadge from '../common/AppAvatarBadge.vue'
import type { NavigationScene } from './navigation.types'

withDefaults(
  defineProps<{
    active: NavigationScene
    outdoorLabel?: string
    indoorLabel?: string
    profileText?: string
  }>(),
  {
    outdoorLabel: '室外',
    indoorLabel: '室内',
    profileText: '旅',
  },
)

const emit = defineEmits<{
  (event: 'change-scene', scene: NavigationScene): void
  (event: 'profile-click'): void
}>()
</script>

<template>
  <view class="nav-overlay">
    <view class="scene-switch">
      <view
        class="scene-item"
        :class="{ active: active === 'outdoor' }"
        @click="emit('change-scene', 'outdoor')"
      >
        <text class="scene-text" :class="{ 'scene-text-active': active === 'outdoor' }">
          {{ outdoorLabel }}
        </text>
      </view>
      <view
        class="scene-item"
        :class="{ active: active === 'indoor' }"
        @click="emit('change-scene', 'indoor')"
      >
        <text class="scene-text" :class="{ 'scene-text-active': active === 'indoor' }">
          {{ indoorLabel }}
        </text>
      </view>
    </view>

    <view class="profile-trigger" @click="emit('profile-click')">
      <AppAvatarBadge :text="profileText" :size="78" :font-size="34" :core-inset="6" />
    </view>
  </view>
</template>

<style scoped>
.nav-overlay {
  position: absolute;
  top: calc(var(--status-bar-height) + 70rpx);
  left: 32rpx;
  right: 32rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
  z-index: 3;
}

.scene-switch {
  width: 242rpx;
  height: 64rpx;
  padding: 6rpx;
  display: flex;
  align-items: center;
  gap: 6rpx;
  border-radius: 999rpx;
  background: var(--app-surface-overlay);
  border: 1rpx solid var(--app-border);
  backdrop-filter: blur(22rpx);
  box-shadow: 0 18rpx 32rpx var(--app-shadow-color);
  box-sizing: border-box;
}

.scene-item {
  flex: 1;
  height: 52rpx;
  border-radius: 999rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.scene-item.active {
  background: var(--app-primary-soft);
  box-shadow: inset 0 0 0 1rpx rgba(120, 174, 232, 0.18);
}

.scene-text {
  font-size: 26rpx;
  line-height: 1;
  color: var(--app-text-muted);
  font-weight: 600;
}

.scene-text-active {
  color: var(--app-primary);
}

.profile-trigger {
  display: flex;
  align-items: center;
  justify-content: center;
}
</style>
