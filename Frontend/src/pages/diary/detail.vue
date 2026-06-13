<script setup lang="ts">
import { computed, shallowRef } from 'vue'
import { onLoad } from '@dcloudio/uni-app'

import DiaryDetailHero from '../../components/diary/DiaryDetailHero.vue'
import DiarySpotSection from '../../components/diary/DiarySpotSection.vue'
import { getAuthToken, getCurrentUserFromStorage } from '../../utils/auth-api'
import {
  buildTravelNoteDetailFromDraft,
  createSpotReviewDraft,
  deleteTravelNoteRating,
  fetchTravelNoteDetail,
  likeTravelNote,
  loadDiaryPreviewDraft,
  rateTravelNote,
  unlikeTravelNote,
  type TravelNoteDetail,
} from '../../utils/diary-note'

const note = shallowRef<TravelNoteDetail | null>(null)
const previewMode = shallowRef(false)
const likeSubmitting = shallowRef(false)
const ratingSubmitting = shallowRef(false)

const createdAtLabel = computed(() => {
  const createdAt = note.value?.createdAt
  if (!createdAt) {
    return ''
  }

  const date = new Date(createdAt)
  if (Number.isNaN(date.getTime())) {
    return createdAt
  }

  const year = date.getFullYear()
  const month = `${date.getMonth() + 1}`.padStart(2, '0')
  const day = `${date.getDate()}`.padStart(2, '0')
  return `${year}.${month}.${day}`
})

function goBack() {
  if (getCurrentPages().length > 1) {
    uni.navigateBack()
    return
  }

  uni.switchTab({ url: '/pages/diary/index' })
}

function buildLegacyNote(options: Record<string, string | undefined>): TravelNoteDetail {
  let title = '北京一日穿梭：从校门到古建，再把山河看尽'
  let authorName = getCurrentUserFromStorage()?.nickname || '旅行用户'

  if (options.data) {
    try {
      const parsed = JSON.parse(decodeURIComponent(options.data)) as {
        title?: string
        author?: string
      }
      title = parsed.title?.trim() || title
      authorName = parsed.author?.trim() || authorName
    } catch {
      // ignore parse errors
    }
  }

  return buildTravelNoteDetailFromDraft(
    {
      title,
      coverImage: '/static/mock-diary/great-wall.jpg',
      intro: '早上从校门出发，中午把城墙和山脊走到尽头，傍晚再把节奏收进古建院落。这一段不是装饰文案，而是整篇游记的必要开场，用来先交代路线、节奏和当天最值得看的重点。',
      outro: '一天的路线不算长，但从校门、山脊到院落，节奏是完整的。傍晚回看这条线，最留下来的不是某一张照片，而是这一天从热闹到安静的收束感。',
      outroVideo: '',
      reviews: [
        {
          ...createSpotReviewDraft(1),
          spotId: 101,
          spotName: '北京邮电大学',
          score: 4,
          content: '第一站从校门开始。早晨的校园比较安静，树影把道路压出很长的斜线，适合作为这篇游记的起点。正文排版保持连贯，让读者先进入路线和当天的节奏，而不是被功能卡片打断。',
          images: ['/static/mock-diary/bupt-gate.jpg'],
          displayOrder: 1,
        },
        {
          ...createSpotReviewDraft(2),
          spotId: 102,
          spotName: '八达岭长城',
          score: 5,
          content: '从城区一路抬升到山脊，视野会突然打开。第二段开始把脚步放慢，重点写人站到城墙之后的风和坡度。图片区也按段落顺序加重，一张收路线，一张收远景，和正文一起往前推。',
          images: ['/static/mock-diary/great-wall.jpg', '/static/mock-diary/canyon-river.jpg'],
          displayOrder: 2,
        },
        {
          ...createSpotReviewDraft(3),
          spotId: 103,
          spotName: '古建院落',
          score: 4,
          content: '最后把整天的速度收进院落和细部里。到第三段，文字和图片都应该更密一点：墙面、光线、屋脊和一处安静角落，把这篇游记的尾声落稳。这样整篇读下来会更像一本攻略内页，而不是点评列表。',
          images: [
            '/static/mock-diary/palace-courtyard.jpg',
            '/static/mock-diary/bupt-gate.jpg',
            '/static/mock-diary/great-wall.jpg',
          ],
          displayOrder: 3,
        },
      ],
    },
    {
      id: 'mock-note-beijing-route',
      authorName,
      createdAt: '2026-05-06T09:30:00.000Z',
    },
  )
}

