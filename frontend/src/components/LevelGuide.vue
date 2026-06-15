<template>
  <div v-if="visible" class="guide-overlay" @click.self="close">
    <div class="guide-modal">
      <div class="guide-header">
        <h2>关卡难度说明</h2>
        <button class="close-btn" @click="close">&times;</button>
      </div>
      <div class="guide-body">
        <p class="guide-intro">每个关卡对正确率、打字速度和时间有不同要求，达标即可通关晋级。</p>
        <table class="guide-table">
          <thead>
            <tr>
              <th>关卡</th>
              <th>名称</th>
              <th>时间限制</th>
              <th>最低正确率</th>
              <th>最低速度</th>
              <th>通关说明</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="level in levels" :key="level.id" :class="'level-row-' + level.id">
              <td><span class="badge">Lv.{{ level.id }}</span></td>
              <td>{{ level.name }}</td>
              <td>{{ level.time_limit }}s</td>
              <td>{{ (level.min_accuracy * 100).toFixed(0) }}%</td>
              <td>{{ level.min_speed }} 字符/分</td>
              <td class="desc-cell">{{ levelDesc(level.id) }}</td>
            </tr>
          </tbody>
        </table>
        <div class="scoring-section">
          <h3>计分规则</h3>
          <ul>
            <li><strong>基础分</strong>：每正确字符 {{ scoring.base_score_per_char || 10 }} 分</li>
            <li><strong>高精度奖励</strong>：正确率 ≥ 95% 时，得分 × {{ scoring.accuracy_bonus_multiplier || 2.0 }}</li>
            <li><strong>速度奖励</strong>：正确率 ≥ 80% 时，得分 × {{ scoring.speed_bonus_multiplier || 1.5 }}</li>
            <li><strong>连击奖励</strong>：连续 2 题及以上正确率 ≥ 80%，每连击额外 +{{ scoring.combo_bonus || 50 }} × (连击数-1) 分</li>
          </ul>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { systemApi } from '../api/index.js'

const props = defineProps({
  visible: { type: Boolean, default: false }
})

const emit = defineEmits(['close'])

const levels = ref([])
const scoring = ref({})

onMounted(async () => {
  try {
    const res = await systemApi.config()
    levels.value = res.data.data.levels || []
    scoring.value = res.data.data.scoring || {}
  } catch (e) {
    console.error(e)
  }
})

function levelDesc(id) {
  const descs = {
    1: '适合新手，节奏宽松，熟悉代码输入',
    2: '要求基本准确率和速度，开始计时压力',
    3: '中等难度，需要较高正确率和流畅输入',
    4: '高难挑战，时间紧迫，容错率低',
    5: '大师级，极速极准，追求极限表现',
  }
  return descs[id] || ''
}

function close() {
  emit('close')
}
</script>

<style scoped>
.guide-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.7);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.guide-modal {
  background: #16213e;
  border: 1px solid #0f3460;
  border-radius: 12px;
  max-width: 750px;
  width: 90%;
  max-height: 85vh;
  overflow-y: auto;
}

.guide-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 1.2rem 1.5rem;
  border-bottom: 1px solid #0f3460;
}

.guide-header h2 {
  color: #00d4ff;
  margin: 0;
}

.close-btn {
  background: none;
  border: none;
  color: #a0a0a0;
  font-size: 1.8rem;
  cursor: pointer;
  line-height: 1;
}

.close-btn:hover {
  color: #ff4757;
}

.guide-body {
  padding: 1.5rem;
}

.guide-intro {
  color: #a0a0a0;
  margin-bottom: 1.2rem;
}

.guide-table {
  width: 100%;
  border-collapse: collapse;
  margin-bottom: 1.5rem;
}

.guide-table th,
.guide-table td {
  padding: 0.6rem 0.8rem;
  text-align: left;
  border-bottom: 1px solid #2d3748;
  font-size: 0.9rem;
}

.guide-table th {
  color: #00d4ff;
  background: #0d1b2a;
  white-space: nowrap;
}

.badge {
  background: #0f3460;
  color: #00d4ff;
  padding: 0.15rem 0.5rem;
  border-radius: 4px;
  font-size: 0.8rem;
}

.desc-cell {
  color: #718096;
  font-size: 0.85rem;
}

.level-row-1 { border-left: 3px solid #2ed573; }
.level-row-2 { border-left: 3px solid #7bed9f; }
.level-row-3 { border-left: 3px solid #ffa502; }
.level-row-4 { border-left: 3px solid #ff6348; }
.level-row-5 { border-left: 3px solid #ff4757; }

.scoring-section {
  background: #0d1b2a;
  border-radius: 8px;
  padding: 1.2rem;
}

.scoring-section h3 {
  color: #00d4ff;
  margin-bottom: 0.8rem;
  font-size: 1rem;
}

.scoring-section ul {
  list-style: none;
  padding: 0;
}

.scoring-section li {
  color: #a0a0a0;
  margin: 0.4rem 0;
  padding-left: 1rem;
  position: relative;
}

.scoring-section li::before {
  content: '•';
  color: #00d4ff;
  position: absolute;
  left: 0;
}
</style>
