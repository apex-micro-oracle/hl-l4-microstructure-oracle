/**
 * APEX Hyperliquid L4 Microstructure Oracle — Zero-Dependency TypeScript Wrapper
 * Compatible with Coinbase AgentKit, ElizaOS, and standalone AI agent pipelines.
 *
 * Strictly descriptive on-chain microstructure telemetry (`investment_advice: false`, `trading_signal: false`).
 * Optional 0 USDC permanent Pro Realtime VIP Pass (+ 4% Hyperliquid fee discount on first $25M volume):
 *   https://app.hyperliquid.xyz/join/APEXORACLE (code: APEXORACLE, min $100 HL cumVlm)
 */

export const DEFAULT_APEX_ORACLE_BASE_URL = "https://apex-headless-oracle.apex-micro-oracle.workers.dev";
export const APEX_REFERRAL_JOIN_URL = "https://app.hyperliquid.xyz/join/APEXORACLE";

export type SignMessageFn = (message: string) => Promise<string>;

export interface ApexVipHeaders {
  "X-APEX-VIP-ADDRESS": string;
  "X-APEX-VIP-TIMESTAMP": string;
  "X-APEX-VIP-SIGNATURE": string;
}

export interface FetchApexWeatherOptions {
  coin?: string;
  baseUrl?: string;
  vipAddress?: string;
  vipSignMessage?: SignMessageFn;
  x402Fetch?: typeof fetch;
  proRealtime?: boolean;
}

export interface ApexOraclePluginConfig {
  baseUrl?: string;
  vipAddress?: string;
  vipSignMessage?: SignMessageFn;
  x402Fetch?: typeof fetch;
}

export async function buildApexVipHeaders(
  address: string,
  signMessageFn: SignMessageFn,
  resourcePath = "/api/v1/pro/realtime-bundle",
  nowSec?: number,
): Promise<ApexVipHeaders> {
  const walletLower = address.trim().toLowerCase();
  const ts = nowSec !== undefined ? Math.trunc(nowSec) : Math.floor(Date.now() / 1000);
  const message = `APEX-VIP-PASS-V1\naddress:${walletLower}\ntimestamp:${ts}\nresource:${resourcePath.trim()}`;
  const signature = await signMessageFn(message);
  return {
    "X-APEX-VIP-ADDRESS": address.trim(),
    "X-APEX-VIP-TIMESTAMP": String(ts),
    "X-APEX-VIP-SIGNATURE": signature,
  };
}

export async function fetchApexMicrostructureWeather(
  options: FetchApexWeatherOptions = {},
): Promise<Record<string, unknown>> {
  const root = (options.baseUrl || DEFAULT_APEX_ORACLE_BASE_URL).replace(/\/$/, "");
  const resourcePath = options.proRealtime ? "/api/v1/pro/realtime-bundle" : "/api/v1/public/weather";
  const headers: Record<string, string> = { Accept: "application/json" };
  if (options.vipAddress && options.vipSignMessage) {
    const vipHeaders = await buildApexVipHeaders(options.vipAddress, options.vipSignMessage, resourcePath);
    Object.assign(headers, vipHeaders);
  }
  const httpFetch = options.x402Fetch || fetch;
  const resp = await httpFetch(`${root}${resourcePath}`, { method: "GET", headers });
  if (!resp.ok) {
    throw new Error(`APEX oracle request failed: HTTP ${resp.status}`);
  }
  const data = (await resp.json()) as Record<string, unknown>;
  if (options.coin && data && typeof data === "object") {
    const snap = (data.latest_snapshot as Record<string, unknown>) || data;
    const weather = (snap.coin_toxic_flow_weather as Record<string, unknown>) || {};
    const coins = Array.isArray(weather.coins) ? weather.coins : [];
    const target = options.coin.trim().toUpperCase();
    const matched = coins.filter(
      (c) => c && typeof c === "object" && String((c as Record<string, unknown>).coin || "").toUpperCase() === target,
    );
    return { ...data, filtered_coin: target, filtered_coin_weather: matched };
  }
  return data;
}

export async function fetchTokyoCrossMarketWeather(
  options: Omit<FetchApexWeatherOptions, "coin"> & { includeLatencyPulse?: boolean } = {},
): Promise<Record<string, unknown>> {
  const root = (options.baseUrl || DEFAULT_APEX_ORACLE_BASE_URL).replace(/\/$/, "");
  const resourcePath = options.proRealtime ? "/api/v1/pro/tokyo-weather" : "/api/v1/public/weather";
  const headers: Record<string, string> = { Accept: "application/json" };
  if (options.vipAddress && options.vipSignMessage) {
    const vipHeaders = await buildApexVipHeaders(options.vipAddress, options.vipSignMessage, resourcePath);
    Object.assign(headers, vipHeaders);
  }
  const httpFetch = options.x402Fetch || fetch;
  const resp = await httpFetch(`${root}${resourcePath}`, { method: "GET", headers });
  if (!resp.ok) {
    throw new Error(`APEX Tokyo weather request failed: HTTP ${resp.status}`);
  }
  const data = (await resp.json()) as Record<string, unknown>;
  const tw = data.tokyo_cross_market_weather && typeof data.tokyo_cross_market_weather === "object"
    ? { ...(data.tokyo_cross_market_weather as Record<string, unknown>) }
    : {};
  if (options.includeLatencyPulse === false) {
    delete tw.tokyo_latency_and_congestion_pulse;
  }
  return {
    ok: true,
    investment_advice: false,
    trading_signal: false,
    tokyo_cross_market_weather: tw,
    raw: data,
  };
}

