<script setup lang="ts">
import { computed, ref, shallowRef, watch } from 'vue'
import { onLoad, onShow, onUnload } from '@dcloudio/uni-app'

import DiaryEditorHeader from '../../components/diary/DiaryEditorHeader.vue'
import DiaryMetaForm from '../../components/diary/DiaryMetaForm.vue'
import DiaryOutroBlock from '../../components/diary/DiaryOutroBlock.vue'
import DiaryOutroVideoGeneratingDialog from '../../components/diary/DiaryOutroVideoGeneratingDialog.vue'
import DiarySpotPickerSheet from '../../components/diary/DiarySpotPickerSheet.vue'
import SpotReviewEditorCard from '../../components/diary/SpotReviewEditorCard.vue'
import { useDiaryEditor } from '../../composables/useDiaryEditor'
import {
  clearDiaryTripDraft,
  clearDiaryPreviewDraft,
  generateDiaryReviewContent,
  loadDiaryTripDraft,
  publishDiaryNote,
  saveDiaryPreviewDraft,
} from '../../utils/diary-note'
import { ensureAuthenticated } from '../../utils/auth-api'
import { getCurrentPageUrl, openLoginPage } from '../../utils/auth-navigation'
import { getAllSpots, type SpotItem } from '../../utils/spot-api'

const editor = useDiaryEditor()
const allSpots = ref<SpotItem[]>([])
const loadingSpots = shallowRef(true)
const isLeavingConfirmed = shallowRef(false)
const isAiGenerating = shallowRef(false)
const isOutroVideoGeneratingDialogVisible = shallowRef(false)

const AI_GENERATED_OUTRO_VIDEO_PATH = '/comment-video/1.mp4'

let outroVideoGeneratingTimer: ReturnType<typeof setInterval> | null = null
let outroVideoGeneratingDeadlineMs = 0

const reviewCount = computed(() =>
  editor.draft.reviews.filter((review) => review.spotId !== null || review.content.trim() || review.images.length > 0).length
    || editor.draft.reviews.length,
)

const canPreview = computed(() => !loadingSpots.value)

async function loadSpots() {
  try {
    loadingSpots.value = true
    allSpots.value = await getAllSpots()
  } catch (error) {
    uni.showToast({
      title: error instanceof Error ? error.message : '景点列表加载失败',
      icon: 'none',
    })
  } finally {
    loadingSpots.value = false
  }
}

function redirectToLogin() {
  uni.showToast({
    title: '请先登录',
    icon: 'none',
  })
  setTimeout(() => {
    openLoginPage({
      redirectUrl: getCurrentPageUrl(),
      mode: 'reLaunch',
    })
  }, 180)
}

async function guardEditorAccess(): Promise<boolean> {
  try {
    await ensureAuthenticated()
    return true
  } catch {
    redirectToLogin()
    return false
  }
}

function navigateBackUnsafe() {
  if (getCurrentPages().length > 1) {
    uni.navigateBack()
    return
  }

  uni.switchTab({ url: '/pages/diary/index' })
}

function handleBack() {
  if (!editor.isDirty.value || isLeavingConfirmed.value) {
    navigateBackUnsafe()
    return
  }

  uni.showModal({
    title: '确认离开',
    content: '离开后当前内容会丢失，是否继续离开？',
    confirmText: '离开',
    success: (res) => {
      if (!res.confirm) {
        return
      }

      isLeavingConfirmed.value = true
      navigateBackUnsafe()
    },
  })
}

function handlePreview() {
  const validation = editor.validateBeforePreview()
  if (!validation.valid) {
    uni.showToast({ title: validation.message, icon: 'none' })
    return
  }

  const snapshot = editor.createDraftSnapshot()
  saveDiaryPreviewDraft(snapshot)
  uni.navigateTo({ url: '/pages/diary/detail?mode=preview' })
}

