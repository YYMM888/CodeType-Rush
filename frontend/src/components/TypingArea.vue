<template>
  <div class="typing-area">
    <div class="code-display">
      <pre><span
        v-for="(char, idx) in displayChars"
        :key="idx"
        :class="charClass(idx)"
      >{{ char === '\n' ? '↵\n' : char }}</span></pre>
    </div>
    <div class="input-section">
      <textarea
        ref="inputEl"
        v-model="typed"
        :placeholder="'开始输入代码...'"
        @keydown.ctrl.enter="submit"
        autofocus
        spellcheck="false"
      ></textarea>
      <div class="input-footer">
        <span class="hint">Ctrl+Enter 提交</span>
        <span class="char-count">{{ typed.length }} / {{ question?.content?.length || 0 }}</span>
        <button class="btn-primary" @click="submit">提交</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, nextTick } from 'vue'

const props = defineProps({
  question: { type: Object, default: null }
})

const emit = defineEmits(['submit'])

const typed = ref('')
const inputEl = ref(null)

const displayChars = computed(() => {
  return props.question?.content?.split('') || []
})

function charClass(idx) {
  if (idx >= typed.value.length) return 'pending'
  if (typed.value[idx] === displayChars.value[idx]) return 'correct'
  return 'incorrect'
}

function submit() {
  emit('submit', typed.value)
  typed.value = ''
}

watch(() => props.question, () => {
  typed.value = ''
  nextTick(() => {
    if (inputEl.value) inputEl.value.focus()
  })
})
</script>

<style scoped>
.typing-area {
  background: #16213e;
  border: 1px solid #0f3460;
  border-radius: 12px;
  overflow: hidden;
}

.code-display {
  padding: 1.5rem;
  background: #0d1b2a;
  border-bottom: 1px solid #0f3460;
  overflow-x: auto;
}

.code-display pre {
  font-size: 1.1rem;
  line-height: 1.6;
  white-space: pre-wrap;
  word-break: break-all;
}

.pending { color: #4a5568; }
.correct { color: #2ed573; }
.incorrect { color: #ff4757; background: rgba(255, 71, 87, 0.2); border-radius: 2px; }

.input-section {
  padding: 1rem;
}

.input-section textarea {
  width: 100%;
  min-height: 120px;
  resize: vertical;
  font-size: 1rem;
  line-height: 1.6;
  white-space: pre-wrap;
}

.input-footer {
  display: flex;
  align-items: center;
  gap: 1rem;
  margin-top: 0.8rem;
}

.hint {
  color: #718096;
  font-size: 0.85rem;
}

.char-count {
  color: #a0a0a0;
  font-size: 0.9rem;
  margin-left: auto;
}
</style>
