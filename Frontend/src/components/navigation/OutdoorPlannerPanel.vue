<script setup lang="ts">
import type { RoutePoint, StrategyType } from './navigation.types'

const props = defineProps<{
  points: RoutePoint[]
  strategy: StrategyType
  selectedSpotName: string
}>()

const emit = defineEmits<{
  (event: 'select-spot'): void
  (event: 'add-point'): void
  (event: 'remove-point', index: number): void
  (event: 'select-point', point: RoutePoint): void
  (event: 'swap-route'): void
  (event: 'change-strategy', strategy: StrategyType): void
}>()

function getPointTag(role: RoutePoint['role']) {
  if (role === 'origin') return '起'
  if (role === 'destination') return '终'
  return '途'
}

const strategyItems: Array<{ key: StrategyType; label: string; note: string }> = [
  { key: 'distance', label: '最短距离', note: '按距离规划' },
  { key: 'time', label: '最短时间', note: '按耗时规划' },
  { key: 'transport', label: '交通工具', note: '按通行方式' },
]
</script>

<template>
  <view class="planner-panel">
    <view class="panel-head">
      <view class="panel-spot">
        <text class="panel-spot-label">当前景点</text>
        <text class="panel-spot-name">{{ props.selectedSpotName || '未选择景点' }}</text>
      </view>

      <view class="spot-trigger" @click="emit('select-spot')">
        <text class="spot-trigger-text">景点选择</text>
      </view>
    </view>

    <view class="route-shell">
      <view class="route-track"></view>

      <view
        v-for="(point, index) in props.points"
        :key="point.role + '-' + (point.index ?? index)"
        class="route-row"
        @click="emit('select-point', point)"
      >
        <view class="route-badge" :class="`route-badge-${point.role}`">
          <text class="route-badge-text">{{ getPointTag(point.role) }}</text>
        </view>

        <view class="route-content">
          <text class="route-name">{{ point.name }}</text>
        </view>

        <text
          v-if="point.closable"
          class="route-remove"
          @click.stop="emit('remove-point', index)"
        >
          ×
        </text>
      </view>

      <view class="route-actions">
        <view class="route-action route-action-ghost" @click="emit('add-point')">
          <image class="route-action-icon" src="/static/icons/plus.svg" mode="aspectFit" />
          <text class="route-action-text">途经点</text>
        </view>

        <view class="route-action route-action-solid" @click="emit('swap-route')">
          <text class="route-swap-icon">⇅</text>
          <text class="route-action-text route-action-text-solid">反转路线</text>
        </view>
      </view>
    </view>

    <view class="strategy-grid">
      <view
        v-for="item in strategyItems"
        :key="item.key"
        class="strategy-card"
        :class="{ active: props.strategy === item.key }"
        @click="emit('change-strategy', item.key)"
      >
        <text class="strategy-label">{{ item.label }}</text>
        <text class="strategy-note">{{ item.note }}</text>
      </view>
    </view>
  </view>
</template>

<style scoped>
.planner-panel {
  display: flex;
  flex-direction: column;
  gap: 18rpx;
  padding: 24rpx;
  border-radius: 32rpx;
  background: linear-gradient(180deg, rgba(250, 252, 255, 0.98), rgba(244, 248, 255, 0.98));
  border: 1rpx solid rgba(216, 225, 243, 0.95);
  box-shadow: 0 18rpx 34rpx rgba(44, 94, 182, 0.08);
}

.panel-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18rpx;
}

.panel-spot {
  min-width: 0;
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 8rpx;
}

.panel-spot-label {
  font-size: 20rpx;
  line-height: 1;
  color: #7c89a6;
}

