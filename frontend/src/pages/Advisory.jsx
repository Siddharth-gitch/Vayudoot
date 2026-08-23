import { useEffect, useState } from "react";
import { api } from "../lib/api.js";

export default function Advisory({ ctx }) {
  const { place, lang } = ctx;
  const [data, setData] = useState(null);
  const hi = lang === "hi";

  useEffect(() => {
    setData(null);
    api.advisory(place.lat, place.lon, place.name).then(setData).catch(() => {});
  }, [place]);

  const a = data?.advisory;
  const tabs = [
    ["agriculture", hi ? "कृषि" : "Agriculture"],
    ["aviation", hi ? "उड्डयन" : "Aviation"],
    ["marine", hi ? "समुद्री" : "Marine"],
    ["urban", hi ? "शहरी" : "Urban"],
    ["disaster", hi ? "आपदा" : "Disaster"],
  ];
  const [tab, setTab] = useState("agriculture");

  return (
    <div className="page">
      <div className="h-row">
        <div>
          <h1>{hi ? "क्षेत्रीय सलाह" : "Sector advisories"}</h1>
          <p>
            {hi
              ? `${place.name} के लिए खेती, उड़ान, मछली पकड़ना, स्मार्ट सिटी और आपदा कक्ष।`
              : `Farm, flight, fishing, smart-city and control-room guidance for ${place.name}.`}
          </p>
        </div>
      </div>
      <div className="chips" style={{ marginBottom: 16 }}>
        {tabs.map(([id, label]) => (
          <button key={id} className="chip" onClick={() => setTab(id)} style={tab === id ? { borderColor: "var(--gold)", color: "var(--gold)" } : {}}>
            {label}
          </button>
        ))}
      </div>
      {!a && <div className="loading">Writing the bulletin</div>}
      {a && tab === "agriculture" && (
        <div className="adv-grid">
          <div className="card">
            <h3>{a.agriculture.headline}</h3>
            <ol className="list">
              {a.agriculture.actions.map((x) => (
                <li key={x}>{x}</li>
              ))}
            </ol>
          </div>
          <div className="card">
            <h3>{hi ? "फसल कैलेंडर संकेत" : "Crop calendar cues"}</h3>
            {a.agriculture.crops.map((c) => (
              <p key={c.crop}>
                <b>{c.crop}.</b> {c.tip}
              </p>
            ))}
          </div>
        </div>
      )}
      {a && tab === "aviation" && (
        <div className="adv-grid">
          <div className="card">
            <h3>Flight category · {a.aviation.category}</h3>
            <div className="statrow">
              <div className="stat">
                Visibility
                <b>{a.aviation.visibility_km} km</b>
              </div>
              <div className="stat">
                Wind
                <b>{a.aviation.wind} km/h</b>
              </div>
              <div className="stat">
                Gust
                <b>{a.aviation.gust} km/h</b>
              </div>
            </div>
            <p style={{ fontFamily: "var(--mono)", color: "var(--foam)" }}>{a.aviation.metar_like}</p>
            <ul className="list">
              {a.aviation.notes.map((n) => (
                <li key={n}>{n}</li>
              ))}
            </ul>
          </div>
          <div className="card">
            <h3>Timeline</h3>
            {(a.aviation.timeline || []).map((h) => (
              <div key={h.time} style={{ display: "flex", justifyContent: "space-between", fontFamily: "var(--mono)", fontSize: 13, padding: "6px 0", borderBottom: "1px solid #1e3a4c" }}>
                <span>{h.time?.slice(11, 16)}</span>
                <span>{h.temp}°</span>
                <span>{h.vis_km} km</span>
                <span>{h.gust} g</span>
              </div>
            ))}
          </div>
        </div>
      )}
      {a && tab === "marine" && (
        <div className="card">
          <h3>
            {a.marine.status} · <span className={"badge " + a.marine.color}>{a.marine.color}</span>
          </h3>
          <p>{a.marine.advice}</p>
          {a.marine.wave_m != null && <p>Significant wave height {a.marine.wave_m} m</p>}
        </div>
      )}
      {a && tab === "urban" && (
        <div className="grid-2">
          {a.urban.items.map((i) => (
            <div className="card" key={i.topic}>
              <h3>{i.topic}</h3>
              <p>{i.text}</p>
            </div>
          ))}
        </div>
      )}
      {a && tab === "disaster" && (
        <div className="card">
          <h3>
            Readiness <span className={"badge " + (a.disaster.readiness === "normal" ? "green" : a.disaster.readiness)}>{a.disaster.readiness}</span>
          </h3>
          <ol className="list">
            {a.disaster.sop.map((s) => (
              <li key={s}>{s}</li>
            ))}
          </ol>
        </div>
      )}
    </div>
  );
}
