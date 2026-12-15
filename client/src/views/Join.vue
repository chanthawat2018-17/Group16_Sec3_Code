<template>
  <div class="join-page">
    <h1>Join UNO Game</h1>
    <form @submit.prevent="joinGame" class="join-form">
      <label>
        Name:
        <input v-model="name" placeholder="Enter your name" required />
      </label>

      <label>
        Room Code:
        <input v-model="room" placeholder="Enter room code" required />
      </label>

      <button type="submit">Join Game</button>
    </form>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const name = ref('')
const room = ref('')

function joinGame() {
  localStorage.setItem('playerName', name.value)
    router.push(`/game/${room.value}`)

}
</script>

<style scoped>
.join-page {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100vh;
  background: #32a852;
  color: white;
}
.join-form {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}
input {
  padding: 0.5rem;
  border-radius: 0.5rem;
  border: none;
}
button {
  background: #ffcc00;
  border: none;
  padding: 0.5rem 1rem;
  border-radius: 0.5rem;
  cursor: pointer;
}
</style>
