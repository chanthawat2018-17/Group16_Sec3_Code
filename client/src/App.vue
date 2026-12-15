<template>
  <div class="app">
    <!-- Header -->
    <header class="header">
      <h1 class="logo">🎴 UNO Online</h1>
    </header>

    <!-- หน้ารอ Join -->
    <div v-if="!state.connected" class="join-container">
      <div class="join-card">
        <h2>Join a Game</h2>
        <input v-model="roomId" placeholder="Enter Room ID" class="input" />
        <input v-model="name" placeholder="Enter Your Name" class="input" />
        <button class="btn-join" @click="join">Join Game</button>
      </div>
    </div>

    <!-- หน้าหลัก (Lobby หรือ Game) -->
    <div v-else class="main-container">
      <Lobby v-if="!state.state?.started" />
      <Game v-else />

      <!-- Chat -->
      <section class="chat">
        <h3>💬 Chat</h3>
        <div class="chat-box">
          <div v-for="(c, i) in state.chat" :key="i" class="chat-line">
            <b>{{ c.from }}:</b> {{ c.text }}
          </div>
        </div>

        <form @submit.prevent="sendChat" class="chat-form">
          <input v-model="text" placeholder="Type your message..." class="chat-input" />
          <button class="btn-send">Send</button>
        </form>
      </section>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { state, connect, send } from './store'
import Lobby from './views/Lobby.vue'
import Game from './views/Game.vue'

const roomId = ref('room-1')
const name = ref('')
const text = ref('')

async function join() {
  if (!roomId.value || !name.value) {
    alert('Please enter your name and room ID!')
    return
  }
  await connect(roomId.value.trim(), name.value.trim())
}

function sendChat() {
  if (!text.value) return
  send({ type: 'chat', text: text.value })
  text.value = ''
}
</script>

<style scoped>
/* 🔹 พื้นหลังและโครงหลัก */
.app {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background: linear-gradient(135deg, #ff3c3c, #ffcc00, #32a852);
  background-size: 300% 300%;
  animation: gradientMove 8s ease infinite;
  color: #fff;
  font-family: "Poppins", sans-serif;
}

/* 🔹 Header */
.header {
  text-align: center;
  padding: 1rem 0;
  background: rgba(0, 0, 0, 0.2);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.25);
}
.logo {
  font-size: 2rem;
  font-weight: 700;
  letter-spacing: 1px;
}

/* 🔹 Join Card */
.join-container {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
}
.join-card {
  background: rgba(255, 255, 255, 0.9);
  color: #222;
  padding: 2rem 3rem;
  border-radius: 20px;
  box-shadow: 0 10px 20px rgba(0, 0, 0, 0.25);
  text-align: center;
  width: 320px;
}
.join-card h2 {
  margin-bottom: 1rem;
}
.input {
  display: block;
  width: 100%;
  padding: 0.7rem;
  margin-bottom: 1rem;
  border: none;
  border-radius: 10px;
  font-size: 1rem;
  outline: none;
}
.btn-join {
  width: 100%;
  padding: 0.8rem;
  border: none;
  border-radius: 10px;
  background: linear-gradient(90deg, #ff4747, #ffcc00);
  color: white;
  font-size: 1.1rem;
  font-weight: bold;
  cursor: pointer;
  transition: 0.25s;
}
.btn-join:hover {
  transform: scale(1.05);
  filter: brightness(1.1);
}

/* 🔹 Lobby/Game Container */
.main-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 1rem;
}

/* 🔹 Chat Section */
.chat {
  margin-top: 1rem;
  width: 100%;
  max-width: 600px;
  background: rgba(255, 255, 255, 0.15);
  border-radius: 15px;
  padding: 1rem;
  backdrop-filter: blur(6px);
}
.chat h3 {
  margin-bottom: 0.5rem;
}
.chat-box {
  max-height: 200px;
  overflow-y: auto;
  margin-bottom: 0.5rem;
  background: rgba(0, 0, 0, 0.25);
  border-radius: 10px;
  padding: 0.5rem;
}
.chat-line {
  margin-bottom: 0.25rem;
  font-size: 0.95rem;
}
.chat-form {
  display: flex;
  gap: 0.5rem;
}
.chat-input {
  flex: 1;
  border: none;
  padding: 0.6rem;
  border-radius: 8px;
  font-size: 1rem;
}
.btn-send {
  background: #ffcc00;
  border: none;
  padding: 0.6rem 1rem;
  border-radius: 8px;
  font-weight: bold;
  cursor: pointer;
  transition: 0.2s;
}
.btn-send:hover {
  background: #ffd633;
  transform: scale(1.05);
}

/* 🔹 Animation */
@keyframes gradientMove {
  0% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
  100% { background-position: 0% 50%; }
}
</style>
