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

      <el-form-item label="关联地点" prop="scenic_id">
        <el-select
          v-model="diaryForm.scenic_id"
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
              <el-button size="small" @click="editor.chain().focus().toggleBold().run()" title="粗体">
                <el-icon><Edit /></el-icon>
              </el-button>
              <el-button size="small" @click="editor.chain().focus().toggleItalic().run()" title="斜体">
                <el-icon><View /></el-icon>
              </el-button>
              <el-button size="small" @click="editor.chain().focus().toggleStrike().run()" title="删除线">
                <el-icon><Hide /></el-icon>
              </el-button>
            </el-button-group>

            <el-divider direction="vertical" />

            <el-button-group>
              <el-button size="small" @click="editor.chain().focus().setParagraph().run()" title="段落">
                <el-icon><Plus /></el-icon>
              </el-button>
              <el-button size="small" @click="editor.chain().focus().toggleBulletList().run()" title="无序列表">
                <el-icon><Delete /></el-icon>
              </el-button>
              <el-button size="small" @click="editor.chain().focus().toggleOrderedList().run()" title="有序列表">
                <el-icon><Check /></el-icon>
              </el-button>
              <el-button size="small" @click="editor.chain().focus().toggleBlockquote().run()" title="引用">
                <el-icon><ChatDotRound /></el-icon>
              </el-button>
              <el-button size="small" @click="editor.chain().focus().toggleCodeBlock().run()" title="代码">
                <el-icon><DocumentCopy /></el-icon>
              </el-button>
            </el-button-group>

            <el-divider direction="vertical" />

            <el-button-group>
              <el-button size="small" @click="insertImage" title="图片">
                <el-icon><Picture /></el-icon>
              </el-button>
            </el-button-group>
          </div>

          <!-- 编辑器内容区 -->
          <EditorContent :editor="editor" class="editor-content" />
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

    <!-- 预览对话框 -->
    <el-dialog v-model="previewDiaryVisible" title="日记预览" width="80%">
      <div class="diary-preview">
        <h2>{{ diaryForm.title }}</h2>
        <div class="diary-meta">
          <span v-if="selectedPlace">{{ selectedPlace.name }}</span>
          <span>{{ formatDateTime(new Date()) }}</span>
        </div>
        <div class="diary-content-preview" v-html="diaryForm.content"></div>
      </div>
    </el-dialog>

    <!-- 图片上传对话框 -->
    <el-dialog v-model="showImageUpload" title="上传图片" width="500px">
      <el-upload
        class="image-uploader"
        drag
        :auto-upload="false"
        :show-file-list="false"
        :on-change="handleImageUpload"
        :before-upload="beforeImageUpload"
        accept="image/*"
      >
        <el-icon class="el-icon--upload"><upload-filled /></el-icon>
        <div class="el-upload__text">
          将图片拖到此处，或<em>点击上传</em>
        </div>
        <template #tip>
          <div class="el-upload__tip">
            支持 jpg/png/gif 格式，文件大小不超过 5MB
          </div>
        </template>
      </el-upload>
      
      <div v-if="uploadedImages.length > 0" class="uploaded-images">
        <h4>已上传的图片：</h4>
        <div class="image-list">
          <div v-for="(image, index) in uploadedImages" :key="index" class="image-item">
            <img :src="image.url" :alt="image.name" />
            <div class="image-actions">
              <el-button size="small" @click="insertImageFromList(image)">插入</el-button>
              <el-button size="small" type="danger" @click="removeImage(index)">删除</el-button>
            </div>
          </div>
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
  Edit, View, Hide, Picture, Plus, Delete, Check, ChatDotRound, DocumentCopy, UploadFilled
} from '@element-plus/icons-vue'
import { EditorContent } from '@tiptap/vue-3'
import { useEditor } from '@tiptap/vue-3'
import StarterKit from '@tiptap/starter-kit'
import Image from '@tiptap/extension-image'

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
  scenic_id: null,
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
const inputRef = ref()
const saving = ref(false)
const draftSaving = ref(false)
const autoSaving = ref(false)
const lastSaveTime = ref(null)
const previewDiaryVisible = ref(false)
const showImageUpload = ref(false)
const uploadedImages = ref([])