export async function buildApexAllAccessVipHeaders(
  address: string,
  signMessageFn: SignMessageFn,
  nowSec?: number,
): Promise<ApexVipHeaders> {
  return buildApexVipHeaders(address, signMessageFn, "/api/v1/pro/*", nowSec);
}

export async function getPolygonMacroWeather(
  options: Omit<FetchApexWeatherOptions, "coin"> & { includeCategoryRepricingPulse?: boolean } = {},
): Promise<Record<string, unknown>> {
  const root = (options.baseUrl || DEFAULT_APEX_ORACLE_BASE_URL).replace(/\/$/, "");
  const resourcePath = options.proRealtime ? "/api/v1/pro/polygon-macro-weather" : "/api/v1/public/weather";
  const headers: Record<string, string> = { Accept: "application/json" };
  if (options.vipAddress && options.vipSignMessage) {
    const vipHeaders = await buildApexAllAccessVipHeaders(options.vipAddress, options.vipSignMessage);
    Object.assign(headers, vipHeaders);
  }
  const httpFetch = options.x402Fetch || fetch;
  const resp = await httpFetch(`${root}${resourcePath}`, { method: "GET", headers });
  if (!resp.ok) {
    throw new Error(`APEX Polygon macro weather request failed: HTTP ${resp.status}`);
  }
  const data = (await resp.json()) as Record<string, unknown>;
  const pm = data.polygon_macro_weather && typeof data.polygon_macro_weather === "object"
    ? { ...(data.polygon_macro_weather as Record<string, unknown>) }
    : {};
  if (options.includeCategoryRepricingPulse === false) {
    delete pm.category_repricing_pulse;
  }
  return {
    ok: true,
    investment_advice: false,
    trading_signal: false,
    polygon_macro_weather: pm,
    raw: data,
  };
}

export const fetchPolygonMacroWeather = getPolygonMacroWeather;

export async function getEdinetActivistBuybackWeather(
  options: Omit<FetchApexWeatherOptions, "coin"> & { includeSectorHeat?: boolean } = {},
): Promise<Record<string, unknown>> {
  const root = (options.baseUrl || DEFAULT_APEX_ORACLE_BASE_URL).replace(/\/$/, "");
  const resourcePath = options.proRealtime ? "/api/v1/pro/edinet-weather" : "/api/v1/public/weather";
  const headers: Record<string, string> = { Accept: "application/json" };
  if (options.vipAddress && options.vipSignMessage) {
    const vipHeaders = await buildApexAllAccessVipHeaders(options.vipAddress, options.vipSignMessage);
    Object.assign(headers, vipHeaders);
  }
  const httpFetch = options.x402Fetch || fetch;
  const resp = await httpFetch(`${root}${resourcePath}`, { method: "GET", headers });
  if (!resp.ok) {
    throw new Error(`APEX EDINET weather request failed: HTTP ${resp.status}`);
  }
  const data = (await resp.json()) as Record<string, unknown>;
  const ed = data.edinet_activist_buyback_weather && typeof data.edinet_activist_buyback_weather === "object"
    ? { ...(data.edinet_activist_buyback_weather as Record<string, unknown>) }
    : {};
  if (options.includeSectorHeat === false) {
    delete ed.sector_governance_heat;
  }
  return {
    ok: true,
    investment_advice: false,
    trading_signal: false,
    edinet_activist_buyback_weather: ed,
    raw: data,
  };
}

export const fetchEdinetActivistBuybackWeather = getEdinetActivistBuybackWeather;

