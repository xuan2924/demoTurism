import http from './http'

export const placesApi = {
  // 获取景点推荐
  recommend: (params) => {
    return http.get('/places/recommend', { params })
  },

  // 搜索景点
  search: (params) => {
    return http.get('/places/search', { params })
  },

  // 获取景点详情
  getDetail: (id) => {
    return http.get(`/places/${id}`)
  },

  // 获取景点列表
  getList: (params) => {
    return http.get('/places', { params })
  },

  // 获取景区列表
  getScenicList: (params) => {
    return http.get('/places/scenic', { params })
  },

  // 获取所有地点（景区+内部地点）
  getAllPlaces: (params) => {
    return http.get('/places/all', { params })
  },

  // 获取景点分类
  getCategories: () => {
    return http.get('/places/categories')
  },

  // 获取热门景点
  getPopular: (params = {}) => {
    return http.get('/places/popular', { params })
  },

  // 获取附近景点
  getNearby: (params) => {
    return http.get('/places/nearby', { params })
  },

  // 更新景点热度
  updateHeat: (id) => {
    return http.post(`/places/${id}/heat`)
  },

  // 景点评分
  ratePlace: (id, rating) => {
    return http.post(`/places/${id}/rating`, { rating })
  }
}
