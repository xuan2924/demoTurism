<script setup lang="ts">
import { computed, ref, shallowRef, watch } from 'vue'

import {
  buildAnimationPreviewDraft,
  MAX_ANIMATION_PHOTOS,
  pickLocalAnimationPhotos,
  type AnimationGenerationMode,
  type AnimationPreviewDraft,
  type AnimationScene,
  type AnimationSourcePhoto,
} from '../../utils/animation-preview'

type PlaybackState = 'idle' | 'ready' | 'playing' | 'paused' | 'ended'

const props = defineProps<{
  sourcePhotos: AnimationSourcePhoto[]
}>()

const localPhotos = ref<AnimationSourcePhoto[]>([])
const generationMode = shallowRef<AnimationGenerationMode>('local-smart')
const draft = shallowRef<AnimationPreviewDraft | null>(null)
const playbackState = shallowRef<PlaybackState>('idle')
const activeSceneIndex = shallowRef(0)
const sceneProgress = shallowRef(0)

let sceneTimer: ReturnType<typeof setTimeout> | null = null
let progressTimer: ReturnType<typeof setInterval> | null = null
let sceneStartedAt = 0

const allPhotos = computed(() => [...props.sourcePhotos, ...localPhotos.value])
const selectedPhotos = computed(() => allPhotos.value.slice(0, MAX_ANIMATION_PHOTOS))
const overflowCount = computed(() => Math.max(allPhotos.value.length - MAX_ANIMATION_PHOTOS, 0))
const scenes = computed(() => draft.value?.scenes ?? [])
const activeScene = computed(() => scenes.value[activeSceneIndex.value] ?? null)
const hasScenes = computed(() => scenes.value.length > 0)
const totalDurationText = computed(() => {
  const duration = draft.value?.totalDurationMs ?? 0
  if (!duration) {
    return '0s'
  }
  return `${Math.ceil(duration / 1000)}s`
})
const progressWidth = computed(() => {
  if (!scenes.value.length) {
    return '0%'
  }
  if (playbackState.value === 'ended') {
    return '100%'
  }
  const sceneShare = 100 / scenes.value.length
  const value = activeSceneIndex.value * sceneShare + sceneProgress.value * sceneShare
  return `${Math.min(100, Math.max(0, value))}%`
})
const primaryActionText = computed(() => {
  if (!hasScenes.value) {
    return '生成动画'
  }
  if (playbackState.value === 'playing') {
    return '暂停'
  }
  if (playbackState.value === 'paused') {
    return '继续播放'
  }
  if (playbackState.value === 'ended') {
    return '再看一遍'
  }
  return '开始播放'
})

function clearTimers() {
  if (sceneTimer) {
    clearTimeout(sceneTimer)
    sceneTimer = null
  }
  if (progressTimer) {
    clearInterval(progressTimer)
    progressTimer = null
  }
}

function resetPlayback(nextState: PlaybackState = 'idle') {
  clearTimers()
  playbackState.value = nextState
  activeSceneIndex.value = 0
  sceneProgress.value = 0
}

function startProgress(scene: AnimationScene) {
  sceneStartedAt = Date.now()
  progressTimer = setInterval(() => {
    const elapsed = Date.now() - sceneStartedAt
    sceneProgress.value = Math.min(1, elapsed / scene.durationMs)
  }, 120)
}

function playScene(index: number) {
  clearTimers()
  const scene = scenes.value[index]
  if (!scene) {
    playbackState.value = 'ended'
    sceneProgress.value = 1
    return
  }

  activeSceneIndex.value = index
  sceneProgress.value = 0
  playbackState.value = 'playing'
  startProgress(scene)
  sceneTimer = setTimeout(() => {
    const nextIndex = index + 1
    if (nextIndex >= scenes.value.length) {
      clearTimers()
      activeSceneIndex.value = index
      sceneProgress.value = 1
      playbackState.value = 'ended'
      return
    }
    playScene(nextIndex)
  }, scene.durationMs)
}

