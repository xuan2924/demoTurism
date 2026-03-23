<template>
  <div class="route-panel">
    <el-card class="route-card">
      <template #header>
        <div class="route-header">
          <h3>路线规划</h3>
          <el-button 
            v-if="hasRoute" 
            size="small" 
            type="danger" 
            @click="clearRoute"
          >
            清除路线
          </el-button>
        </div>
      </template>

      <!-- 路线策略选择 -->
      <el-form :model="routeForm" label-width="80px" size="small">
        <el-form-item label="策略">
          <el-select v-model="routeForm.strategy" @change="onStrategyChange">
            <el-option label="最短距离" value="distance" />
            <el-option label="最短时间" value="time" />
            <el-option label="混合交通" value="multimodal" />
          </el-select>
        </el-form-item>

        <el-form-item label="交通工具">
          <el-select 
            v-model="routeForm.vehicle" 
            :disabled="routeForm.strategy === 'multimodal'"
            @change="onVehicleChange"
          >
            <el-option label="步行" value="walk" />
            <el-option label="骑行" value="bike" />
            <el-option label="观光车" value="cart" />
          </el-select>
        </el-form-item>

        <el-form-item label="多目标">
          <el-checkbox 
            v-model="routeForm.returnToStart"
            @change="onReturnToStartChange"
          >
            返回起点
          </el-checkbox>
        </el-form-item>
      </el-form>

      <!-- 起点终点选择 -->
      <div class="point-selection">
        <el-form :model="pointForm" label-width="60px" size="small">
          <el-form-item label="起点">
            <el-select
              v-model="pointForm.startNode"
              placeholder="选择起点"
              filterable
              @change="onStartPointChange"
            >
              <el-option
                v-for="place in places"
                :key="place.id"
                :label="place.name"
                :value="place.id"
              />
            </el-select>
          </el-form-item>

          <el-form-item label="终点">
            <el-select
              v-model="pointForm.endNodes"
              placeholder="选择终点（可多选）"
              multiple
              filterable
              @change="onEndPointChange"
            >
              <el-option
                v-for="place in places"
                :key="place.id"
                :label="place.name"
                :value="place.id"
              />
            </el-select>
          </el-form-item>
        </el-form>
      </div>

      <!-- 规划按钮 -->
      <div class="plan-button">
        <el-button 
          type="primary" 
          :loading="isPlanning"
          :disabled="!canPlan"
          @click="planRoute"
        >
          {{ isPlanning ? '规划中...' : '开始规划' }}
        </el-button>
      </div>

      <!-- 路线结果 -->
      <div v-if="hasRoute" class="route-result">
        <el-divider>路线信息</el-divider>
        
        <div class="route-summary">
          <el-descriptions :column="2" size="small">
            <el-descriptions-item label="总距离">
              {{ formatDistance(totalDistance) }}
            </el-descriptions-item>
            <el-descriptions-item label="总时间">
              {{ formatTime(totalTime) }}
            </el-descriptions-item>
            <el-descriptions-item label="策略">
              {{ getStrategyText(routeForm.strategy) }}
            </el-descriptions-item>
            <el-descriptions-item label="交通工具">
              {{ getVehicleText(routeForm.vehicle) }}
            </el-descriptions-item>
          </el-descriptions>
        </div>

        <!-- 路段详情 -->
        <div class="route-segments">
          <el-divider>路段详情</el-divider>
          <el-collapse v-model="activeSegments">
            <el-collapse-item
              v-for="(segment, index) in currentRoute.segments"
              :key="index"
              :title="`路段 ${index + 1}: ${segment.from_name} → ${segment.to_name}`"
              :name="index"
            >
              <div class="segment-detail">
                <el-descriptions :column="1" size="small">
                  <el-descriptions-item label="距离">
                    {{ formatDistance(segment.distance) }}
                  </el-descriptions-item>
                  <el-descriptions-item label="时间">
                    {{ formatTime(segment.time) }}
                  </el-descriptions-item>
                  <el-descriptions-item label="道路类型">
                    <el-tag :color="getRouteColor(segment.road_type)">
                      {{ getVehicleText(segment.road_type) }}
                    </el-tag>
                  </el-descriptions-item>
                  <el-descriptions-item label="拥挤度">
                    <el-progress 
                      :percentage="segment.congestion * 100" 
                      :color="getCongestionColor(segment.congestion)"
                      :show-text="false"
                      style="width: 100px;"
                    />
                    <span class="congestion-text">
                      {{ (segment.congestion * 100).toFixed(0) }}%
                    </span>
                  </el-descriptions-item>
                </el-descriptions>
              </div>
            </el-collapse-item>
          </el-collapse>
        </div>

        <!-- 操作按钮 -->
        <div class="route-actions">
          <el-button size="small" @click="saveRoute">
            保存路线
          </el-button>
          <el-button size="small" @click="shareRoute">
            分享路线
          </el-button>
          <el-button size="small" @click="navigateRoute">
            开始导航
          </el-button>
        </div>
      </div>

      <!-- 错误提示 -->
      <el-alert
        v-if="routeError"
        :title="routeError"
        type="error"
        show-icon
        :closable="false"
        class="route-error"
      />
    </el-card>

    <!-- 历史记录 -->
    <el-card v-if="routeHistory.length > 0" class="history-card">
      <template #header>
        <div class="history-header">
          <h4>历史记录</h4>
          <el-button size="small" text @click="clearHistory">
            清空
          </el-button>
        </div>
      </template>
      
      <div class="history-list">
        <div
          v-for="item in routeHistory.slice(0, 5)"
          :key="item.id"
          class="history-item"
          @click="loadHistoryItem(item)"
        >
          <div class="history-info">
            <div class="history-strategy">
              {{ getStrategyText(item.strategy) }}
            </div>
            <div class="history-time">
              {{ formatTime(item.route.total_time) }}
            </div>
            <div class="history-date">
              {{ formatDate(item.timestamp) }}
            </div>
          </div>
          <el-button size="small" text>
            加载
          </el-button>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { useRouteStore } from '@/stores/route'
