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
      <text class="page-title">用户协议</text>
      <view class="placeholder"></view>
    </view>

    <view class="content-card">
      <text class="section-title">1. 服务说明</text>
      <text class="paragraph">
        个性化旅游系统为用户提供景点探索、导航、行程规划与旅行记录服务。用户在注册、登录、编辑资料、创建行程及发布内容时，应保证所提交信息真实、合法且不侵犯第三方权益。
      </text>

      <text class="section-title">2. 账号使用</text>
      <text class="paragraph">
        用户需妥善保管自己的账号与密码。除设置页中的主动退出登录或账号注销外，系统不会因为普通资料修改而强制终止当前会话。
      </text>

      <text class="section-title">3. 内容责任</text>
      <text class="paragraph">
        用户在系统内发布的游记、评价、标题、图片及其它内容，应遵守适用法律法规与校园/平台规范。因用户自行发布内容产生的责任，由发布者自行承担。
      </text>

      <text class="section-title">4. 账号注销</text>
      <text class="paragraph">
        用户可在设置页主动发起账号注销。注销成功后，账号及其级联数据会被真实删除，且该操作不可恢复。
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
  margin-top: 20rpx;
  font-size: 30rpx;
  line-height: 1.3;
}

.section-title:first-child {
  margin-top: 0;
}

.paragraph {
  display: block;
  margin-top: 12rpx;
  font-size: 25rpx;
  line-height: 1.8;
  color: var(--app-text-muted);
}
</style>
