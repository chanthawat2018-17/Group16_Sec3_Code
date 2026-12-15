<template>
  <WinnerModal v-if="state.gameOver" :winner="state.winner"
                @close="() => { state.gameOver = false; state.winner = null }" />



  <!-- ✅ หน้าห้อง Lobby -->
  <div v-if="!state.gameState?.started" class="lobby">
    <div class="lobby-box">
      <h1 class="title">🎮 UNO Lobby</h1>
      <h2 class="room">Room: {{ state.roomId }}</h2>

      <p class="waiting-text">
        Waiting for players... <br />
        <span class="hint">(Need at least 2 players to start)</span>
      </p>

      <div class="player-list">
        <h3>Players:</h3>
        <ul>
          <li v-for="p in state.gameState?.players" :key="p.id">
            <span class="avatar">{{ p.name.charAt(0).toUpperCase() }}</span>
            {{ p.name }}
          </li>
        </ul>
      </div>

      <div class="controls">
        <button
          class="btn start2"
          :disabled="!state.gameState?.canStart2"
          @click="startGame"
        >
          ▶ Start (2+ Players)
        </button>
        <button
          class="btn start4"
          :disabled="!state.gameState?.canStart4"
          @click="startGame"
        >
          🚀 Start (4 Players)
        </button>
      </div>
    </div>
  </div>

  <!-- ✅ แสดงหน้าเกม -->
  <Game v-else />
</template>

<script setup>
import { state, send } from '../store'
import Game from './Game.vue'
import WinnerModal from '../components/WinnerModal.vue'

function startGame() {
  send({ type: 'start_game' })
}
</script>

<style scoped>
.lobby {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100vh;
  background: linear-gradient(135deg, #4ecb4e, #3ca03c);
  color: white;
  font-family: 'Poppins', sans-serif;
}

.lobby-box {
  background: rgba(255, 255, 255, 0.1);
  border-radius: 1rem;
  padding: 2rem 3rem;
  text-align: center;
  backdrop-filter: blur(8px);
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.25);
}

.title {
  font-size: 2.5rem;
  margin-bottom: 0.5rem;
}

.room {
  font-weight: 500;
  margin-bottom: 1rem;
}

.waiting-text {
  font-size: 1.1rem;
  margin-bottom: 1rem;
}

.hint {
  font-size: 0.9rem;
  opacity: 0.8;
}

.player-list {
  background: rgba(0, 0, 0, 0.2);
  border-radius: 1rem;
  padding: 1rem 2rem;
  margin-bottom: 1.5rem;
}

.player-list h3 {
  margin-bottom: 0.5rem;
}

.player-list ul {
  list-style: none;
  padding: 0;
  margin: 0;
}

.player-list li {
  display: flex;
  align-items: center;
  margin-bottom: 0.5rem;
}

.avatar {
  background: #ffeb3b;
  color: #333;
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  font-weight: bold;
  margin-right: 0.8rem;
}

.controls {
  display: flex;
  justify-content: center;
  gap: 1rem;
}

.btn {
  background: white;
  color: #333;
  border: none;
  padding: 0.6rem 1.2rem;
  border-radius: 0.8rem;
  font-weight: 600;
  cursor: pointer;
  transition: 0.2s;
}

.btn:hover {
  transform: scale(1.05);
}

.start2 {
  background: #c8e6c9;
}

.start4 {
  background: #ffcdd2;
}
</style>
