<template>
  <div class="question-bank">
    <h2>题库管理</h2>

    <div class="actions-bar">
      <button class="btn-primary" @click="showAdd = true">添加题目</button>
      <select v-model="filterLevel" @change="loadQuestions">
        <option :value="null">全部关卡</option>
        <option v-for="i in 5" :key="i" :value="i">Lv.{{ i }}</option>
      </select>
    </div>

    <div v-if="showAdd || editing" class="question-form">
      <h3>{{ editing ? '编辑题目' : '添加题目' }}</h3>
      <div class="form-group">
        <label>代码内容</label>
        <textarea v-model="form.content" rows="5" placeholder="输入代码片段"></textarea>
      </div>
      <div class="form-row">
        <div class="form-group">
          <label>关卡等级</label>
          <select v-model="form.level">
            <option v-for="i in 5" :key="i" :value="i">Lv.{{ i }}</option>
          </select>
        </div>
        <div class="form-group">
          <label>编程语言</label>
          <input v-model="form.language" placeholder="python" />
        </div>
        <div class="form-group">
          <label>分类</label>
          <input v-model="form.category" placeholder="general" />
        </div>
      </div>
      <div class="form-actions">
        <button class="btn-primary" @click="saveQuestion">保存</button>
        <button class="btn-secondary" @click="cancelEdit">取消</button>
      </div>
      <p v-if="formError" class="error">{{ formError }}</p>
    </div>

    <div v-if="questions.length === 0" class="empty">暂无题目</div>

    <div class="question-list">
      <div v-for="q in questions" :key="q.id" class="question-card">
        <div class="q-header">
          <span class="q-badge">Lv.{{ q.level }}</span>
          <span class="q-lang">{{ q.language }}</span>
          <span class="q-cat">{{ q.category }}</span>
        </div>
        <pre class="q-content">{{ q.content }}</pre>
        <div class="q-actions">
          <button class="btn-secondary" @click="editQuestion(q)">编辑</button>
          <button class="btn-danger" @click="deleteQuestion(q.id)">删除</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { questionApi } from '../api/index.js'

const questions = ref([])
const filterLevel = ref(null)
const showAdd = ref(false)
const editing = ref(null)
const formError = ref('')
const form = ref({ content: '', level: 1, language: 'python', category: 'general' })

onMounted(() => loadQuestions())

async function loadQuestions() {
  try {
    const res = await questionApi.list(filterLevel.value)
    questions.value = res.data.data || []
  } catch (e) {
    console.error(e)
  }
}

function editQuestion(q) {
  editing.value = q.id
  form.value = { content: q.content, level: q.level, language: q.language, category: q.category }
  showAdd.value = false
}

function cancelEdit() {
  editing.value = null
  showAdd.value = false
  form.value = { content: '', level: 1, language: 'python', category: 'general' }
  formError.value = ''
}

async function saveQuestion() {
  formError.value = ''
  try {
    if (editing.value) {
      await questionApi.update(editing.value, form.value)
    } else {
      await questionApi.create(form.value)
    }
    cancelEdit()
    await loadQuestions()
  } catch (e) {
    formError.value = e.response?.data?.detail || '保存失败'
  }
}

async function deleteQuestion(id) {
  if (!confirm('确认删除此题目？')) return
  try {
    await questionApi.delete(id)
    await loadQuestions()
  } catch (e) {
    console.error(e)
  }
}
</script>

<style scoped>
.question-bank h2 {
  color: #00d4ff;
  margin-bottom: 1.5rem;
}

.actions-bar {
  display: flex;
  gap: 1rem;
  margin-bottom: 1.5rem;
}

.question-form {
  background: #16213e;
  border: 1px solid #0f3460;
  border-radius: 8px;
  padding: 1.5rem;
  margin-bottom: 1.5rem;
}

.question-form h3 {
  margin-bottom: 1rem;
  color: #00d4ff;
}

.form-group {
  margin-bottom: 1rem;
}

.form-group label {
  display: block;
  margin-bottom: 0.3rem;
  color: #a0a0a0;
}

.form-group textarea,
.form-group input,
.form-group select {
  width: 100%;
}

.form-row {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 1rem;
}

.form-actions {
  display: flex;
  gap: 0.5rem;
}

.error { color: #ff4757; margin-top: 0.5rem; }
.empty { text-align: center; color: #a0a0a0; padding: 2rem; }

.question-list {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.question-card {
  background: #16213e;
  border: 1px solid #0f3460;
  border-radius: 8px;
  padding: 1rem;
}

.q-header {
  display: flex;
  gap: 0.5rem;
  margin-bottom: 0.5rem;
}

.q-badge {
  background: #0f3460;
  color: #00d4ff;
  padding: 0.1rem 0.5rem;
  border-radius: 4px;
  font-size: 0.8rem;
}

.q-lang, .q-cat {
  color: #718096;
  font-size: 0.85rem;
}

.q-content {
  background: #1a1a2e;
  padding: 0.8rem;
  border-radius: 4px;
  overflow-x: auto;
  font-size: 0.9rem;
  margin-bottom: 0.5rem;
  white-space: pre-wrap;
}

.q-actions {
  display: flex;
  gap: 0.5rem;
  justify-content: flex-end;
}
</style>
