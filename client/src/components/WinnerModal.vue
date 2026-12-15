<template>
  <div class="overlay" @click.self="$emit('close')">
    <div class="modal">
      <h2 class="title">🎉 ผู้ชนะ!</h2>

      <p class="name">
        <span class="label">Winner:</span>
        <strong>{{ displayName }}</strong>
      </p>

      <div class="actions">
        <button class="btn primary" @click="$emit('close')">ปิด</button>
      </div>

      <!-- 🔧 Debug toggle: กด Alt+D เพื่อดูข้อมูลดิบเวลาทดสอบ -->
      <pre v-if="showDebug" class="debug">{{ winner }}</pre>
    </div>
  </div>
</template>

<script setup>
import { computed, ref, onMounted, onBeforeUnmount } from 'vue'

const props = defineProps({
  winner: { type: Object, default: null }
})

const displayName = computed(() => {
  // รองรับโครงสร้าง winner ที่อาจแตกต่าง
  if (props.winner?.name) return props.winner.name
  if (props.winner?.username) return props.winner.username
  if (props.winner?.displayName) return props.winner.displayName
  return 'Unknown'
})

// กด Alt+D เพื่อเปิด/ปิด debug ในตอนทดสอบ
const showDebug = ref(false)
function onKey(e) {
  if (e.altKey && (e.key === 'd' || e.key === 'D')) showDebug.value = !showDebug.value
}
onMounted(() => window.addEventListener('keydown', onKey))
onBeforeUnmount(() => window.removeEventListener('keydown', onKey))
</script>

<style scoped>
/* พื้นหลังโปร่งทึบทั้งหน้าจอ */
.overlay {
  position: fixed;
  inset: 0;
  background: rgba(0,0,0,0.6);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 9999;
}

/* กล่องโมดัล */
.modal {
  width: min(92vw, 480px);
  background: #ffffff;
  border-radius: 16px;
  padding: 24px;
  box-shadow: 0 20px 60px rgba(0,0,0,0.25);
  text-align: center;

  /* 👇 บังคับสีตัวอักษรให้เห็นชัด (แก้ปัญหาตัวหนังสือหาย) */
  color: #1f2937; /* slate-800 */
}

.title {
  margin: 0 0 8px;
  font-size: 1.6rem;
  font-weight: 800;
}

.name {
  margin: 8px 0 24px;
  font-size: 1.2rem;
}

.label {
  opacity: .7;
  margin-right: 6px;
}

.actions {
  display: flex;
  justify-content: center;
  gap: 12px;
}

.btn {
  padding: 10px 16px;
  border-radius: 12px;
  border: none;
  cursor: pointer;
  font-weight: 700;
}

.btn.primary {
  background: #2ecc71;
  color: white;
}
.btn.primary:hover { filter: brightness(0.95); }

/* Debug box (optional) */
.debug {
  text-align: left;
  margin-top: 16px;
  padding: 10px 12px;
  background: #f8fafc; /* slate-50 */
  border: 1px solid #e5e7eb; /* gray-200 */
  border-radius: 10px;
  color: #111827; /* gray-900 */
  white-space: pre-wrap;
  word-break: break-all;
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace;
  font-size: 12px;
}
</style>
