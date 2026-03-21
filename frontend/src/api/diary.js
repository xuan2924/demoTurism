import http from './http'

export const diaryApi = {
  // 创建日记
  create: (diaryData) => {
    return http.post('/diary', diaryData)
  },

  // 获取日记列表
  getList: (params) => {
    return http.get('/diary', { params })
  },

  // 获取日记详情
  getDetail: (id) => {
    return http.get(`/diary/${id}`)
  },

  // 更新日记
  update: (id, diaryData) => {
    return http.put(`/diary/${id}`, diaryData)
  },

  // 删除日记
  delete: (id) => {
    return http.delete(`/diary/${id}`)
  },

  // 搜索日记
  search: (params) => {
    return http.get('/diary/search', { params })
  },

  // 日记评分
  rate: (id, rating) => {
    return http.put(`/diary/${id}/rating`, { rating })
  },

  // 获取我的日记
  getMyDiaries: (params) => {
    return http.get('/diary/my', { params })
  },

  // 获取热门日记
  getPopular: (params) => {
    return http.get('/diary/popular', { params })
  },

  // 点赞日记
  like: (id) => {
    return http.post(`/diary/${id}/like`)
  },

  // 取消点赞
  unlike: (id) => {
    return http.delete(`/diary/${id}/like`)
  },

  // 上传日记图片
  uploadImage: (formData) => {
    return http.post('/diary/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
  }
}