function handleAiGenerate() {
  if (isAiGenerating.value) {
    return
  }

  const selectedReviews = editor.draft.reviews.filter((review) => review.spotId && review.spotName)
  if (!selectedReviews.length) {
    uni.showToast({
      title: '请先添加景点',
      icon: 'none',
    })
    return
  }

  const targetReviews = selectedReviews.filter((review) => !review.content.trim())
  if (!targetReviews.length) {
    uni.showToast({
      title: '景点段落已有文案',
      icon: 'none',
    })
    return
  }

  isAiGenerating.value = true
  uni.showLoading({ title: 'AI写文案中...' })
  void (async () => {
    try {
      const generatedReviews = await generateDiaryReviewContent({
        title: editor.draft.title,
        intro: editor.draft.intro,
        reviews: targetReviews.map((review) => ({
          localId: review.localId,
          spotId: review.spotId!,
          spotName: review.spotName,
          internalPointName: review.internalPointName || undefined,
          displayOrder: review.displayOrder,
        })),
      })

      const generatedMap = new Map(generatedReviews.map((review) => [review.localId, review.content]))
      let updatedCount = 0
      targetReviews.forEach((review) => {
        const content = generatedMap.get(review.localId)
        if (!content) {
          return
        }
        editor.updateReviewContent(review.localId, content)
        updatedCount += 1
      })

      if (!updatedCount) {
        throw new Error('AI 未生成有效文案')
      }

      uni.showToast({
        title: `已填充 ${updatedCount} 段文案，图片仍需手动添加`,
        icon: 'none',
        duration: 2600,
      })
    } catch (error) {
      uni.showToast({
        title: error instanceof Error ? error.message : 'AI 文案生成失败',
        icon: 'none',
        duration: 2600,
      })
    } finally {
      uni.hideLoading()
      isAiGenerating.value = false
    }
  })()
}

function clearOutroVideoGeneratingTimer() {
  if (!outroVideoGeneratingTimer) {
    return
  }

  clearInterval(outroVideoGeneratingTimer)
  outroVideoGeneratingTimer = null
}

function closeOutroVideoGeneratingDialog() {
  clearOutroVideoGeneratingTimer()
  isOutroVideoGeneratingDialogVisible.value = false
  outroVideoGeneratingDeadlineMs = 0
}

function completeOutroVideoGenerating() {
  if (!editor.draft.outroVideo) {
    editor.setOutroVideo(AI_GENERATED_OUTRO_VIDEO_PATH)
  }
  closeOutroVideoGeneratingDialog()
}

function syncOutroVideoGeneratingCountdown() {
  if (!isOutroVideoGeneratingDialogVisible.value) {
    closeOutroVideoGeneratingDialog()
    return
  }

  const remainingSeconds = Math.max(0, Math.ceil((outroVideoGeneratingDeadlineMs - Date.now()) / 1000))
  if (remainingSeconds > 0) {
    return
  }

  completeOutroVideoGenerating()
}

function openOutroVideoGeneratingDialog() {
  if (isOutroVideoGeneratingDialogVisible.value) {
    return
  }

  isOutroVideoGeneratingDialogVisible.value = true
  outroVideoGeneratingDeadlineMs = Date.now() + 3 * 60 * 1000
  clearOutroVideoGeneratingTimer()
  syncOutroVideoGeneratingCountdown()
  outroVideoGeneratingTimer = setInterval(syncOutroVideoGeneratingCountdown, 1000)
}

async function handlePublish() {
  if (editor.isPublishing.value) {
    return
  }

  const validation = editor.validateBeforePreview()
  if (!validation.valid) {
    uni.showToast({ title: validation.message, icon: 'none' })
    return
  }

  editor.setPublishing(true)
  try {
    const note = await publishDiaryNote(editor.createDraftSnapshot())
    clearDiaryPreviewDraft()

    uni.showToast({
      title: '游记已发布',
      icon: 'none',
    })

    setTimeout(() => {
      uni.redirectTo({ url: `/pages/diary/detail?noteId=${encodeURIComponent(note.id)}` })
    }, 220)
  } catch (error) {
    uni.showToast({
      title: error instanceof Error ? error.message : '游记发布失败',
      icon: 'none',
    })
  } finally {
    editor.setPublishing(false)
  }
}

watch(
  () => editor.pickerVisible.value,
  (visible) => {
    if (visible) {
      return
    }

    isLeavingConfirmed.value = false
  },
)

onLoad(() => {
  void (async () => {
    const allowed = await guardEditorAccess()
    if (!allowed) {
      return
    }
    const tripDraft = loadDiaryTripDraft()
    if (tripDraft) {
      editor.replaceDraft(tripDraft)
      clearDiaryTripDraft()
    }
    loadSpots()
  })()
})

onShow(() => {
  void guardEditorAccess()
})

onUnload(() => {
  closeOutroVideoGeneratingDialog()
  editor.closePicker()
})
</script>

