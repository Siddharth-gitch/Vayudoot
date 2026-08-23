import { useEffect, useState } from "react";
import { api } from "../lib/api.js";

export default function Alerts({ ctx }) {
  const { place, lang } = ctx;
  const [data, setData] = useState(null);
  const hi = lang === "hi";

  useEffect(() => {
    setData(null);
    api.alerts(place.lat, place.lon, place.name).then(setData).catch(() => {});
  }, [place]);

  const items = data?.alerts || [];

  return (
    <div className="page">
      <div className="h-row">
        <div>
          <h1>{hi ? "पूर्व चेतावनी कक्ष" : "Early Warning Desk"}</h1>
          <p>
            {hi
              ? "आईएमडी रंग-कोड — हरा, पीला, नारंगी, लाल — एनडब्ल्यूपी और सीमाओं से जीवंत।"
              : "IMD colour protocol — Green, Yellow, Orange, Red — live from NWP and official thresholds."}
          </p>
        </div>
        {data?.headline && <span className={"badge " + data.headline.color}>{data.headline.color}</span>}
      </div>
      <div className="grid-2">
        <div>
          {items.map((a) => (
            <div className="alert-row" key={a.kind + a.title} style={{ marginBottom: 12 }}>
              <div className={"bar " + a.color} />
              <div>
                <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
                  <b>{hi ? a.title_hi : a.title}</b>
                  <span className={"badge " + a.color}>{a.color}</span>
                </div>
                <p style={{ margin: "8px 0", color: "var(--sand)" }}>{a.detail}</p>
                <div style={{ color: "var(--muted)", fontSize: 13 }}>{a.action}</div>
                <div style={{ marginTop: 8, fontFamily: "var(--mono)", fontSize: 12, color: "var(--muted)" }}>
                  {Object.entries(a.metrics || {})
                    .map(([k, v]) => `${k}: ${typeof v === "number" ? v.toFixed?.(1) ?? v : v}`)
                    .join("  ·  ")}
                </div>
              </div>
            </div>
          ))}
        </div>
        <div className="card">
          <h3>{hi ? "कैसे पढ़ें" : "How to read this"}</h3>
          <p><span className="badge green">green</span> {hi ? "कोई चेतावनी नहीं" : "No warning"}</p>
          <p><span className="badge yellow">yellow</span> {hi ? "जागरूक रहें" : "Be aware"}</p>
          <p><span className="badge orange">orange</span> {hi ? "तैयार रहें" : "Be prepared"}</p>
          <p><span className="badge red">red</span> {hi ? "कार्रवाई करें" : "Take action"}</p>
          <p style={{ color: "var(--muted)", fontSize: 14 }}>
            {hi
              ? "इंजन आईएमडी वर्षा वर्ग, लू/शीत लहर सीमा, सीएपीई, दृश्यता, लहर ऊँचाई और नदी प्रवाह का उपयोग करता है। आधिकारिक बुलेटिन हमेशा अंतिम हैं।"
              : "The engine uses IMD rainfall classes, heat/cold-wave thresholds, CAPE, visibility, wave height and river discharge. Official IMD bulletins remain authoritative."}
          </p>
        </div>
      </div>
    </div>
  );
}
