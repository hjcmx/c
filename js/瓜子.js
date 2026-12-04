const axios = require("axios");
const crypto = require("crypto");
const fs = require("fs");
const http = require("http");
const https = require("https");
const path = require("path");

// ============================================================
// 瓜子 T4 路由 — 基于 PY hipy 源转换 (2026-08-14)

const API_UA = "okhttp/3.12.0";
const MEDIA_UA = "Lavf/57.83.100";
const MEDIA_REFERER = "http://WJiZxLXA2.com/";

// 兜底 API 域名
const FALLBACK_HOSTS = [
  "https://api.anctjd.com",
  "https://apinew.uozvr.com",
  "https://api.w32z7vtd.com",
  "https://api.6a7nnf7.com",
  "https://api.umygrx3.com",
  "https://api.rmedphk.com",
];

// 控制节点（动态拉取最新 API 域名）
const CONTROL_URLS = ["https://api.rqqakqyn.com"];

// 新版密钥 (GZ0055 / v3.0.5.2)
const AES_KEY = "OITxa5OqAYjhswxx";
const AES_IV = "rCMNwZASNBKZ8mXV";
const DEVICE_OLD_KEY = "aLFBMWpxBrIDAD1Si/KVvm41";

const RSA_PUBLIC_KEY = `-----BEGIN PUBLIC KEY-----
MIGfMA0GCSqGSIb3DQEBAQUAA4GNADCBiQKBgQDUM5+/y8sPsWkd1/RQS64X259E
UwxFXFE5HlA65MqrxnPs0JqoSRojSDy5QhwvROlaD6TwRQHKMY2OAZ6SnQeUJsCh
TEFIR9qUkwrs3/MVUMxjsv6JS6Oe/juclyJGTgVmDhB55EafXsD0SQYVj/QXXsxR
6ewR5E2kL52yAAD4yQIDAQAB
-----END PUBLIC KEY-----`;

const RSA_PRIVATE_KEY = `-----BEGIN PRIVATE KEY-----
MIICdgIBADANBgkqhkiG9w0BAQEFAASCAmAwggJcAgEAAoGAe6hKrWLi1zQmjTT1
ozbE4QdFeJGNxubxld6GrFGximxfMsMB6BpJhpcTouAqywAFppiKetUBBbXwYsYU
1wNr648XVmPmCMCy4rY8vdliFnbMUj086DU6Z+/oXBdWU3/b1G0DN3E9wULRSwcK
ZT3wj/cCI1vsCm3gj2R5SqkA9Y0CAwEAAQKBgAJH+4CxV0/zBVcLiBCHvSANm0l7
HetybTh/j2p0Y1sTXro4ALwAaCTUeqdBjWiLSo9lNwDHFyq8zX90+gNxa7c5EqcW
V9FmlVXr8VhfBzcZo1nXeNdXFT7tQ2yah/odtdcx+vRMSGJd1t/5k5bDd9wAvYdI
DblMAg+wiKKZ5KcdAkEA1cCakEN4NexkF5tHPRrR6XOY/XHfkqXxEhMqmNbB9U34
saTJnLWIHC8IXys6Qmzz30TtzCjuOqKRRy+FMM4TdwJBAJQZFPjsGC+RqcG5UvVM
iMPhnwe/bXEehShK86yJK/g/UiKrO87h3aEu5gcJqBygTq3BBBoH2md3pr/W+hUM
WBsCQQChfhTIrdDinKi6lRxrdBnn0Ohjg2cwuqK5zzU9p/N+S9x7Ck8wUI53DKm8
jUJE8WAG7WLj/oCOWEh+ic6NIwTdAkEAj0X8nhx6AXsgCYRql1klbqtVmL8+95KZ
K7PnLWG/IfjQUy3pPGoSaZ7fdquG8bq8oyf5+dzjE/oTXcByS+6XRQJAP/5ciy1b
L3NhUhsaOVy55MHXnPjdcTX0FaLi+ybXZIfIQ2P4rb19mVq1feMbCXhz+L1rG8oa
t5lYKfpe8k83ZA==
-----END PRIVATE KEY-----`;

const LIMIT = 30;
const AUTH_FILE = process.env.GUAZI_AUTH_FILE || path.join("/tmp", "guazi_auth_new.json");

const meta = {
  key: "guazi_new",
  name: "瓜子(新版)",
  type: 4,
  api: "/video/guazi_new",
  searchable: 1,
  quickSearch: 1,
  filterable: 1,
  changeable: 0,
};