function generatePreview() {
  if (!selectedPhotos.value.length) {
    uni.showToast({
      title: '请先添加或选择照片',
      icon: 'none',
    })
    return
  }

  if (overflowCount.value > 0) {
    uni.showToast({
      title: '已选取前 6 张生成动画',
      icon: 'none',
    })
  }

  draft.value = buildAnimationPreviewDraft(selectedPhotos.value, generationMode.value)
  resetPlayback('ready')
}

function handlePrimaryAction() {
  if (!hasScenes.value || playbackState.value === 'idle') {
    generatePreview()
    return
  }
  if (playbackState.value === 'playing') {
    clearTimers()
    playbackState.value = 'paused'
    return
  }
  if (playbackState.value === 'paused') {
    playScene(activeSceneIndex.value)
    return
  }
  playScene(0)
}

async function chooseLocalPhotos() {
  const remaining = MAX_ANIMATION_PHOTOS - selectedPhotos.value.length
  if (remaining <= 0) {
    uni.showToast({
      title: '最多使用 6 张照片',
      icon: 'none',
    })
    return
  }

  try {
    const photos = await pickLocalAnimationPhotos(remaining)
    localPhotos.value = [...localPhotos.value, ...photos]
    resetPlayback('idle')
    draft.value = null
  } catch (error) {
    uni.showToast({
      title: error instanceof Error ? error.message : '选择照片失败',
      icon: 'none',
    })
  }
}

function clearLocalPhotos() {
  localPhotos.value = []
  draft.value = null
  resetPlayback('idle')
}

function setMode(mode: AnimationGenerationMode) {
  generationMode.value = mode
  draft.value = null
  resetPlayback('idle')
}

function sceneStyle(scene: AnimationScene | null): Record<string, string> {
  if (!scene) {
    return {}
  }
  return {
    '--motion-x': `${scene.motion.translateX}rpx`,
    '--motion-y': `${scene.motion.translateY}rpx`,
    '--scale-from': `${scene.motion.scaleFrom}`,
    '--scale-to': `${scene.motion.scaleTo}`,
    '--scene-duration': `${scene.durationMs}ms`,
    '--glow-alpha': `${scene.motion.glow}`,
  }
}

watch(
  () => props.sourcePhotos.map((photo) => photo.src).join('|'),
  () => {
    draft.value = null
    resetPlayback('idle')
  },
)
</script>

