export const MAX_ANIMATION_PHOTOS = 6

export type AnimationGenerationMode = 'local-smart' | 'cloud-aigc'

export type AnimationPhotoSource = 'cover' | 'review' | 'local'

export interface AnimationSourcePhoto {
  id: string
  src: string
  source: AnimationPhotoSource
  spotName?: string
  width?: number
  height?: number
}

export interface AnimationImageFeatures {
  tags: string[]
  tone: 'daylight' | 'night' | 'campus' | 'nature' | 'heritage' | 'city'
  subjectHint: string
  energy: number
}

export interface AnimationStoryboardBeat {
  title: string
  caption: string
  tags: string[]
}

export interface AnimationMotionPlan {
  name: 'push-in' | 'drift-left' | 'drift-right' | 'rise-up' | 'float-zoom' | 'cinematic-pan'
  scaleFrom: number
  scaleTo: number
  translateX: number
  translateY: number
  glow: number
}

export interface AnimationScene {
  id: string
  index: number
  sourcePhoto: AnimationSourcePhoto
  features: AnimationImageFeatures
  title: string
  caption: string
  tags: string[]
  stylePrompt: string
  motion: AnimationMotionPlan
  filterClass: string
  durationMs: number
}

export interface AnimationPreviewDraft {
  mode: AnimationGenerationMode
  scenes: AnimationScene[]
  totalDurationMs: number
  modelHint: string
}

const CAMPUS_KEYWORDS = ['campus', 'school', 'university', 'college', 'bupt', 'gate', 'library', 'classroom', '校园', '大学', '学校', '校门', '图书馆']
const NATURE_KEYWORDS = ['garden', 'park', 'lake', 'mountain', 'river', 'forest', 'tree', 'flower', '园', '湖', '山', '河', '森林']
const HERITAGE_KEYWORDS = ['palace', 'temple', 'museum', 'wall', 'heritage', 'courtyard', '故宫', '长城', '寺', '博物馆', '古', '宫']
const NIGHT_KEYWORDS = ['night', 'evening', 'light', 'neon', '夜', '灯', '晚']
const CITY_KEYWORDS = ['street', 'city', 'mall', 'metro', 'road', 'tower', '街', '城', '路', '塔']

function normalizeText(value: string): string {
  return value.trim().toLowerCase()
}

function includesAny(value: string, keywords: string[]): boolean {
  return keywords.some((keyword) => value.includes(keyword.toLowerCase()))
}

function unique(values: string[]): string[] {
  return Array.from(new Set(values.filter(Boolean)))
}

function getPhotoText(photo: AnimationSourcePhoto): string {
  return normalizeText(`${photo.src} ${photo.spotName ?? ''}`)
}

export function extractImageFeatures(photo: AnimationSourcePhoto, index: number): AnimationImageFeatures {
  const text = getPhotoText(photo)
  const tags: string[] = []
  let tone: AnimationImageFeatures['tone'] = 'daylight'
  let subjectHint = photo.spotName?.trim() || '旅途定格'

  if (photo.source === 'cover') {
    tags.push('封面主视觉')
  }
  if (includesAny(text, CAMPUS_KEYWORDS)) {
    tags.push('校园光影')
    tone = 'campus'
    subjectHint = photo.spotName?.trim() || '校园光影'
  }
  if (includesAny(text, NATURE_KEYWORDS)) {
    tags.push('自然风光')
    tone = tone === 'daylight' ? 'nature' : tone
    subjectHint = photo.spotName?.trim() || subjectHint
  }
  if (includesAny(text, HERITAGE_KEYWORDS)) {
    tags.push('人文建筑')
    tone = tone === 'daylight' ? 'heritage' : tone
    subjectHint = photo.spotName?.trim() || subjectHint
  }
  if (includesAny(text, CITY_KEYWORDS)) {
    tags.push('城市漫游')
    tone = tone === 'daylight' ? 'city' : tone
  }
  if (includesAny(text, NIGHT_KEYWORDS)) {
    tags.push('夜游氛围')
    tone = 'night'
  }
  if (!tags.length) {
    tags.push(index === 0 ? '旅途开场' : '旅途定格')
  }

  return {
    tags: unique(tags).slice(0, 3),
    tone,
    subjectHint,
    energy: 0.62 + ((index % 4) * 0.08),
  }
}

export function generateStoryboard(
  photo: AnimationSourcePhoto,
  features: AnimationImageFeatures,
  index: number,
  total: number,
): AnimationStoryboardBeat {
  const sceneNumber = index + 1
  const title = total === 1 ? '第 1 幕 独家旅行动画' : `第 ${sceneNumber} 幕 ${features.subjectHint}`
  const captionSubject = photo.spotName?.trim() || features.subjectHint
  const caption = sceneNumber === 1
    ? `${captionSubject} 作为开场镜头，生成动漫旅行短片的第一帧记忆。`
    : `${captionSubject} 接入第 ${sceneNumber} 段分镜，让照片沿着游记顺序动起来。`

  return {
    title,
    caption,
    tags: unique([...features.tags, total > 1 ? '智能分镜' : '单图运镜']).slice(0, 4),
  }
}

