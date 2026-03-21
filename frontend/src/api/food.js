import http from './http'

export const foodApi = {
  // 获取美食推荐
  recommend: (params) => {
    return http.get('/food/recommend', { params })
  },

  // 获取美食列表
  getList: (params) => {
    return http.get('/food', { params })
  },

  // 获取美食详情
  getDetail: (id) => {
    return http.get(`/food/${id}`)
  },

  // 搜索美食
  search: (params) => {
    return http.get('/food/search', { params })
  },

  // 获取美食分类
  getCategories: () => {
    return http.get('/food/categories')
  },

  // 获取菜系类型
  getCuisines: () => {
    return http.get('/food/cuisines')
  },

  // 获取景区美食
  getByPlace: (placeId, params) => {
    return http.get(`/food/place/${placeId}`, { params })
  },

  // 美食评分
  rate: (id, rating) => {
    return http.post(`/food/${id}/rating`, { rating })
  },

  // 获取热门美食
  getPopular: (params) => {
    return http.get('/food/popular', { params })
  },

  // 获取附近美食
  getNearby: (params) => {
    return http.get('/food/nearby', { params })
  },

  // 收藏美食
  favorite: (id) => {
    return http.post(`/food/${id}/favorite`)
  },

  // 取消收藏
  unfavorite: (id) => {
    return http.delete(`/food/${id}/favorite`)
  },

  // 获取收藏的美食
  getFavorites: (params) => {
    return http.get('/food/favorites', { params })
  }
}
