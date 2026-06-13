import { buildApiUrl } from './api-base'
import { clearAuthSession, getAuthToken, type ApiResponse } from './auth-api'
import { shouldUploadDiaryVideo } from './diary-video.js'

export interface SpotReviewDraft {
  localId: string
  spotId: number | null
  spotName: string
  navigationId?: number | null
  internalPointId?: number | null
  internalPointName?: string
  score: number | null
  content: string
  images: string[]
  displayOrder: number
}

export interface TravelNoteDraft {
  title: string
  coverImage: string
  intro: string
  outro: string
  outroVideo: string
  reviews: SpotReviewDraft[]
}

export interface TravelNoteSummary {
  id: string
  title: string
  coverImage: string
  spotCount: number
  likeCount: number
  likedByMe: boolean
  createdAt: string
  authorName: string
}

export interface TravelNotePage {
  page: number
  pageSize: number
  total: number
  items: TravelNoteSummary[]
}

export interface TravelNoteDetail {
  id: string
  title: string
  coverImage: string
  intro: string
  outro: string
  outroVideo: string
  authorName: string
  likeCount: number
  likedByMe: boolean
  ratingAvg: number
  ratingCount: number
  viewCount: number
  myRating: number
  createdAt: string
  reviews: SpotReviewDraft[]
}

export interface TravelNoteLikeState {
  noteId: string
  likeCount: number
  likedByMe: boolean
}

export interface TravelNoteRatingState {
  noteId: string
  ratingAvg: number
  ratingCount: number
  myRating: number
}

export interface DiaryAiReviewRequest {
  localId: string
  spotId: number
  spotName: string
  internalPointName?: string
  displayOrder: number
}

export interface DiaryAiReviewResult {
  localId: string
  content: string
}

interface TravelNoteAuthorApi {
  userId: number
  nickname: string
}

interface TravelNoteReviewApi {
  id: number
  spotId: number
  spotName: string
  navigationId?: number | null
  internalPointId?: number | null
  internalPointName?: string | null
  score: number
  content: string
  images: string[]
  displayOrder: number
}

interface TravelNoteDetailApi {
  id: number
  title: string
  coverImage: string
  intro: string
  outro: string
  outroVideo?: string
  author: TravelNoteAuthorApi
  createdAt: string
  likeCount?: number
  likedByMe?: boolean
  ratingAvg?: number
  ratingCount?: number
  viewCount?: number
  myRating?: number
  reviews: TravelNoteReviewApi[]
}

interface TravelNoteSummaryApi {
  id: number
  title: string
  coverImage: string
  spotCount: number
  createdAt: string
  likeCount?: number
  likedByMe?: boolean
  author?: TravelNoteAuthorApi
}

interface TravelNoteLikeStateApi {
  noteId: number
  likeCount: number
  likedByMe: boolean
}

interface TravelNoteRatingStateApi {
  noteId: number
  ratingAvg: number
  ratingCount: number
  myRating: number
}

interface TravelNoteListApi {
  page: number
  pageSize: number
  total: number
  items: TravelNoteSummaryApi[]
}

interface UploadDiaryImageApi {
  url: string
}

interface UploadDiaryVideoApi {
  url: string
}

interface DiaryAiGenerateApi {
  reviews: DiaryAiReviewResult[]
}

const DIARY_PREVIEW_KEY = 'diaryPreviewDraft'
const DIARY_TRIP_DRAFT_KEY = 'diaryTripDraft'
export const PUBLIC_TRAVEL_NOTES_PAGE_SIZE = 20

function request<T>(
  path: string,
  options: {
    method?: 'GET' | 'POST' | 'DELETE'
    data?: Record<string, unknown>
    token?: string
  } = {},
): Promise<ApiResponse<T>> {
  const { method = 'GET', data, token } = options
  return new Promise((resolve, reject) => {
    uni.request({
      url: buildApiUrl(path),
      method,
      data,
      header: token ? { Authorization: token } : undefined,
      success: (response) => resolve(response.data as ApiResponse<T>),
      fail: () => reject(new Error('网络请求失败')),
    })
  })
}

function normalizeScore(score: unknown): number | null {
  if (typeof score !== 'number' || !Number.isInteger(score)) {
    return null
  }

  if (score < 1 || score > 5) {
    return null
  }

  return score
}

