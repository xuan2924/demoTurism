import { shallowRef } from 'vue'

import { requestAgentTranscription } from '../utils/agent-api'

const MAX_RECORDING_SECONDS = 15
const MAX_RECORDING_DURATION_MS = MAX_RECORDING_SECONDS * 1000
const COUNTDOWN_TICK_MS = 200
const RECORDER_MIME_TYPE_CANDIDATES = [
  'audio/webm;codecs=opus',
  'audio/webm',
  'audio/ogg;codecs=opus',
  'audio/mp4',
] as const

type StopReason = 'submit' | 'timeout' | 'discard'

interface UseAssistantVoiceInputOptions {
  onRecognized: (text: string) => void
}

function supportsVoiceRecording() {
  return (
    typeof navigator !== 'undefined' &&
    typeof MediaRecorder !== 'undefined' &&
    Boolean(navigator.mediaDevices?.getUserMedia)
  )
}

function resolveRecorderMimeType() {
  if (typeof MediaRecorder === 'undefined' || typeof MediaRecorder.isTypeSupported !== 'function') {
    return ''
  }
  return RECORDER_MIME_TYPE_CANDIDATES.find((candidate) => MediaRecorder.isTypeSupported(candidate)) || ''
}

function blobToBase64(blob: Blob): Promise<string> {
  return new Promise((resolve, reject) => {
    const reader = new FileReader()
    reader.onload = () => {
      const result = typeof reader.result === 'string' ? reader.result : ''
      const [, base64 = ''] = result.split(',', 2)
      resolve(base64)
    }
    reader.onerror = () => reject(new Error('读取录音失败'))
    reader.readAsDataURL(blob)
  })
}

export function useAssistantVoiceInput(options: UseAssistantVoiceInputOptions) {
  const isRecording = shallowRef(false)
  const isTranscribing = shallowRef(false)
  const remainingSeconds = shallowRef(MAX_RECORDING_SECONDS)

  let mediaRecorder: MediaRecorder | null = null
  let mediaStream: MediaStream | null = null
  let countdownTimer: ReturnType<typeof setInterval> | null = null
  let recordingStartedAt = 0
  let stopReason: StopReason = 'discard'
  let recordingMimeType = 'audio/webm'
  let recordingChunks: Blob[] = []
  let transcriptionSequence = 0

  function clearCountdownTimer() {
    if (!countdownTimer) {
      return
    }
    clearInterval(countdownTimer)
    countdownTimer = null
  }

  function releaseMediaStream() {
    if (!mediaStream) {
      return
    }
    mediaStream.getTracks().forEach((track) => track.stop())
    mediaStream = null
  }

  function resetRecordingSession() {
    clearCountdownTimer()
    releaseMediaStream()
    mediaRecorder = null
    recordingStartedAt = 0
    recordingMimeType = 'audio/webm'
    recordingChunks = []
    stopReason = 'discard'
    isRecording.value = false
    remainingSeconds.value = MAX_RECORDING_SECONDS
  }

  function notifyRecognitionFailure() {
    uni.showToast({
      title: '识别失败',
      icon: 'none',
    })
  }

  function stopRecorder(nextReason: StopReason) {
    stopReason = nextReason
    clearCountdownTimer()

    if (!mediaRecorder) {
      resetRecordingSession()
      if (nextReason === 'timeout') {
        uni.showToast({ title: '超时', icon: 'none' })
      }
      return
    }

    if (mediaRecorder.state !== 'inactive') {
      mediaRecorder.stop()
      return
    }

    resetRecordingSession()
    if (nextReason === 'timeout') {
      uni.showToast({ title: '超时', icon: 'none' })
    }
  }

  function startCountdown() {
    const deadline = Date.now() + MAX_RECORDING_DURATION_MS
    clearCountdownTimer()
    countdownTimer = setInterval(() => {
      const remainingMs = deadline - Date.now()
      const nextRemainingSeconds = Math.max(0, Math.ceil(remainingMs / 1000))
      remainingSeconds.value = nextRemainingSeconds

      if (remainingMs <= 0) {
        stopRecorder('timeout')
      }
    }, COUNTDOWN_TICK_MS)
  }

  async function handleRecorderStop() {
    const currentStopReason = stopReason
    const durationMs = Math.min(
      MAX_RECORDING_DURATION_MS,
      Math.max(1, Date.now() - recordingStartedAt),
    )
    const chunks = [...recordingChunks]
    const mimeType = recordingMimeType

    resetRecordingSession()

    if (currentStopReason === 'timeout') {
      uni.showToast({ title: '超时', icon: 'none' })
      return
    }

    if (currentStopReason === 'discard') {
      return
    }

    if (!chunks.length) {
      notifyRecognitionFailure()
      return
    }

    isTranscribing.value = true
    const currentTranscriptionSequence = ++transcriptionSequence
    try {
      const blob = new Blob(chunks, { type: mimeType })
      const audioBase64 = await blobToBase64(blob)
      const result = await requestAgentTranscription({
        audioBase64,
        mimeType: mimeType || blob.type || 'audio/webm',
        durationMs,
      })
      if (currentTranscriptionSequence !== transcriptionSequence) {
        return
      }
      const recognizedText = result.text.trim()
      if (!recognizedText) {
        throw new Error('empty transcript')
      }
      options.onRecognized(recognizedText)
    } catch (error) {
      if (currentTranscriptionSequence === transcriptionSequence) {
        console.warn('语音识别失败', error)
        notifyRecognitionFailure()
      }
    } finally {
      isTranscribing.value = false
    }
  }

  async function startRecording() {
    if (!supportsVoiceRecording()) {
      uni.showToast({
        title: '当前环境不支持语音输入',
        icon: 'none',
      })
      return
    }

    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
      const preferredMimeType = resolveRecorderMimeType()
      const recorder = preferredMimeType
        ? new MediaRecorder(stream, { mimeType: preferredMimeType })
        : new MediaRecorder(stream)

      mediaStream = stream
      mediaRecorder = recorder
      recordingMimeType = recorder.mimeType || preferredMimeType || 'audio/webm'
      recordingChunks = []
      recordingStartedAt = Date.now()
      stopReason = 'discard'
      remainingSeconds.value = MAX_RECORDING_SECONDS
      isRecording.value = true

      recorder.ondataavailable = (event) => {
        if (event.data && event.data.size > 0) {
          recordingChunks.push(event.data)
        }
      }
      recorder.onerror = () => {
        stopReason = 'discard'
        notifyRecognitionFailure()
        resetRecordingSession()
      }
      recorder.onstop = () => {
        void handleRecorderStop()
      }

      recorder.start()
      startCountdown()
    } catch (error) {
      console.warn('启动录音失败', error)
      resetRecordingSession()
      uni.showToast({
        title: '无法使用麦克风',
        icon: 'none',
      })
    }
  }

  async function handleVoiceClick() {
    if (isTranscribing.value) {
      return
    }

    if (isRecording.value) {
      stopRecorder('submit')
      return
    }

    await startRecording()
  }

  function cleanup() {
    transcriptionSequence += 1
    isTranscribing.value = false
    if (isRecording.value) {
      stopRecorder('discard')
      return
    }
    resetRecordingSession()
  }

  return {
    isRecording,
    isTranscribing,
    remainingSeconds,
    handleVoiceClick,
    cleanup,
  }
}
