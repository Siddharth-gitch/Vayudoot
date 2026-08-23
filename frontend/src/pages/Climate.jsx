import { useEffect, useState } from "react";
import { api } from "../lib/api.js";

export default function Climate({ ctx }) {
  const { place, lang } = ctx;
  const [data, setData] = useState(null);
  const [nwp, setNwp] = useState(null);
  const hi = lang === "hi";

  useEffect(() => {
    setData(null);
    api.climate(place.lat, place.lon).then(setData).catch(() => setData({ narrative: "Archive unavailable." }));
    api.nwp(place.lat, place.lon).then(setNwp).catch(() => {});
  }, [place]);

  const months = data?.monthly_ytd || [];
  const maxR = Math.max(1, ...months.map((m) => m.rain || 0));
  const outlook = data?.outlook_7d || [];

  return (
    <div className="page">
      <div className="h-row">
        <div>
          <h1>{hi ? "जलवायु लेख" : "Climate Desk"}</h1>
          <p>
            {hi
              ? `${place.name} के लिए ERA5 इतिहास, १०-वर्ष सामान्य और मॉडल सहमति।`
              : `ERA5 history, 10-year normals and model consensus for ${place.name}.`}
          </p>
        </div>
      </div>

      {!data && <div className="loading">Opening the archive</div>}

      {data && (
        <>
          <div className="card" style={{ marginBottom: 16 }}>
            <h3>{hi ? "आख्यान" : "Narrative"}</h3>
            <p style={{ fontSize: 18, lineHeight: 1.55, margin: 0 }}>{data.narrative}</p>
          </div>
          <div className="grid-4" style={{ marginBottom: 16 }}>
            <Stat label={hi ? "30 दिन वर्षा" : "30-day rain"} value={(data.current_30d?.rain_sum ?? "—") + " mm"} />
            <Stat label={hi ? "10-वर्ष सामान्य" : "10-y normal"} value={(data.normal_30d_10y?.rain_sum ?? "—") + " mm"} />
            <Stat
              label={hi ? "वर्षा विसंगति" : "Rain anomaly"}
              value={data.anomaly ? `${data.anomaly.rain_pct}%` : "—"}
            />
            <Stat
              label={hi ? "तापमान विसंगति" : "Temp anomaly"}
              value={data.anomaly?.tmax_delta != null ? `${data.anomaly.tmax_delta}°C` : "—"}
            />
          </div>
          <div className="grid-2">
            <div className="card">
              <h3>{hi ? "इस वर्ष मासिक वर्षा" : "Year-to-date monthly rain"}</h3>
              <div className="bars" style={{ height: 160 }}>
                {months.map((m) => (
                  <i key={m.month} style={{ height: `${(100 * (m.rain || 0)) / maxR}%` }} title={`${m.month}: ${m.rain} mm`} />
                ))}
              </div>
              <div className="statrow">
                {months.map((m) => (
                  <div className="stat" key={m.month}>
                    {m.month.slice(5)}
                    <b>{Math.round(m.rain)}</b>
                  </div>
                ))}
              </div>
            </div>
            <div className="card">
              <h3>{hi ? "7-दिन दृष्टिकोण" : "7-day outlook"}</h3>
              <table style={{ width: "100%", borderCollapse: "collapse", fontFamily: "var(--mono)", fontSize: 13 }}>
                <thead>
                  <tr style={{ color: "var(--muted)", textAlign: "left" }}>
                    <th>Day</th>
                    <th>Max</th>
                    <th>Min</th>
                    <th>Rain</th>
                  </tr>
                </thead>
                <tbody>
                  {outlook.map((d) => (
                    <tr key={d.time}>
                      <td style={{ padding: "6px 0" }}>{d.time}</td>
                      <td>{d.tmax}</td>
                      <td>{d.tmin}</td>
                      <td style={{ color: "var(--foam)" }}>{d.rain} mm</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </>
      )}

      {nwp && (
        <div className="card" style={{ marginTop: 16 }}>
          <h3>{hi ? "एनडब्ल्यूपी सहमति · GFS / ECMWF / ICON" : "NWP consensus · GFS / ECMWF / ICON"}</h3>
          <div className="grid-4">
            {(nwp.models || []).map((m) => (
              <div key={m.id} className="day" style={{ textAlign: "left", padding: 12 }}>
                <div className="d">{m.agency}</div>
                <b>{m.name}</b>
                <div className="r">{m.ok ? `T ${m.current?.temperature_2m}°` : m.error}</div>
              </div>
            ))}
          </div>
          <table style={{ width: "100%", marginTop: 14, borderCollapse: "collapse", fontFamily: "var(--mono)", fontSize: 13 }}>
            <thead>
              <tr style={{ color: "var(--muted)", textAlign: "left" }}>
                <th>Date</th>
                <th>Rain μ</th>
                <th>Spread</th>
                <th>Agree</th>
                <th>Tmax μ</th>
              </tr>
            </thead>
            <tbody>
              {(nwp.consensus || []).slice(0, 8).map((c) => (
                <tr key={c.time}>
                  <td style={{ padding: "6px 0" }}>{c.time}</td>
                  <td>{c.rain_mean}</td>
                  <td>{c.rain_spread}</td>
                  <td>{c.rain_agreement}%</td>
                  <td>{c.tmax_mean}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

function Stat({ label, value }) {
  return (
    <div className="card">
      <h3>{label}</h3>
      <div style={{ fontFamily: "var(--serif)", fontSize: 32 }}>{value}</div>
    </div>
  );
}
