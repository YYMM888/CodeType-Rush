<template>
  <div class="home">
    <div class="hero">
      <h1>CodeType Rush</h1>
      <p class="subtitle">编程打字测速闯关小游戏</p>
      <p class="desc">提升你的代码输入速度，从入门到大师，逐级挑战！</p>
    </div>

    <div class="levels">
      <h2>选择关卡 <button class="btn-guide" @click="showGuide = true">难度说明</button></h2>
      <div class="level-grid">
        <div v-for="level in levels" :key="level.id" class="level-card">
          <div class="level-header">
            <span class="level-badge">Lv.{{ level.id }}</span>
            <span class="level-name">{{ level.name }}</span>
          </div>
          <div class="level-info">
            <p>时间限制: {{ level.time_limit }}s</p>
            <p>最低正确率: {{ (level.min_accuracy * 100).toFixed(0) }}%</p>
            <p>最低速度: {{ level.min_speed }} 字符/分钟</p>
          </div>
          <button class="btn-primary" @click="goToGame(level.id)">开始挑战</button>
        </div>
      </div>
    </div>

    <div class="stats" v-if="questionCount">
      <h2>题库统计</h2>
      <div class="stat-row">
        <span>总题数: {{ questionCount.total }}</span>
        <span v-for="i in 5" :key="i">Lv.{{ i }}: {{ questionCount['level_' + i] || 0 }}</span>
      </div>
    </div>

    <LevelGuide :visible="showGuide" @close="showGuide = false" />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { systemApi, questionApi } from '../api/index.js'
import LevelGuide from '../components/LevelGuide.vue'

const router = useRouter()
const levels = ref([])
const questionCount = ref(null)
const showGuide = ref(false)

onMounted(async () => {
  try {
    const configRes = await systemApi.config()
    levels.value = configRes.data.data.levels || []
    const countRes = await questionApi.count()
    questionCount.value = countRes.data.data
  } catch (e) {
    console.error('Failed to load config:', e)
  }
})

function goToGame(level) {
  router.push({ path: '/game', query: { level } })
}
</script>

<style scoped>
.home {
  text-align: center;
}

.hero {
  padding: 3rem 0;
}

.hero h1 {
  font-size: 3rem;
  color: #00d4ff;
  margin-bottom: 0.5rem;
}

.subtitle {
  font-size: 1.3rem;
  color: #a0a0a0;
  margin-bottom: 1rem;
}

.desc {
  color: #718096;
}

.levels {
  margin-top: 2rem;
}

.levels h2 {
  margin-bottom: 1.5rem;
  color: #00d4ff;
  display: flex;
  align-items: center;
  gap: 1rem;
}

.btn-guide {
  font-size: 0.85rem;
  padding: 0.3rem 0.8rem;
  background: #0f3460;
  color: #00d4ff;
  border: 1px solid #00d4ff;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.3s;
}

.btn-guide:hover {
  background: rgba(0, 212, 255, 0.15);
}

.level-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 1.5rem;
  margin-bottom: 2rem;
}

.level-card {
  background: #16213e;
  border: 1px solid #0f3460;
  border-radius: 12px;
  padding: 1.5rem;
  transition: transform 0.3s, border-color 0.3s;
}

.level-card:hover {
  transform: translateY(-4px);
  border-color: #00d4ff;
}

.level-header {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin-bottom: 1rem;
}

.level-badge {
  background: #0f3460;
  color: #00d4ff;
  padding: 0.2rem 0.6rem;
  border-radius: 4px;
  font-size: 0.85rem;
}

.level-name {
  font-size: 1.2rem;
  font-weight: bold;
}

.level-info {
  text-align: left;
  margin-bottom: 1rem;
  color: #a0a0a0;
  font-size: 0.9rem;
}

.level-info p {
  margin: 0.3rem 0;
}

.stats {
  margin-top: 2rem;
  padding: 1.5rem;
  background: #16213e;
  border-radius: 12px;
}

.stats h2 {
  margin-bottom: 1rem;
  color: #00d4ff;
}

.stat-row {
  display: flex;
  gap: 2rem;
  justify-content: center;
  flex-wrap: wrap;
  color: #a0a0a0;
}
</style>
