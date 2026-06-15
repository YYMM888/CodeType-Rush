<template>
  <div class="scoreboard">
    <div class="score-item">
      <span class="score-label">得分</span>
      <span class="score-value">{{ score }}</span>
    </div>
    <div class="score-item">
      <span class="score-label">正确率</span>
      <span class="score-value">{{ (accuracy * 100).toFixed(1) }}%</span>
    </div>
    <div class="score-item">
      <span class="score-label">速度</span>
      <span class="score-value">{{ speed }} cpm</span>
    </div>
  </div>
</template>

<script setup>
defineProps({
  score: { type: Number, default: 0 },
  accuracy: { type: Number, default: 0 },
  speed: { type: Number, default: 0 },
})
</script>

<style scoped>
.scoreboard {
  display: flex;
  gap: 2rem;
  padding: 1rem;
  background: #16213e;
  border-radius: 8px;
  border: 1px solid #0f3460;
}

.score-item {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.score-label {
  font-size: 0.8rem;
  color: #718096;
}

.score-value {
  font-size: 1.3rem;
  color: #00d4ff;
  font-weight: bold;
}
</style>
