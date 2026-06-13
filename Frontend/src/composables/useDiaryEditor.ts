import { computed, reactive, shallowRef } from 'vue'
import type { SpotItem } from '../utils/spot-api'
import { validateDiaryOutroVideoSelection } from '../utils/diary-video.js'
import {
  cloneTravelNoteDraft,
  createSpotReviewDraft,
  type TravelNoteDraft,
} from '../utils/diary-note'

interface PreviewValidationResult {
  valid: boolean
  message: string
}

export function useDiaryEditor() {
  const draft = reactive<TravelNoteDraft>({
    title: '',
    coverImage: '',
    intro: '',
    outro: '',
    outroVideo: '',
    reviews: [createSpotReviewDraft(1)],
  })

  const pickerVisible = shallowRef(false)
  const pickerTargetReviewId = shallowRef<string | null>(null)
  const pickerMode = shallowRef<'add' | 'replace'>('add')
  const isPublishing = shallowRef(false)

  const selectedSpotIds = computed(() =>
    draft.reviews
      .map((review) => review.spotId)
      .filter((spotId): spotId is number => typeof spotId === 'number'),
  )

  const totalImageCount = computed(() =>
    draft.reviews.reduce((count, review) => count + review.images.length, draft.coverImage ? 1 : 0),
  )

  const canAddMoreReviews = computed(() => draft.reviews.length < 99)

  const isDirty = computed(() =>
    Boolean(
      draft.title.trim()
      || draft.coverImage
      || draft.intro.trim()
      || draft.outro.trim()
      || draft.outroVideo
      || draft.reviews.some((review) =>
        review.spotId !== null
        || review.score !== null
        || review.content.trim()
        || review.images.length > 0,
      ),
    ),
  )

  function normalizeDisplayOrder() {
    draft.reviews.forEach((review, index) => {
      review.displayOrder = index + 1
    })
  }

  function openAddReviewPicker() {
    if (!canAddMoreReviews.value) {
      uni.showToast({ title: '景点段落已达上限', icon: 'none' })
      return
    }

    const newReview = createSpotReviewDraft(draft.reviews.length + 1)
    draft.reviews.push(newReview)
    pickerTargetReviewId.value = newReview.localId
    pickerMode.value = 'add'
    pickerVisible.value = true
  }

  function openReplaceReviewPicker(reviewLocalId: string) {
    pickerTargetReviewId.value = reviewLocalId
    pickerMode.value = 'replace'
    pickerVisible.value = true
  }

  function closePicker() {
    const targetId = pickerTargetReviewId.value
    const lastReview = draft.reviews[draft.reviews.length - 1]
    const isNewEmptyAdd =
      pickerMode.value === 'add'
      && targetId
      && lastReview?.localId === targetId
      && !lastReview?.spotName
      && lastReview?.score === null
      && !lastReview?.content
      && lastReview?.images.length === 0

    if (isNewEmptyAdd && draft.reviews.length > 1) {
      draft.reviews.pop()
      normalizeDisplayOrder()
    }

    pickerVisible.value = false
    pickerTargetReviewId.value = null
    pickerMode.value = 'add'
  }

  function updateTitle(value: string) {
    draft.title = value
  }

  function updateIntro(value: string) {
    draft.intro = value
  }

  function updateOutro(value: string) {
    draft.outro = value
  }

  function updateReviewContent(reviewLocalId: string, value: string) {
    const review = draft.reviews.find((item) => item.localId === reviewLocalId)
    if (!review) {
      return
    }

    review.content = value
  }

  function updateReviewScore(reviewLocalId: string, value: number) {
    const review = draft.reviews.find((item) => item.localId === reviewLocalId)
    if (!review || value < 1 || value > 5) {
      return
    }

    review.score = value
  }

  function chooseCoverImage() {
    uni.chooseImage({
      count: 1,
      sizeType: ['compressed'],
      success: (res) => {
        draft.coverImage = res.tempFilePaths[0] ?? ''
      },
    })
  }

  function removeCoverImage() {
    draft.coverImage = ''
  }

  function chooseOutroVideo() {
    uni.chooseVideo({
      compressed: true,
      sourceType: ['album', 'camera'],
      success: (res) => {
        const validation = validateDiaryOutroVideoSelection({
          path: res.tempFilePath,
          sizeBytes: res.size,
          durationSeconds: res.duration,
        })

        if (!validation.valid) {
          uni.showToast({ title: validation.message, icon: 'none' })
          return
        }

        draft.outroVideo = res.tempFilePath
      },
    })
  }

  function removeOutroVideo() {
    draft.outroVideo = ''
  }

  function setOutroVideo(path: string) {
    draft.outroVideo = typeof path === 'string' ? path : ''
  }

  function addReviewImages(reviewLocalId: string) {
    const review = draft.reviews.find((item) => item.localId === reviewLocalId)
    if (!review) {
      return
    }

    const remaining = Math.max(0, 9 - review.images.length)
    if (!remaining) {
      uni.showToast({ title: '单个景点最多 9 张图', icon: 'none' })
      return
    }

    uni.chooseImage({
      count: remaining,
      sizeType: ['compressed'],
      success: (res) => {
        review.images = [...review.images, ...res.tempFilePaths].slice(0, 9)
      },
    })
  }

  function removeReviewImage(reviewLocalId: string, imageIndex: number) {
    const review = draft.reviews.find((item) => item.localId === reviewLocalId)
    if (!review) {
      return
    }

    review.images = review.images.filter((_, index) => index !== imageIndex)
  }

  function moveReviewUp(reviewLocalId: string) {
    const currentIndex = draft.reviews.findIndex((item) => item.localId === reviewLocalId)
    if (currentIndex <= 0) {
      return
    }

    const [review] = draft.reviews.splice(currentIndex, 1)
    draft.reviews.splice(currentIndex - 1, 0, review)
    normalizeDisplayOrder()
  }

  function moveReviewDown(reviewLocalId: string) {
    const currentIndex = draft.reviews.findIndex((item) => item.localId === reviewLocalId)
    if (currentIndex === -1 || currentIndex >= draft.reviews.length - 1) {
      return
    }

    const [review] = draft.reviews.splice(currentIndex, 1)
    draft.reviews.splice(currentIndex + 1, 0, review)
    normalizeDisplayOrder()
  }

  function removeReview(reviewLocalId: string) {
    if (draft.reviews.length === 1) {
      draft.reviews[0] = createSpotReviewDraft(1)
      return
    }

    const nextReviews = draft.reviews.filter((item) => item.localId !== reviewLocalId)
    draft.reviews.splice(0, draft.reviews.length, ...nextReviews)
    normalizeDisplayOrder()
  }

  function selectSpotForTarget(spot: SpotItem): boolean {
    const targetId = pickerTargetReviewId.value
    if (!targetId) {
      return false
    }

    const duplicateReview = draft.reviews.find((review) => review.localId !== targetId && review.spotId === spot.id)
    if (duplicateReview) {
      uni.showToast({
        title: '该景点已添加到本篇游记，请勿重复选择',
        icon: 'none',
      })
      return false
    }

    const targetReview = draft.reviews.find((review) => review.localId === targetId)
    if (!targetReview) {
      return false
    }

    targetReview.spotId = spot.id
    targetReview.spotName = spot.name
    closePicker()
    return true
  }

  function validateBeforePreview(): PreviewValidationResult {
    if (!draft.title.trim()) {
      return { valid: false, message: '请先填写游记标题' }
    }

    if (!draft.coverImage) {
      return { valid: false, message: '请先上传封面图' }
    }

    if (!draft.intro.trim()) {
      return { valid: false, message: '请先填写导语' }
    }

    if (!draft.reviews.length || draft.reviews.every((review) => !review.spotId)) {
      return { valid: false, message: '请至少添加一个景点段落' }
    }

    for (const review of draft.reviews) {
      if (!review.spotId || !review.spotName) {
        return { valid: false, message: `请先为第 ${review.displayOrder} 段选择景点` }
      }

      if (review.score === null) {
        return { valid: false, message: `请为 ${review.spotName} 补充评分` }
      }

      if (!review.content.trim()) {
        return { valid: false, message: `请先填写 ${review.spotName} 的内容` }
      }
    }

    if (!draft.outro.trim()) {
      return { valid: false, message: '请先填写结语' }
    }

    return { valid: true, message: '' }
  }

  function createDraftSnapshot(): TravelNoteDraft {
    return cloneTravelNoteDraft(draft)
  }

  function replaceDraft(nextDraft: TravelNoteDraft): void {
    const clonedDraft = cloneTravelNoteDraft(nextDraft)
    draft.title = clonedDraft.title
    draft.coverImage = clonedDraft.coverImage
    draft.intro = clonedDraft.intro
    draft.outro = clonedDraft.outro
    draft.outroVideo = clonedDraft.outroVideo
    draft.reviews.splice(0, draft.reviews.length, ...clonedDraft.reviews)
    normalizeDisplayOrder()
  }

  function setPublishing(value: boolean) {
    isPublishing.value = value
  }

  return {
    draft,
    pickerVisible,
    pickerMode,
    selectedSpotIds,
    totalImageCount,
    isDirty,
    isPublishing,
    chooseCoverImage,
    removeCoverImage,
    chooseOutroVideo,
    removeOutroVideo,
    setOutroVideo,
    updateTitle,
    updateIntro,
    updateOutro,
    updateReviewContent,
    updateReviewScore,
    addReviewImages,
    removeReviewImage,
    moveReviewUp,
    moveReviewDown,
    removeReview,
    openAddReviewPicker,
    openReplaceReviewPicker,
    closePicker,
    selectSpotForTarget,
    validateBeforePreview,
    createDraftSnapshot,
    replaceDraft,
    setPublishing,
  }
}
