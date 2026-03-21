// 路线显示调试脚本
// 在浏览器控制台中运行此脚本来诊断路线显示问题

console.log('=== 路线显示调试 ===');

// 1. 检查Route Store状态
const routeStore = window.Vue?.config?.globalProperties?.$routeStore;
if (routeStore) {
  console.log('Route Store状态:', {
    currentRoute: routeStore.currentRoute,
    hasRoute: routeStore.hasRoute,
    totalDistance: routeStore.totalDistance,
    totalTime: routeStore.totalTime,
    isPlanning: routeStore.isPlanning,
    routeError: routeStore.routeError
  });
} else {
  console.warn('Route Store未找到');
}

// 2. 检查Map Store状态
const mapStore = window.Vue?.config?.globalProperties?.$mapStore;
if (mapStore) {
  console.log('Map Store状态:', {
    mapInstance: !!mapStore.mapInstance,
    selectedPlace: mapStore.selectedPlace,
    places: mapStore.places?.length || 0
  });
} else {
  console.warn('Map Store未找到');
}

// 3. 检查Leaflet地图实例
const mapContainer = document.querySelector('.map-canvas');
if (mapContainer) {
  const mapElement = mapContainer._leaflet_map; // Leaflet内部引用
  console.log('地图容器状态:', {
    containerExists: !!mapContainer,
    mapInitialized: !!mapElement
  });
} else {
  console.warn('地图容器未找到');
}

// 4. 检查路线数据结构
function debugRouteData(routeData) {
  if (!routeData) {
    console.warn('路线数据为空');
    return;
  }
  
  console.log('路线数据结构:', {
    hasWaypoints: !!routeData.waypoints,
    waypointsCount: routeData.waypoints?.length || 0,
    hasSegments: !!routeData.segments,
    segmentsCount: routeData.segments?.length || 0,
    firstSegment: routeData.segments?.[0],
    totalDistance: routeData.total_distance,
    totalTime: routeData.total_time
  });
  
  // 检查路段数据
  if (routeData.segments) {
    routeData.segments.forEach((segment, index) => {
      console.log(`路段 ${index + 1}:`, {
        from: segment.from,
        to: segment.to,
        fromName: segment.from_name,
        toName: segment.to_name,
        distance: segment.distance,
        time: segment.time,
        roadType: segment.road_type,
        hasCoordinates: !!(segment.from_lat && segment.from_lng && segment.to_lat && segment.to_lng)
      });
    });
  }
}

// 5. 模拟路线规划测试
async function testRoutePlanning() {
  console.log('=== 测试路线规划 ===');
  
  try {
    const response = await fetch('/api/v1/route/plan', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        start_node: 1,
        end_nodes: [2],
        strategy: 'distance',
        vehicle: 'walk',
        return_to_start: false
      })
    });
    
    const data = await response.json();
    console.log('API响应:', data);
    
    if (data.code === 200) {
      debugRouteData(data.data);
    } else {
      console.error('API错误:', data.msg);
    }
  } catch (error) {
    console.error('请求失败:', error);
  }
}

// 6. 检查地点数据
async function checkPlacesData() {
  try {
    const response = await fetch('/api/v1/places?limit=10');
    const data = await response.json();
    
    if (data.code === 200) {
      console.log('地点数据:', {
        count: data.data.items?.length || 0,
        firstPlace: data.data.items?.[0]
      });
    } else {
      console.error('获取地点数据失败:', data.msg);
    }
  } catch (error) {
    console.error('请求失败:', error);
  }
}

// 导出调试函数
window.routeDebug = {
  debugRouteData,
  testRoutePlanning,
  checkPlacesData
};

console.log('调试函数已加载，使用 routeDebug.testRoutePlanning() 测试路线规划');
