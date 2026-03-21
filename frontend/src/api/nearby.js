import http from './http'

export const nearbyApi = {
  // 获取附近设施
  getFacilities: (params) => {
    return http.get('/nearby/facilities', { params })
  },

  // 获取附近卫生间
  getRestrooms: (params) => {
    return http.get('/nearby/restrooms', { params })
  },

  // 获取附近餐厅
  getRestaurants: (params) => {
    return http.get('/nearby/restaurants', { params })
  },

  // 获取附近停车场
  getParking: (params) => {
    return http.get('/nearby/parking', { params })
  },

  // 获取附近景点
  getAttractions: (params) => {
    return http.get('/nearby/attractions', { params })
  },

  // 获取附近购物
  getShopping: (params) => {
    return http.get('/nearby/shopping', { params })
  },

  // 获取附近住宿
  getAccommodation: (params) => {
    return http.get('/nearby/accommodation', { params })
  },

  // 搜索附近设施
  searchNearby: (params) => {
    return http.get('/nearby/search', { params })
  }
}
