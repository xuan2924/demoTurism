<script setup lang="ts">
import AppBottomTabBar from '../common/AppBottomTabBar.vue'
import type { HomeTabItem } from './home.types'

defineProps<{
  items: HomeTabItem[]
  activeKey: string
}>()

const emit = defineEmits<{
  (event: 'select', key: string): void
}>()
</script>

<template>
  <AppBottomTabBar
    :items="items"
    :active-key="activeKey"
    @select="emit('select', $event)"
  />
</template>
