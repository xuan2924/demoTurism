<template>
  <div class="diary-editor">
    <el-form :model="diaryForm" :rules="rules" ref="formRef" label-width="80px">
      <el-form-item label="标题" prop="title">
        <el-input
          v-model="diaryForm.title"
          placeholder="请输入日记标题"
          maxlength="100"
          show-word-limit
        />
      </el-form-item>

      <el-form-item label="关联地点" prop="place_id">
        <el-select
          v-model="diaryForm.place_id"
          placeholder="选择关联地点"
          filterable
          clearable
        >
          <el-option
            v-for="place in places"
            :key="place.id"
            :label="place.name"
            :value="place.id"
          />
        </el-select>
      </el-form-item>

      <el-form-item label="内容" prop="content">
        <div class="editor-container">
          <!-- 编辑器工具栏 -->
          <div class="editor-toolbar">
            <el-button-group>
              <el-button size="small" @click="formatText('bold')">
                <el-icon><Bold /></el-icon>
              </el-button>
              <el-button size="small" @click="formatText('italic')">
                <el-icon><Italic /></el-icon>
              </el-button>
              <el-button size="small" @click="formatText('underline')">
                <el-icon><Underline /></el-icon>
              </el-button>
            </el-button-group>

            <el-divider direction="vertical" />

            <el-button-group>
              <el-button size="small" @click="insertHeading">
                <el-icon><Heading /></el-icon>
              </el-button>
              <el-button size="small" @click="insertList('ul')">
                <el-icon><List /></el-icon>
              </el-button>
              <el-button size="small" @click="insertList('ol')">
                <el-icon><OrderedList /></el-icon>
              </el-button>
            </el-button-group>

            <el-divider direction="vertical" />

            <el-button-group>
              <el-button size="small" @click="insertLink">
                <el-icon><Link /></el-icon>
              </el-button>
              <el-button size="small" @click="insertImage">
                <el-icon><Picture /></el-icon>
              </el-button>
              <el-button size="small" @click="insertEmoji">
                <el-icon><More /></el-icon>
              </el-button>
            </el-button-group>
          </div>

          <!-- 编辑器内容区 -->
          <div
            ref="editorRef"
            class="editor-content"
            contenteditable="true"
            @input="onContentInput"
            @paste="handlePaste"
            placeholder="开始记录你的旅行故事..."
          ></div>

          <!-- 字数统计 -->
          <div class="editor-footer">
            <span class="word-count">
              字数: {{ wordCount }} / {{ maxWords }}
            </span>
            <span class="auto-save" v-if="autoSaving">
              <el-icon><Loading /></el-icon>
              自动保存中...
            </span>
            <span class="last-save" v-else-if="lastSaveTime">
              上次保存: {{ formatTime(lastSaveTime) }}
            </span>
          </div>
        </div>
      </el-form-item>

      <el-form-item label="图片">
        <div class="image-upload">
          <el-upload
            ref="uploadRef"
            :action="uploadUrl"
            :headers="uploadHeaders"
            :on-success="handleUploadSuccess"
            :on-error="handleUploadError"
            :before-upload="beforeUpload"
            multiple
            list-type="picture-card"
          >
            <el-icon><Plus /></el-icon>
          </el-upload>

          <!-- 已上传的图片列表 -->
          <div v-if="diaryForm.media_urls.length > 0" class="uploaded-images">
            <div
              v-for="(url, index) in diaryForm.media_urls"
              :key="index"
              class="uploaded-image"
            >
              <img :src="url" :alt="`图片 ${index + 1}`" />
              <div class="image-actions">
                <el-button size="small" circle @click="previewImage(url)">
                  <el-icon><View /></el-icon>
                </el-button>
                <el-button size="small" circle type="danger" @click="removeImage(index)">
                  <el-icon><Delete /></el-icon>
                </el-button>
              </div>
            </div>
          </div>
        </div>
      </el-form-item>

      <el-form-item label="标签">
        <el-tag
          v-for="tag in diaryForm.tags"
          :key="tag"
          closable
          @close="removeTag(tag)"
          class="tag-item"
        >
          {{ tag }}
        </el-tag>
        
        <el-input
          v-if="inputVisible"
          ref="inputRef"
          v-model="inputValue"
          size="small"
          style="width: 100px"
          @keyup.enter="addTag"
          @blur="addTag"
        />
        
        <el-button
          v-else
          size="small"
          @click="showInput"
        >
          + 添加标签
        </el-button>
      </el-form-item>

      <el-form-item>
        <el-space>
          <el-button type="primary" @click="saveDiary" :loading="saving">
            {{ isEdit ? '更新' : '保存' }}
          </el-button>
          <el-button @click="saveDraft" :loading="draftSaving">
            保存草稿
          </el-button>
          <el-button @click="previewDiary">
            预览
          </el-button>
          <el-button type="danger" @click="cancelEdit">
            取消
          </el-button>
        </el-space>
      </el-form-item>
    </el-form>

    <!-- 图片预览对话框 -->
    <el-dialog v-model="previewVisible" title="图片预览" width="80%">
      <img :src="previewImageUrl" style="width: 100%;" />
    </el-dialog>

    <!-- 预览对话框 -->
    <el-dialog v-model="previewDiaryVisible" title="日记预览" width="80%">
      <div class="diary-preview">
        <h2>{{ diaryForm.title }}</h2>
        <div class="diary-meta">
          <span v-if="selectedPlace">{{ selectedPlace.name }}</span>
          <span>{{ formatDateTime(new Date()) }}</span>
        </div>
        <div class="diary-content-preview" v-html="diaryForm.content"></div>
        <div v-if="diaryForm.media_urls.length > 0" class="diary-images">
          <img
            v-for="(url, index) in diaryForm.media_urls"
            :key="index"
            :src="url"
            :alt="`图片 ${index + 1}`"
          />
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted, onUnmounted, nextTick } from 'vue'
import { useUserStore } from '@/stores/user'
import { diaryApi } from '@/api/diary'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Bold, Italic, Underline, Heading, List, OrderedList,
  Link, Picture, More, Plus, View, Delete, Loading
} from '@element-plus/icons-vue'

