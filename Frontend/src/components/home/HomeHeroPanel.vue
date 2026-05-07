<script setup lang="ts">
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
          <text class="hero-avatar-text">{{ avatarText }}</text>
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
  padding: 20rpx 20rpx 18rpx;
  border-radius: 34rpx;
  background: linear-gradient(180deg, #edf5ff 0%, #e7f1ff 100%);
  box-shadow: 0 10rpx 24rpx rgba(115, 146, 190, 0.1);
  border: 1rpx solid rgba(202, 220, 244, 0.9);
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
  gap: 10rpx;
  min-height: 58rpx;
}

.hero-brand {
  display: flex;
  align-items: center;
  min-width: 0;
  min-height: 58rpx;
}

.hero-brand-chip {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 58rpx;
  padding: 0 18rpx;
  border-radius: 999rpx;
  background: rgba(255, 255, 255, 0.92);
  box-shadow: inset 0 0 0 1rpx rgba(204, 218, 238, 0.9);
  box-sizing: border-box;
}

.hero-brand-chip-text {
  display: block;
  font-size: 18rpx;
  letter-spacing: 1rpx;
  color: #6d84a9;
  font-weight: 600;
  line-height: 58rpx;
  transform: translateY(-2rpx);
}

.hero-actions {
  display: flex;
  align-items: center;
  gap: 10rpx;
  min-height: 58rpx;
}

.hero-search {
  width: 58rpx;
  height: 58rpx;
  border-radius: 999rpx;
  background: rgba(255, 255, 255, 0.92);
  box-shadow: inset 0 0 0 1rpx rgba(204, 218, 238, 0.9);
  display: flex;
  align-items: center;
  justify-content: center;
}

.hero-search-icon {
  position: relative;
  width: 24rpx;
  height: 24rpx;
}

.hero-search-circle {
  position: absolute;
  left: 0;
  top: 0;
  width: 16rpx;
  height: 16rpx;
  border: 3rpx solid #6d84a9;
  border-radius: 50%;
  box-sizing: border-box;
}

.hero-search-handle {
  position: absolute;
  right: 1rpx;
  bottom: 1rpx;
  width: 4rpx;
  height: 10rpx;
  border-radius: 999rpx;
  background: #6d84a9;
  transform: rotate(-45deg);
}

.hero-avatar {
  width: 58rpx;
  height: 58rpx;
  border-radius: 999rpx;
  background: linear-gradient(135deg, #5f93dc 0%, #2f68bb 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.hero-avatar-text {
  font-size: 28rpx;
  color: #f6fbff;
  font-weight: 700;
}

.hero-copy {
  margin-top: 16rpx;
  display: flex;
  flex-direction: column;
}

.hero-greeting {
  font-size: 26rpx;
  color: #3f5f91;
}

.hero-title {
  margin-top: 10rpx;
  display: block;
  font-size: 46rpx;
  line-height: 1.06;
  letter-spacing: -1rpx;
  color: #20385c;
  font-weight: 700;
  white-space: nowrap;
}

.hero-subtitle {
  margin-top: 8rpx;
  font-size: 22rpx;
  line-height: 1.45;
  color: #7286a8;
}
</style>
