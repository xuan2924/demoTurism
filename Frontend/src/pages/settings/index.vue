<template>
  <view class="page">
    <view class="page-header">
      <view class="back-btn" @click="goBack">
        <view class="back-arrow"></view>
      </view>
      <text class="page-title">设置</text>
      <view class="placeholder"></view>
    </view>

    <scroll-view show-scrollbar="false" scroll-y class="settings-scroll">
      <view class="section">
        <text class="section-title">账号设置</text>
        <view class="setting-item" @click="navigateTo('profile')">
          <view class="item-left">
            <image class="item-icon" src="/static/icons/profile.svg" mode="aspectFit" />
            <text class="item-text">个人资料</text>
          </view>
          <view class="arrow-right"></view>
        </view>
      </view>

      <view class="section">
        <text class="section-title">通用设置</text>
        <view class="setting-item">
          <view class="item-left">
            <image class="item-icon" src="/static/icons/bell.svg" mode="aspectFit" />
            <text class="item-text">消息通知</text>
          </view>
          <switch
            class="setting-switch"
            color="#007aff"
            :checked="settings.notificationsEnabled"
            @change="toggleSetting('notificationsEnabled', $event.detail.value)"
          />
        </view>
        <view class="setting-item">
          <view class="item-left">
            <image class="item-icon" src="/static/icons/location.svg" mode="aspectFit" />
            <text class="item-text">位置权限</text>
          </view>
          <switch
            class="setting-switch"
            color="#007aff"
            :checked="settings.locationEnabled"
            @change="toggleSetting('locationEnabled', $event.detail.value)"
          />
        </view>
        <view class="setting-item" @click="navigateTo('theme')">
          <view class="item-left">
            <image class="item-icon" src="/static/icons/sun.svg" mode="aspectFit" />
            <text class="item-text">主题</text>
          </view>
          <view class="item-right">
            <text class="right-text">{{ getThemeLabel(settings.theme) }}</text>
            <view class="arrow-right"></view>
          </view>
        </view>
      </view>

      <view class="section">
        <text class="section-title">关于</text>
        <view class="setting-item" @click="navigateTo('about')">
          <view class="item-left">
            <image class="item-icon" src="/static/icons/info.svg" mode="aspectFit" />
            <text class="item-text">关于我们</text>
          </view>
          <view class="arrow-right"></view>
        </view>
        <view class="setting-item" @click="navigateTo('agreement')">
          <view class="item-left">
            <image class="item-icon" src="/static/icons/file.svg" mode="aspectFit" />
            <text class="item-text">用户协议</text>
          </view>
          <view class="arrow-right"></view>
        </view>
        <view class="setting-item" @click="navigateTo('version')">
          <view class="item-left">
            <image class="item-icon" src="/static/icons/package.svg" mode="aspectFit" />
            <text class="item-text">版本信息</text>
          </view>
          <view class="item-right">
            <text class="right-text">1.0.0</text>
            <view class="arrow-right"></view>
          </view>
        </view>
      </view>

      <view class="section danger-section">
        <text class="section-title">危险区域</text>
        <view class="setting-item danger" @click="handleLogout">
          <text class="danger-text">退出登录</text>
        </view>
        <view class="setting-item danger" @click="handleDeleteAccount">
          <text class="danger-text">注销账号</text>
        </view>
      </view>

      <view class="bottom-space"></view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import { reactive } from 'vue'
import { onShow } from '@dcloudio/uni-app'

import { getAuthSession, logout } from '../../utils/auth-api'
import { clearPostLoginDestination, getCurrentPageUrl, openLoginPage } from '../../utils/auth-navigation'
import {
  getAppSettings,
  getThemeLabel,
  setLocationEnabled,
  setNotificationsEnabled,
} from '../../utils/app-settings'

const settings = reactive(getAppSettings())

function goBack() {
  uni.navigateBack()
}

function navigateTo(page: string) {
  const routeMap: Record<string, string> = {
    profile: '/pages/settings/profile',
    theme: '/pages/settings/theme',
    about: '/pages/settings/about',
    agreement: '/pages/settings/agreement',
    version: '/pages/settings/version',
  }

  const targetUrl = routeMap[page]
  if (!targetUrl) {
    return
  }

  uni.navigateTo({ url: targetUrl })
}

function syncSettings() {
  Object.assign(settings, getAppSettings())
}

function toggleSetting(key: 'notificationsEnabled' | 'locationEnabled', value: boolean) {
  if (key === 'notificationsEnabled') {
    Object.assign(settings, setNotificationsEnabled(value))
    return
  }

  Object.assign(settings, setLocationEnabled(value))
}

function handleLogout() {
  uni.showModal({
    title: '提示',
    content: '确定要退出登录吗？',
    success: async (res) => {
      if (res.confirm) {
        try {
          await logout()
          clearPostLoginDestination()
          uni.reLaunch({ url: '/pages/login/index' })
        } catch (error) {
          uni.showToast({
            title: error instanceof Error ? error.message : '退出登录失败',
            icon: 'none',
          })
        }
      }
    }
  })
}

function handleDeleteAccount() {
  uni.navigateTo({ url: '/pages/settings/profile?section=danger' })
}

onShow(() => {
  syncSettings()
  if (!getAuthSession()) {
    openLoginPage({
      redirectUrl: getCurrentPageUrl(),
      mode: 'reLaunch',
    })
  }
})
</script>

<style scoped>
.page {
  min-height: 100vh;
  background: var(--app-page-bg);
  display: flex;
  flex-direction: column;
}

.page-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 88rpx;
  padding: 0 32rpx;
  background: var(--app-surface-strong);
  position: sticky;
  top: 0;
  z-index: 10;
}

.back-btn {
  width: 60rpx;
  height: 60rpx;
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
  font-weight: 600;
  color: var(--app-text);
  line-height: 1;
}

.placeholder {
  width: 60rpx;
}

.settings-scroll {
  flex: 1;
  padding: 16rpx 24rpx 0;
  box-sizing: border-box;
}

.section {
  background: var(--app-surface-strong);
  border-radius: 28rpx;
  padding: 4rpx 0;
  margin-bottom: 16rpx;
  overflow: hidden;
}

.section-title {
  display: block;
  padding: 18rpx 24rpx 10rpx;
  font-size: 22rpx;
  color: var(--app-text-muted);
  line-height: 1;
}

.setting-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 84rpx;
  padding: 0 24rpx;
  transition: background 0.2s ease;
}

.setting-item:active {
  background: var(--app-primary-soft);
}

.item-left {
  display: flex;
  align-items: center;
  gap: 16rpx;
}

.item-icon {
  width: 36rpx;
  height: 36rpx;
  opacity: 0.6;
  filter: var(--app-icon-filter);
}

.item-text {
  font-size: 28rpx;
  color: var(--app-text);
  line-height: 1;
}

.item-right {
  display: flex;
  align-items: center;
  gap: 8rpx;
}

.right-text {
  font-size: 24rpx;
  color: var(--app-text-muted);
  line-height: 1;
}

.arrow-right {
  width: 16rpx;
  height: 16rpx;
  border-right: 3rpx solid var(--app-text-soft);
  border-bottom: 3rpx solid var(--app-text-soft);
  transform: rotate(-45deg);
}

.setting-switch {
  transform: scale(0.75);
}

.danger-section {
  margin-top: 8rpx;
}

.danger-section .section-title {
  color: #ff3b30;
}

.setting-item.danger {
  justify-content: center;
}

.danger-text {
  font-size: 28rpx;
  color: #ff3b30;
  line-height: 1;
}

.bottom-space {
  height: 16rpx;
}
</style>