// PY 源的 8 分类
const CLASSES = [
  { type_id: "hot", type_name: "热门" },
  { type_id: "1", type_name: "电影" },
  { type_id: "2", type_name: "电视剧" },
  { type_id: "4", type_name: "动漫" },
  { type_id: "3", type_name: "综艺" },
  { type_id: "64", type_name: "短剧" },
  { type_id: "74", type_name: "漫剧" },
  { type_id: "33", type_name: "儿童" },
];

const AREA_FILTER = {
  key: "area", name: "地区",
  value: [
    { n: "全部", v: "0" }, { n: "大陆", v: "大陆" }, { n: "香港", v: "香港" },
    { n: "台湾", v: "台湾" }, { n: "美国", v: "美国" }, { n: "韩国", v: "韩国" },
    { n: "日本", v: "日本" }, { n: "英国", v: "英国" }, { n: "法国", v: "法国" },
    { n: "泰国", v: "泰国" }, { n: "印度", v: "印度" }, { n: "其他", v: "其他" },
  ],
};

const YEAR_FILTER = {
  key: "year", name: "年份",
  value: [
    { n: "全部", v: "0" },
    ...Array.from({ length: 21 }, (_, i) => { const y = String(2026 - i); return { n: y, v: y }; }),
    { n: "更早", v: "2004" },
  ],
};

const SORT_FILTER = {
  key: "sort", name: "排序",
  value: [
    { n: "最新", v: "d_id" }, { n: "最热", v: "d_hits" }, { n: "推荐", v: "d_score" },
  ],
};

const FILTERS = Object.fromEntries(CLASSES.map((c) => [c.type_id, [AREA_FILTER, YEAR_FILTER, SORT_FILTER]]));

// ===================== 状态 =====================
const state = {
  hosts: [...FALLBACK_HOSTS],
  hostIndex: 0,
  host: FALLBACK_HOSTS[0],
  token: "",
  tokenId: "",
  deviceId: "",
  deviceKey: "",
  registered: false,
  tokenReady: false,
  hostsReady: false,
};

const cache = {
  api: new Map(),
  ttl: 5 * 60 * 1000,
};

function cacheGet(key) {
  const hit = cache.api.get(key);
  if (!hit) return null;
  if (Date.now() - hit.ts > cache.ttl) { cache.api.delete(key); return null; }
  return hit.value;
}
function cacheSet(key, value) {
  cache.api.set(key, { ts: Date.now(), value });
  if (cache.api.size > 500) cache.api.clear();
  return value;
}

