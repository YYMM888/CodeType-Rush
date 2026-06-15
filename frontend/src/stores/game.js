import { defineStore } from 'pinia'
import { ref } from 'vue'
import { gameApi } from '../api/index.js'

export const useGameStore = defineStore('game', () => {
  const sessionId = ref(null)
  const currentQuestion = ref(null)
  const levelConfig = ref(null)
  const totalQuestions = ref(0)
  const currentIndex = ref(0)
  const totalScore = ref(0)
  const status = ref('idle')
  const results = ref([])

  async function startGame(level, playerName) {
    const res = await gameApi.start({ level, player_name: playerName })
    const data = res.data.data
    sessionId.value = data.session_id
    levelConfig.value = data.level
    totalQuestions.value = data.total_questions
    currentQuestion.value = data.current_question
    currentIndex.value = 0
    totalScore.value = 0
    status.value = 'playing'
    results.value = []
  }

  async function submitAnswer(typedContent) {
    const res = await gameApi.submit({
      session_id: sessionId.value,
      typed_content: typedContent,
    })
    const data = res.data.data
    totalScore.value = data.total_score
    results.value.push(data.result)
    currentIndex.value++

    if (data.is_finished) {
      status.value = data.status
      currentQuestion.value = null
    } else {
      currentQuestion.value = data.next_question
    }
    return data
  }

  async function finishGame() {
    const res = await gameApi.finish({ session_id: sessionId.value })
    status.value = 'finished'
    return res.data.data
  }

  function reset() {
    sessionId.value = null
    currentQuestion.value = null
    levelConfig.value = null
    totalQuestions.value = 0
    currentIndex.value = 0
    totalScore.value = 0
    status.value = 'idle'
    results.value = []
  }

  return {
    sessionId, currentQuestion, levelConfig, totalQuestions,
    currentIndex, totalScore, status, results,
    startGame, submitAnswer, finishGame, reset,
  }
})
