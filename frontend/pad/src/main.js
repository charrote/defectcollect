import { createApp } from 'vue'
import { createPinia } from 'pinia'
import { createRouter, createWebHistory } from 'vue-router'
import App from './App.vue'
import Vant from 'vant'
import { Toast, Notify } from 'vant'
import 'vant/lib/index.css'
import './style.css'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      name: 'Home',
      component: () => import('./views/Home.vue')
    },
    {
      path: '/records',
      name: 'Records',
      component: () => import('./views/Records.vue')
    }
  ]
})

const app = createApp(App)
app.use(createPinia())
app.use(router)
app.use(Vant)
app.use(Toast)
app.use(Notify)
app.mount('#app')
