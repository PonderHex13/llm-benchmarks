export class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

export async function fetchJson(url, options = {}) {
  const { headers, retries = 2, backoffMs = 300, timeoutMs = 5000 } = options;
  let lastStatus = 0;
  for (let attempt = 0; attempt <= retries; attempt++) {
    if (attempt > 0) await sleep(backoffMs * 2 ** (attempt - 1));
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), timeoutMs);
    let res;
    try {
      res = await fetch(url, { headers, signal: ctrl.signal });
    } catch (e) {
      lastStatus = 0;
      continue;
    } finally {
      clearTimeout(timer);
    }
    if (res.ok) return res.json();
    lastStatus = res.status;
    if (res.status !== 429 && res.status < 500) throw new ApiError(`Request failed: ${res.status}`, res.status);
  }
  throw new ApiError(`Request failed after ${retries + 1} attempts`, lastStatus);
}
