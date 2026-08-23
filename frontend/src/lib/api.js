const BASE = "/api";

async function req(path, opts = {}) {
  const r = await fetch(BASE + path, {
    headers: { "Content-Type": "application/json", ...(opts.headers || {}) },
    ...opts,
  });
  if (!r.ok) {
    let msg = r.statusText;
    try {
      const j = await r.json();
      msg = j.detail || JSON.stringify(j);
    } catch {
      msg = await r.text();
    }
    throw new Error(msg || `HTTP ${r.status}`);
  }
  return r.json();
}

export const api = {
  health: () => req("/health"),
  chat: (body) => req("/chat", { method: "POST", body: JSON.stringify(body) }),
  snapshot: (lat, lon, place) =>
    req(`/snapshot?lat=${lat}&lon=${lon}&place=${encodeURIComponent(place || "")}`),
  overview: () => req("/india/overview"),
  climate: (lat, lon) => req(`/climate?lat=${lat}&lon=${lon}`),
  nwp: (lat, lon) => req(`/nwp?lat=${lat}&lon=${lon}`),
  alerts: (lat, lon, place) =>
    req(`/alerts?lat=${lat}&lon=${lon}&place=${encodeURIComponent(place || "")}`),
  advisory: (lat, lon, place) =>
    req(`/advisory?lat=${lat}&lon=${lon}&place=${encodeURIComponent(place || "")}`),
  geocode: (q) => req(`/geocode?q=${encodeURIComponent(q)}`),
  places: (q = "") => req(`/places?q=${encodeURIComponent(q)}`),
  air: (lat, lon) => req(`/air?lat=${lat}&lon=${lon}`),
};

export function wmoIcon(code) {
  const c = Number(code || 0);
  if (c === 0 || c === 1) return "sun";
  if (c === 2) return "cloud-sun";
  if (c === 3) return "cloud";
  if (c === 45 || c === 48) return "fog";
  if (c >= 51 && c <= 57) return "drizzle";
  if (c >= 61 && c <= 67) return "rain";
  if (c >= 71 && c <= 77) return "snow";
  if (c >= 80 && c <= 82) return "showers";
  if (c >= 95) return "thunder";
  return "cloud";
}

export function fmtTime(iso) {
  if (!iso) return "";
  const d = new Date(iso.length === 10 ? iso + "T12:00:00" : iso);
  return d.toLocaleString("en-IN", { hour: "2-digit", minute: "2-digit", hour12: false });
}

export function fmtDay(iso) {
  if (!iso) return "";
  const d = new Date(iso.length === 10 ? iso + "T12:00:00" : iso);
  return d.toLocaleDateString("en-IN", { weekday: "short", day: "numeric", month: "short" });
}

export function wd(deg) {
  if (deg == null) return "—";
  const dirs = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"];
  return dirs[Math.round(deg / 45) % 8];
}
