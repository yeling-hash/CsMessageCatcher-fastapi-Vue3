import axios from "axios";

const api = axios.create({
  baseURL: "/api",
  timeout: 60000,
});

/** 获取国内高价排行榜 */
export function getDomesticHigh(limit = 30) {
  return api.get("/domestic-high", { params: { limit } });
}

/** 获取国外高价排行榜 */
export function getForeignHigh(limit = 30) {
  return api.get("/foreign-high", { params: { limit } });
}

/** 触发数据同步（从 SteamDT 拉取最新价格） */
export function syncPrices(marketHashNames) {
  return api.post("/sync", marketHashNames);
}

/** 健康检查 */
export function healthCheck() {
  return api.get("/health");
}
