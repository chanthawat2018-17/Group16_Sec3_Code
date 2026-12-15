<template>
  <div class="chat-box">
    <h3 class="chat-title">💬 Chat</h3>

    <div class="chat-messages" ref="messagesBox">
      <div v-for="(msg, i) in state.chat" :key="i" class="chat-message">
        <b>{{ msg.from }}:</b> <span>{{ msg.text }}</span>
      </div>
    </div>

    <form class="chat-form" @submit.prevent="sendChat">
      <input
        v-model="text"
        placeholder="Type your message..."
        class="chat-input"
      />
      <button class="chat-send">Send</button>
    </form>
  </div>
</template>

<script setup>
import { ref, nextTick } from 'vue'
import { state, send } from '../store'

const text = ref('')
const messagesBox = ref(null)

function sendChat() {
  if (!text.value.trim()) return
  send({ type: 'chat', text: text.value })
  text.value = ''

  // Scroll ลงล่างสุดอัตโนมัติหลังส่งข้อความ
  nextTick(() => {
    if (messagesBox.value) {
      messagesBox.value.scrollTop = messagesBox.value.scrollHeight
    }
  })
}
</script>

<style scoped>
.chat-box {
  background: rgba(255, 255, 255, 0.15);
  border-radius: 1rem;
  margin-top: 1.5rem;
  padding: 1rem;
  color: #fff;
  width: 360px;
  backdrop-filter: blur(6px);
}

.chat-title {
  font-size: 1.2rem;
  font-weight: 600;
  margin-bottom: 0.6rem;
  text-align: center;
}

.chat-messages {
  background: rgba(255, 255, 255, 0.1);
  border-radius: 0.6rem;
  height: 160px;
  overflow-y: auto;
  padding: 0.5rem;
  font-size: 0.95rem;
}

.chat-message {
  margin: 4px 0;
  word-break: break-word;
}

.chat-form {
  display: flex;
  margin-top: 0.5rem;
  gap: 0.5rem;
}

.chat-input {
  flex: 1;
  border: none;
  border-radius: 0.5rem;
  padding: 0.4rem 0.6rem;
  font-size: 0.95rem;
}

.chat-send {
  background: #ffcc00;
  border: none;
  border-radius: 0.5rem;
  padding: 0.4rem 0.8rem;
  font-weight: bold;
  cursor: pointer;
  color: #333;
}

.chat-send:hover {
  background: #ffe066;
}
</style>
