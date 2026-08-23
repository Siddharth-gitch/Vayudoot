import { useEffect, useRef, useState } from "react";
import { useLocation } from "react-router-dom";
import { Ico, WxGlyph } from "../components/Icons.jsx";
import { useVoice } from "../hooks/useVoice.js";
import { api, fmtDay } from "../lib/api.js";

const STARTERS_EN = [
  "Will it rain in Kanpur tomorrow?",
  "Heatwave risk in Rajasthan this week",
  "Should I irrigate wheat in Punjab?",
  "Aviation briefing for Delhi airport",
  "Flood outlook for Assam",
];
const STARTERS_HI = [
  "कल कानपुर में बारिश होगी क्या?",
  "राजस्थान में लू का खतरा",
  "पंजाब में गेहूं की सिंचाई करूँ?",
  "दिल्ली हवाई अड्डे की ब्रीफिंग",
  "असम में बाढ़ की स्थिति",
];

export default function Chat({ ctx }) {
  const { place, setPlace, lang } = ctx;
  const [cid, setCid] = useState(null);
  const [msgs, setMsgs] = useState([]);
  const [text, setText] = useState("");
  const [busy, setBusy] = useState(false);
  const [side, setSide] = useState(null);
  const box = useRef(null);
  const loc = useLocation();
  const { listening, supported, listen, speak } = useVoice(lang);
  const hi = lang === "hi";

  useEffect(() => {
    if (loc.state?.seed) send(loc.state.seed);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    box.current?.scrollTo({ top: box.current.scrollHeight, behavior: "smooth" });
  }, [msgs, busy]);

  async function send(raw) {
    const message = (raw ?? text).trim();
    if (!message || busy) return;
    setText("");
    setMsgs((m) => [...m, { role: "user", content: message }]);
    setBusy(true);
    try {
      const res = await api.chat({
        message,
        conversation_id: cid,
        lat: place.lat,
        lon: place.lon,
        place: place.name,
        lang,
      });
      setCid(res.conversation_id);
      if (res.place?.lat) setPlace({ name: res.place.name, state: res.place.state, lat: res.place.lat, lon: res.place.lon });
      setMsgs((m) => [...m, { role: "assistant", content: res.text, payload: res }]);
      setSide(res);
    } catch (e) {
      setMsgs((m) => [...m, { role: "assistant", content: "I could not reach the weather fabric: " + e.message }]);
    } finally {
      setBusy(false);
    }
  }

  const starters = hi ? STARTERS_HI : STARTERS_EN;

  return (
    <div className="page" style={{ paddingBottom: 16 }}>
      <div className="h-row">
        <div>
          <h1>{hi ? "वाणी" : "Vani"}</h1>
          <p>
            {hi
              ? "प्राकृतिक भाषा में पूछें — बारिश, लू, बाढ़, खेती, उड़ान। हिंदी, हिंग्लिश या अंग्रेज़ी।"
              : "Ask in natural language — rain, heat, floods, farms, flights. English, Hindi or Hinglish."}
          </p>
        </div>
      </div>
      <div className="chat-wrap">
        <div className="thread">
          <div className="msgs" ref={box}>
            {msgs.length === 0 && (
              <div className="bubble bot">
                <div className="who">Vayudoot</div>
                {hi
                  ? "नमस्ते, मैं वायुदूत हूँ। किसी शहर का नाम लेकर पूछिए — या माइक दबाकर बोलिए।"
                  : "Namaste. I am Vayudoot, messenger of the wind. Name a place, or hold the mic and speak."}
                <div className="chips">
                  {starters.map((s) => (
                    <button key={s} className="chip" onClick={() => send(s)}>
                      {s}
                    </button>
                  ))}
                </div>
              </div>
            )}
            {msgs.map((m, i) => (
              <div key={i} className={"bubble " + (m.role === "user" ? "user" : "bot")}>
                <div className="who">{m.role === "user" ? (hi ? "आप" : "You") : "Vayudoot"}</div>
                {m.content}
                {m.payload?.daily && (
                  <div className="week" style={{ marginTop: 12 }}>
                    {m.payload.daily.slice(0, 7).map((d) => (
                      <div className="day" key={d.time}>
                        <div className="d">{fmtDay(d.time)}</div>
                        <WxGlyph code={d.weather_code} size={22} />
                        <div className="t">{Math.round(d.temperature_2m_max)}°</div>
                        <div className="r">{d.precipitation_sum} mm</div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            ))}
            {busy && <div className="bubble bot loading">{hi ? "आँकड़े पढ़ रहा हूँ" : "Reading the models"}</div>}
          </div>
          <form
            className="composer"
            onSubmit={(e) => {
              e.preventDefault();
              send();
            }}
          >
            <textarea
              value={text}
              onChange={(e) => setText(e.target.value)}
              placeholder={hi ? "पूछें… जैसे “कल लखनऊ में बारिश?”" : "Ask… e.g. “Will it rain in Lucknow tomorrow?”"}
              onKeyDown={(e) => {
                if (e.key === "Enter" && !e.shiftKey) {
                  e.preventDefault();
                  send();
                }
              }}
            />
            {supported && (
              <button
                type="button"
                className={"icon-btn" + (listening ? " live" : "")}
                onClick={() => listen((t) => send(t))}
                title="Voice"
              >
                {Ico.mic}
              </button>
            )}
            <button className="send" type="submit" disabled={busy}>
              {Ico.send}
            </button>
          </form>
        </div>
        <aside className="side-stack">
          <div className="card">
            <h3>{hi ? "संदर्भ स्थान" : "Pinned location"}</h3>
            <div className="place-kicker">{place.name}</div>
            <div style={{ fontSize: 13, color: "var(--muted)" }}>{place.state}</div>
            {side?.current && (
              <div style={{ display: "flex", alignItems: "center", gap: 10, marginTop: 10 }}>
                <WxGlyph code={side.current.weather_code} size={40} />
                <div>
                  <b style={{ fontFamily: "var(--serif)", fontSize: 28 }}>{Math.round(side.current.temperature_2m)}°</b>
                  <div style={{ color: "var(--muted)" }}>{side.current.condition?.text_en}</div>
                </div>
              </div>
            )}
            {side?.text && (
              <button className="chip" style={{ marginTop: 12 }} onClick={() => speak(side.text)}>
                {hi ? "सुनो" : "Speak reply"}
              </button>
            )}
          </div>
          {(side?.alerts || []).filter((a) => a.color !== "green").slice(0, 3).map((a) => (
            <div className="card" key={a.title}>
              <span className={"badge " + a.color}>{a.color}</span>
              <div style={{ marginTop: 8 }}>{hi ? a.title_hi : a.title}</div>
            </div>
          ))}
          <div className="card">
            <h3>{hi ? "सुझाव" : "Try next"}</h3>
            <div className="chips">
              {(side?.suggestions || starters).slice(0, 4).map((s) => (
                <button key={s} className="chip" onClick={() => send(s)}>
                  {s}
                </button>
              ))}
            </div>
          </div>
        </aside>
      </div>
    </div>
  );
}
