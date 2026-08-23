import { NavLink, Route, Routes, useNavigate } from "react-router-dom";
import { useEffect, useMemo, useState } from "react";
import { Ico, Mark } from "./components/Icons.jsx";
import { api } from "./lib/api.js";
import Command from "./pages/Command.jsx";
import Chat from "./pages/Chat.jsx";
import Alerts from "./pages/Alerts.jsx";
import Climate from "./pages/Climate.jsx";
import Advisory from "./pages/Advisory.jsx";
import Atlas from "./pages/Atlas.jsx";

const NAV = [
  { to: "/", label: "Command", ico: Ico.command },
  { to: "/chat", label: "Vani", ico: Ico.chat },
  { to: "/alerts", label: "Alerts", ico: Ico.alerts },
  { to: "/climate", label: "Climate", ico: Ico.climate },
  { to: "/advisory", label: "Advisory", ico: Ico.advisory },
  { to: "/atlas", label: "Atlas", ico: Ico.atlas },
];

const DEFAULT = { name: "Kanpur", state: "Uttar Pradesh", lat: 26.4499, lon: 80.3319 };

export default function App() {
  const [place, setPlace] = useState(() => {
    try {
      return JSON.parse(localStorage.getItem("vy.place")) || DEFAULT;
    } catch {
      return DEFAULT;
    }
  });
  const [lang, setLang] = useState(() => localStorage.getItem("vy.lang") || "en");
  const [q, setQ] = useState("");
  const [clock, setClock] = useState("");
  const [headline, setHeadline] = useState(null);
  const nav = useNavigate();

  useEffect(() => {
    localStorage.setItem("vy.place", JSON.stringify(place));
  }, [place]);
  useEffect(() => {
    localStorage.setItem("vy.lang", lang);
  }, [lang]);

  useEffect(() => {
    const tick = () => {
      const d = new Date();
      setClock(
        d.toLocaleString("en-IN", {
          timeZone: "Asia/Kolkata",
          weekday: "short",
          hour: "2-digit",
          minute: "2-digit",
          second: "2-digit",
          hour12: false,
        }) + " IST"
      );
    };
    tick();
    const id = setInterval(tick, 1000);
    return () => clearInterval(id);
  }, []);

  useEffect(() => {
    let dead = false;
    api
      .alerts(place.lat, place.lon, place.name)
      .then((d) => {
        if (!dead) setHeadline(d.headline);
      })
      .catch(() => {});
    return () => {
      dead = true;
    };
  }, [place.lat, place.lon, place.name]);

  useEffect(() => {
    if (!navigator.geolocation) return;
    if (localStorage.getItem("vy.geo")) return;
    navigator.geolocation.getCurrentPosition(
      async (pos) => {
        try {
          const r = await fetch(`/api/reverse?lat=${pos.coords.latitude}&lon=${pos.coords.longitude}`);
          const j = await r.json();
          setPlace({ name: j.name, state: j.state, lat: j.lat, lon: j.lon });
          localStorage.setItem("vy.geo", "1");
        } catch {
          /* keep default */
        }
      },
      () => {},
      { timeout: 6000 }
    );
  }, []);

  const search = async (e) => {
    e?.preventDefault();
    if (!q.trim()) return;
    try {
      const hit = await api.geocode(q.trim());
      setPlace({ name: hit.name, state: hit.state, lat: hit.lat, lon: hit.lon });
      setQ("");
    } catch {
      nav("/chat", { state: { seed: q } });
      setQ("");
    }
  };

  const ctx = useMemo(() => ({ place, setPlace, lang, setLang, headline }), [place, lang, headline]);

  return (
    <div className="app">
      <aside className="rail">
        <div className="brand" title="Vayudoot">
          <Mark />
        </div>
        {NAV.map((n) => (
          <NavLink key={n.to} to={n.to} end={n.to === "/"} className={({ isActive }) => "nav-btn" + (isActive ? " active" : "")} title={n.label}>
            {n.ico}
          </NavLink>
        ))}
        <div className="grow" />
        <button className={"lang-toggle" + (lang === "hi" ? " on" : "")} onClick={() => setLang(lang === "hi" ? "en" : "hi")}>
          {lang === "hi" ? "हिन्दी" : "English"}
        </button>
      </aside>
      <div className="stage">
        <header className="topbar">
          <div className="wordmark">
            <b>
              Vayudoot<i>वायुदूत</i>
            </b>
            <small>{lang === "hi" ? "हवा का संदेशवाहक" : "The wind’s messenger"}</small>
          </div>
          <form className="search" onSubmit={search}>
            <input
              value={q}
              onChange={(e) => setQ(e.target.value)}
              placeholder={lang === "hi" ? "शहर, ज़िला या प्रश्न…" : "City, district, or a weather question…"}
            />
            <button type="submit">{lang === "hi" ? "जाएँ" : "Go"}</button>
          </form>
          <div className="meta">
            <span className="pill">
              <span className={"dot " + (headline?.color || "green")} />
              {place.name}
            </span>
            <span className="clock">{clock}</span>
          </div>
        </header>
        <Routes>
          <Route path="/" element={<Command ctx={ctx} />} />
          <Route path="/chat" element={<Chat ctx={ctx} />} />
          <Route path="/alerts" element={<Alerts ctx={ctx} />} />
          <Route path="/climate" element={<Climate ctx={ctx} />} />
          <Route path="/advisory" element={<Advisory ctx={ctx} />} />
          <Route path="/atlas" element={<Atlas ctx={ctx} />} />
        </Routes>
      </div>
    </div>
  );
}
