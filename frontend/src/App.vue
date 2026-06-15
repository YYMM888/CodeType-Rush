<template>
  <div id="app">
    <nav class="navbar">
      <div class="nav-brand">
        <router-link to="/">⌨️ CodeType Rush</router-link>
      </div>
      <div class="nav-links">
        <router-link to="/">首页</router-link>
        <router-link to="/game">开始闯关</router-link>
        <router-link to="/records">成绩记录</router-link>
        <router-link to="/questions">题库管理</router-link>
      </div>
    </nav>
    <main class="main-content">
      <router-view />
    </main>
  </div>
</template>

<script setup>
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
  background: #1a1a2e;
  color: #eaeaea;
  min-height: 100vh;
}

#app {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.navbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 1rem 2rem;
  background: #16213e;
  border-bottom: 2px solid #0f3460;
}

.nav-brand a {
  font-size: 1.5rem;
  font-weight: bold;
  color: #00d4ff;
  text-decoration: none;
}

.nav-links {
  display: flex;
  gap: 1.5rem;
}

.nav-links a {
  color: #a0a0a0;
  text-decoration: none;
  padding: 0.5rem 1rem;
  border-radius: 4px;
  transition: all 0.3s;
}

.nav-links a:hover,
.nav-links a.router-link-active {
  color: #00d4ff;
  background: rgba(0, 212, 255, 0.1);
}

.main-content {
  flex: 1;
  padding: 2rem;
  max-width: 1200px;
  margin: 0 auto;
  width: 100%;
}

button {
  cursor: pointer;
  padding: 0.6rem 1.2rem;
  border: none;
  border-radius: 6px;
  font-size: 1rem;
  font-family: inherit;
  transition: all 0.3s;
}

.btn-primary {
  background: #00d4ff;
  color: #1a1a2e;
  font-weight: bold;
}

.btn-primary:hover {
  background: #00b8e6;
  transform: translateY(-1px);
}

.btn-danger {
  background: #ff4757;
  color: white;
}

.btn-danger:hover {
  background: #e0384a;
}

.btn-secondary {
  background: #2d3748;
  color: #eaeaea;
  border: 1px solid #4a5568;
}

.btn-secondary:hover {
  background: #4a5568;
}

input, textarea, select {
  padding: 0.6rem 1rem;
  border: 1px solid #4a5568;
  border-radius: 6px;
  background: #2d3748;
  color: #eaeaea;
  font-family: inherit;
  font-size: 1rem;
}

input:focus, textarea:focus, select:focus {
  outline: none;
  border-color: #00d4ff;
  box-shadow: 0 0 0 2px rgba(0, 212, 255, 0.2);
}
</style>