import { routeApi } from '@/api/route'
import { ElMessage } from 'element-plus'

const props = defineProps({
  places: {
    type: Array,
    default: () => []
  }
})

const emit = defineEmits(['routePlanned', 'placeSelect'])

const routeStore = useRouteStore()

// 表单数据
const routeForm = ref({
  strategy: 'distance',
  vehicle: 'walk',
  returnToStart: false
})

const pointForm = ref({
  startNode: null,
  endNodes: []
})

// 组件状态
const activeSegments = ref([])

// 计算属性
const hasRoute = computed(() => routeStore.hasRoute)
const currentRoute = computed(() => routeStore.currentRoute)
const totalDistance = computed(() => routeStore.totalDistance)
const totalTime = computed(() => routeStore.totalTime)
const isPlanning = computed(() => routeStore.isPlanning)
const routeError = computed(() => routeStore.routeError)
const routeHistory = computed(() => routeStore.routeHistory)

const canPlan = computed(() => {
  return pointForm.value.startNode && pointForm.value.endNodes.length > 0
})

// 方法
const onStrategyChange = (strategy) => {
  routeStore.setRouteStrategy(strategy)
}

const onVehicleChange = (vehicle) => {
  routeStore.setRouteVehicle(vehicle)
}

const onReturnToStartChange = (returnToStart) => {
  routeStore.setReturnToStart(returnToStart)
}

const onStartPointChange = (startNode) => {
  const place = props.places.find(p => p.id === startNode)
  if (place) {
    emit('placeSelect', place)
  }
}

const onEndPointChange = (endNodes) => {
  // 可以在这里处理多选终点的逻辑
}

const planRoute = async () => {
  if (!canPlan.value) {
    ElMessage.warning('请选择起点和终点')
    return
  }

  routeStore.setPlanning(true)
  routeStore.clearRouteError()

  try {
    const routeData = {
      start_node: pointForm.value.startNode,
      end_nodes: pointForm.value.endNodes,
      strategy: routeForm.value.strategy,
      vehicle: routeForm.value.vehicle,
      return_to_start: routeForm.value.returnToStart
    }

    const response = await routeApi.plan(routeData)
    routeStore.setCurrentRoute(response.data)
    emit('routePlanned', response.data)
    ElMessage.success('路线规划成功')
  } catch (error) {
    routeStore.setRouteError(error.message || '路线规划失败')
  } finally {
    routeStore.setPlanning(false)
  }
}

const clearRoute = () => {
  routeStore.clearRoute()
  pointForm.value = {
    startNode: null,
    endNodes: []
  }
}