const props = defineProps({
  initialData: {
    type: Object,
    default: () => ({})
  },
  places: {
    type: Array,
    default: () => []
  },
  isEdit: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['save', 'cancel', 'preview'])

const userStore = useUserStore()

// 表单数据
const diaryForm = ref({
  title: '',
  content: '',
  place_id: null,
  media_urls: [],
  tags: []
})

// 表单验证规则
const rules = {
  title: [
    { required: true, message: '请输入日记标题', trigger: 'blur' },
    { min: 1, max: 100, message: '标题长度在 1 到 100 个字符', trigger: 'blur' }
  ],
  content: [
    { required: true, message: '请输入日记内容', trigger: 'blur' },
    { min: 10, message: '内容至少 10 个字符', trigger: 'blur' }
  ]
}

// 组件状态
const formRef = ref()
const editorRef = ref()
const uploadRef = ref()
const inputRef = ref()
const saving = ref(false)
const draftSaving = ref(false)
const autoSaving = ref(false)
const lastSaveTime = ref(null)
const previewVisible = ref(false)
const previewDiaryVisible = ref(false)
const previewImageUrl = ref('')

// 标签输入
const inputVisible = ref(false)
const inputValue = ref('')

// 计算属性
const selectedPlace = computed(() => {
  return props.places.find(p => p.id === diaryForm.value.place_id)
})

const wordCount = computed(() => {
  const text = diaryForm.value.content.replace(/<[^>]*>/g, '')
  return text.length
})

const maxWords = ref(10000)

const uploadUrl = computed(() => {
  return '/api/v1/diary/upload'
})

const uploadHeaders = computed(() => {
  return {
    Authorization: `Bearer ${userStore.token}`
  }
})

// 自动保存定时器
let autoSaveTimer = null

// 方法
const onContentInput = () => {
  diaryForm.value.content = editorRef.value.innerHTML
  startAutoSave()
}

const formatText = (command) => {
  document.execCommand(command, false, null)
  editorRef.value.focus()
}

const insertHeading = () => {
  const selection = window.getSelection()
  const range = selection.getRangeAt(0)
  const heading = document.createElement('h3')
  heading.textContent = '标题文本'
  range.insertNode(heading)
  range.selectNodeContents(heading)
  selection.removeAllRanges()
  selection.addRange(range)
  editorRef.value.focus()
}

const insertList = (type) => {
  const command = type === 'ul' ? 'insertUnorderedList' : 'insertOrderedList'
  document.execCommand(command, false, null)
  editorRef.value.focus()
}

const insertLink = () => {
  const url = prompt('请输入链接地址:')
  if (url) {
    document.execCommand('createLink', false, url)
  }
  editorRef.value.focus()
}

const insertImage = () => {
  uploadRef.value.$el.querySelector('input').click()
}

const insertEmoji = () => {
  // 简单的emoji选择器
  const emojis = ['😊', '😂', '❤️', '👍', '🎉', '🌟', '🏞️', '🗺️']
  const emoji = prompt(`选择emoji: ${emojis.join(' ')}`)
  if (emoji && emojis.includes(emoji)) {
    document.execCommand('insertText', false, emoji)
  }
  editorRef.value.focus()
}

const handlePaste = (e) => {
  e.preventDefault()
  const text = e.clipboardData.getData('text/plain')
  document.execCommand('insertText', false, text)
}

const beforeUpload = (file) => {
  const isImage = file.type.startsWith('image/')
  const isLt5M = file.size / 1024 / 1024 < 5

  if (!isImage) {
    ElMessage.error('只能上传图片文件!')
    return false
  }
  if (!isLt5M) {
    ElMessage.error('图片大小不能超过 5MB!')
    return false
  }
  return true
}

const handleUploadSuccess = (response) => {
  if (response.code === 200) {
    diaryForm.value.media_urls.push(response.data.url)
    ElMessage.success('图片上传成功')
  } else {
    ElMessage.error(response.msg || '图片上传失败')
  }
}

const handleUploadError = () => {
  ElMessage.error('图片上传失败')
}

const previewImage = (url) => {
  previewImageUrl.value = url
  previewVisible.value = true
}

const removeImage = (index) => {
  diaryForm.value.media_urls.splice(index, 1)
}

const showInput = () => {
  inputVisible.value = true
  nextTick(() => {
    inputRef.value.focus()
  })
}

const addTag = () => {
  const tag = inputValue.value.trim()
  if (tag && !diaryForm.value.tags.includes(tag)) {
    diaryForm.value.tags.push(tag)
  }
  inputVisible.value = false
  inputValue.value = ''
}

const removeTag = (tag) => {
  const index = diaryForm.value.tags.indexOf(tag)
  if (index > -1) {
    diaryForm.value.tags.splice(index, 1)
  }
}

const startAutoSave = () => {
  if (autoSaveTimer) {
    clearTimeout(autoSaveTimer)
  }
  
  autoSaveTimer = setTimeout(() => {
    saveDraft(true)
  }, 3000) // 3秒后自动保存
}

const saveDiary = async () => {
  try {
    await formRef.value.validate()
    saving.value = true

    const data = { ...diaryForm }
    
    let response
    if (props.isEdit) {
      response = await diaryApi.update(props.initialData.id, data)
    } else {
      response = await diaryApi.create(data)
    }

    emit('save', response.data)
    ElMessage.success(props.isEdit ? '日记更新成功' : '日记保存成功')
  } catch (error) {
    if (error.message) {
      ElMessage.error(error.message)
    }
  } finally {
    saving.value = false
  }
}

const saveDraft = async (isAuto = false) => {
  if (wordCount.value < 5) return

  try {
    if (isAuto) {
      autoSaving.value = true
    } else {
      draftSaving.value = true
    }

    const draftData = {
      ...diaryForm,
      is_draft: true
    }

    // 这里可以调用保存草稿的API
    localStorage.setItem('diary_draft', JSON.stringify(draftData))
    lastSaveTime.value = Date.now()
    
    if (!isAuto) {
      ElMessage.success('草稿保存成功')
    }
  } catch (error) {
    if (!isAuto) {
      ElMessage.error('草稿保存失败')
    }
  } finally {
    autoSaving.value = false
    draftSaving.value = false
  }
}

const previewDiary = () => {
  previewDiaryVisible.value = true
}

const cancelEdit = async () => {
  try {
    await ElMessageBox.confirm('确定要取消编辑吗？未保存的内容将丢失。', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    emit('cancel')
  } catch {
    // 用户取消
  }
}

const formatTime = (timestamp) => {
  const date = new Date(timestamp)
  return `${date.getHours().toString().padStart(2, '0')}:${date.getMinutes().toString().padStart(2, '0')}`
}

const formatDateTime = (date) => {
  return date.toLocaleString('zh-CN')
}

// 初始化
const initEditor = () => {
  if (props.initialData) {
    diaryForm.value = { ...props.initialData }
    nextTick(() => {
      if (editorRef.value) {
        editorRef.value.innerHTML = diaryForm.value.content || ''
      }
    })
  }
}

// 加载草稿
const loadDraft = () => {
  const draft = localStorage.getItem('diary_draft')
  if (draft && !props.isEdit) {
    try {
      const draftData = JSON.parse(draft)
      diaryForm.value = { ...draftData }
      nextTick(() => {
        if (editorRef.value) {
          editorRef.value.innerHTML = diaryForm.value.content || ''
        }
      })
    } catch (error) {
      console.error('加载草稿失败:', error)
    }
  }
}

// 监听props变化
watch(() => props.initialData, initEditor, { immediate: true })

onMounted(() => {
  initEditor()
  if (!props.isEdit) {
    loadDraft()
  }
})

onUnmounted(() => {
  if (autoSaveTimer) {
    clearTimeout(autoSaveTimer)
  }
})
</script>

<style lang="scss" scoped>
.diary-editor {
  max-width: 800px;
  margin: 0 auto;

  .editor-container {
    border: 1px solid #dcdfe6;
    border-radius: 4px;
    overflow: hidden;
  }

  .editor-toolbar {
    background: #f5f7fa;
    padding: 8px;
    border-bottom: 1px solid #dcdfe6;
    display: flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
  }

  .editor-content {
    min-height: 300px;
    padding: 16px;
    outline: none;
    font-size: 14px;
    line-height: 1.6;
    color: #303133;

    &:empty:before {
      content: attr(placeholder);
      color: #c0c4cc;
      pointer-events: none;
    }

    &:focus {
      border-color: #409eff;
    }
  }

  .editor-footer {
    background: #f5f7fa;
    padding: 8px 16px;
    border-top: 1px solid #dcdfe6;
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 12px;
    color: #909399;

    .auto-save {
      color: #409eff;
      display: flex;
      align-items: center;
      gap: 4px;
    }
  }

  .image-upload {
    .uploaded-images {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      margin-top: 8px;
    }

    .uploaded-image {
      position: relative;
      width: 100px;
      height: 100px;
      border-radius: 4px;
      overflow: hidden;

      img {
        width: 100%;
        height: 100%;
        object-fit: cover;
      }

      .image-actions {
        position: absolute;
        top: 50%;
        left: 50%;
        transform: translate(-50%, -50%);
        display: none;
        gap: 4px;
      }

      &:hover .image-actions {
        display: flex;
      }
    }
  }

  .tag-item {
    margin-right: 8px;
    margin-bottom: 8px;
  }

  .diary-preview {
    h2 {
      margin-bottom: 16px;
      color: #303133;
    }

    .diary-meta {
      color: #909399;
      font-size: 14px;
      margin-bottom: 16px;

      span {
        margin-right: 16px;
      }
    }

    .diary-content-preview {
      line-height: 1.6;
      margin-bottom: 16px;
    }

    .diary-images {
      img {
        max-width: 100%;
        margin-bottom: 8px;
        border-radius: 4px;
      }
    }
  }
}

:deep(.el-upload--picture-card) {
  width: 100px;
  height: 100px;
  line-height: 100px;
}
</style>
