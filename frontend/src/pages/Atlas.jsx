import { useEffect, useRef, useState } from "react";
import { api } from "../lib/api.js";

export default function Atlas({ ctx }) {
  const { place, setPlace, lang } = ctx;
  const ref = useRef(null);
  const mapRef = useRef(null);
  const [ready, setReady] = useState(false);
  const hi = lang === "hi";

  useEffect(() => {
    let cancelled = false;
    (async () => {
      const leafletCss = document.createElement("link");
      leafletCss.rel = "stylesheet";
      leafletCss.href = "https://unpkg.com/leaflet@1.9.4/dist/leaflet.css";
      document.head.appendChild(leafletCss);
      const L = (await import("leaflet")).default;
      if (cancelled || !ref.current) return;
      if (mapRef.current) {
        mapRef.current.remove();
        mapRef.current = null;
      }
      const map = L.map(ref.current, { zoomControl: false, attributionControl: false }).setView([place.lat, place.lon], 6);
      L.tileLayer("https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png", { maxZoom: 18 }).addTo(map);
      L.control.zoom({ position: "topright" }).addTo(map);
      mapRef.current = map;
      setReady(true);
      try {
        const ov = await api.overview();
        ov.items.forEach((c) => {
          if (c.error) return;
          const color = { green: "#3cb371", yellow: "#e8c36a", orange: "#e07a3d", red: "#e85d4c" }[c.alert?.color] || "#7fdbda";
          const m = L.circleMarker([c.lat, c.lon], {
            radius: 8,
            color,
            weight: 2,
            fillColor: color,
            fillOpacity: 0.35,
          }).addTo(map);
          m.bindPopup(
            `<b>${c.name}</b><br/>${c.temp}°C · ${c.condition?.text_en || ""}<br/>${c.alert?.title || ""}`
          );
          m.on("click", () => setPlace({ name: c.name, state: "", lat: c.lat, lon: c.lon }));
        });
      } catch {
        /* mosaic optional */
      }
    })();
    return () => {
      cancelled = true;
    };
  }, []);

  useEffect(() => {
    if (mapRef.current) mapRef.current.setView([place.lat, place.lon], 7);
  }, [place.lat, place.lon]);

  return (
    <div className="page">
      <div className="h-row">
        <div>
          <h1>{hi ? "मौसम एटलस" : "Weather atlas"}</h1>
          <p>{hi ? "भारत का जीवंत चेतावनी मानचित्र। नगर चुनें।" : "Live warning map of India. Click a city to pin it."}</p>
        </div>
      </div>
      <div className="map-wrap" ref={ref} />
      {!ready && <div className="loading">Unrolling the chart</div>}
    </div>
  );
}