function normalizeLikeCount(value: unknown): number {
  if (typeof value !== 'number' || !Number.isFinite(value) || value < 0) {
    return 0
  }
  return Math.floor(value)
}

function createLocalId(prefix: string): string {
  return `${prefix}-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`
}

function isServerMediaPath(path: string): boolean {
  return path.startsWith('/comment-img/') || path.startsWith('/comment-video/')
}

function resolveDiaryMediaUrl(path: string): string {
  if (!path) {
    return ''
  }

  if (isServerMediaPath(path)) {
    return buildApiUrl(path)
  }

  return path
}

function normalizeReview(review: SpotReviewDraft): SpotReviewDraft {
  return {
    ...review,
    navigationId: review.navigationId ?? null,
    internalPointId: review.internalPointId ?? null,
    internalPointName: review.internalPointName || '',
    score: normalizeScore(review.score),
    images: Array.isArray(review.images) ? [...review.images] : [],
  }
}

function cloneReviews(reviews: SpotReviewDraft[]): SpotReviewDraft[] {
  return reviews.map((review) => normalizeReview(review))
}

export function createMockCoverGradient(seed: string): string {
  const normalizedSeed = seed.trim() || 'travel'
  const codeSum = normalizedSeed
    .split('')
    .reduce((sum, char) => sum + char.charCodeAt(0), 0)

  const hueA = codeSum % 360
  const hueB = (codeSum + 58) % 360
  const hueC = (codeSum + 126) % 360

  return `linear-gradient(135deg, hsl(${hueA} 70% 86%) 0%, hsl(${hueB} 64% 78%) 52%, hsl(${hueC} 58% 70%) 100%)`
}

export function createSpotReviewDraft(displayOrder: number): SpotReviewDraft {
  return {
    localId: createLocalId('review'),
    spotId: null,
    spotName: '',
    navigationId: null,
    internalPointId: null,
    internalPointName: '',
    score: null,
    content: '',
    images: [],
    displayOrder,
  }
}

export function cloneTravelNoteDraft(draft: TravelNoteDraft): TravelNoteDraft {
  return {
    title: draft.title,
    coverImage: draft.coverImage,
    intro: draft.intro,
    outro: draft.outro,
    outroVideo: draft.outroVideo || '',
    reviews: cloneReviews(draft.reviews),
  }
}

export function buildTravelNoteDetailFromDraft(
  draft: TravelNoteDraft,
  options: {
    id?: string
    authorName: string
    createdAt?: string
  },
): TravelNoteDetail {
  return {
    id: options.id ?? createLocalId('note'),
    title: draft.title.trim(),
    coverImage: draft.coverImage,
    intro: draft.intro.trim(),
    outro: draft.outro.trim(),
    outroVideo: draft.outroVideo,
    authorName: options.authorName,
    likeCount: 0,
    likedByMe: false,
    ratingAvg: 0,
    ratingCount: 0,
    viewCount: 0,
    myRating: 0,
    createdAt: options.createdAt ?? new Date().toISOString(),
    reviews: cloneReviews(draft.reviews),
  }
}

export function saveDiaryPreviewDraft(draft: TravelNoteDraft): void {
  try {
    uni.setStorageSync(DIARY_PREVIEW_KEY, cloneTravelNoteDraft(draft))
  } catch {
    // ignore storage errors
  }
}

export function loadDiaryPreviewDraft(): TravelNoteDraft | null {
  try {
    const value = uni.getStorageSync(DIARY_PREVIEW_KEY) as TravelNoteDraft | null
    if (
      !value
      || typeof value.title !== 'string'
      || typeof value.intro !== 'string'
      || typeof value.outro !== 'string'
      || !Array.isArray(value.reviews)
    ) {
      return null
    }
    return cloneTravelNoteDraft(value)
  } catch {
    return null
  }
}

export function clearDiaryPreviewDraft(): void {
  try {
    uni.removeStorageSync(DIARY_PREVIEW_KEY)
  } catch {
    // ignore storage errors
  }
}

export function saveDiaryTripDraft(draft: TravelNoteDraft): void {
  try {
    uni.setStorageSync(DIARY_TRIP_DRAFT_KEY, cloneTravelNoteDraft(draft))
  } catch {
    // ignore storage errors
  }
}

