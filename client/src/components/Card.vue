<template>
  <div class="card" :class="cardClass" @click="$emit('click')">
    <div class="rank" v-if="card">{{ card.rank?.toUpperCase() }}</div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  card: { type: Object, required: true },
  clickable: { type: Boolean, default: false }
})

const cardClass = computed(() => [
  props.card?.color || 'back',
  { clickable: props.clickable }
])
</script>

<style scoped>
.card {
  width: 70px;
  height: 100px;
  border-radius: 10px;
  border: 2px solid #333;
  display:flex;
  align-items:center;
  justify-content:center;
  font-weight: 800;
  cursor: default;
  user-select: none;
  box-shadow: 2px 2px 0 rgba(0,0,0,.2);
}
.card.clickable { cursor:pointer; transform: translateY(0); }
.card.clickable:hover { transform: translateY(-3px); }
.red { background: #ff5a5a; }
.yellow { background: #ffd84d; }
.green { background: #6adf7b; }
.blue { background: #5aa8ff; }
.wild { background: linear-gradient(45deg, #ff5a5a, #ffd84d, #6adf7b, #5aa8ff); }
.back { background: #333; } /* สำหรับ dummy card กองหลัง */
.rank { font-size: 18px; color: #111; text-shadow: 0 1px 0 rgba(255,255,255,.6); }
</style>