// TipTap编辑器初始化
const editor = useEditor({
  content: '',
  extensions: [
    StarterKit,
    Image.configure({
      HTMLAttributes: {
        class: 'editor-image',
        style: 'max-width: 100%; height: auto;'
      }
    })
  ],
  onUpdate: ({ editor }) => {
    diaryForm.value.content = editor.getHTML()
    startAutoSave()
  }
})

// 标签输入
const inputVisible = ref(false)
const inputValue = ref('')

// 计算属性
const selectedPlace = computed(() => {
  return props.places.find(p => p.id === diaryForm.value.scenic_id)
})

const wordCount = computed(() => {
  const text = (diaryForm.value.content || '').replace(/<[^>]*>/g, '')
  return text.length
})

// 自动保存定时器
let autoSaveTimer = null


// 方法
const onContentInput = () => {
  diaryForm.value.content = editorRef.value.innerText || editorRef.value.textContent || ''
  startAutoSave()
}

const insertMarkdown = (prefix, suffix = '') => {
  const selection = window.getSelection()
  if (selection.rangeCount === 0) return
  
  const range = selection.getRangeAt(0)
  const selectedText = range.toString() || '文本'
  const newText = prefix + selectedText + suffix
  
  const textNode = document.createTextNode(newText)
  range.deleteContents()
  range.insertNode(textNode)
  
  // 设置光标位置到插入文本的末尾
  const newRange = document.createRange()
  newRange.setStart(textNode, newText.length)
  newRange.collapse(true)
  selection.removeAllRanges()
  selection.addRange(newRange)
  
  editorRef.value.focus()
  onContentInput()
}

const insertImage = () => {
  if (!editor.value) {
    ElMessage.error('编辑器未初始化');
    return;
  }
  const url = prompt('请输入图片 URL');
  if (url) {
    editor.value.chain().focus().setImage({ src: url }).run();
  }
}

const handleImageUpload = (file) => {
  // 这里可以实现图片上传逻辑
  const reader = new FileReader()
  reader.onload = (e) => {
    const imageUrl = e.target.result
    const alt = file.name || '图片'
    insertMarkdown(`![${alt}](${imageUrl})`, '')
    uploadedImages.value.push({ url: imageUrl, name: file.name })
  }
  reader.readAsDataURL(file)
  return false // 阻止默认上传行为
}