// ===================== 工具 =====================
function cleanText(v = "") {
  return String(v || "").replace(/&nbsp;/g, " ").replace(/&amp;/g, "&").replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/\s+/g, " ").trim();
}
function sanitizeValue(v = "") {
  return cleanText(v).replace(/[$#]/g, " ").slice(0, 240);
}
function pageOf(v) { return Math.max(1, parseInt(v || "1", 10) || 1); }

function decodeExt(raw) {
  if (!raw) return {};
  if (typeof raw === "object") return raw;
  const attempts = [String(raw)];
  try { attempts.push(decodeURIComponent(String(raw))); } catch {}
  try { attempts.push(Buffer.from(String(raw), "base64").toString("utf8")); } catch {}
  try { attempts.push(Buffer.from(String(raw), "base64url").toString("utf8")); } catch {}
  for (const s of attempts) {
    try { const p = JSON.parse(s); return p && typeof p === "object" ? p : {}; } catch {}
  }
  return {};
}

function apiJsonStringify(v) {
  return JSON.stringify(v).replace(/[^\x00-\x7F]/g, (c) => `\\u${c.charCodeAt(0).toString(16).padStart(4, "0")}`);
}

function md5Upper(v) {
  return crypto.createHash("md5").update(String(v)).digest("hex").toUpperCase();
}

// ===================== 加解密 =====================
function aesEncryptHex(text, key = AES_KEY, iv = AES_IV) {
  const cipher = crypto.createCipheriv("aes-128-cbc", Buffer.from(key, "utf8"), Buffer.from(iv, "utf8"));
  cipher.setAutoPadding(true);
  return Buffer.concat([cipher.update(String(text), "utf8"), cipher.final()]).toString("hex").toUpperCase();
}

function aesDecryptHex(hexText, key, iv) {
  const decipher = crypto.createDecipheriv("aes-128-cbc", Buffer.from(key, "utf8"), Buffer.from(iv, "utf8"));
  decipher.setAutoPadding(true);
  return Buffer.concat([decipher.update(Buffer.from(String(hexText || ""), "hex")), decipher.final()]).toString("utf8");
}

function rsaEncrypt(data) {
  return crypto.publicEncrypt(
    { key: RSA_PUBLIC_KEY, padding: crypto.constants.RSA_PKCS1_PADDING },
    Buffer.from(String(data), "utf8")
  ).toString("base64");
}

function rsaDecrypt(encryptedText) {
  const encrypted = Buffer.from(String(encryptedText || ""), "base64");
  // 先试 PKCS1 v1.5
  try {
    return crypto.privateDecrypt(
      { key: RSA_PRIVATE_KEY, padding: crypto.constants.RSA_PKCS1_PADDING },
      encrypted
    ).toString("utf8");
  } catch {}
  // 兜底: RSA_NO_PADDING + 手动去 PKCS1 padding
  const raw = crypto.privateDecrypt(
    { key: RSA_PRIVATE_KEY, padding: crypto.constants.RSA_NO_PADDING },
    encrypted
  );
  if (raw[0] === 0x00 && raw[1] === 0x02) {
    const split = raw.indexOf(0x00, 2);
    if (split >= 10) return raw.slice(split + 1).toString("utf8");
  }
  return raw.toString("utf8").replace(/^\x00+/, "");
}

// ===================== 设备缓存 =====================
function loadAuth() {
  try {
    if (fs.existsSync(AUTH_FILE)) {
      const d = JSON.parse(fs.readFileSync(AUTH_FILE, "utf8"));
      state.token = String(d.token || "");
      state.tokenId = String(d.tokenId || d.token_id || "");
      state.deviceId = String(d.deviceId || d.device_id || "");
      state.deviceKey = String(d.deviceKey || d.device_key || "");
      state.registered = !!d.registered || !!state.token;
    }
  } catch {}
  if (state.deviceId && state.deviceKey) return;
  // 15 位纯数字 deviceId
  state.deviceId = Array.from({ length: 15 }, () => "0123456789"[Math.floor(Math.random() * 10)]).join("");
  // 40 位 hex 大写 deviceKey
  state.deviceKey = Array.from({ length: 40 }, () => "0123456789ABCDEF"[Math.floor(Math.random() * 16)]).join("");
  state.token = "";
  state.tokenId = "";
  state.registered = false;
  saveAuth();
}

function saveAuth() {
  try {
    fs.writeFileSync(AUTH_FILE, JSON.stringify({
      token: state.token, tokenId: state.tokenId,
      deviceId: state.deviceId, deviceKey: state.deviceKey,
      registered: state.registered,
    }, null, 2));
  } catch {}
}

// ===================== 域名发现 =====================
const httpClient = axios.create({
  timeout: 22000, maxRedirects: 5,
  httpAgent: new http.Agent({ keepAlive: true }),
  httpsAgent: new https.Agent({ keepAlive: true, rejectUnauthorized: false }),
  validateStatus: () => true,
});

async function fetchLatestHosts() {
  for (const ctrl of CONTROL_URLS) {
    try {
      const url = `${ctrl}/gz/initialize/getApiUrlList?parameter=key`;
      const resp = await httpClient.post(url, {}, { headers: getHeaders(), timeout: 6000 });
      if (!resp || resp.status !== 200) continue;
      const body = typeof resp.data === "string" ? JSON.parse(resp.data) : resp.data;
      if (!body || body.code !== 200 || !body.data) continue;

      // PY: base64 decode
      let decoded;
      try { decoded = Buffer.from(body.data, "base64").toString("utf8"); }
      catch { decoded = String(body.data); }

      let hostsData;
      try { hostsData = JSON.parse(decoded); } catch { continue; }

      let candidate = null;
      if (Array.isArray(hostsData) && hostsData.length) candidate = hostsData;
      else if (typeof hostsData === "object") {
        for (const k of ["list", "urls", "data", "hosts"]) {
          if (Array.isArray(hostsData[k]) && hostsData[k].length) { candidate = hostsData[k]; break; }
        }
      }
      if (candidate) {
        state.hosts = candidate.map((x) => String(x).trim()).filter(Boolean);
        state.hostIndex = 0;
        state.host = state.hosts[0];
        state.hostsReady = true;
        console.log(`[guazi_new] 动态域名更新: ${state.hosts.join(", ")}`);
        return;
      }
    } catch (e) {
      console.log(`[guazi_new] 控制节点 ${ctrl} 异常: ${e.message}`);
    }
  }
  // 兜底
  state.hosts = [...FALLBACK_HOSTS];
  state.host = state.hosts[0];
  state.hostsReady = true;
  console.log(`[guazi_new] 动态获取域名失败，使用兜底列表`);
}

async function ensureHost() {
  if (!state.hostsReady) await fetchLatestHosts();
  return state.host;
}

function getHeaders() {
  return {
    "User-Agent": API_UA,
    "code": "GZ0055",
    "deviceId": state.deviceId || "",
    "lang": "zh_cn",
    "Cache-Control": "no-cache",
    "Content-Type": "application/x-www-form-urlencoded",
    "Version": "2608011",
    "PackageName": "com.xf4a1daee2.g3520dce0d.f8a8ed889d20260813",
    "Ver": "3.0.5.2",
    "api-ver": "3.0.5.2",
    "Referer": state.host,
  };
}

// ===================== 鉴权 =====================
function applyAuth(result = {}) {
  const newToken = String(result.token || "");
  if (!newToken) throw new Error(`认证无 token: ${JSON.stringify(result).slice(0, 200)}`);
  state.token = newToken;
  const newTokenId = String(result.app_user_id || result.token_id || "");
  if (newTokenId) state.tokenId = newTokenId;
  saveAuth();
}

async function signUp() {
  try {
    const result = await rawApiRequest("/App/Authentication/Device/signUp", {
      new_key: state.deviceKey, old_key: DEVICE_OLD_KEY, phone_type: 1, code: "",
    });
    applyAuth(result);
    state.registered = true;
    saveAuth();
  } catch (e) {
    // 用户已存在，回退到 signIn
    if (String(e.message).includes("已经存在") || String(e.message).includes("已存在")) {
      console.log("[guazi_new] 设备已注册，转 signIn");
      state.registered = true;
      await signIn();
      return;
    }
    throw e;
  }
}

async function signIn() {
  const result = await rawApiRequest("/App/Authentication/Device/signIn", {
    new_key: state.deviceKey, old_key: DEVICE_OLD_KEY,
  });
  applyAuth(result);
}

async function refreshToken() {
  const result = await rawApiRequest("/App/Authentication/Authenticator/refresh", {});
  applyAuth(result);
}

async function ensureToken(force = false) {
  if (!force && state.tokenReady && state.token) return;
  loadAuth();
  if (!state.token) {
    if (state.registered) await signIn();
    else await signUp();
  }
  try {
    await refreshToken();
  } catch (e) {
    if (!state.registered) throw e;
    await signIn();
  }
  state.tokenReady = true;
}

// ===================== 请求核心 =====================
async function safePost(url, headers, data, timeout = 6000) {
  return httpClient.post(url, data, { headers, timeout });
}

async function rawApiRequest(reqPath, params = {}, retry = 0, options = {}) {
  const authPath = String(reqPath).startsWith("/App/Authentication/");
  if (!authPath) await ensureToken();
  await ensureHost();

  const requestParams = { ...params };
  if (requestParams.token !== undefined) requestParams.token = state.token;
  if (requestParams.token_id !== undefined) requestParams.token_id = state.tokenId;

  const useCache = options.useCache === true && !authPath;
  const cacheKey = `${state.host}|${reqPath}|${apiJsonStringify(requestParams)}`;
  if (useCache) {
    const cached = cacheGet(cacheKey);
    if (cached) return cached;
  }

  const jsonParams = apiJsonStringify(requestParams);
  const requestKey = aesEncryptHex(jsonParams);
  const keys = rsaEncrypt(JSON.stringify({ iv: AES_IV, key: AES_KEY }));
  const time = String(Math.floor(Date.now() / 1000));

  // PY 签名串格式
  const signStr = `token_id=${state.tokenId},token=${state.token}` +
    `,phone_type=1,request_key=${requestKey},app_id=1,time=${time},keys=${keys}*&zvdvdvddbfikkkumtmdwqppp?|4Y!s!2br`;
  const signature = md5Upper(signStr);

  const body = new URLSearchParams({
    token: state.token,
    token_id: state.tokenId,
    phone_type: "1",
    time,
    phone_model: "xiaomi-25031",
    keys,
    request_key: requestKey,
    signature,
    app_id: "1",
    ad_version: "1",
  }).toString();

  const url = `${state.host}${reqPath}`;
  let resp;
  try {
    resp = await safePost(url, getHeaders(), body);
  } catch (e) {
    if (!authPath && retry < 1) {
      state.hostIndex = (state.hostIndex + 1) % state.hosts.length;
      state.host = state.hosts[state.hostIndex];
      return rawApiRequest(reqPath, params, retry + 1, options);
    }
    throw new Error(`POST 无响应: ${url} - ${e.message}`);
  }

  if (resp.status < 200 || resp.status >= 400) {
    if (!authPath && retry < 1) {
      state.hostIndex = (state.hostIndex + 1) % state.hosts.length;
      state.host = state.hosts[state.hostIndex];
      return rawApiRequest(reqPath, params, retry + 1, options);
    }
    throw new Error(`HTTP ${resp.status} ${reqPath}`);
  }

  const response = typeof resp.data === "string" ? JSON.parse(resp.data) : resp.data;
  if (!response || typeof response !== "object") throw new Error(`空响应 ${reqPath}`);

  if (response.code != null && Number(response.code) !== 200) {
    if (!authPath && retry < 1) {
      state.tokenReady = false;
      try { await ensureToken(true); } catch {}
      return rawApiRequest(reqPath, params, retry + 1, options);
    }
    throw new Error(`业务码 ${response.code}: ${response.msg || ""} ${reqPath}`);
  }

  const encryptedData = response.data || {};
  if (!encryptedData.response_key) {
    // 部分接口直接返回明文
    if (typeof encryptedData === "object" && (encryptedData.list || encryptedData.vodInfo)) return encryptedData;
    throw new Error(`响应缺 response_key: ${reqPath}`);
  }

  // 解密响应 keys
  let respKey = AES_KEY, respIv = AES_IV;
  if (encryptedData.keys) {
    try {
      const decKeys = rsaDecrypt(encryptedData.keys);
      const keyInfo = JSON.parse(decKeys);
      if (keyInfo.key) respKey = keyInfo.key;
      if (keyInfo.iv) respIv = keyInfo.iv;
    } catch {}
  }

  const decrypted = aesDecryptHex(encryptedData.response_key, respKey, respIv);
  const result = JSON.parse(decrypted);
  if (useCache) cacheSet(cacheKey, result);
  return result;
}

// ===================== 业务逻辑 =====================
function vodRemarks(item = {}) {
  const continu = parseInt(item.vod_continu || 0) || 0;
  if (continu === 0) return "电影";
  return `更新至${continu}集`;
}

function listItem(item = {}) {
  const vodId = String(item.vod_id || item.id || "");
  if (!vodId) return null;
  return {
    vod_id: `${vodId}/${item.vod_continu || 0}`,
    vod_name: sanitizeValue(item.vod_name || ""),
    vod_pic: String(item.vod_pic || ""),
    vod_remarks: vodRemarks(item),
  };
}

function listResult(list, page) {
  return {
    list: (Array.isArray(list) ? list : []).map(listItem).filter((x) => x && x.vod_name),
    page: pageOf(page), pagecount: 9999, limit: LIMIT, total: 999999,
  };
}

async function homeContent() {
  return { class: CLASSES, filters: FILTERS, list: [] };
}

async function categoryContent({ id, page, ext }) {
  const pg = pageOf(page);
  const decodedExt = decodeExt(ext);
  const tid = String(id || "hot");
  const requestTid = tid === "hot" ? "0" : tid;
  const requestSort = tid === "hot" ? "d_hits" : (decodedExt.sort || "d_id");
  const data = await rawApiRequest("/App/IndexList/indexList", {
    area: decodedExt.area || "0",
    year: decodedExt.year || "0",
    pageSize: String(LIMIT),
    sort: requestSort,
    page: String(pg),
    tid: requestTid,
  }, 0, { useCache: true });
  return listResult(data?.list || [], pg);
}

async function searchContent({ wd, page }) {
  const keyword = cleanText(wd);
  const pg = pageOf(page);
  if (!keyword) return listResult([], pg);
  const data = await rawApiRequest("/App/Index/findMoreVod", {
    keywords: keyword, order_val: "1", page: String(pg),
  }, 0, { useCache: false });
  return listResult(data?.list || [], pg);
}

async function detailContent({ ids }) {
  const vodId = String(Array.isArray(ids) ? ids[0] : String(ids || "")).split("/")[0];
  if (!vodId) return { list: [] };

  const time = String(Math.floor(Date.now() / 1000));
  const playInfo = await rawApiRequest("/App/IndexPlay/playInfo", {
    token_id: state.tokenId, vod_id: vodId, mobile_time: time, token: state.token,
  });
  const vurlInfo = await rawApiRequest("/App/Resource/Vurl/show", {
    vurl_cloud_id: "2", vod_d_id: vodId,
  });

  const vod = playInfo?.vodInfo || {};
  if (!vod.vod_name) return { list: [] };

  // PY 播放格式: epName$param||resolution
  const episodes = Array.isArray(vurlInfo?.list) ? vurlInfo.list : [];
  const playList = [];
  episodes.forEach((item, index) => {
    const playObj = item?.play || {};
    const epName = episodes.length === 1 ? (vod.vod_name || "正片") : String(index + 1);
    const qualities = [];
    for (const [quality, ep] of Object.entries(playObj)) {
      const param = String(ep?.param || "");
      if (param) qualities.push({ quality, param });
    }
    if (qualities.length) {
      // 取最高画质
      qualities.sort((a, b) => resolutionScore(b.quality) - resolutionScore(a.quality));
      const best = qualities[0];
      playList.push(`${sanitizeValue(epName)}$${best.param}||${best.quality}`);
    }
  });

  return {
    list: [{
      vod_id: vodId,
      vod_name: sanitizeValue(vod.vod_name || ""),
      vod_pic: String(vod.vod_pic || ""),
      vod_year: String(vod.vod_year || ""),
      vod_area: sanitizeValue(vod.vod_area || ""),
      vod_actor: sanitizeValue(vod.vod_actor || ""),
      vod_director: sanitizeValue(vod.vod_director || ""),
      vod_content: cleanText(String(vod.vod_use_content || "").replace(/\u3000/g, "\n")),
      vod_play_from: "瓜子影视",
      vod_play_url: playList.join("#"),
    }],
  };
}

function resolutionScore(value) {
  const t = String(value || "").toUpperCase();
  if (t.includes("4K") || t.includes("2160")) return 2160;
  if (t.includes("1080")) return 1080;
  if (t.includes("720")) return 720;
  if (t.includes("480")) return 480;
  const n = parseInt(t.replace(/[^0-9]/g, ""), 10);
  return Number.isFinite(n) ? n : 0;
}

async function playContent({ id }) {
  // PY 格式: param||resolution
  const parts = String(id || "").split("||");
  if (parts.length < 2) return { parse: 0, jx: 0, playUrl: "", url: "" };

  const paramStr = parts[0];
  const resolutions = parts[1].split("@");

  const params = {};
  for (const pair of paramStr.split("&")) {
    const idx = pair.indexOf("=");
    if (idx > 0) params[pair.slice(0, idx)] = pair.slice(idx + 1);
  }
  if (resolutions.length) params.resolution = resolutions[0];

  const data = await rawApiRequest("/App/Resource/VurlDetail/showOne", params, 0, { useCache: false });
  const url = String(data?.url || "");
  return {
    parse: 0, jx: 0, playUrl: "", url,
    header: { "User-Agent": MEDIA_UA, "Referer": MEDIA_REFERER },
  };
}

// ===================== T4 路由 =====================
module.exports = async function guaziNew(app, opt) {
  loadAuth();
  app.get(meta.api, async (req) => {
    try {
      const q = req.query || {};
      if (q.play || q.ac === "play") return await playContent({ id: q.play || q.id });
      if (q.wd) return await searchContent({ wd: q.wd, page: q.pg || q.page });
      if (q.ids || (q.ac === "detail" && q.id && !q.t)) return await detailContent({ ids: q.ids || q.id });
      if (q.t) return await categoryContent({ id: q.t, page: q.pg || q.page, ext: q.ext || q.extend || q.f });
      if (q.id) return await detailContent({ ids: q.id });
      return await homeContent();
    } catch (error) {
      return { list: [], msg: error?.message || String(error) };
    }
  });
  if (opt && Array.isArray(opt.sites)) opt.sites.push(meta);
};

module.exports.meta = meta;
