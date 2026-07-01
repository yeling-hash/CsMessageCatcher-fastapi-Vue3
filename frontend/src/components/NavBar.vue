<template>
  <header class="navbar">
    <h1 class="title">🔫 CsMessageCatcher</h1>
    <p class="subtitle">CS 饰品国内外差价套利 · 实时排行</p>
    <div class="actions">
      <button :disabled="loading" @click="$emit('refresh')">
        {{ loading ? "刷新中..." : "🔄 刷新数据" }}
      </button>
    </div>
  </header>
</template>

<script setup>
defineProps({
  loading: Boolean,
});
defineEmits(["refresh"]);
</script>

<style scoped>
.navbar {
  text-align: center;
  padding: 32px 0 24px;
  border-bottom: 1px solid #21262d;
  margin-bottom: 32px;
}

.title {
  font-size: 28px;
  font-weight: 700;
  letter-spacing: 0.5px;
}

.subtitle {
  color: #8b949e;
  margin-top: 8px;
  font-size: 14px;
}

.actions {
  margin-top: 20px;
}

button {
  padding: 10px 28px;
  font-size: 14px;
  border: 1px solid #30363d;
  border-radius: 8px;
  background: #21262d;
  color: #c9d1d9;
  cursor: pointer;
  transition: background 0.2s;
}

button:hover:not(:disabled) {
  background: #30363d;
}

button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}
</style>
