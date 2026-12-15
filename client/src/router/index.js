// src/router/index.js
import { createRouter, createWebHistory } from 'vue-router'

// นำเข้า Views
import Lobby from '../views/Lobby.vue'
import Game from '../views/Game.vue'

// กำหนด routes
const routes = [
  {
    path: '/',           // หน้าแรก
    name: 'Lobby',
    component: Lobby
  },
  {
    path: '/game/:roomId', // หน้าเกม โดย roomId เป็น dynamic param
    name: 'Game',
    component: Game,
    props: true           // ให้ roomId ถูกส่งเป็น props
  }
]

// สร้าง router
const router = createRouter({
  history: createWebHistory(), // ใช้ HTML5 history mode
  routes
})

export default router
