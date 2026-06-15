<template>
  <div class="timer" :class="{ warning: remaining <= 10 }">
    <span class="timer-icon">⏱</span>
    <span class="timer-value">{{ formatTime(remaining) }}</span>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue'

const props = defineProps({
  limit: { type: Number, default: 60 }
})

const emit = defineEmits(['timeout'])

const remaining = ref(props.limit)
let intervalId = null

function startTimer() {
  stopTimer()
  remaining.value = props.limit
  intervalId = setInterval(() => {
    remaining.value--
    if (remaining.value <= 0) {
      remaining.value = 0
      stopTimer()
      emit('timeout')
    }
  }, 1000)
}

function stopTimer() {
  if (intervalId) {
    clearInterval(intervalId)
    intervalId = null
  }
}

function reset() {
  startTimer()
}

function formatTime(seconds) {
  const m = Math.floor(seconds / 60)
  const s = seconds % 60
  return `${m}:${s.toString().padStart(2, '0')}`
}

onMounted(() => startTimer())
onUnmounted(() => stopTimer())

watch(() => props.limit, () => startTimer())

defineExpose({ reset })
</script>

<style scoped>
.timer {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 1.2rem;
  color: #00d4ff;
  padding: 0.4rem 1rem;
  background: #0f3460;
  border-radius: 6px;
}

.timer.warning {
  color: #ff4757;
  animation: pulse 1s infinite;
}

.timer-icon { font-size: 1rem; }

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}
</style>
