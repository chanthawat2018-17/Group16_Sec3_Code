<template>
  <div class="player-bar">
    <p>Player: {{ name }}</p>
  </div>
</template>

<script setup>
defineProps({
  name: {
    type: String,
    default: 'Unknown Player'
  }
})
</script>

<style scoped>
.player-bar {
  padding: 8px;
  border: 1px solid #ccc;
  margin-bottom: 4px;
  border-radius: 6px;
}
</style>
