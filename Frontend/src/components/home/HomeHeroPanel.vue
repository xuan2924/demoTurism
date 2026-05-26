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
  background: linear-gradient(180deg, var(--app-surface-elevated) 0%, var(--app-surface) 100%);
  box-shadow: 0 12rpx 28rpx var(--app-shadow-color);
  border: 1rpx solid var(--app-border);
}

.hero-topbar,
.hero-copy {
  position: relative;
  z-index: 1;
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
  background: var(--app-surface);
  box-shadow: inset 0 0 0 1rpx var(--app-border);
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
  background: var(--app-surface);
  box-shadow: inset 0 0 0 1rpx var(--app-border);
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
