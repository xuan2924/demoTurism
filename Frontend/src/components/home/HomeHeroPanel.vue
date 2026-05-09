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
  padding: 20rpx 22rpx 22rpx;
  border-radius: 30rpx;
  background: linear-gradient(180deg, #eef6ff 0%, #e8f2ff 100%);
  box-shadow: 0 12rpx 28rpx rgba(87, 126, 182, 0.12);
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
  background: rgba(255, 255, 255, 0.92);
  box-shadow: inset 0 0 0 1rpx rgba(204, 218, 238, 0.9);
  box-sizing: border-box;
}

.hero-brand-chip-text {
  display: block;
  font-size: 21rpx;
  letter-spacing: 0;
  color: #6d84a9;
  font-weight: 700;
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
  background: rgba(255, 255, 255, 0.92);
  box-shadow: inset 0 0 0 1rpx rgba(204, 218, 238, 0.9);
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
  border: 3rpx solid #6d84a9;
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
  background: #6d84a9;
  transform: rotate(-45deg);
}

.hero-avatar {
  width: 62rpx;
  height: 62rpx;
  border-radius: 999rpx;
  background: linear-gradient(135deg, #5f93dc 0%, #2f68bb 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.hero-avatar-text {
  font-size: 32rpx;
  color: #f6fbff;
  font-weight: 700;
}

.hero-copy {
  margin-top: 14rpx;
  display: flex;
  flex-direction: column;
}

.hero-greeting {
  font-size: 28rpx;
  line-height: 1.35;
  color: #3f5f91;
}

.hero-title {
  margin-top: 8rpx;
  display: block;
  font-size: 48rpx;
  line-height: 1.12;
  letter-spacing: 0;
  color: #20385c;
  font-weight: 800;
  white-space: normal;
}

.hero-subtitle {
  margin-top: 8rpx;
  font-size: 26rpx;
  line-height: 1.45;
  color: #7286a8;
}
</style>
