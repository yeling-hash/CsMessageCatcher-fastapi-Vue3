<template>
  <NavBar :loading="refreshing" @refresh="doRefresh" />

  <main>
    <div v-if="syncMsg" class="sync-msg">{{ syncMsg }}</div>
    <div v-if="metaInfo" class="meta-info">
      汇率: 1 USD = ¥{{ metaInfo.exchange_rate }}
      &nbsp;·&nbsp; 国内手续费: {{ metaInfo.fee_domestic_pct }}%
      &nbsp;·&nbsp; 国外手续费: {{ metaInfo.fee_foreign_pct }}%
      &nbsp;·&nbsp; 国外价格已换算为人民币
    </div>

    <LeaderboardTable
      title="📉 国内高价 → 国外低价"
      description="(国内最高价 - 国外价格) / 国外价格 × 100% · 降序排列 · 前 30 名"
      :items="domesticItems"
      :loading="loadingDomestic"
    />

    <LeaderboardTable
      title="📈 国外高价 → 国内低价"
      description="(国外价格 - 国内最低价) / 国内最低价 × 100% · 降序排列 · 前 30 名"
      :items="foreignItems"
      :loading="loadingForeign"
    />
  </main>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { getDomesticHigh, getForeignHigh, syncPrices } from "./api/index.js";
import NavBar from "./components/NavBar.vue";
import LeaderboardTable from "./components/LeaderboardTable.vue";

const domesticItems = ref([]);
const foreignItems = ref([]);
const loadingDomestic = ref(true);
const loadingForeign = ref(true);
const refreshing = ref(false);
const syncMsg = ref("");
const metaInfo = ref(null);

async function fetchLeaderboards() {
  try {
    const [domRes, forRes] = await Promise.all([
      getDomesticHigh(30),
      getForeignHigh(30),
    ]);
    domesticItems.value = domRes.data.items;
    foreignItems.value = forRes.data.items;
  } catch (e) {
    console.error("获取排行榜失败:", e);
  }
}

async function doRefresh() {
  refreshing.value = true;
  loadingDomestic.value = true;
  loadingForeign.value = true;
  syncMsg.value = "⏳ 正在从 SteamDT + CSFloat 拉取最新价格...";

  try {
    const syncRes = await syncPrices([]);
    const d = syncRes.data;
    if (d.ok) {
      syncMsg.value = `✅ 同步完成: 国内 ${d.domestic_synced} 条 + 国外 ${d.foreign_synced} 条 / 共 ${d.total} 条`;
      metaInfo.value = {
        exchange_rate: d.exchange_rate,
        fee_domestic_pct: d.fee_domestic_pct,
        fee_foreign_pct: d.fee_foreign_pct,
      };
    } else {
      syncMsg.value = `❌ 同步失败: ${d.msg || "未知错误"}`;
    }
  } catch (e) {
    syncMsg.value = "❌ 同步失败，请确认后端已启动且 API Key 已配置";
    console.error("同步失败:", e);
  }

  await fetchLeaderboards();

  loadingDomestic.value = false;
  loadingForeign.value = false;
  refreshing.value = false;
}

onMounted(fetchLeaderboards);
</script>

<style scoped>
.sync-msg {
  text-align: center;
  padding: 10px 16px;
  margin-bottom: 8px;
  background: #161b22;
  border: 1px solid #21262d;
  border-radius: 8px;
  font-size: 13px;
  color: #8b949e;
}

.meta-info {
  text-align: center;
  padding: 6px 16px;
  margin-bottom: 20px;
  font-size: 12px;
  color: #6e7681;
}
</style>
