export function Mark() {
  return (
    <svg viewBox="0 0 64 64" fill="none" aria-hidden>
      <path d="M8 40c10-16 18-8 24-20 7 14 13 5 24 18" stroke="#D4A054" strokeWidth="3.2" strokeLinecap="round" />
      <path d="M12 48c11-9 17-4 22-13 6 9 11 3 20 12" stroke="#7FDBDA" strokeWidth="2.2" strokeLinecap="round" />
      <circle cx="48" cy="20" r="5" fill="#E8B86D" />
    </svg>
  );
}

export const Ico = {
  command: (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6">
      <circle cx="12" cy="12" r="3" />
      <path d="M12 3v3M12 18v3M3 12h3M18 12h3M5.6 5.6l2.1 2.1M16.3 16.3l2.1 2.1M18.4 5.6l-2.1 2.1M7.7 16.3l-2.1 2.1" />
    </svg>
  ),
  chat: (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6">
      <path d="M5 6h14v9H8l-3 3V6z" />
    </svg>
  ),
  alerts: (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6">
      <path d="M12 4l8 14H4L12 4z" />
      <path d="M12 10v4M12 16.5v.5" />
    </svg>
  ),
  climate: (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6">
      <path d="M4 16c2-6 6-10 8-10s4 2 4 5c3 0 4 2 4 4H4z" />
      <path d="M8 19h.01M12 19h.01M16 19h.01" />
    </svg>
  ),
  advisory: (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6">
      <path d="M7 20V9l5-5 5 5v11" />
      <path d="M10 20v-5h4v5" />
    </svg>
  ),
  atlas: (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6">
      <circle cx="12" cy="12" r="8" />
      <path d="M4 12h16M12 4c2.5 2.8 3.8 5.6 3.8 8S14.5 17.2 12 20c-2.5-2.8-3.8-5.6-3.8-8S9.5 6.8 12 4z" />
    </svg>
  ),
  mic: (
    <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" strokeWidth="1.7">
      <rect x="9" y="3" width="6" height="11" rx="3" />
      <path d="M6 11a6 6 0 0012 0M12 17v4" />
    </svg>
  ),
  send: (
    <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" strokeWidth="1.8">
      <path d="M4 12l16-7-6 16-2-7-8-2z" />
    </svg>
  ),
};

export function WxGlyph({ code = 0, size = 36 }) {
  const c = Number(code);
  const s = { width: size, height: size };
  if (c <= 1)
    return (
      <svg viewBox="0 0 48 48" style={s}>
        <circle cx="24" cy="24" r="9" fill="#E8B86D" />
        {[0, 45, 90, 135, 180, 225, 270, 315].map((a) => (
          <line
            key={a}
            x1="24"
            y1="6"
            x2="24"
            y2="11"
            stroke="#E8B86D"
            strokeWidth="2.2"
            transform={`rotate(${a} 24 24)`}
            strokeLinecap="round"
          />
        ))}
      </svg>
    );
  if (c === 2)
    return (
      <svg viewBox="0 0 48 48" style={s}>
        <circle cx="18" cy="18" r="7" fill="#E8B86D" />
        <path d="M14 34h20a7 7 0 000-14 9 9 0 00-17 4 6 6 0 00-3 10z" fill="#8AA4B5" />
      </svg>
    );
  if (c === 3)
    return (
      <svg viewBox="0 0 48 48" style={s}>
        <path d="M12 34h24a8 8 0 000-16 11 11 0 00-21 5 7 7 0 00-3 11z" fill="#8AA4B5" />
      </svg>
    );
  if (c === 45 || c === 48)
    return (
      <svg viewBox="0 0 48 48" style={s}>
        <path d="M8 18h32M6 24h36M10 30h28" stroke="#A8C0CC" strokeWidth="2.4" strokeLinecap="round" />
      </svg>
    );
  if (c >= 95)
    return (
      <svg viewBox="0 0 48 48" style={s}>
        <path d="M12 24h24a8 8 0 000-16 11 11 0 00-21 5 7 7 0 00-3 11z" fill="#6B8496" />
        <path d="M22 26l-4 8h6l-3 8 10-12h-6l3-4z" fill="#E8C36A" />
      </svg>
    );
  if (c >= 71)
    return (
      <svg viewBox="0 0 48 48" style={s}>
        <path d="M12 22h24a8 8 0 000-16 11 11 0 00-21 5 7 7 0 00-3 11z" fill="#9BB0C0" />
        <path d="M16 30l2 4 2-4 2 4M26 32l2 4 2-4 2 4" stroke="#EAF2F6" strokeWidth="1.6" />
      </svg>
    );
  return (
    <svg viewBox="0 0 48 48" style={s}>
      <path d="M12 22h24a8 8 0 000-16 11 11 0 00-21 5 7 7 0 00-3 11z" fill="#6B8EA3" />
      <path d="M18 28v8M24 30v8M30 28v8" stroke="#7FDBDA" strokeWidth="2.2" strokeLinecap="round" />
    </svg>
  );
}