export function generateStylePrompt(features: AnimationImageFeatures, beat: AnimationStoryboardBeat): string {
  const tonePromptMap: Record<AnimationImageFeatures['tone'], string> = {
    daylight: 'bright daylight, clean sky, soft cinematic glow',
    night: 'night travel atmosphere, neon rim light, dreamy highlights',
    campus: 'youth campus memory, warm sunlight, fresh documentary anime',
    nature: 'lush nature, gentle breeze, watercolor anime landscape',
    heritage: 'heritage architecture, elegant line art, historical postcard',
    city: 'city walk, dynamic street frame, modern anime travel vlog',
  }
  return `anime travel postcard, ${tonePromptMap[features.tone]}, ${beat.tags.join(', ')}, cinematic pan`
}

export function generateMotionPlan(index: number, features: AnimationImageFeatures): AnimationMotionPlan {
  const plans: AnimationMotionPlan[] = [
    { name: 'push-in', scaleFrom: 1, scaleTo: 1.12, translateX: 0, translateY: -8, glow: 0.42 },
    { name: 'drift-left', scaleFrom: 1.04, scaleTo: 1.14, translateX: -18, translateY: 0, glow: 0.34 },
    { name: 'drift-right', scaleFrom: 1.03, scaleTo: 1.13, translateX: 18, translateY: -4, glow: 0.36 },
    { name: 'rise-up', scaleFrom: 1.02, scaleTo: 1.1, translateX: 0, translateY: -18, glow: 0.4 },
    { name: 'float-zoom', scaleFrom: 1, scaleTo: 1.16, translateX: 10, translateY: -10, glow: 0.48 },
    { name: 'cinematic-pan', scaleFrom: 1.05, scaleTo: 1.15, translateX: -12, translateY: -6, glow: 0.38 },
  ]
  const selected = plans[index % plans.length]
  return {
    ...selected,
    glow: Number(Math.min(0.68, selected.glow + features.energy * 0.12).toFixed(2)),
  }
}

export function getFilterClass(features: AnimationImageFeatures, index: number): string {
  if (features.tone === 'daylight') {
    return ['filter-sora', 'filter-mori', 'filter-city'][index % 3]
  }

  const toneFilterMap: Record<AnimationImageFeatures['tone'], string> = {
    daylight: 'filter-sora',
    night: 'filter-neon',
    campus: 'filter-campus',
    nature: 'filter-mori',
    heritage: 'filter-heritage',
    city: 'filter-city',
  }
  return toneFilterMap[features.tone] || ['filter-sora', 'filter-mori', 'filter-city'][index % 3]
}

export function buildAnimationScenes(photos: AnimationSourcePhoto[]): AnimationScene[] {
  return photos.slice(0, MAX_ANIMATION_PHOTOS).map((photo, index, selectedPhotos) => {
    const features = extractImageFeatures(photo, index)
    const beat = generateStoryboard(photo, features, index, selectedPhotos.length)
    return {
      id: `scene-${index + 1}-${photo.id}`,
      index: index + 1,
      sourcePhoto: { ...photo },
      features,
      title: beat.title,
      caption: beat.caption,
      tags: beat.tags,
      stylePrompt: generateStylePrompt(features, beat),
      motion: generateMotionPlan(index, features),
      filterClass: getFilterClass(features, index),
      durationMs: 3600 + (index % 3) * 450,
    }
  })
}

export function buildAnimationPreviewDraft(
  photos: AnimationSourcePhoto[],
  mode: AnimationGenerationMode = 'local-smart',
): AnimationPreviewDraft {
  const scenes = buildAnimationScenes(photos)

  if (mode === 'cloud-aigc') {
    return {
      mode,
      scenes,
      totalDurationMs: scenes.reduce((sum, scene) => sum + scene.durationMs, 0),
      modelHint: '云端 AIGC 增强：素材理解 -> 智能分镜 -> 高清风格增强 -> 动漫短片渲染',
    }
  }

  return {
    mode,
    scenes,
    totalDurationMs: scenes.reduce((sum, scene) => sum + scene.durationMs, 0),
    modelHint: '本地智能生成：素材理解 -> 智能分镜 -> 风格提示词 -> 运镜参数 -> 动漫渲染',
  }
}

export async function pickLocalAnimationPhotos(maxCount: number): Promise<AnimationSourcePhoto[]> {
  const count = Math.max(1, Math.min(maxCount, MAX_ANIMATION_PHOTOS))
  const result = await new Promise<UniApp.ChooseImageSuccessCallbackResult>((resolve, reject) => {
    uni.chooseImage({
      count,
      sizeType: ['compressed'],
      sourceType: ['album', 'camera'],
      success: resolve,
      fail: () => reject(new Error('选择照片失败')),
    })
  })

  return result.tempFilePaths.map((src, index) => ({
    id: `local-${Date.now()}-${index}`,
    src,
    source: 'local',
  }))
}
