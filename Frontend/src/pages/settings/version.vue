<script setup lang="ts">
function goBack() {
  uni.navigateBack()
}
</script>

<template>
  <view class="page">
    <view class="page-header">
      <view class="back-btn" @click="goBack">
        <view class="back-arrow"></view>
      </view>
      <text class="page-title">版本信息</text>
      <view class="placeholder"></view>
    </view>

    <view class="content-card">
      <text class="version-label">当前版本</text>
      <text class="version-value">v1.0.0</text>
      <text class="paragraph">本版本包含真实设置能力：资料修改、改密、主题偏好保存、退出登录与账号注销。</text>
      <text class="paragraph">如果后续功能继续扩展，设置页会在保持登录态一致性的前提下逐步补齐更多真实可落库或可持久化的配置项。</text>
    </view>
  </view>
</template>

<style scoped>
.page {
  min-height: 100vh;
  background: var(--app-page-bg);
  padding: 0 24rpx 32rpx;
  box-sizing: border-box;
}

.page-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: calc(88rpx + env(safe-area-inset-top));
  padding-top: env(safe-area-inset-top);
}

.back-btn,
.placeholder {
  width: 60rpx;
  height: 60rpx;
}

.back-btn {
  display: flex;
  align-items: center;
  justify-content: center;
}

.back-arrow {
  width: 20rpx;
  height: 20rpx;
  border-left: 4rpx solid var(--app-text);
  border-bottom: 4rpx solid var(--app-text);
  transform: rotate(45deg);
}

.page-title {
  font-size: 34rpx;
  line-height: 1;
  color: var(--app-text);
  font-family: "STZhongsong", "Songti SC", serif;
}

.content-card {
  background: var(--app-surface);
  border-radius: 28rpx;
  border: 2rpx solid var(--app-border);
  box-shadow: 0 18rpx 40rpx rgba(37, 69, 99, 0.08);
  padding: 32rpx 28rpx;
}

.version-label {
  display: block;
  font-size: 24rpx;
  line-height: 1;
  color: var(--app-text-muted);
}

.version-value {
  display: block;
  margin-top: 12rpx;
  font-size: 52rpx;
  line-height: 1.1;
  color: var(--app-text);
  font-family: "STZhongsong", "Songti SC", serif;
}

.paragraph {
  display: block;
  margin-top: 20rpx;
  font-size: 25rpx;
  line-height: 1.8;
  color: var(--app-text-muted);
}
</style>
