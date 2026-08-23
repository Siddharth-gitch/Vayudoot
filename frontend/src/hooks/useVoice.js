import { useCallback, useEffect, useRef, useState } from "react";

export function useVoice(lang = "en") {
  const [listening, setListening] = useState(false);
  const [supported, setSupported] = useState(false);
  const recRef = useRef(null);

  useEffect(() => {
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    setSupported(Boolean(SR));
  }, []);

  const listen = useCallback(
    (onText) => {
      const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
      if (!SR) return;
      if (recRef.current) {
        recRef.current.stop();
        recRef.current = null;
        setListening(false);
        return;
      }
      const rec = new SR();
      rec.lang = lang.startsWith("hi") ? "hi-IN" : "en-IN";
      rec.interimResults = false;
      rec.maxAlternatives = 1;
      rec.onresult = (e) => {
        const t = e.results?.[0]?.[0]?.transcript;
        if (t) onText(t);
      };
      rec.onend = () => {
        setListening(false);
        recRef.current = null;
      };
      rec.onerror = () => {
        setListening(false);
        recRef.current = null;
      };
      recRef.current = rec;
      setListening(true);
      rec.start();
    },
    [lang]
  );

  const speak = useCallback(
    (text) => {
      if (!window.speechSynthesis || !text) return;
      window.speechSynthesis.cancel();
      const u = new SpeechSynthesisUtterance(text);
      u.lang = lang.startsWith("hi") ? "hi-IN" : "en-IN";
      u.rate = 1.02;
      const voices = window.speechSynthesis.getVoices();
      const pref = voices.find((v) => v.lang.startsWith(u.lang.slice(0, 2)));
      if (pref) u.voice = pref;
      window.speechSynthesis.speak(u);
    },
    [lang]
  );

  return { listening, supported, listen, speak };
}
