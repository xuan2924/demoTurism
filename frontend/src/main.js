import { createApp } from 'vue'
import { createPinia } from 'pinia'
import router from './router'
import App from './App.vue'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import './styles/tailwind.css'
import './styles/main.scss'

const app = createApp(App)

// Global error handler for debugging
app.config.errorHandler = (err, vm, info) => {
  console.error('Vue Error:', err)
  console.error('Component:', vm)
  console.error('Error Info:', info)
  
  // Check for instance initialization error
  if (err.message && err.message.includes('Cannot access')) {
    console.error('Instance initialization error detected:', {
      message: err.message,
      stack: err.stack,
      component: vm?.$options?.name || 'Unknown'
    })
  }
}

// Handle unhandled promise rejections
window.addEventListener('unhandledrejection', (event) => {
  console.error('Unhandled Promise Rejection:', event.reason)
  if (event.reason && event.reason.message && event.reason.message.includes('instance')) {
    console.error('Instance-related promise rejection:', event.reason)
  }
})

app.use(createPinia())
app.use(router)
app.use(ElementPlus)

app.mount('#app')
