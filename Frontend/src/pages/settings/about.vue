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
      <text class="page-title">关于我们</text>
      <view class="placeholder"></view>
    </view>

    <view class="content-card">
      <text class="section-title">个性化旅游系统</text>
      <text class="paragraph">
        这是一个围绕路线推荐、景点探索、行程整理与旅行记录构建的课程项目。我们希望把“去哪、怎么走、玩什么、记什么”收敛到同一套体验里，让旅行决策更轻、更快、更贴近个人偏好。
      </text>
      <text class="paragraph">
        当前版本已支持景点推荐、室内外导航、行程管理、游记记录与个人兴趣标签。设置页中的账号资料、主题以及账号注销能力，也都以真实可保存的方式接入到了现有系统。
      </text>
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

.page-title,
.section-title {
  color: var(--app-text);
  font-family: "STZhongsong", "Songti SC", serif;
}

.page-title {
  font-size: 34rpx;
  line-height: 1;
}

.content-card {
  background: var(--app-surface);
  border-radius: 28rpx;
  border: 2rpx solid var(--app-border);
  box-shadow: 0 18rpx 40rpx rgba(37, 69, 99, 0.08);
  padding: 28rpx;
}

.section-title {
  display: block;
  font-size: 34rpx;
  line-height: 1.2;
}

.paragraph {
  display: block;
  margin-top: 18rpx;
  font-size: 26rpx;
  line-height: 1.8;
  color: var(--app-text-muted);
}
</style>
