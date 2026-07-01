<template>
  <section class="leaderboard">
    <h2 class="board-title">{{ title }}</h2>
    <p class="board-desc">{{ description }}</p>

    <div v-if="loading" class="loading">加载中...</div>
    <div v-else-if="!items.length" class="empty">暂无数据，请先同步价格</div>
    <table v-else>
      <thead>
        <tr>
          <th class="col-rank">#</th>
          <th class="col-name">饰品名称</th>
          <th class="col-wear">磨损</th>
          <th class="col-price">国内高价</th>
          <th class="col-price">国内低价</th>
          <th class="col-price">国外价格</th>
          <th class="col-pct">利润率</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="(item, idx) in items" :key="item.id">
          <td class="col-rank">{{ idx + 1 }}</td>
          <td class="col-name">{{ item.name }}</td>
          <td class="col-wear">
            <span class="wear-tag" :class="wearClass(item.wear)">{{ item.wear }}</span>
          </td>
          <td class="col-price">{{ fmt(item.domestic_high) }}</td>
          <td class="col-price">{{ fmt(item.domestic_low) }}</td>
          <td class="col-price">{{ fmt(item.foreign_price) }}</td>
          <td class="col-pct">
            <span class="pct-badge" :class="item.profit_pct > 0 ? 'positive' : 'negative'">
              {{ item.profit_pct > 0 ? "+" : "" }}{{ item.profit_pct }}%
            </span>
          </td>
        </tr>
      </tbody>
    </table>
  </section>
</template>

<script setup>
defineProps({
  title: String,
  description: String,
  items: Array,
  loading: Boolean,
});

function fmt(val) {
  if (val == null) return "—";
  return "¥" + Number(val).toFixed(2);
}

function wearClass(wear) {
  return "wear-" + (wear || "").toLowerCase();
}
</script>

<style scoped>
.leaderboard {
  margin-bottom: 40px;
}

.board-title {
  font-size: 20px;
  font-weight: 600;
  margin-bottom: 4px;
}

.board-desc {
  font-size: 13px;
  color: #8b949e;
  margin-bottom: 16px;
}

.loading,
.empty {
  text-align: center;
  padding: 48px 0;
  color: #8b949e;
  font-size: 15px;
}

table {
  width: 100%;
  border-collapse: collapse;
  font-size: 14px;
}

thead th {
  text-align: left;
  padding: 10px 12px;
  color: #8b949e;
  font-weight: 600;
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  border-bottom: 2px solid #21262d;
  position: sticky;
  top: 0;
  background: #0f1117;
}

tbody td {
  padding: 12px 12px;
  border-bottom: 1px solid #161b22;
  vertical-align: middle;
}

tbody tr:hover {
  background: #161b22;
}

.col-rank {
  width: 40px;
  color: #8b949e;
}

.col-name {
  min-width: 220px;
}

.col-wear {
  width: 80px;
}

.col-price {
  width: 110px;
  font-variant-numeric: tabular-nums;
  text-align: right;
}

.col-pct {
  width: 100px;
  text-align: right;
}

.wear-tag {
  display: inline-block;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 600;
}

.wear-fn { background: #1a3a2a; color: #4ade80; }
.wear-mw { background: #1a3a5c; color: #60a5fa; }
.wear-ft { background: #5c4a1a; color: #fbbf24; }
.wear-ww { background: #5c2a1a; color: #f87171; }
.wear-bs { background: #3a1a1a; color: #ef4444; }

.pct-badge {
  font-weight: 700;
  font-variant-numeric: tabular-nums;
}

.pct-badge.positive { color: #4ade80; }
.pct-badge.negative { color: #ef4444; }
</style>