const saveRoute = async () => {
  try {
    await routeApi.save(currentRoute.value)
    ElMessage.success('路线保存成功')
  } catch (error) {
    ElMessage.error('路线保存失败')
  }
}

const shareRoute = async () => {
  try {
    const response = await routeApi.share(currentRoute.value.id)
    const shareUrl = `${window.location.origin}/route/shared/${response.data.share_code}`
    
    await navigator.clipboard.writeText(shareUrl)
    ElMessage.success('分享链接已复制到剪贴板')
  } catch (error) {
    ElMessage.error('分享失败')
  }
}

const navigateRoute = () => {
  // 开始导航逻辑
  ElMessage.info('导航功能开发中...')
}

const loadHistoryItem = (item) => {
  routeStore.loadRouteFromHistory(item)
  
  // 更新表单
  routeForm.value.strategy = item.strategy
  routeForm.value.vehicle = item.vehicle
  routeForm.value.returnToStart = item.returnToStart
  
  ElMessage.success('历史路线已加载')
}

const clearHistory = () => {
  routeStore.clearHistory()
  ElMessage.success('历史记录已清空')
}

const getStrategyText = (strategy) => {
  const strategyMap = {
    distance: '最短距离',
    time: '最短时间',
    multimodal: '混合交通'
  }
  return strategyMap[strategy] || strategy
}

const getVehicleText = (vehicle) => {
  const vehicleMap = {
    walk: '步行',
    bike: '骑行',
    cart: '观光车'
  }
  return vehicleMap[vehicle] || vehicle
}

const getRouteColor = (roadType) => {
  return routeStore.getRouteColor(roadType)
}

const getCongestionColor = (congestion) => {
  if (congestion < 0.3) return '#67C23A'
  if (congestion < 0.7) return '#E6A23C'
  return '#F56C6C'
}

const formatDistance = (distance) => {
  return routeStore.formatDistance(distance)
}

const formatTime = (time) => {
  return routeStore.formatTime(time)
}

const formatDate = (timestamp) => {
  const date = new Date(timestamp)
  return `${date.getMonth() + 1}/${date.getDate()} ${date.getHours()}:${date.getMinutes().toString().padStart(2, '0')}`
}

// 监听store变化
watch(() => routeStore.routeStrategy, (strategy) => {
  routeForm.value.strategy = strategy
})

watch(() => routeStore.routeVehicle, (vehicle) => {
  routeForm.value.vehicle = vehicle
})

watch(() => routeStore.returnToStart, (returnToStart) => {
  routeForm.value.returnToStart = returnToStart
})
</script>

<style lang="scss" scoped>
.route-panel {
  height: 100%;
  overflow-y: auto;
  padding: 16px;

  .route-card {
    margin-bottom: 16px;
  }

  .route-header {
    display: flex;
    justify-content: space-between;
    align-items: center;

    h3 {
      margin: 0;
    }
  }

  .point-selection {
    margin: 16px 0;
  }

  .plan-button {
    text-align: center;
    margin: 16px 0;
  }

  .route-result {
    margin-top: 16px;
  }

  .route-summary {
    margin-bottom: 16px;
  }

  .route-segments {
    margin-bottom: 16px;
  }

  .segment-detail {
    .congestion-text {
      margin-left: 8px;
      font-size: 12px;
      color: #606266;
    }
  }

  .route-actions {
    display: flex;
    gap: 8px;
    justify-content: center;
  }

  .route-error {
    margin-top: 16px;
  }

  .history-card {
    .history-header {
      display: flex;
      justify-content: space-between;
      align-items: center;

      h4 {
        margin: 0;
      }
    }

    .history-list {
      .history-item {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 8px 0;
        border-bottom: 1px solid #f0f0f0;
        cursor: pointer;

        &:hover {
          background: #f5f7fa;
        }

        &:last-child {
          border-bottom: none;
        }

        .history-info {
          flex: 1;

          .history-strategy {
            font-weight: bold;
            color: #303133;
          }

          .history-time {
            font-size: 12px;
            color: #606266;
          }

          .history-date {
            font-size: 12px;
            color: #909399;
          }
        }
      }
    }
  }
}

:deep(.el-collapse-item__header) {
  font-size: 14px;
  font-weight: 500;
}

:deep(.el-descriptions__label) {
  font-weight: 500;
}
</style>