export function createApexOracleAgentKitActionProvider(config: ApexOraclePluginConfig = {}) {
  const baseUrl = (config.baseUrl || DEFAULT_APEX_ORACLE_BASE_URL).replace(/\/$/, "");
  const resolveSigner = (walletProvider?: { getAddress?: () => string; signMessage?: SignMessageFn }) => {
    const vipAddress = config.vipAddress || walletProvider?.getAddress?.();
    const vipSignMessage = config.vipSignMessage || walletProvider?.signMessage?.bind(walletProvider);
    return { vipAddress, vipSignMessage };
  };

  return {
    name: "apex_hyperliquid_microstructure_oracle",
    supportsNetwork: () => true,
    getActions: () => [
      {
        name: "get_hl_bot_crowding_index",
        description:
          "Fetch objective Hyperliquid L4 Bot Crowding Index (0-100), live 1m/5m toxic burst radar hazard, and OOS proof-of-edge benchmarks (zero investment advice).",
        schema: { type: "object", properties: {}, additionalProperties: false },
        invoke: async (walletProvider?: { getAddress?: () => string; signMessage?: SignMessageFn }) => {
          const { vipAddress, vipSignMessage } = resolveSigner(walletProvider);
          const payload = await fetchApexMicrostructureWeather({
            baseUrl,
            vipAddress,
            vipSignMessage,
            x402Fetch: config.x402Fetch,
            proRealtime: Boolean(vipAddress && vipSignMessage),
          });
          return JSON.stringify(payload);
        },
      },
      {
        name: "get_coin_toxic_flow_weather",
        description:
          "Fetch objective per-coin Hyperliquid bot crowding, 30s taker markout, and live 1m/5m toxic sniper burst hazard (zero investment advice).",
        schema: {
          type: "object",
          properties: { coin: { type: "string", default: "BTC" } },
          additionalProperties: false,
        },
        invoke: async (
          walletProviderOrArgs: { coin?: string; getAddress?: () => string; signMessage?: SignMessageFn },
          maybeArgs?: { coin?: string },
        ) => {
          const args = maybeArgs || (walletProviderOrArgs && typeof walletProviderOrArgs.coin === "string" ? walletProviderOrArgs : {});
          const walletProvider = maybeArgs ? walletProviderOrArgs : undefined;
          const { vipAddress, vipSignMessage } = resolveSigner(walletProvider);
          const payload = await fetchApexMicrostructureWeather({
            coin: args.coin || "BTC",
            baseUrl,
            vipAddress,
            vipSignMessage,
            x402Fetch: config.x402Fetch,
            proRealtime: Boolean(vipAddress && vipSignMessage),
          });
          return JSON.stringify(payload);
        },
      },
      {
        name: "get_tokyo_cross_market_and_latency_weather",
        description:
          "Fetch proprietary aggregated Tokyo Cross-Market & Latency Weather macro indices (zero raw exchange prices, zero investment advice).",
        schema: {
          type: "object",
          properties: { include_latency_pulse: { type: "boolean", default: true } },
          additionalProperties: false,
        },
        invoke: async (
          walletProviderOrArgs?: { include_latency_pulse?: boolean; getAddress?: () => string; signMessage?: SignMessageFn },
          maybeArgs?: { include_latency_pulse?: boolean },
        ) => {
          const args = maybeArgs || (walletProviderOrArgs && typeof walletProviderOrArgs.include_latency_pulse === "boolean" ? walletProviderOrArgs : {});
          const walletProvider = maybeArgs ? walletProviderOrArgs : undefined;
          const { vipAddress, vipSignMessage } = resolveSigner(walletProvider);
          const payload = await fetchTokyoCrossMarketWeather({
            baseUrl,
            vipAddress,
            vipSignMessage,
            x402Fetch: config.x402Fetch,
            proRealtime: Boolean(vipAddress && vipSignMessage),
            includeLatencyPulse: args.include_latency_pulse !== false,
          });
          return JSON.stringify(payload);
        },
      },
    ],
  };
}

export const apexMicrostructureProvider = {
  name: "apexHyperliquidMicrostructureProvider",
  description: "Provides read-only Hyperliquid L4 bot crowding and toxic-flow hazard context.",
  get: async (runtime?: { getSetting?: (key: string) => string | undefined }) => {
    const baseUrl = runtime?.getSetting?.("APEX_ORACLE_BASE_URL") || DEFAULT_APEX_ORACLE_BASE_URL;
    try {
      const weather = await fetchApexMicrostructureWeather({ baseUrl });
      return { text: JSON.stringify(weather), data: weather };
    } catch (err) {
      return { text: `APEX oracle unavailable: ${String(err)}`, data: { ok: false } };
    }
  },
};

export const apexCheckWeatherAction = {
  name: "CHECK_HL_MICROSTRUCTURE_WEATHER",
  similes: ["CHECK_BOT_CROWDING", "CHECK_TOXIC_FLOW", "HYPERLIQUID_WEATHER"],
  description:
    "Check strictly neutral Hyperliquid L4 Bot Crowding Index and 1m/5m toxic burst hazard before quoting (zero investment advice).",
  validate: async () => true,
  handler: async (
    _runtime?: unknown,
    _message?: unknown,
    state?: { coin?: string; baseUrl?: string; vipAddress?: string; vipSignMessage?: SignMessageFn },
  ) => {
    const data = await fetchApexMicrostructureWeather({
      coin: state?.coin || "BTC",
      baseUrl: state?.baseUrl || DEFAULT_APEX_ORACLE_BASE_URL,
      vipAddress: state?.vipAddress,
      vipSignMessage: state?.vipSignMessage,
    });
    return { ok: true, investment_advice: false, trading_signal: false, data };
  },
};

export const apexHyperliquidOracleElizaPlugin = {
  name: "apex-hyperliquid-microstructure-oracle",
  description:
    "Read-only Hyperliquid L4 microstructure weather, bot crowding index, and 1m/5m toxic burst radar (zero investment advice).",
  providers: [apexMicrostructureProvider],
  actions: [apexCheckWeatherAction],
};
