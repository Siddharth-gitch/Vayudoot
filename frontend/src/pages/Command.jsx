import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { WxGlyph } from "../components/Icons.jsx";
import { api, fmtDay, wd } from "../lib/api.js";

export default function Command({ ctx }) {
  const { place, setPlace, lang } = ctx;
  const [snap, setSnap] = useState(null);
  const [overview, setOverview] = useState(null);
  const [err, setErr] = useState("");
  const nav = useNavigate();
  const hi = lang === "hi";

  useEffect(() => {
    let dead = false;
    setSnap(null);
    api
      .snapshot(place.lat, place.lon, place.name)
      .then((d) => !dead && setSnap(d))
      .catch((e) => !dead && setErr(String(e.message || e)));
    return () => {
      dead = true;
    };
  }, [place.lat, place.lon, place.name]);

  useEffect(() => {
    api
      .overview()
      .then(setOverview)
      .catch(() => {});
  }, []);

  const cur = snap?.weather?.current;
  const daily = snap?.weather?.daily || [];
  const hourly = (snap?.weather?.hourly || []).slice(0, 12);
  const alerts = (snap?.alerts || []).filter((a) => a.color !== "green");

  return (
    <div className="page">
      <div className="h-row">
        <div>
          <h1>{hi ? "कमांड सेंटर" : "Mission Control"}</h1>
          <p>
            {hi
              ? "भारत भर के जीवंत प्रेक्षण, नाउकास्ट और ज़िला-स्तर की चेतावनियाँ — एक जगह।"
              : "Live observations, nowcasts and district-scale warnings for India — one pane of glass."}
          </p>
        </div>
        <button className="chip" onClick={() => nav("/chat")}>
          {hi ? "वायुदूत से पूछें →" : "Ask Vayudoot →"}
        </button>
      </div>

      {!snap && !err && <div className="loading">Syncing NWP blend</div>}
      {err && <div className="err">{err}</div>}

      {cur && (
        <div className="grid-2">
          <div className="card hero-wx">
            <div className="now">
              <div>
                <div className="place-kicker">
                  {place.name}
                  {place.state ? ` · ${place.state}` : ""} · {snap.weather.elevation} m
                </div>
                <div style={{ display: "flex", alignItems: "center", gap: 16, marginTop: 10 }}>
                  <WxGlyph code={cur.weather_code} size={72} />
                  <div>
                    <div className="temp-xl">
                      {Math.round(cur.temperature_2m)}
                      <span>°C</span>
                    </div>
                    <div className="cond">{hi ? cur.condition?.text_hi : cur.condition?.text_en}</div>
                  </div>
                </div>
              </div>
              <div className="statrow">
                <div className="stat">
                  {hi ? "महसूस" : "Feels"}
                  <b>{cur.apparent_temperature}°</b>
                </div>
                <div className="stat">
                  {hi ? "नमी" : "Humidity"}
                  <b>{cur.relative_humidity_2m}%</b>
                </div>
                <div className="stat">
                  {hi ? "हवा" : "Wind"}
                  <b>
                    {cur.wind_speed_10m} {wd(cur.wind_direction_10m)}
                  </b>
                </div>
                <div className="stat">
                  {hi ? "झोंका" : "Gust"}
                  <b>{cur.wind_gusts_10m} km/h</b>
                </div>
                <div className="stat">
                  QNH
                  <b>{Math.round(cur.pressure_msl)} hPa</b>
                </div>
                <div className="stat">
                  {hi ? "दृश्यता" : "Visibility"}
                  <b>{((cur.visibility || 0) / 1000).toFixed(1)} km</b>
                </div>
              </div>
            </div>
            <div>
              <h3>{hi ? "अगले घंटे" : "Next hours"}</h3>
              <div className="bars" title="Hourly rain mm">
                {hourly.map((h) => {
                  const mm = h.precipitation || 0;
                  return <i key={h.time} style={{ height: `${Math.min(100, 8 + mm * 18)}%` }} title={`${h.time.slice(-5)} · ${mm} mm`} />;
                })}
              </div>
              <div className="statrow" style={{ marginTop: 12 }}>
                {hourly.filter((_, i) => i % 3 === 0).map((h) => (
                  <div className="stat" key={h.time}>
                    {h.time.slice(-5)}
                    <b>{Math.round(h.temperature_2m)}°</b>
                  </div>
                ))}
              </div>
            </div>
          </div>

          <div className="card">
            <h3>{hi ? "सक्रिय चेतावनियाँ" : "Active warnings"}</h3>
            {alerts.length === 0 && <p style={{ color: "var(--muted)" }}>{hi ? "कोई चरम चेतावनी नहीं।" : "No extreme colour warning."}</p>}
            {alerts.slice(0, 4).map((a) => (
              <div className="alert-row" key={a.kind + a.title}>
                <div className={"bar " + a.color} />
                <div>
                  <b>{hi ? a.title_hi : a.title}</b>
                  <div style={{ color: "var(--muted)", fontSize: 13, marginTop: 4 }}>{a.detail.slice(0, 140)}…</div>
                </div>
                <span className={"badge " + a.color}>{a.color}</span>
              </div>
            ))}
            <div className="statrow">
              <div className="stat">
                AQI
                <b>
                  {snap.air?.band?.label || "—"} {snap.air?.current?.european_aqi ?? ""}
                </b>
              </div>
              <div className="stat">
                PM2.5
                <b>{snap.air?.current?.pm2_5 ?? "—"}</b>
              </div>
            </div>
          </div>
        </div>
      )}

      {daily.length > 0 && (
        <div className="card" style={{ marginTop: 16 }}>
          <h3>{hi ? "सात दिवसीय पूर्वानुमान · मल्टी-मॉडल ब्लेंड" : "Seven-day outlook · multi-model blend"}</h3>
          <div className="week">
            {daily.slice(0, 7).map((d) => (
              <div className="day" key={d.time}>
                <div className="d">{fmtDay(d.time)}</div>
                <WxGlyph code={d.weather_code} size={28} />
                <div className="t">
                  {Math.round(d.temperature_2m_max)}° / {Math.round(d.temperature_2m_min)}°
                </div>
                <div className="r">{d.precipitation_sum ?? 0} mm</div>
              </div>
            ))}
          </div>
        </div>
      )}

      <div className="card" style={{ marginTop: 16 }}>
        <h3>
          {hi ? "भारत मौसम मोजेक" : "India weather mosaic"}{" "}
          {overview?.counts && (
            <span style={{ marginLeft: 10, textTransform: "none", letterSpacing: 0 }}>
              <span className="badge red">{overview.counts.red} red</span>{" "}
              <span className="badge orange">{overview.counts.orange} orange</span>{" "}
              <span className="badge yellow">{overview.counts.yellow} yellow</span>
            </span>
          )}
        </h3>
        <div className="mosaic">
          {(overview?.items || []).map((c) => (
            <button
              className="city"
              key={c.name}
              onClick={() => setPlace({ name: c.name, state: "", lat: c.lat, lon: c.lon })}
            >
              <div className="nm">{c.name}</div>
              <div className="tp">{c.temp != null ? Math.round(c.temp) + "°" : "—"}</div>
              <div className={"al badge " + (c.alert?.color || "green")}>{c.alert?.kind || ""}</div>
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
