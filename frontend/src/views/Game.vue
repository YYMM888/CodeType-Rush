<template>
  <div class="game-page">
    <div v-if="store.status === 'idle'" class="game-setup">
      <h2>准备开始</h2>
      <button class="btn-guide" @click="showGuide = true">查看难度说明</button>
      <div class="form-group">
        <label>玩家名称</label>
        <input v-model="playerName" placeholder="输入你的名字" maxlength="20" />
      </div>
      <div class="form-group">
        <label>选择关卡</label>
        <select v-model="selectedLevel">
          <option v-for="i in 5" :key="i" :value="i">Lv.{{ i }}</option>
        </select>
      </div>
      <button class="btn-primary" @click="start" :disabled="loading">
        {{ loading ? '加载中...' : '开始游戏' }}
      </button>
      <p v-if="error" class="error">{{ error }}</p>
    </div>

    <div v-else-if="store.status === 'playing'" class="game-area">
      <div class="game-header">
        <div class="info-bar">
          <span>关卡: {{ store.levelConfig?.name }}</span>
          <span>题目: {{ store.currentIndex + 1 }} / {{ store.totalQuestions }}</span>
          <span>得分: {{ store.totalScore }}</span>
        </div>
        <Timer ref="timerRef" :limit="store.levelConfig?.time_limit || 60" @timeout="handleTimeout" />
      </div>

      <TypingArea
        :question="store.currentQuestion"
        @submit="handleSubmit"
      />

      <div v-if="lastResult" class="last-result">
        <span :class="lastResult.accuracy >= 0.8 ? 'good' : 'bad'">
          正确率: {{ (lastResult.accuracy * 100).toFixed(1) }}%
        </span>
        <span v-if="comboStreak >= 2" class="combo">Combo x{{ comboStreak }}</span>
      </div>
    </div>

    <div v-else class="game-over">
      <h2>{{ store.status === 'timeout' ? '时间到！' : '游戏结束！' }}</h2>
      <div v-if="summary" class="summary">
        <div class="summary-grid">
          <div class="stat-card">
            <div class="stat-value">{{ summary.total_score }}</div>
            <div class="stat-label">总分</div>
          </div>
          <div class="stat-card">
            <div class="stat-value">{{ (summary.accuracy * 100).toFixed(1) }}%</div>
            <div class="stat-label">正确率</div>
          </div>
          <div class="stat-card">
            <div class="stat-value">{{ summary.speed_cpm }}</div>
            <div class="stat-label">速度(字符/分)</div>
          </div>
          <div class="stat-card">
            <div class="stat-value">{{ summary.total_time }}s</div>
            <div class="stat-label">总用时</div>
          </div>
        </div>
        <div class="pass-result" :class="summary.passed ? 'passed' : 'failed'">
          {{ summary.passed ? '恭喜通关！' : '未能通关，继续加油！' }}
        </div>
      </div>
      <div class="game-actions">
        <button class="btn-primary" @click="restart">再来一次</button>
        <button class="btn-secondary" @click="$router.push('/')">返回首页</button>
      </div>
    </div>

    <LevelGuide :visible="showGuide" @close="showGuide = false" />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { useGameStore } from '../stores/game.js'
import TypingArea from '../components/TypingArea.vue'
import Timer from '../components/Timer.vue'
import LevelGuide from '../components/LevelGuide.vue'

const route = useRoute()
const store = useGameStore()

const playerName = ref('匿名玩家')
const selectedLevel = ref(1)
const loading = ref(false)
const error = ref('')
const lastResult = ref(null)
const summary = ref(null)
const timerRef = ref(null)
const showGuide = ref(false)
const comboStreak = ref(0)

onMounted(() => {
  store.reset()
  if (route.query.level) {
    selectedLevel.value = parseInt(route.query.level)
  }
})

async function start() {
  error.value = ''
  loading.value = true
  try {
    await store.startGame(selectedLevel.value, playerName.value)
  } catch (e) {
    error.value = e.response?.data?.detail || '启动游戏失败'
  } finally {
    loading.value = false
  }
}

async function handleSubmit(typed) {
  try {
    const data = await store.submitAnswer(typed)
    lastResult.value = data.result
    comboStreak.value = data.combo_streak || 0
    if (data.is_finished) {
      await endGame()
    } else if (timerRef.value) {
      timerRef.value.reset()
    }
  } catch (e) {
    error.value = e.response?.data?.detail || '提交失败'
  }
}

async function handleTimeout() {
  await endGame()
}

async function endGame() {
  try {
    summary.value = await store.finishGame()
  } catch (e) {
    console.error(e)
  }
}

function restart() {
  store.reset()
  summary.value = null
  lastResult.value = null
  error.value = ''
}
</script>

<style scoped>
.game-setup {
  max-width: 400px;
  margin: 2rem auto;
  text-align: center;
}

.game-setup h2 {
  color: #00d4ff;
  margin-bottom: 1.5rem;
}

.btn-guide {
  font-size: 0.85rem;
  padding: 0.3rem 0.8rem;
  background: #0f3460;
  color: #00d4ff;
  border: 1px solid #00d4ff;
  border-radius: 4px;
  cursor: pointer;
  margin-bottom: 1.5rem;
  transition: all 0.3s;
}

.btn-guide:hover {
  background: rgba(0, 212, 255, 0.15);
}

.form-group {
  margin-bottom: 1rem;
  text-align: left;
}

.form-group label {
  display: block;
  margin-bottom: 0.3rem;
  color: #a0a0a0;
}

.form-group input,
.form-group select {
  width: 100%;
}

.error {
  color: #ff4757;
  margin-top: 1rem;
}

.game-area {
  max-width: 800px;
  margin: 0 auto;
}

.game-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
  flex-wrap: wrap;
  gap: 1rem;
}

.info-bar {
  display: flex;
  gap: 1.5rem;
  color: #a0a0a0;
}

.last-result {
  margin-top: 1rem;
  text-align: center;
  font-size: 1.1rem;
}

.good { color: #2ed573; }
.bad { color: #ff4757; }
.combo { color: #ffd700; font-weight: bold; margin-left: 1rem; animation: comboPulse 0.5s; }

@keyframes comboPulse {
  0% { transform: scale(1); }
  50% { transform: scale(1.3); }
  100% { transform: scale(1); }
}

.game-over {
  text-align: center;
  max-width: 600px;
  margin: 2rem auto;
}

.game-over h2 {
  color: #00d4ff;
  margin-bottom: 1.5rem;
  font-size: 2rem;
}

.summary-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 1rem;
  margin-bottom: 1.5rem;
}

.stat-card {
  background: #16213e;
  border: 1px solid #0f3460;
  border-radius: 8px;
  padding: 1rem;
}

.stat-value {
  font-size: 1.8rem;
  color: #00d4ff;
  font-weight: bold;
}

.stat-label {
  color: #a0a0a0;
  font-size: 0.9rem;
  margin-top: 0.3rem;
}

.pass-result {
  font-size: 1.3rem;
  padding: 1rem;
  border-radius: 8px;
  margin-bottom: 1.5rem;
}

.passed {
  background: rgba(46, 213, 115, 0.1);
  color: #2ed573;
  border: 1px solid #2ed573;
}

.failed {
  background: rgba(255, 71, 87, 0.1);
  color: #ff4757;
  border: 1px solid #ff4757;
}

.game-actions {
  display: flex;
  gap: 1rem;
  justify-content: center;
}
</style>