export function loadDiaryTripDraft(): TravelNoteDraft | null {
  try {
    const value = uni.getStorageSync(DIARY_TRIP_DRAFT_KEY) as TravelNoteDraft | null
    if (
      !value
      || typeof value.title !== 'string'
      || typeof value.intro !== 'string'
      || typeof value.outro !== 'string'
      || !Array.isArray(value.reviews)
    ) {
      return null
    }
    return cloneTravelNoteDraft(value)
  } catch {
    return null
  }
}

export function clearDiaryTripDraft(): void {
  try {
    uni.removeStorageSync(DIARY_TRIP_DRAFT_KEY)
  } catch {
    // ignore storage errors
  }
}

function mapTravelNoteReviewFromApi(review: TravelNoteReviewApi): SpotReviewDraft {
  return {
    localId: `review-${review.id}`,
    spotId: review.spotId,
    spotName: review.spotName,
    navigationId: review.navigationId ?? review.spotId,
    internalPointId: review.internalPointId ?? null,
    internalPointName: review.internalPointName ?? '',
    score: normalizeScore(review.score),
    content: review.content,
    images: (review.images || []).map((image) => resolveDiaryMediaUrl(image)),
    displayOrder: review.displayOrder,
  }
}

function mapTravelNoteDetailFromApi(note: TravelNoteDetailApi): TravelNoteDetail {
  return {
    id: String(note.id),
    title: note.title,
    coverImage: resolveDiaryMediaUrl(note.coverImage),
    intro: note.intro,
    outro: note.outro,
    outroVideo: resolveDiaryMediaUrl(note.outroVideo ?? ''),
    authorName: note.author?.nickname || '旅行用户',
    likeCount: normalizeLikeCount(note.likeCount),
    likedByMe: Boolean(note.likedByMe),
    ratingAvg: typeof note.ratingAvg === 'number' ? note.ratingAvg : 0,
    ratingCount: typeof note.ratingCount === 'number' ? note.ratingCount : 0,
    viewCount: typeof note.viewCount === 'number' ? note.viewCount : 0,
    myRating: typeof note.myRating === 'number' ? note.myRating : 0,
    createdAt: note.createdAt,
    reviews: (note.reviews || []).map((review) => mapTravelNoteReviewFromApi(review)),
  }
}

function mapTravelNoteSummaryFromApi(item: TravelNoteSummaryApi): TravelNoteSummary {
  return {
    id: String(item.id),
    title: item.title,
    coverImage: resolveDiaryMediaUrl(item.coverImage),
    spotCount: item.spotCount,
    likeCount: normalizeLikeCount(item.likeCount),
    likedByMe: Boolean(item.likedByMe),
    createdAt: item.createdAt,
    authorName: item.author?.nickname || '旅行用户',
  }
}

function mapTravelNoteLikeStateFromApi(payload: TravelNoteLikeStateApi): TravelNoteLikeState {
  return {
    noteId: String(payload.noteId),
    likeCount: normalizeLikeCount(payload.likeCount),
    likedByMe: Boolean(payload.likedByMe),
  }
}

function mapTravelNoteRatingStateFromApi(payload: TravelNoteRatingStateApi): TravelNoteRatingState {
  return {
    noteId: String(payload.noteId),
    ratingAvg: typeof payload.ratingAvg === 'number' ? payload.ratingAvg : 0,
    ratingCount: typeof payload.ratingCount === 'number' ? payload.ratingCount : 0,
    myRating: typeof payload.myRating === 'number' ? payload.myRating : 0,
  }
}

function ensureToken(): string {
  const token = getAuthToken()
  if (!token) {
    throw new Error('请先登录')
  }
  return token
}

function getOptionalToken(): string {
  return getAuthToken()
}

function handleUnauthorized(code: number): void {
  if (code === 401) {
    clearAuthSession()
  }
}

async function uploadDiaryImage(filePath: string, usage: 'cover' | 'review'): Promise<string> {
  const token = ensureToken()

  return new Promise((resolve, reject) => {
    uni.uploadFile({
      url: buildApiUrl('/api/travel-notes/images'),
      filePath,
      name: 'file',
      formData: { usage },
      header: { Authorization: token },
      success: (response) => {
        try {
          const parsed = JSON.parse(response.data) as ApiResponse<UploadDiaryImageApi>
          if (parsed.code !== 200 || !parsed.data?.url) {
            handleUnauthorized(parsed.code)
            reject(new Error(parsed.message || '图片上传失败'))
            return
          }
          resolve(parsed.data.url)
        } catch {
          reject(new Error('图片上传失败'))
        }
      },
      fail: () => reject(new Error('图片上传失败')),
    })
  })
}