async function handleToggleLike() {
  if (!note.value || previewMode.value || likeSubmitting.value) {
    return
  }
  if (!getAuthToken()) {
    uni.showToast({
      title: '未登录无法点赞',
      icon: 'none',
    })
    return
  }

  const current = note.value
  const previousLikedByMe = current.likedByMe
  const previousLikeCount = current.likeCount
  const nextLikedByMe = !previousLikedByMe
  const nextLikeCount = Math.max(previousLikeCount + (nextLikedByMe ? 1 : -1), 0)

  note.value = {
    ...current,
    likedByMe: nextLikedByMe,
    likeCount: nextLikeCount,
  }
  likeSubmitting.value = true

  try {
    const nextState = nextLikedByMe
      ? await likeTravelNote(current.id)
      : await unlikeTravelNote(current.id)

    note.value = {
      ...current,
      likedByMe: nextState.likedByMe,
      likeCount: nextState.likeCount,
    }
  } catch (error) {
    note.value = {
      ...current,
      likedByMe: previousLikedByMe,
      likeCount: previousLikeCount,
    }
    const message = error instanceof Error ? error.message : '点赞操作失败'
    uni.showToast({
      title: message,
      icon: 'none',
    })
  } finally {
    likeSubmitting.value = false
  }
}

async function handleRate(score: number) {
  if (!note.value || previewMode.value || ratingSubmitting.value) {
    return
  }
  if (!getAuthToken()) {
    uni.showToast({
      title: '未登录无法评分',
      icon: 'none',
    })
    return
  }

  const current = note.value
  const previousMyRating = current.myRating
  const previousRatingAvg = current.ratingAvg
  const previousRatingCount = current.ratingCount

  // 乐观更新
  const newRatingCount = previousMyRating > 0 ? previousRatingCount : previousRatingCount + 1
  const newRatingAvg = newRatingCount > 0
    ? ((previousRatingAvg * previousRatingCount - previousMyRating + score) / newRatingCount)
    : score

  note.value = {
    ...current,
    myRating: score,
    ratingAvg: Math.round(newRatingAvg * 10) / 10,
    ratingCount: newRatingCount,
  }
  ratingSubmitting.value = true

  try {
    const nextState = await rateTravelNote(current.id, score)
    note.value = {
      ...current,
      myRating: nextState.myRating,
      ratingAvg: nextState.ratingAvg,
      ratingCount: nextState.ratingCount,
    }
  } catch (error) {
    note.value = {
      ...current,
      myRating: previousMyRating,
      ratingAvg: previousRatingAvg,
      ratingCount: previousRatingCount,
    }
    const message = error instanceof Error ? error.message : '评分操作失败'
    uni.showToast({
      title: message,
      icon: 'none',
    })
  } finally {
    ratingSubmitting.value = false
  }
}

async function handleCancelRating() {
  if (!note.value || previewMode.value || ratingSubmitting.value) {
    return
  }
  if (!getAuthToken()) {
    uni.showToast({
      title: '未登录无法取消评分',
      icon: 'none',
    })
    return
  }

  const current = note.value
  const previousMyRating = current.myRating
  const previousRatingAvg = current.ratingAvg
  const previousRatingCount = current.ratingCount

  // 乐观更新
  const newRatingCount = Math.max(previousRatingCount - 1, 0)
  const newRatingAvg = newRatingCount > 0
    ? ((previousRatingAvg * previousRatingCount - previousMyRating) / newRatingCount)
    : 0

  note.value = {
    ...current,
    myRating: 0,
    ratingAvg: Math.round(newRatingAvg * 10) / 10,
    ratingCount: newRatingCount,
  }
  ratingSubmitting.value = true

  try {
    const nextState = await deleteTravelNoteRating(current.id)
    note.value = {
      ...current,
      myRating: nextState.myRating,
      ratingAvg: nextState.ratingAvg,
      ratingCount: nextState.ratingCount,
    }
  } catch (error) {
    note.value = {
      ...current,
      myRating: previousMyRating,
      ratingAvg: previousRatingAvg,
      ratingCount: previousRatingCount,
    }
    const message = error instanceof Error ? error.message : '取消评分失败'
    uni.showToast({
      title: message,
      icon: 'none',
    })
  } finally {
    ratingSubmitting.value = false
  }
}

