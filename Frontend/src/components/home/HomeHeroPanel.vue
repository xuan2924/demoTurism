<script setup lang="ts">
defineProps<{
  eyebrow: string
  greeting: string
  title: string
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
        <text class="hero-brand-mark">旅</text>
        <view class="hero-brand-copy">
          <text class="hero-brand-name">旅行首页</text>
          <text class="hero-brand-sub">今日推荐</text>
        </view>
      </view>

      <view class="hero-utilities">
        <view class="hero-search" @click="emit('search-click')">
          <text class="hero-search-text">搜索景点</text>
        </view>
        <view class="hero-avatar" @click="emit('avatar-click')">
          <text class="hero-avatar-text">{{ avatarText }}</text>
        </view>
      </view>
    </view>

    <view class="hero-copy">
      <text v-if="eyebrow" class="hero-eyebrow">{{ eyebrow }}</text>
      <text class="hero-greeting">{{ greeting }}</text>
      <text class="hero-title">{{ title }}</text>
    </view>
  </view>
</template>

<style scoped>
.hero {
  position: relative;
  overflow: hidden;
  padding: 24rpx;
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
  gap: 12rpx;
}

.hero-brand {
  display: flex;
  align-items: center;
  gap: 12rpx;
  min-width: 0;
}

.hero-brand-mark {
  width: 54rpx;
  height: 54rpx;
  border-radius: 18rpx;
  background: #dceaff;
  color: #3c6fbc;
  font-size: 26rpx;
  font-weight: 700;
  line-height: 54rpx;
  text-align: center;
  box-shadow: none;
}

.hero-brand-copy {
  min-width: 0;
  display: flex;
  flex-direction: column;
}

.hero-brand-name {
  font-size: 22rpx;
  letter-spacing: 1rpx;
  color: #355f9f;
  font-weight: 700;
}

.hero-brand-sub {
  margin-top: 6rpx;
  font-size: 20rpx;
  color: #7b90b3;
}

.hero-utilities {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 10rpx;
}

.hero-search {
  min-width: 0;
  flex: 1;
  max-width: 320rpx;
  height: 52rpx;
  padding: 0 18rpx;
  border-radius: 999rpx;
  background: #ffffff;
  box-shadow: inset 0 0 0 1rpx rgba(204, 218, 238, 0.9);
  display: flex;
  align-items: center;
  justify-content: center;
}

.hero-search-text {
  max-width: 220rpx;
  font-size: 22rpx;
  color: #6d84a9;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.hero-avatar {
  width: 52rpx;
  height: 52rpx;
  border-radius: 18rpx;
  background: #ffffff;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: inset 0 0 0 1rpx rgba(204, 218, 238, 0.9);
  flex-shrink: 0;
}

.hero-avatar-text {
  font-size: 24rpx;
  color: #4f78b9;
  font-weight: 700;
}

.hero-copy {
  margin-top: 22rpx;
  display: flex;
  flex-direction: column;
}

.hero-eyebrow {
  font-size: 20rpx;
  letter-spacing: 2rpx;
  color: #6284b7;
  font-weight: 700;
}

.hero-greeting {
  margin-top: 14rpx;
  font-size: 32rpx;
  color: #3f5f91;
}

.hero-title {
  margin-top: 14rpx;
  display: block;
  font-size: 42rpx;
  line-height: 1.08;
  letter-spacing: -1rpx;
  color: #20385c;
  font-weight: 700;
  white-space: nowrap;
}
</style>