async function uploadDiaryVideo(filePath: string): Promise<string> {
  const token = ensureToken()

  return new Promise((resolve, reject) => {
    uni.uploadFile({
      url: buildApiUrl('/api/travel-notes/videos'),
      filePath,
      name: 'file',
      header: { Authorization: token },
      success: (response) => {
        try {
          const parsed = JSON.parse(response.data) as ApiResponse<UploadDiaryVideoApi>
          if (parsed.code !== 200 || !parsed.data?.url) {
            handleUnauthorized(parsed.code)
            reject(new Error(parsed.message || '视频上传失败'))
            return
          }
          resolve(parsed.data.url)
        } catch {
          reject(new Error('视频上传失败'))
        }
      },
      fail: () => reject(new Error('视频上传失败')),
    })
  })
}

async function uploadIfNeeded(path: string, usage: 'cover' | 'review'): Promise<string> {
  if (!path || isServerMediaPath(path) || /^https?:\/\//.test(path)) {
    return path
  }
  return uploadDiaryImage(path, usage)
}

async function uploadVideoIfNeeded(path: string): Promise<string> {
  if (!shouldUploadDiaryVideo(path)) {
    return path
  }
  return uploadDiaryVideo(path)
}

async function uploadDraftAssets(draft: TravelNoteDraft): Promise<TravelNoteDraft> {
  const nextDraft = cloneTravelNoteDraft(draft)
  nextDraft.coverImage = await uploadIfNeeded(nextDraft.coverImage, 'cover')

  for (const review of nextDraft.reviews) {
    const nextImages: string[] = []
    for (const image of review.images) {
      nextImages.push(await uploadIfNeeded(image, 'review'))
    }
    review.images = nextImages
  }

  nextDraft.outroVideo = await uploadVideoIfNeeded(nextDraft.outroVideo)

  return nextDraft
}

export async function generateDiaryReviewContent(payload: {
  title?: string
  intro?: string
  reviews: DiaryAiReviewRequest[]
}): Promise<DiaryAiReviewResult[]> {
  const token = ensureToken()
  const res = await request<DiaryAiGenerateApi>('/api/auth/me/travel-notes/ai-review-content', {
    method: 'POST',
    token,
    data: {
      title: payload.title?.trim() || '',
      intro: payload.intro?.trim() || '',
      reviews: payload.reviews.map((review) => ({
        localId: review.localId,
        spotId: review.spotId,
        spotName: review.spotName,
        internalPointName: review.internalPointName || undefined,
        displayOrder: review.displayOrder,
      })),
    },
  })

  if (res.code !== 200 || !res.data) {
    handleUnauthorized(res.code)
    throw new Error(res.message || 'AI 文案生成失败')
  }

  return Array.isArray(res.data.reviews)
    ? res.data.reviews
        .filter((review) => typeof review?.localId === 'string' && typeof review?.content === 'string' && review.content.trim())
        .map((review) => ({
          localId: review.localId,
          content: review.content.trim(),
        }))
    : []
}

export async function publishDiaryNote(draft: TravelNoteDraft): Promise<TravelNoteDetail> {
  const token = ensureToken()
  const uploadedDraft = await uploadDraftAssets(draft)

  const res = await request<TravelNoteDetailApi>('/api/auth/me/travel-notes', {
    method: 'POST',
    token,
    data: {
      title: uploadedDraft.title.trim(),
      coverImage: uploadedDraft.coverImage,
      intro: uploadedDraft.intro.trim(),
      outro: uploadedDraft.outro.trim(),
      outroVideo: uploadedDraft.outroVideo,
      reviews: uploadedDraft.reviews.map((review) => ({
        spotId: review.spotId,
        navigationId: review.navigationId ?? review.spotId,
        internalPointId: review.internalPointId ?? undefined,
        internalPointName: review.internalPointName || undefined,
        score: review.score,
        content: review.content.trim(),
        images: [...review.images],
        displayOrder: review.displayOrder,
      })),
    },
  })

  if (res.code !== 200 || !res.data) {
    handleUnauthorized(res.code)
    throw new Error(res.message || '游记发布失败')
  }

  return mapTravelNoteDetailFromApi(res.data)
}