onLoad((options) => {
  const normalizedOptions = (options ?? {}) as Record<string, string | undefined>

  void (async () => {
    if (normalizedOptions.mode === 'preview') {
      const previewDraft = loadDiaryPreviewDraft()
      if (previewDraft) {
        previewMode.value = true
        note.value = buildTravelNoteDetailFromDraft(previewDraft, {
          id: 'preview-note',
          authorName: getCurrentUserFromStorage()?.nickname || '旅行用户',
        })
        return
      }
    }

    if (normalizedOptions.noteId) {
      try {
        note.value = await fetchTravelNoteDetail(normalizedOptions.noteId)
        return
      } catch (error) {
        uni.showToast({
          title: error instanceof Error ? error.message : '游记详情加载失败',
          icon: 'none',
        })
      }
    }

    note.value = buildLegacyNote(normalizedOptions)
  })()
})
</script>

<template>
  <view class="page">
    <scroll-view show-scrollbar="false" scroll-y class="page-scroll">
      <view class="page-shell">
        <DiaryDetailHero
          v-if="note"
          :title="note.title"
          :cover-image="note.coverImage"
          :author-name="note.authorName"
          :created-at-label="createdAtLabel"
          :preview-mode="previewMode"
          :like-count="note.likeCount"
          :liked-by-me="note.likedByMe"
          :like-submitting="likeSubmitting"
          :rating-avg="note.ratingAvg"
          :rating-count="note.ratingCount"
          :view-count="note.viewCount"
          :my-rating="note.myRating"
          :rating-submitting="ratingSubmitting"
          @back="goBack"
          @toggle-like="handleToggleLike"
          @rate="handleRate"
          @cancel-rating="handleCancelRating"
        />

        <view v-if="note" class="page-content">
          <view class="summary-block">
            <text class="summary-label">导语</text>
            <text class="summary-text">{{ note.intro }}</text>
          </view>

          <view class="section-list">
            <DiarySpotSection
              v-for="review in note.reviews"
              :key="review.localId"
              :section-id="`review-section-${review.localId}`"
              :display-order="review.displayOrder"
              :spot-name="review.spotName || `第 ${review.displayOrder} 站`"
              :score="review.score"
              :content="review.content"
              :images="review.images"
            />
          </view>

          <view class="ending-block">
            <text class="summary-label">结语</text>
            <text class="summary-text">{{ note.outro }}</text>

            <view v-if="note.outroVideo" class="ending-video-block">
              <video class="ending-video-player" :src="note.outroVideo" controls />
            </view>
          </view>

          <view class="bottom-space"></view>
        </view>
      </view>
    </scroll-view>
  </view>
</template>

<style scoped>
.page {
  min-height: 100vh;
  background:
    radial-gradient(circle at top right, rgba(169, 204, 238, 0.24) 0%, rgba(169, 204, 238, 0) 30%),
    radial-gradient(circle at 18% 72%, rgba(222, 236, 249, 0.22) 0%, rgba(222, 236, 249, 0) 38%),
    linear-gradient(180deg, var(--app-page-grad-top) 0%, var(--app-page-bg) 40%, var(--app-page-grad-bottom) 100%);
}

.page-scroll {
  height: 100vh;
}

.page-shell {
  min-height: 100vh;
  padding-bottom: 40rpx;
}

.page-content {
  padding: 24rpx 24rpx 0;
}

.summary-block,
.ending-block {
  margin: 0 18rpx 34rpx;
  padding: 22rpx 24rpx 24rpx;
  border-radius: 24rpx;
  background: var(--app-surface-overlay);
  border: 2rpx solid var(--app-border);
  box-shadow: 0 18rpx 42rpx var(--app-shadow-color), inset 0 1rpx 0 rgba(255, 255, 255, 0.18);
}

.summary-label {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 12rpx;
  padding: 6rpx 16rpx;
  border-radius: 999rpx;
  background: var(--app-primary-soft);
  font-size: 22rpx;
  color: var(--app-primary);
}

.summary-text {
  display: block;
  font-size: 28rpx;
  line-height: 1.92;
  color: var(--app-text);
  white-space: pre-wrap;
}

.section-list {
  display: flex;
  flex-direction: column;
  gap: 0;
}

.section-list :deep(.section + .section) {
  margin-top: 6rpx;
  padding-top: 30rpx;
  border-top: 2rpx solid var(--app-border);
}

.ending-block {
  margin-top: 12rpx;
}

.ending-video-block {
  margin-top: 20rpx;
}

.ending-video-player {
  width: 100%;
  height: 360rpx;
  border-radius: 18rpx;
  background: #000000;
}

.bottom-space {
  height: calc(24rpx + env(safe-area-inset-bottom));
}
</style>

