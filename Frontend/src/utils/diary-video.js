export const MAX_DIARY_OUTRO_VIDEO_SIZE_BYTES = 100 * 1024 * 1024
export const MAX_DIARY_OUTRO_VIDEO_DURATION_SECONDS = 15

function isRemoteVideoPath(path) {
  return /^https?:\/\//i.test(path)
}

function isServerVideoPath(path) {
  return path.startsWith('/comment-video/')
}

function isMp4Path(path) {
  return /\.mp4(?:$|[?#])/i.test(path)
}

function isMp4MimeType(mimeType) {
  return !mimeType || /mp4/i.test(mimeType)
}

export function validateDiaryOutroVideoSelection(input) {
  const path = typeof input?.path === 'string' ? input.path.trim() : ''
  const sizeBytes = typeof input?.sizeBytes === 'number' ? input.sizeBytes : 0
  const durationSeconds = typeof input?.durationSeconds === 'number' ? input.durationSeconds : 0
  const mimeType = typeof input?.mimeType === 'string' ? input.mimeType.trim() : ''

  if (!path) {
    return { valid: false, message: '请选择视频' }
  }

  if (!isMp4Path(path) || !isMp4MimeType(mimeType)) {
    return { valid: false, message: '仅支持上传 mp4 视频' }
  }

  if (sizeBytes <= 0) {
    return { valid: false, message: '视频文件无效' }
  }

  if (sizeBytes > MAX_DIARY_OUTRO_VIDEO_SIZE_BYTES) {
    return { valid: false, message: '视频不能超过100MB' }
  }

  if (durationSeconds <= 0) {
    return { valid: false, message: '视频时长无效' }
  }

  if (durationSeconds > MAX_DIARY_OUTRO_VIDEO_DURATION_SECONDS) {
    return { valid: false, message: '视频时长不能超过15秒' }
  }

  return { valid: true, message: '' }
}

export function shouldUploadDiaryVideo(path) {
  const normalizedPath = typeof path === 'string' ? path.trim() : ''
  return Boolean(normalizedPath && !isServerVideoPath(normalizedPath) && !isRemoteVideoPath(normalizedPath))
}

export function buildDiaryVideoPreviewState(path) {
  const hasVideo = Boolean(typeof path === 'string' && path.trim())
  return {
    hasVideo,
    canPickVideo: !hasVideo,
  }
}