<template>
  <view class="page">
    <view class="page-glow page-glow-left"></view>
    <view class="page-glow page-glow-right"></view>
    <view class="page-grid"></view>

    <DiaryEditorHeader
      :ai-generating="isAiGenerating"
      :preview-disabled="!canPreview"
      @back="handleBack"
      @ai-generate="handleAiGenerate"
      @preview="handlePreview"
    />

    <scroll-view show-scrollbar="false" scroll-y class="page-scroll">
      <view class="page-content">
        <DiaryMetaForm
          :title="editor.draft.title"
          :cover-image="editor.draft.coverImage"
          :intro="editor.draft.intro"
          :review-count="reviewCount"
          :image-count="editor.totalImageCount.value"
          @update:title="editor.updateTitle"
          @update:intro="editor.updateIntro"
          @pick-cover="editor.chooseCoverImage"
          @remove-cover="editor.removeCoverImage"
        />

        <view class="section-head">
          <view>
            <text class="section-title">景点段落</text>
            <text class="section-subtitle">按旅行顺序整理，每段只写一个景点</text>
          </view>
          <view class="section-chip">
            <text class="section-chip-text">{{ editor.draft.reviews.length }} 段</text>
          </view>
        </view>

        <view class="review-list">
          <SpotReviewEditorCard
            v-for="(review, index) in editor.draft.reviews"
            :key="review.localId"
            :local-id="review.localId"
            :display-order="review.displayOrder"
            :spot-name="review.spotName"
            :internal-point-name="review.internalPointName"
            :score="review.score"
            :content="review.content"
            :images="review.images"
            :can-move-up="index > 0"
            :can-move-down="index < editor.draft.reviews.length - 1"
            @replace-spot="editor.openReplaceReviewPicker"
            @delete-review="editor.removeReview"
            @update:score="editor.updateReviewScore($event.reviewLocalId, $event.value)"
            @update:content="editor.updateReviewContent($event.reviewLocalId, $event.value)"
            @add-images="editor.addReviewImages"
            @remove-image="editor.removeReviewImage($event.reviewLocalId, $event.imageIndex)"
            @move-up="editor.moveReviewUp"
            @move-down="editor.moveReviewDown"
          />
        </view>

        <view class="review-add-card" @click="editor.openAddReviewPicker">
          <view class="review-add-copy">
            <text class="review-add-kicker">继续扩展行程</text>
            <text class="review-add-title">添加景点段落</text>
            <text class="review-add-subtitle">还有下一站就继续加，全部补完后再写结语。</text>
          </view>
          <view class="review-add-action">
            <text class="review-add-action-plus">+</text>
          </view>
        </view>

        <view class="outro-anchor">
          <text class="outro-anchor-kicker">最后一步</text>
          <text class="outro-anchor-title">写结语</text>
          <text class="outro-anchor-subtitle">如果景点段落已经补完，这里就是整篇游记的收尾。</text>
        </view>

        <DiaryOutroBlock
          :outro="editor.draft.outro"
          :outro-video="editor.draft.outroVideo"
          @update:outro="editor.updateOutro"
          @generate-ai-video="openOutroVideoGeneratingDialog"
          @pick-video="editor.chooseOutroVideo"
          @remove-video="editor.removeOutroVideo"
        />

        <view class="bottom-space"></view>
      </view>
    </scroll-view>

    <view class="bottom-bar">
      <view class="bottom-bar-bg"></view>
      <view class="bottom-actions">
        <view class="bottom-ghost" @click="editor.openAddReviewPicker">
          <text class="bottom-ghost-text">继续添加</text>
        </view>
        <view class="bottom-primary" @click="handlePublish">
          <text class="bottom-primary-text">{{ editor.isPublishing.value ? '发布中...' : '发布游记' }}</text>
        </view>
      </view>
    </view>

    <DiarySpotPickerSheet
      :visible="editor.pickerVisible.value"
      :spots="allSpots"
      @close="editor.closePicker"
      @select-spot="editor.selectSpotForTarget"
    />

    <DiaryOutroVideoGeneratingDialog
      :visible="isOutroVideoGeneratingDialogVisible"
      @close="closeOutroVideoGeneratingDialog"
    />
  </view>
</template>

<style scoped>
.page {
  position: relative;
  height: 100vh;
  overflow: hidden;
  background:
    radial-gradient(circle at top left, rgba(150, 211, 255, 0.22), transparent 30%),
    radial-gradient(circle at top right, rgba(196, 225, 255, 0.22), transparent 28%),
    linear-gradient(180deg, var(--app-page-grad-top) 0%, var(--app-page-bg) 38%, var(--app-page-grad-bottom) 100%);
}

.page-glow {
  position: absolute;
  border-radius: 999rpx;
  filter: blur(18rpx);
  opacity: 0.7;
  pointer-events: none;
}

.page-glow-left {
  top: 160rpx;
  left: -120rpx;
  width: 320rpx;
  height: 320rpx;
  background: radial-gradient(circle, rgba(125, 188, 255, 0.38) 0%, rgba(125, 188, 255, 0) 72%);
}

.page-glow-right {
  top: 360rpx;
  right: -120rpx;
  width: 300rpx;
  height: 300rpx;
  background: radial-gradient(circle, rgba(255, 207, 153, 0.24) 0%, rgba(255, 207, 153, 0) 72%);
}

