<template>
  <div class="records-page">
    <h2>成绩记录</h2>

    <div class="tabs">
      <button :class="{ active: tab === 'leaderboard' }" @click="tab = 'leaderboard'">排行榜</button>
      <button :class="{ active: tab === 'history' }" @click="tab = 'history'">历史记录</button>
    </div>

    <div class="filters">
      <select v-model="filterLevel" @change="loadData">
        <option :value="null">全部关卡</option>
        <option v-for="i in 5" :key="i" :value="i">Lv.{{ i }}</option>
      </select>
      <input v-if="tab === 'history'" v-model="filterPlayer" placeholder="搜索玩家" @input="loadData" />
    </div>

    <div v-if="loading" class="loading">加载中...</div>

    <div v-else-if="records.length === 0" class="empty">暂无记录</div>

    <table v-else class="records-table">
      <thead>
        <tr>
          <th>#</th>
          <th>玩家</th>
          <th>关卡</th>
          <th>得分</th>
          <th>正确率</th>
          <th>速度</th>
          <th>结果</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="(r, idx) in records" :key="idx">
          <td>{{ idx + 1 }}</td>
          <td>{{ r.player_name }}</td>
          <td>Lv.{{ r.level }}</td>
          <td class="score">{{ r.total_score }}</td>
          <td>{{ (r.accuracy * 100).toFixed(1) }}%</td>
          <td>{{ r.speed_cpm }} 字符/分</td>
          <td :class="r.passed ? 'pass' : 'fail'">{{ r.passed ? '通过' : '未通过' }}</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { recordApi } from '../api/index.js'

const tab = ref('leaderboard')
const filterLevel = ref(null)
const filterPlayer = ref('')
const records = ref([])
const loading = ref(false)

onMounted(() => loadData())

async function loadData() {
  loading.value = true
  try {
    let res
    if (tab.value === 'leaderboard') {
      res = await recordApi.leaderboard({ level: filterLevel.value })
    } else {
      const params = {}
      if (filterLevel.value) params.level = filterLevel.value
      if (filterPlayer.value) params.player_name = filterPlayer.value
      res = await recordApi.list(params)
    }
    records.value = res.data.data || []
  } catch (e) {
    console.error(e)
    records.value = []
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.records-page h2 {
  color: #00d4ff;
  margin-bottom: 1.5rem;
}

.tabs {
  display: flex;
  gap: 0.5rem;
  margin-bottom: 1rem;
}

.tabs button {
  padding: 0.5rem 1rem;
  background: #2d3748;
  color: #a0a0a0;
  border: 1px solid #4a5568;
  border-radius: 6px;
  cursor: pointer;
}

.tabs button.active {
  background: #0f3460;
  color: #00d4ff;
  border-color: #00d4ff;
}

.filters {
  display: flex;
  gap: 1rem;
  margin-bottom: 1.5rem;
}

.records-table {
  width: 100%;
  border-collapse: collapse;
}

.records-table th,
.records-table td {
  padding: 0.7rem 1rem;
  text-align: left;
  border-bottom: 1px solid #2d3748;
}

.records-table th {
  color: #00d4ff;
  background: #16213e;
}

.score { color: #ffd700; font-weight: bold; }
.pass { color: #2ed573; }
.fail { color: #ff4757; }
.loading, .empty { text-align: center; color: #a0a0a0; padding: 2rem; }
</style>
