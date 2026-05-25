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
  background: rgba(248, 251, 253, 0.78);
  border: 1rpx solid rgba(255, 255, 255, 0.8);
  backdrop-filter: blur(22rpx);
  box-shadow: 0 20rpx 36rpx rgba(31, 55, 44, 0.12);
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
  background: linear-gradient(135deg, rgba(230, 242, 255, 0.98), rgba(237, 245, 255, 0.98));
  box-shadow: inset 0 0 0 1rpx rgba(92, 145, 224, 0.14);
}

.scene-text {
  font-size: 26rpx;
  line-height: 1;
  color: #6f7d74;
  font-weight: 600;
}

.scene-text-active {
  color: #2f6fed;
}

.profile-trigger {
  display: flex;
  align-items: center;
  justify-content: center;
}
</style>