.panel-spot-name {
  font-size: 30rpx;
  line-height: 1.2;
  color: #2f4f8f;
  font-weight: 700;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.spot-trigger {
  flex-shrink: 0;
  min-width: 136rpx;
  height: 56rpx;
  padding: 0 22rpx;
  border-radius: 999rpx;
  background: linear-gradient(135deg, #2f6fed, #4f8dff);
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 12rpx 24rpx rgba(47, 111, 237, 0.22);
  box-sizing: border-box;
}

.spot-trigger-text {
  font-size: 22rpx;
  line-height: 1;
  color: #f8f8f5;
  font-weight: 700;
}

.route-shell {
  position: relative;
  padding: 16rpx;
  border-radius: 28rpx;
  background: linear-gradient(180deg, rgba(238, 243, 252, 0.9), rgba(247, 249, 255, 0.96));
  border: 1rpx solid rgba(222, 230, 246, 0.92);
  overflow: hidden;
}

.route-track {
  position: absolute;
  left: 42rpx;
  top: 48rpx;
  bottom: 110rpx;
  width: 2rpx;
  background: repeating-linear-gradient(
    to bottom,
    rgba(113, 147, 197, 0.48) 0,
    rgba(113, 147, 197, 0.48) 14rpx,
    transparent 14rpx,
    transparent 26rpx
  );
}

.route-row {
  position: relative;
  display: flex;
  align-items: center;
  gap: 18rpx;
  min-height: 92rpx;
  padding: 0 8rpx;
}

.route-badge {
  position: relative;
  z-index: 1;
  width: 38rpx;
  height: 38rpx;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  border: 4rpx solid rgba(255, 255, 255, 0.96);
  box-shadow: 0 8rpx 18rpx rgba(35, 58, 48, 0.12);
}

.route-badge-origin {
  background: #2f9e62;
}

.route-badge-destination {
  background: #e7634f;
}

.route-badge-waypoint {
  background: #528bd8;
}

.route-badge-text {
  font-size: 18rpx;
  line-height: 1;
  color: #ffffff;
  font-weight: 700;
}

.route-content {
  flex: 1;
  min-width: 0;
  min-height: 84rpx;
  padding: 0 20rpx;
  border-radius: 22rpx;
  background: rgba(255, 255, 255, 0.88);
  border: 1rpx solid rgba(223, 231, 244, 0.95);
  display: flex;
  align-items: center;
}

.route-name {
  font-size: 28rpx;
  line-height: 1.3;
  color: #20332a;
  font-weight: 600;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.route-remove {
  width: 44rpx;
  height: 44rpx;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #86948c;
  font-size: 30rpx;
  line-height: 1;
  flex-shrink: 0;
}

.route-actions {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 14rpx;
  margin-top: 10rpx;
}

.route-action {
  height: 76rpx;
  border-radius: 22rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10rpx;
}

.route-action-ghost {
  background: rgba(255, 255, 255, 0.9);
  border: 1rpx dashed rgba(72, 129, 224, 0.42);
}

.route-action-solid {
  background: linear-gradient(135deg, rgba(231, 240, 255, 0.98), rgba(224, 236, 255, 0.98));
  border: 1rpx solid rgba(194, 212, 247, 0.88);
}

.route-action-icon {
  width: 28rpx;
  height: 28rpx;
}

.route-swap-icon {
  font-size: 28rpx;
  line-height: 1;
  color: #3259a6;
  font-weight: 700;
}

.route-action-text {
  font-size: 24rpx;
  line-height: 1;
  color: #3259a6;
  font-weight: 600;
}

.route-action-text-solid {
  color: #2f5dc3;
}

.strategy-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12rpx;
}

.strategy-card {
  min-height: 110rpx;
  padding: 18rpx 16rpx;
  border-radius: 24rpx;
  background: rgba(245, 249, 255, 0.92);
  border: 1rpx solid rgba(221, 229, 245, 0.98);
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 10rpx;
  box-sizing: border-box;
}

.strategy-card.active {
  background: linear-gradient(180deg, rgba(47, 111, 237, 0.96), rgba(81, 140, 255, 0.96));
  border-color: transparent;
  box-shadow: 0 14rpx 24rpx rgba(47, 111, 237, 0.2);
}

.strategy-label {
  font-size: 26rpx;
  line-height: 1.1;
  color: #2f4f8f;
  font-weight: 700;
}

.strategy-note {
  font-size: 20rpx;
  line-height: 1.2;
  color: #7c89a6;
}

.strategy-card.active .strategy-label,
.strategy-card.active .strategy-note {
  color: #f5fbf7;
}
</style>