export async function fetchMyTravelNotes(page: number = 1, pageSize: number = 10): Promise<TravelNoteSummary[]> {
  const token = ensureToken()
  const res = await request<TravelNoteListApi>('/api/auth/me/travel-notes', {
    method: 'GET',
    token,
    data: { page, pageSize },
  })

  if (res.code !== 200 || !res.data) {
    handleUnauthorized(res.code)
    throw new Error(res.message || '游记列表加载失败')
  }

  return (res.data.items || []).map((item) => ({
    ...mapTravelNoteSummaryFromApi(item),
    authorName: '我',
  }))
}

export async function fetchLikedTravelNotes(page: number = 1, pageSize: number = 10): Promise<TravelNoteSummary[]> {
  const token = ensureToken()
  const res = await request<TravelNoteListApi>('/api/auth/me/liked-travel-notes', {
    method: 'GET',
    token,
    data: { page, pageSize },
  })

  if (res.code !== 200 || !res.data) {
    handleUnauthorized(res.code)
    throw new Error(res.message || '点赞游记列表加载失败')
  }

  return (res.data.items || []).map((item) => mapTravelNoteSummaryFromApi(item))
}

export async function fetchPublicTravelNotesPage(
  page: number = 1,
  pageSize: number = PUBLIC_TRAVEL_NOTES_PAGE_SIZE,
): Promise<TravelNotePage> {
  const token = getOptionalToken()
  const res = await request<TravelNoteListApi>('/api/travel-notes', {
    method: 'GET',
    data: { page, pageSize },
    token: token || undefined,
  })

  if (res.code !== 200 || !res.data) {
    handleUnauthorized(res.code)
    throw new Error(res.message || '游记列表加载失败')
  }

  return {
    page: res.data.page,
    pageSize: res.data.pageSize,
    total: res.data.total,
    items: (res.data.items || []).map((item) => mapTravelNoteSummaryFromApi(item)),
  }
}

export async function fetchPublicTravelNotes(
  page: number = 1,
  pageSize: number = PUBLIC_TRAVEL_NOTES_PAGE_SIZE,
): Promise<TravelNoteSummary[]> {
  return (await fetchPublicTravelNotesPage(page, pageSize)).items
}

export async function fetchTravelNoteDetail(noteId: string): Promise<TravelNoteDetail> {
  const normalizedNoteId = Number(noteId)
  if (!Number.isInteger(normalizedNoteId) || normalizedNoteId <= 0) {
    throw new Error('游记不存在')
  }

  const token = getOptionalToken()
  const res = await request<TravelNoteDetailApi>(`/api/travel-notes/${normalizedNoteId}`, {
    token: token || undefined,
  })
  if (res.code !== 200 || !res.data) {
    handleUnauthorized(res.code)
    throw new Error(res.message || '游记详情加载失败')
  }

  return mapTravelNoteDetailFromApi(res.data)
}

export async function likeTravelNote(noteId: string): Promise<TravelNoteLikeState> {
  const normalizedNoteId = Number(noteId)
  if (!Number.isInteger(normalizedNoteId) || normalizedNoteId <= 0) {
    throw new Error('游记不存在')
  }

  const token = getAuthToken()
  if (!token) {
    throw new Error('未登录无法点赞')
  }
  const res = await request<TravelNoteLikeStateApi>(`/api/travel-notes/${normalizedNoteId}/likes`, {
    method: 'POST',
    token,
  })
  if (res.code !== 200 || !res.data) {
    handleUnauthorized(res.code)
    throw new Error(res.message || '点赞失败')
  }

  return mapTravelNoteLikeStateFromApi(res.data)
}

export async function unlikeTravelNote(noteId: string): Promise<TravelNoteLikeState> {
  const normalizedNoteId = Number(noteId)
  if (!Number.isInteger(normalizedNoteId) || normalizedNoteId <= 0) {
    throw new Error('游记不存在')
  }

  const token = getAuthToken()
  if (!token) {
    throw new Error('未登录无法点赞')
  }
  const res = await request<TravelNoteLikeStateApi>(`/api/travel-notes/${normalizedNoteId}/likes`, {
    method: 'DELETE',
    token,
  })
  if (res.code !== 200 || !res.data) {
    handleUnauthorized(res.code)
    throw new Error(res.message || '取消点赞失败')
  }

  return mapTravelNoteLikeStateFromApi(res.data)
}

