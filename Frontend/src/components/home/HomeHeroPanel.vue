<script setup lang="ts">
import AppAvatarBadge from '../common/AppAvatarBadge.vue'

defineProps<{
  greeting: string
  title: string
  subtitle?: string
  avatarText: string
}>()

const emit = defineEmits<{
  (event: 'avatar-click'): void
  (event: 'search-click'): void
}>()
</script>

<template>
  <view class="hero">
    <view class="hero-atmosphere hero-atmosphere-left"></view>
    <view class="hero-atmosphere hero-atmosphere-right"></view>
    <view class="hero-grid"></view>
    <view class="hero-arc hero-arc-large"></view>
    <view class="hero-arc hero-arc-small"></view>

    <view class="hero-topbar">
      <view class="hero-brand">
        <view class="hero-brand-chip">
          <text class="hero-brand-chip-text">TRAVEL DESK</text>
        </view>
      </view>

      <view class="hero-actions">
        <view class="hero-search" @click="emit('search-click')">
          <view class="hero-search-icon">
            <view class="hero-search-circle"></view>
            <view class="hero-search-handle"></view>
          </view>
        </view>

        <view class="hero-avatar" @click="emit('avatar-click')">
          <AppAvatarBadge :text="avatarText" :size="62" :font-size="28" :core-inset="5" :ring-rotation="10" />
        </view>
      </view>
    </view>

    <view class="hero-copy">
      <text class="hero-greeting">{{ greeting }}</text>
      <text class="hero-title">{{ title }}</text>
      <text v-if="subtitle" class="hero-subtitle">{{ subtitle }}</text>
    </view>
  </view>
</template>

<style scoped>
.hero {
  position: relative;
  overflow: hidden;
  padding: 20rpx 22rpx 22rpx;
  border-radius: 30rpx;
  background:
    linear-gradient(135deg, rgba(255, 255, 255, 0.34) 0%, rgba(255, 255, 255, 0.12) 34%, rgba(255, 255, 255, 0.02) 100%),
    radial-gradient(circle at 14% 16%, rgba(255, 255, 255, 0.68) 0%, rgba(255, 255, 255, 0) 30%),
    radial-gradient(circle at 88% 18%, rgba(126, 190, 245, 0.24) 0%, rgba(126, 190, 245, 0) 24%),
    linear-gradient(180deg, var(--app-surface-elevated) 0%, var(--app-surface) 100%);
  box-shadow:
    0 16rpx 36rpx var(--app-shadow-color),
    inset 0 1rpx 0 rgba(255, 255, 255, 0.78),
    inset 0 -1rpx 0 rgba(122, 160, 201, 0.1);
  border: 1rpx solid rgba(255, 255, 255, 0.76);
}

.hero-topbar,
.hero-copy {
  position: relative;
  z-index: 2;
}

.hero-atmosphere,
.hero-grid,
.hero-arc {
  position: absolute;
  pointer-events: none;
}

.hero-atmosphere {
  border-radius: 999rpx;
  filter: blur(10rpx);
  opacity: 0.88;
}

.hero-atmosphere-left {
  left: -90rpx;
  top: -26rpx;
  width: 240rpx;
  height: 240rpx;
  background: radial-gradient(circle, rgba(255, 255, 255, 0.56) 0%, rgba(255, 255, 255, 0) 72%);
}

.hero-atmosphere-right {
  right: -54rpx;
  bottom: -82rpx;
  width: 300rpx;
  height: 300rpx;
  background: radial-gradient(circle, rgba(153, 207, 255, 0.22) 0%, rgba(153, 207, 255, 0) 74%);
}

.hero-grid {
  inset: 0;
  opacity: 0.4;
  background-image:
    linear-gradient(rgba(126, 171, 219, 0.1) 1rpx, transparent 1rpx),
    linear-gradient(90deg, rgba(126, 171, 219, 0.08) 1rpx, transparent 1rpx);
  background-size: 34rpx 34rpx;
  mask-image: linear-gradient(120deg, rgba(0, 0, 0, 0.08) 10%, rgba(0, 0, 0, 0.44) 42%, transparent 84%);
}

.hero-arc {
  border-radius: 999rpx;
  border: 2rpx solid rgba(114, 164, 217, 0.14);
}

.hero-arc-large {
  right: -114rpx;
  top: 14rpx;
  width: 420rpx;
  height: 220rpx;
  border-left-color: transparent;
  border-bottom-color: transparent;
  transform: rotate(8deg);
}

.hero-arc-small {
  left: 188rpx;
  bottom: 18rpx;
  width: 220rpx;
  height: 110rpx;
  border-right-color: transparent;
  border-top-color: transparent;
  opacity: 0.62;
}

.hero-topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14rpx;
  min-height: 62rpx;
}

.hero-brand {
  display: flex;
  align-items: center;
  min-width: 0;
  min-height: 62rpx;
}

.hero-brand-chip {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 58rpx;
  padding: 0 22rpx;
  border-radius: 999rpx;
  background: rgba(255, 255, 255, 0.42);
  box-shadow:
    inset 0 0 0 1rpx rgba(255, 255, 255, 0.62),
    0 10rpx 20rpx rgba(91, 132, 176, 0.08);
  box-sizing: border-box;
}

.hero-brand-chip-text {
  display: block;
  font-size: 21rpx;
  letter-spacing: 0;
  color: var(--home-hero-chip-text);
  font-weight: var(--home-chip-weight);
  line-height: 1;
}

.hero-actions {
  display: flex;
  align-items: center;
  gap: 12rpx;
  min-height: 62rpx;
}

.hero-search {
  width: 62rpx;
  height: 62rpx;
  border-radius: 999rpx;
  background: rgba(255, 255, 255, 0.42);
  box-shadow:
    inset 0 0 0 1rpx rgba(255, 255, 255, 0.62),
    0 10rpx 20rpx rgba(91, 132, 176, 0.08);
  display: flex;
  align-items: center;
  justify-content: center;
}

.hero-search-icon {
  position: relative;
  width: 28rpx;
  height: 28rpx;
}

.hero-search-circle {
  position: absolute;
  left: 0;
  top: 0;
  width: 19rpx;
  height: 19rpx;
  border: 3rpx solid var(--home-hero-search);
  border-radius: 50%;
  box-sizing: border-box;
}

.hero-search-handle {
  position: absolute;
  right: 1rpx;
  bottom: 1rpx;
  width: 5rpx;
  height: 12rpx;
  border-radius: 999rpx;
  background: var(--home-hero-search);
  transform: rotate(-45deg);
}

.hero-avatar {
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.hero-copy {
  margin-top: 14rpx;
  display: flex;
  flex-direction: column;
}

.hero-greeting {
  font-size: 28rpx;
  line-height: 1.35;
  color: var(--home-hero-greeting);
}

.hero-title {
  margin-top: 8rpx;
  display: block;
  font-size: 48rpx;
  line-height: 1.12;
  letter-spacing: 0;
  color: var(--home-hero-title);
  font-weight: var(--home-display-weight);
  white-space: normal;
}

.hero-subtitle {
  margin-top: 8rpx;
  font-size: 26rpx;
  line-height: 1.45;
  color: var(--home-hero-subtitle);
}
</style>