<template>
  <view class="animation-card">
    <view class="card-head">
      <view class="head-copy">
        <text class="eyebrow">AIGC TRAVEL ANIMATION</text>
        <text class="title">AI 旅游动画</text>
        <text class="subtitle">素材理解、智能分镜、风格提示词和运镜参数会自动生成。</text>
      </view>
      <view class="count-pill">
        <text class="count-main">{{ selectedPhotos.length }}/{{ MAX_ANIMATION_PHOTOS }}</text>
        <text class="count-sub">张照片</text>
      </view>
    </view>

    <view class="mode-tabs">
      <view
        class="mode-tab"
        :class="{ active: generationMode === 'local-smart' }"
        @click="setMode('local-smart')"
      >
        <text class="mode-title">本地智能生成</text>
        <text class="mode-sub">可直接预览</text>
      </view>
      <view
        class="mode-tab"
        :class="{ active: generationMode === 'cloud-aigc' }"
        @click="setMode('cloud-aigc')"
      >
        <text class="mode-title">云端 AIGC</text>
        <text class="mode-sub">高清增强</text>
      </view>
    </view>

    <scroll-view v-if="selectedPhotos.length" scroll-x show-scrollbar="false" class="photo-strip">
      <view class="photo-track">
        <view
          v-for="photo in selectedPhotos"
          :key="photo.id"
          class="photo-thumb"
        >
          <image class="photo-image" :src="photo.src" mode="aspectFill" />
          <text class="photo-label">{{ photo.source === 'cover' ? '封面' : photo.source === 'local' ? '临时' : '段落' }}</text>
        </view>
      </view>
    </scroll-view>

    <view v-else class="empty-panel">
      <text class="empty-title">还没有可用于动画的照片</text>
      <text class="empty-subtitle">添加封面或景点段落图片后，系统会自动生成分镜。</text>
    </view>

    <view class="actions">
      <view class="ghost-button" @click="chooseLocalPhotos">
        <text class="ghost-button-text">选择照片</text>
      </view>
      <view v-if="localPhotos.length" class="ghost-button slim" @click="clearLocalPhotos">
        <text class="ghost-button-text">清空临时</text>
      </view>
      <view class="primary-button" @click="handlePrimaryAction">
        <text class="primary-button-text">{{ primaryActionText }}</text>
      </view>
    </view>

    <view class="stage" :class="{ playing: playbackState === 'playing' }" :style="sceneStyle(activeScene)">
      <template v-if="activeScene">
        <image
          class="stage-image"
          :class="[activeScene.filterClass, { moving: playbackState === 'playing' }]"
          :src="activeScene.sourcePhoto.src"
          mode="aspectFill"
        />
        <view class="anime-wash"></view>
        <view class="speed-lines"></view>
        <view class="spark spark-a"></view>
        <view class="spark spark-b"></view>
        <view class="scene-copy">
          <text class="scene-title">{{ activeScene.title }}</text>
          <text class="scene-caption">{{ activeScene.caption }}</text>
          <view class="tag-row">
            <text
              v-for="tag in activeScene.tags"
              :key="tag"
              class="scene-tag"
            >
              {{ tag }}
            </text>
          </view>
        </view>
      </template>

      <view v-else class="stage-placeholder">
        <text class="placeholder-title">等待生成分镜</text>
        <text class="placeholder-subtitle">{{ draft?.modelHint || '选择照片后生成动漫旅游动画预览' }}</text>
      </view>
    </view>

    <view class="progress-box">
      <view class="progress-meta">
        <text class="progress-text">{{ playbackState === 'ended' ? '播放完成' : hasScenes ? `第 ${activeSceneIndex + 1} / ${scenes.length} 幕` : '未生成' }}</text>
        <text class="progress-text">{{ totalDurationText }}</text>
      </view>
      <view class="progress-track">
        <view class="progress-fill" :style="{ width: progressWidth }"></view>
      </view>
    </view>
  </view>
</template>

<style scoped>
.animation-card {
  margin-top: 24rpx;
  padding: 26rpx;
  border-radius: 32rpx;
  background:
    linear-gradient(135deg, rgba(255, 255, 255, 0.88), rgba(239, 247, 255, 0.78)),
    var(--app-surface-elevated);
  border: 2rpx solid rgba(119, 169, 221, 0.2);
  box-shadow: 0 16rpx 34rpx var(--app-shadow-color);
}

.card-head {
  display: flex;
  justify-content: space-between;
  gap: 20rpx;
}

.head-copy {
  min-width: 0;
  flex: 1;
}

.eyebrow,
.title,
.subtitle,
.count-main,
.count-sub,
.mode-title,
.mode-sub {
  display: block;
}

.eyebrow {
  font-size: 19rpx;
  letter-spacing: 3rpx;
  color: var(--app-primary);
}

.title {
  margin-top: 8rpx;
  font-family: "STZhongsong", "Songti SC", serif;
  font-size: 36rpx;
  color: var(--app-text);
}

.subtitle {
  margin-top: 10rpx;
  font-size: 22rpx;
  line-height: 1.55;
  color: var(--app-text-muted);
}

.count-pill {
  flex-shrink: 0;
  width: 118rpx;
  height: 94rpx;
  border-radius: 26rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: rgba(45, 98, 148, 0.08);
  border: 1rpx solid rgba(45, 98, 148, 0.16);
}

.count-main {
  font-size: 28rpx;
  font-weight: 700;
  color: var(--app-primary);
}

