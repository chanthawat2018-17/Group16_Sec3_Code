import { reactive } from 'vue'

export const state = reactive({
  ws: null,
  connected: false,
  roomId: null,
  name: null,
  gameState: null,
  you: null,
  chat: [],
  gameOver: false,
  winner: null,
})

// ข้อความคิวไว้ก่อน websocket เปิด
const sendQueue = []

export function connect(roomId, name) {
  state.roomId = roomId
  state.name = name
  state.gameOver = false
  state.winner = null
  const ws = new WebSocket(`ws://${location.host}/ws/${roomId}`)
  state.ws = ws

  ws.onopen = () => {
    state.connected = true
    ws.send(JSON.stringify({ name }))
    while (sendQueue.length) ws.send(sendQueue.shift())
  }

  ws.onclose = () => {
    state.connected = false
  }

  ws.onmessage = (ev) => {
    const msg = JSON.parse(ev.data)
    console.log('[store] ws onmessage', msg)

    if (msg.type === 'game_over') {
      state.winner = msg.winner   // ควรเป็น { id, name }
      state.gameOver = true
      console.log('🎉 Winner:', state.winner) // ช่วยเช็กใน Console
      return
    }

    // ✅ lobby_state: ข้อมูลก่อนเริ่มเกม
    if (msg.type === 'lobby_state') {
      state.gameState = {
        players: msg.players || [],
        started: false,
        canStart2: !!msg.canStart2,
        canStart4: !!msg.canStart4,
      }
      return
    }
    if (msg.type === 'game_over') {
        state.winner = msg.winner         // เก็บข้อมูลผู้ชนะ
        state.gameOver = true              // ให้หน้า UI เปิด popup
        console.log('🎉 Winner:', msg.winner)
      return
    }

    // ✅ state: ขณะเล่นเกม
    if (msg.type === 'state') {
      state.gameState = msg.state
      state.you = msg.you
      return
    }

    // ✅ chat
    if (msg.type === 'chat') {
      state.chat.push({ from: msg.from, text: msg.text })
      return
    }
  }
}

export function send(obj) {
  const data = JSON.stringify(obj)
  if (state.connected && state.ws?.readyState === WebSocket.OPEN)
    state.ws.send(data)
  else sendQueue.push(data)
}

// ✅ ส่งข้อความแชท
export function sendChat(text) {
  send({ type: 'chat', text })
}
