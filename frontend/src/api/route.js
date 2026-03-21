import http from './http'

export const routeApi = {
  // 路线规划
  plan: (routeData) => {
    return http.post('/route/plan', routeData)
  },

  // 获取路线详情
  getDetail: (routeId) => {
    return http.get(`/route/${routeId}`)
  },

  // 室内导航
  indoor: (params) => {
    return http.get('/route/indoor', { params })
  },

  // 获取路线建议
  getSuggestions: (params) => {
    return http.get('/route/suggestions', { params })
  },

  // 保存路线
  save: (routeData) => {
    return http.post('/route/save', routeData)
  },

  // 获取保存的路线
  getSaved: (params) => {
    return http.get('/route/saved', { params })
  },

  // 删除保存的路线
  deleteSaved: (routeId) => {
    return http.delete(`/route/saved/${routeId}`)
  },

  // 分享路线
  share: (routeId) => {
    return http.post(`/route/${routeId}/share`)
  },

  // 获取分享的路线
  getShared: (shareCode) => {
    return http.get(`/route/shared/${shareCode}`)
  }
}