.count-sub {
  margin-top: 4rpx;
  font-size: 18rpx;
  color: var(--app-text-soft);
}

.mode-tabs {
  margin-top: 22rpx;
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 14rpx;
}

.mode-tab {
  min-width: 0;
  padding: 18rpx;
  border-radius: 24rpx;
  background: rgba(255, 255, 255, 0.54);
  border: 2rpx solid transparent;
}

.mode-tab.active {
  background: rgba(229, 242, 255, 0.9);
  border-color: rgba(55, 121, 184, 0.22);
}

.mode-title {
  font-size: 24rpx;
  color: var(--app-text);
}

.mode-sub {
  margin-top: 6rpx;
  font-size: 19rpx;
  color: var(--app-text-muted);
}

.photo-strip {
  margin-top: 20rpx;
  width: 100%;
  white-space: nowrap;
}

.photo-track {
  display: inline-flex;
  gap: 12rpx;
  padding-right: 16rpx;
}

.photo-thumb {
  position: relative;
  width: 126rpx;
  height: 126rpx;
  border-radius: 22rpx;
  overflow: hidden;
  background: #dbe8f4;
}

.photo-image {
  width: 100%;
  height: 100%;
}

.photo-label {
  position: absolute;
  left: 10rpx;
  bottom: 10rpx;
  padding: 4rpx 10rpx;
  border-radius: 999rpx;
  font-size: 18rpx;
  color: #ffffff;
  background: rgba(18, 40, 62, 0.62);
}

.empty-panel {
  margin-top: 20rpx;
  padding: 28rpx 24rpx;
  border-radius: 26rpx;
  background: rgba(255, 255, 255, 0.52);
  border: 2rpx dashed rgba(86, 139, 193, 0.22);
}

.empty-title,
.empty-subtitle {
  display: block;
  text-align: center;
}

.empty-title {
  font-size: 26rpx;
  color: var(--app-text);
}

.empty-subtitle {
  margin-top: 10rpx;
  font-size: 22rpx;
  line-height: 1.5;
  color: var(--app-text-muted);
}

.actions {
  margin-top: 20rpx;
  display: flex;
  align-items: center;
  gap: 12rpx;
}