const beforeImageUpload = (file) => {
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

const insertImageFromList = (image) => {
  insertMarkdown(`![${image.name}](${image.url})`, '')
  showImageUpload.value = false
}

const removeImage = (index) => {
  uploadedImages.value.splice(index, 1)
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

const formatDateTime = (date) => {
  return date.toLocaleString('zh-CN')
}

// 初始化
const initEditor = () => {
  if (props.initialData) {
    diaryForm.value = { 
      ...props.initialData,
      scenic_id: props.initialData.scenic_id || props.initialData.place_id || null
    }
    nextTick(() => {
      if (editor.value && diaryForm.value.content) {
        editor.value.commands.setContent(diaryForm.value.content)
      }
    })
  } else {
    // 确保新编辑器有空的初始状态
    nextTick(() => {
      if (editor.value) {
        editor.value.commands.clearContent()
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
        if (editor.value && diaryForm.value.content) {
          editor.value.commands.setContent(diaryForm.value.content)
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
  // 销毁TipTap编辑器
  if (editor.value) {
    editor.value.destroy()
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

  .editor-content-wrapper {
    display: flex;
    min-height: 400px;
    border: 1px solid #dcdfe6;
    border-radius: 4px;
    overflow: hidden;
    
    &.preview-mode {
      border-right: 1px solid #dcdfe6;
    }
  }
  
  .editor-pane {
    transition: width 0.3s ease;
  }
  
  .preview-pane {
    border-left: 1px solid #dcdfe6;
    background: #fafafa;
    overflow-y: auto;
    
    .preview-content {
      padding: 16px;
      line-height: 1.6;
      color: #303133;
      
      h1, h2, h3, h4, h5, h6 {
        margin: 16px 0 8px 0;
        color: #303133;
        font-weight: 600;
      }
      
      h1 { font-size: 24px; }
      h2 { font-size: 20px; }
      h3 { font-size: 18px; }
      
      p {
        margin: 8px 0;
        &:first-child { margin-top: 0; }
        &:last-child { margin-bottom: 0; }
      }
      
      ul, ol {
        margin: 8px 0;
        padding-left: 20px;
        
        li {
          margin: 4px 0;
        }
      }
      
      blockquote {
        margin: 8px 0;
        padding: 8px 16px;
        border-left: 4px solid #409eff;
        background: #f5f7fa;
        color: #606266;
      }
      
      code {
        background: #f5f7fa;
        padding: 2px 4px;
        border-radius: 3px;
        font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
        font-size: 12px;
        color: #e74c3c;
      }
      
      pre {
        margin: 8px 0;
        padding: 12px;
        background: #f8f8f8;
        border-radius: 4px;
        overflow-x: auto;
        
        code {
          background: none;
          padding: 0;
          color: #303133;
        }
      }
      
      a {
        color: #409eff;
        text-decoration: none;
        
        &:hover {
          text-decoration: underline;
        }
      }
      
      img {
        max-width: 100%;
        height: auto;
        border-radius: 4px;
        margin: 8px 0;
      }
      
      table {
        width: 100%;
        border-collapse: collapse;
        margin: 8px 0;
        
        th, td {
          border: 1px solid #dcdfe6;
          padding: 8px 12px;
          text-align: left;
        }
        
        th {
          background: #f5f7fa;
          font-weight: 600;
        }
      }
    }
  }

  .editor-content {
    min-height: 400px;
    padding: 16px;
    outline: none;
    font-size: 14px;
    line-height: 1.6;
    color: #303133;
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    border: 1px solid #dcdfe6;
    border-radius: 4px;
    transition: border-color 0.3s ease;

    &:focus {
      border-color: #409eff;
      background: #fafbff;
    }

    &:hover {
      border-color: #c0c4cc;
    }

    // TipTap编辑器样式
    :deep(.ProseMirror) {
      min-height: 400px;
      padding: 16px;
      outline: none;

      &:focus {
        outline: none;
      }

      p {
        margin: 8px 0;
        &:first-child { margin-top: 0; }
        &:last-child { margin-bottom: 0; }
      }

      h1, h2, h3, h4, h5, h6 {
        margin: 16px 0 8px 0;
        font-weight: 600;
        color: #303133;
      }

      h1 { font-size: 24px; }
      h2 { font-size: 20px; }
      h3 { font-size: 18px; }

      ul, ol {
        margin: 8px 0;
        padding-left: 20px;

        li {
          margin: 4px 0;
        }
      }

      blockquote {
        margin: 8px 0;
        padding: 8px 16px;
        border-left: 4px solid #409eff;
        background: #f5f7fa;
        color: #606266;
      }

      code {
        background: #f5f7fa;
        padding: 2px 4px;
        border-radius: 3px;
        font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
        font-size: 12px;
        color: #e74c3c;
      }

      pre {
        margin: 8px 0;
        padding: 12px;
        background: #f8f8f8;
        border-radius: 4px;
        overflow-x: auto;

        code {
          background: none;
          padding: 0;
          color: #303133;
        }
      }

      a {
        color: #409eff;
        text-decoration: none;

        &:hover {
          text-decoration: underline;
        }
      }

      img {
        max-width: 100%;
        height: auto;
        border-radius: 4px;
        margin: 8px 0;
      }

      table {
        width: 100%;
        border-collapse: collapse;
        margin: 8px 0;

        th, td {
          border: 1px solid #dcdfe6;
          padding: 8px 12px;
          text-align: left;
        }

        th {
          background: #f5f7fa;
          font-weight: 600;
        }
      }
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
    flex-wrap: wrap;
    gap: 8px;

    .word-count,
    .char-count,
    .line-count {
      margin-right: 16px;
    }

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

  .image-uploader {
    width: 100%;
    
    :deep(.el-upload) {
      width: 100%;
    }
    
    :deep(.el-upload-dragger) {
      width: 100%;
    }
  }
  
  .uploaded-images {
    margin-top: 20px;
    
    h4 {
      margin-bottom: 12px;
      color: #303133;
    }
    
    .image-list {
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      
      .image-item {
        position: relative;
        width: 120px;
        border: 1px solid #dcdfe6;
        border-radius: 4px;
        overflow: hidden;
        
        img {
          width: 100%;
          height: 80px;
          object-fit: cover;
        }
        
        .image-actions {
          position: absolute;
          bottom: 0;
          left: 0;
          right: 0;
          background: rgba(0, 0, 0, 0.7);
          display: flex;
          justify-content: center;
          gap: 4px;
          padding: 4px;
          
          .el-button {
            padding: 2px 8px;
            font-size: 12px;
          }
        }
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