export async function rateTravelNote(noteId: string, score: number): Promise<TravelNoteRatingState> {
  const normalizedNoteId = Number(noteId)
  if (!Number.isInteger(normalizedNoteId) || normalizedNoteId <= 0) {
    throw new Error('游记不存在')
  }

  if (!Number.isInteger(score) || score < 1 || score > 5) {
    throw new Error('评分必须是1-5之间的整数')
  }

  const token = getAuthToken()
  if (!token) {
    throw new Error('未登录无法评分')
  }
  const res = await request<TravelNoteRatingStateApi>(`/api/travel-notes/${normalizedNoteId}/ratings`, {
    method: 'POST',
    token,
    data: { score },
  })
  if (res.code !== 200 || !res.data) {
    handleUnauthorized(res.code)
    throw new Error(res.message || '评分失败')
  }

  return mapTravelNoteRatingStateFromApi(res.data)
}

export async function deleteTravelNoteRating(noteId: string): Promise<TravelNoteRatingState> {
  const normalizedNoteId = Number(noteId)
  if (!Number.isInteger(normalizedNoteId) || normalizedNoteId <= 0) {
    throw new Error('游记不存在')
  }

  const token = getAuthToken()
  if (!token) {
    throw new Error('未登录无法取消评分')
  }
  const res = await request<TravelNoteRatingStateApi>(`/api/travel-notes/${normalizedNoteId}/ratings`, {
    method: 'DELETE',
    token,
  })
  if (res.code !== 200 || !res.data) {
    handleUnauthorized(res.code)
    throw new Error(res.message || '取消评分失败')
  }

  return mapTravelNoteRatingStateFromApi(res.data)
}

export async function deleteTravelNote(noteId: string): Promise<void> {
  const normalizedNoteId = Number(noteId)
  if (!Number.isInteger(normalizedNoteId) || normalizedNoteId <= 0) {
    throw new Error('游记不存在')
  }

  const token = ensureToken()
  const res = await request<{ id: number, deleted: boolean }>(`/api/auth/me/travel-notes/${normalizedNoteId}`, {
    method: 'DELETE',
    token,
  })

  if (res.code !== 200 || !res.data?.deleted) {
    handleUnauthorized(res.code)
    throw new Error(res.message || '删除游记失败')
  }
}

export interface TravelNoteSearchResult {
  keyword: string
  page: number
  pageSize: number
  total: number
  items: TravelNoteSummary[]
}

interface TravelNoteSearchApi {
  keyword: string
  page: number
  pageSize: number
  total: number
  items: TravelNoteSummaryApi[]
}

interface SpotTravelNotesApi {
  spotId: number
  page: number
  pageSize: number
  total: number
  items: TravelNoteSummaryApi[]
}

export async function searchTravelNotes(
  keyword: string,
  page: number = 1,
  pageSize: number = 10,
): Promise<TravelNoteSearchResult> {
  if (!keyword || !keyword.trim()) {
    throw new Error('请输入搜索关键词')
  }

  const token = getOptionalToken()
  const res = await request<TravelNoteSearchApi>('/api/travel-notes/search', {
    method: 'GET',
    data: { keyword: keyword.trim(), page, pageSize },
    token: token || undefined,
  })

  if (res.code !== 200 || !res.data) {
    handleUnauthorized(res.code)
    throw new Error(res.message || '搜索失败')
  }

  return {
    keyword: res.data.keyword,
    page: res.data.page,
    pageSize: res.data.pageSize,
    total: res.data.total,
    items: (res.data.items || []).map((item) => mapTravelNoteSummaryFromApi(item)),
  }
}

export async function fetchTravelNotesBySpot(
  spotId: number,
  page: number = 1,
  pageSize: number = 10,
): Promise<TravelNotePage> {
  if (!Number.isInteger(spotId) || spotId <= 0) {
    throw new Error('景点不存在')
  }

  const token = getOptionalToken()
  const res = await request<SpotTravelNotesApi>(`/api/spots/${spotId}/travel-notes`, {
    method: 'GET',
    data: { page, pageSize },
    token: token || undefined,
  })

  if (res.code !== 200 || !res.data) {
    handleUnauthorized(res.code)
    throw new Error(res.message || '获取景点游记失败')
  }

  return {
    page: res.data.page,
    pageSize: res.data.pageSize,
    total: res.data.total,
    items: (res.data.items || []).map((item) => mapTravelNoteSummaryFromApi(item)),
  }
}
