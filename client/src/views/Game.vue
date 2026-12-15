<template>
  <!-- ✅ Pop-up ผู้ชนะ -->
  <WinnerModal v-if="state.gameOver" :winner="state.winner" @close="goLobby" />

  <div class="game-container" v-if="state.gameState">
    <div class="center-area">
      <div class="deck-area">
        <div class="deck-stack">
          <Card class="deck-back" back />
          <Card
            v-if="state.gameState.top"
            :card="state.gameState.top"
            class="deck-top"
          />
        </div>
        <div class="info">
          <div v-if="state.gameState.pendingDraw">+{{ state.gameState.pendingDraw }}</div>
          <div class="turn-indicator" v-if="isYourTurn">Your Turn!</div>
        </div>
      </div>
    </div>

    <div class="bottom-hand">
      <div class="player-name">{{ playerName }}</div>
      <div class="cards">
        <Card
          v-for="(c, i) in yourHand"
          :key="i"
          :card="c"
          :clickable="isPlayable(c) && isYourTurn"
          @click="play(i, c)"
        />
      </div>

      <div class="actions">
        <button :disabled="!isYourTurn" @click="draw" class="btn">Draw</button>
        <button
          :disabled="!isYourTurn || yourHand.length !== 1 || saidUNO"
          @click="sayUNO"
          class="btn uno"
        >
          UNO!
        </button>
      </div>
    </div>

    <div v-if="showColorPicker" class="color-picker-overlay">
      <div class="color-picker">
        <h3>เลือกสี</h3>
        <div class="colors">
          <button
            v-for="color in colors"
            :key="color"
            :class="['color-btn', color]"
            @click="selectColor(color)"
          ></button>
        </div>
        <button class="cancel-btn" @click="cancelColor">ยกเลิก</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { state, send } from '../store'
import Card from '../components/Card.vue'
import WinnerModal from '../components/WinnerModal.vue'
import { useRouter } from 'vue-router'

const router = useRouter()
function goLobby() {
  state.gameOver = false
  state.winner = null
  router.push('/')
}

const playerName = computed(() => state.you?.name || localStorage.getItem('playerName') || 'You')
const yourHand = computed(() => state.you?.hand || [])
const isYourTurn = computed(() => state.gameState?.turn === state.you?.id)
const saidUNO = computed(() => state.you?.said_uno)

const showColorPicker = ref(false)
const selectedCardIndex = ref(null)
const selectedCard = ref(null)
const colors = ['red', 'yellow', 'green', 'blue']

function selectColor(color) {
  if (selectedCardIndex.value !== null) {
    send({
      type: 'play',
      index: selectedCardIndex.value,
      color,
      uno: yourHand.value.length === 2,
    })
  }
  showColorPicker.value = false
  selectedCardIndex.value = null
  selectedCard.value = null
}

function cancelColor() {
  showColorPicker.value = false
  selectedCardIndex.value = null
  selectedCard.value = null
}

function canMatch(card, top) {
  if (!top) return true
  if (card.color === 'wild') return true
  const topColor = top.effectiveColor || top.setColor || top.color
  return card.color === topColor || card.rank === top.rank
}

function isPlayable(card) {
  const top = state.gameState?.top
  if (state.gameState?.pendingDraw > 0 && !['+2', '+4'].includes(card.rank)) return false
  return canMatch(card, top)
}

function play(index, card) {
  if (!isPlayable(card)) return
  if (card.color === 'wild') {
    showColorPicker.value = true
    selectedCardIndex.value = index
    selectedCard.value = card
    return
  }
  send({ type: 'play', index, uno: yourHand.value.length === 2 })
}

function draw() {
  send({ type: 'draw' })
}

function sayUNO() {
  send({ type: 'uno' })
}
</script>

<style scoped>
.game-container {
  position: relative;
  background: #3ca03c;
  background-image: radial-gradient(circle at center, #4ecb4e 0%, #3ca03c 100%);
  width: 100%;
  height: 100vh;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.center-area {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  flex-grow: 1;
}

.deck-area {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.deck-stack {
  position: relative;
  width: 120px;
  height: 160px;
}

.deck-back {
  position: absolute;
  top: 0;
  left: 0;
  transform: rotate(-10deg);
}

.deck-top {
  position: absolute;
  top: 5px;
  left: 5px;
  transform: rotate(5deg);
}

.bottom-hand {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding-bottom: 1rem;
}

.player-name {
  color: #fff;
  font-size: 1.3rem;
  font-weight: bold;
  margin-bottom: 0.6rem;
  text-shadow: 1px 1px 3px rgba(0, 0, 0, 0.5);
}

.cards {
  display: flex;
  gap: 0.5rem;
  flex-wrap: wrap;
  justify-content: center;
}

.actions {
  margin-top: 10px;
  display: flex;
  gap: 1rem;
}

.btn {
  background: #fff;
  border: none;
  padding: 8px 16px;
  border-radius: 10px;
  font-weight: bold;
  cursor: pointer;
  transition: 0.2s;
}

.btn:hover {
  transform: scale(1.05);
  background: #f7f7f7;
}

.btn.uno {
  background: #ff4747;
  color: #fff;
}

/* 🎨 Popup เลือกสี */
.color-picker-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.6);
  display: flex;
  align-items: center;
  justify-content: center;
}

.color-picker {
  background: white;
  padding: 1.5rem 2rem;
  border-radius: 1rem;
  text-align: center;
  box-shadow: 0 0 20px rgba(0, 0, 0, 0.3);
}

.color-picker h3 {
  margin-bottom: 1rem;
}

.colors {
  display: flex;
  justify-content: center;
  gap: 1rem;
  margin-bottom: 1rem;
}

.color-btn {
  width: 50px;
  height: 50px;
  border-radius: 50%;
  border: none;
  cursor: pointer;
  transition: transform 0.2s;
}

.color-btn:hover {
  transform: scale(1.15);
}

.color-btn.red {
  background: red;
}

.color-btn.yellow {
  background: gold;
}

.color-btn.green {
  background: limegreen;
}

.color-btn.blue {
  background: dodgerblue;
}

.cancel-btn {
  background: #ddd;
  border: none;
  padding: 0.5rem 1rem;
  border-radius: 10px;
  cursor: pointer;
}
</style>