.page-grid {
  position: absolute;
  inset: 0;
  opacity: 0.24;
  background-image:
    linear-gradient(rgba(104, 146, 187, 0.08) 2rpx, transparent 2rpx),
    linear-gradient(90deg, rgba(104, 146, 187, 0.08) 2rpx, transparent 2rpx);
  background-size: 44rpx 44rpx;
  mask-image: linear-gradient(180deg, rgba(0, 0, 0, 0.22) 0%, rgba(0, 0, 0, 0) 100%);
  pointer-events: none;
}

.page-scroll {
  position: relative;
  z-index: 1;
  height: 100%;
}

.page-content {
  padding: 8rpx 28rpx calc(220rpx + env(safe-area-inset-bottom));
}

.section-head {
  margin-top: 28rpx;
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16rpx;
}

.section-title {
  display: block;
  font-family: "STZhongsong", "Songti SC", serif;
  font-size: 32rpx;
  color: var(--app-text);
}

.section-subtitle {
  display: block;
  margin-top: 10rpx;
  font-size: 22rpx;
  line-height: 1.45;
  color: var(--app-text-muted);
}

.section-chip {
  min-width: 96rpx;
  height: 52rpx;
  padding: 0 16rpx;
  border-radius: 18rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--app-surface-overlay);
  border: 2rpx solid var(--app-border);
}

.section-chip-text {
  font-size: 22rpx;
  color: var(--app-primary);
}

.review-list {
  margin-top: 20rpx;
  display: flex;
  flex-direction: column;
  gap: 18rpx;
}

.review-add-card {
  margin-top: 22rpx;
  padding: 24rpx 26rpx;
  border-radius: 30rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20rpx;
  border: 2rpx dashed rgba(120, 174, 232, 0.3);
  background: linear-gradient(135deg, var(--app-surface-elevated), var(--app-surface-panel));
}

.review-add-copy {
  min-width: 0;
  flex: 1;
}

.review-add-kicker {
  display: block;
  font-size: 20rpx;
  letter-spacing: 3rpx;
  color: var(--app-text-soft);
}

.review-add-title {
  display: block;
  margin-top: 10rpx;
  font-family: "STZhongsong", "Songti SC", serif;
  font-size: 34rpx;
  color: var(--app-text);
}

.review-add-subtitle {
  display: block;
  margin-top: 10rpx;
  font-size: 22rpx;
  line-height: 1.5;
  color: var(--app-text-muted);
}

.review-add-action {
  flex-shrink: 0;
  width: 88rpx;
  height: 88rpx;
  border-radius: 28rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--app-primary-soft);
}

.review-add-action-plus {
  font-size: 46rpx;
  line-height: 1;
  color: var(--app-primary);
}

.outro-anchor {
  margin-top: 28rpx;
  padding: 18rpx 8rpx 4rpx;
}

.outro-anchor-kicker {
  display: block;
  font-size: 20rpx;
  letter-spacing: 3rpx;
  color: var(--app-text-soft);
}

.outro-anchor-title {
  display: block;
  margin-top: 8rpx;
  font-family: "STZhongsong", "Songti SC", serif;
  font-size: 34rpx;
  color: var(--app-text);
}

.outro-anchor-subtitle {
  display: block;
  margin-top: 10rpx;
  font-size: 22rpx;
  line-height: 1.5;
  color: var(--app-text-muted);
}

.bottom-space {
  height: 60rpx;
}

.bottom-bar {
  position: fixed;
  left: 20rpx;
  right: 20rpx;
  bottom: calc(18rpx + env(safe-area-inset-bottom));
  height: 128rpx;
  z-index: 10;
  overflow: hidden;
}

.bottom-bar-bg {
  position: absolute;
  inset: 0;
  border-radius: 34rpx;
  background: var(--app-surface-overlay);
  backdrop-filter: blur(18rpx);
  box-shadow: 0 18rpx 40rpx var(--app-shadow-color);
}

.bottom-actions {
  position: relative;
  z-index: 1;
  height: 100%;
  padding: 14rpx;
  box-sizing: border-box;
  display: grid;
  grid-template-columns: 204rpx minmax(0, 1fr);
  gap: 14rpx;
}

.bottom-ghost,
.bottom-primary {
  height: 100%;
  border-radius: 28rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.bottom-ghost {
  background: var(--app-surface-panel);
}

.bottom-ghost-text {
  font-size: 24rpx;
  color: var(--app-primary);
}

.bottom-primary {
  background: linear-gradient(135deg, #3e79ad 0%, #254b72 100%);
}

.bottom-primary-text {
  font-size: 26rpx;
  color: #ffffff;
}
</style>