.ghost-button,
.primary-button {
  min-height: 68rpx;
  border-radius: 22rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.ghost-button {
  flex: 0 0 150rpx;
  background: rgba(255, 255, 255, 0.7);
  border: 1rpx solid rgba(73, 128, 181, 0.18);
}

.ghost-button.slim {
  flex-basis: 150rpx;
}

.primary-button {
  min-width: 0;
  flex: 1;
  background: linear-gradient(135deg, #3f8ed8 0%, #28577e 100%);
}

.ghost-button-text,
.primary-button-text {
  font-size: 23rpx;
  font-weight: 700;
}

.ghost-button-text {
  color: var(--app-primary);
}

.primary-button-text {
  color: #ffffff;
}

.stage {
  --motion-x: 0rpx;
  --motion-y: -8rpx;
  --scale-from: 1;
  --scale-to: 1.12;
  --scene-duration: 3600ms;
  --glow-alpha: 0.42;
  position: relative;
  margin-top: 22rpx;
  height: 430rpx;
  border-radius: 30rpx;
  overflow: hidden;
  background:
    radial-gradient(circle at 20% 10%, rgba(255, 255, 255, 0.48), transparent 28%),
    linear-gradient(135deg, #d7e7f6 0%, #edf4fb 100%);
  border: 2rpx solid rgba(255, 255, 255, 0.72);
}

.stage-image {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  transform: scale(var(--scale-from));
}

.stage-image.moving {
  animation: sceneMove var(--scene-duration) ease-in-out forwards;
}

.filter-sora {
  filter: saturate(1.32) contrast(1.08) brightness(1.04);
}

.filter-neon {
  filter: saturate(1.5) contrast(1.14) brightness(0.95) hue-rotate(8deg);
}

.filter-campus {
  filter: saturate(1.24) contrast(1.06) brightness(1.08) sepia(0.08);
}

.filter-mori {
  filter: saturate(1.38) contrast(1.08) brightness(1.02) hue-rotate(-8deg);
}

.filter-heritage {
  filter: saturate(1.22) contrast(1.12) brightness(1.02) sepia(0.12);
}

.filter-city {
  filter: saturate(1.42) contrast(1.12) brightness(1.01) hue-rotate(14deg);
}

.anime-wash {
  position: absolute;
  inset: 0;
  background:
    linear-gradient(135deg, rgba(255, 255, 255, 0.24), transparent 34%),
    radial-gradient(circle at 80% 18%, rgba(126, 208, 255, var(--glow-alpha)), transparent 30%),
    linear-gradient(180deg, transparent 42%, rgba(18, 32, 52, 0.42) 100%);
  mix-blend-mode: screen;
}

.speed-lines {
  position: absolute;
  inset: 0;
  opacity: 0.24;
  background-image: repeating-linear-gradient(115deg, rgba(255, 255, 255, 0.9) 0 2rpx, transparent 2rpx 28rpx);
  transform: translateX(-20rpx);
}

.spark {
  position: absolute;
  width: 18rpx;
  height: 18rpx;
  border-radius: 999rpx;
  background: rgba(255, 255, 255, 0.96);
  box-shadow: 0 0 24rpx rgba(255, 255, 255, 0.82);
}

.spark-a {
  right: 82rpx;
  top: 68rpx;
}

.spark-b {
  left: 72rpx;
  top: 116rpx;
}

.scene-copy {
  position: absolute;
  left: 24rpx;
  right: 24rpx;
  bottom: 30rpx;
}

.scene-title,
.scene-caption {
  display: block;
  color: #ffffff;
  text-shadow:
    0 2rpx 0 rgba(24, 46, 72, 0.82),
    0 8rpx 20rpx rgba(0, 0, 0, 0.32);
}

.scene-title {
  font-family: "STZhongsong", "Songti SC", serif;
  font-size: 38rpx;
  line-height: 1.18;
}

.scene-caption {
  margin-top: 10rpx;
  font-size: 22rpx;
  line-height: 1.5;
}

.tag-row {
  margin-top: 14rpx;
  display: flex;
  flex-wrap: wrap;
  gap: 8rpx;
}

.scene-tag {
  padding: 5rpx 12rpx;
  border-radius: 999rpx;
  font-size: 18rpx;
  color: #f4fbff;
  background: rgba(255, 255, 255, 0.2);
  border: 1rpx solid rgba(255, 255, 255, 0.38);
}

.stage-placeholder {
  height: 100%;
  padding: 44rpx;
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
}

.placeholder-title,
.placeholder-subtitle {
  display: block;
}

.placeholder-title {
  font-size: 30rpx;
  color: var(--app-text);
}

.placeholder-subtitle {
  margin-top: 12rpx;
  font-size: 22rpx;
  line-height: 1.55;
  color: var(--app-text-muted);
}

.progress-box {
  margin-top: 18rpx;
}

.progress-meta {
  display: flex;
  justify-content: space-between;
  gap: 12rpx;
}

.progress-text {
  font-size: 20rpx;
  color: var(--app-text-muted);
}

.progress-track {
  margin-top: 10rpx;
  height: 10rpx;
  border-radius: 999rpx;
  overflow: hidden;
  background: rgba(45, 98, 148, 0.12);
}

.progress-fill {
  height: 100%;
  border-radius: inherit;
  background: linear-gradient(90deg, #48a3ff, #f4bf7a);
  transition: width 0.16s ease;
}

@keyframes sceneMove {
  0% {
    transform: scale(var(--scale-from)) translate3d(0, 0, 0);
  }
  100% {
    transform: scale(var(--scale-to)) translate3d(var(--motion-x), var(--motion-y), 0);
  }
}
</style>
