import { useEffect, useRef, useState } from "react";

// Spoken answers: the browser writes down what it hears (Web Speech API: Chrome, Edge, Safari)
// and records the voice (MediaRecorder) so the student can listen to it again.
// Nothing is sent to our server except the text; the recording stays in the page.
// Note: in Chrome, speech recognition sends the audio to Google to turn it into text.

/* eslint-disable @typescript-eslint/no-explicit-any */
type Recognition = any;
const RecognitionCtor: (new () => Recognition) | undefined =
  typeof window !== "undefined" ? ((window as any).SpeechRecognition ?? (window as any).webkitSpeechRecognition) : undefined;
export const dictationSupported = !!RecognitionCtor;
const recordingSupported = typeof navigator !== "undefined" && !!navigator.mediaDevices?.getUserMedia
  && typeof window !== "undefined" && "MediaRecorder" in window;

const DICTATION_ERRORS: Record<string, string> = {
  "network": "La dictée a besoin d'internet et du service de Google (elle ne marche pas dans Brave ni dans certains Edge). L'enregistrement continue : réécoute-toi, puis écris ta réponse.",
  "not-allowed": "Micro refusé pour la dictée : autorise le micro (icône à gauche de l'adresse).",
  "service-not-allowed": "Ce navigateur bloque la dictée (essaie Chrome). L'enregistrement continue : réécoute-toi, puis écris ta réponse.",
  "audio-capture": "La dictée ne trouve pas le micro. Vérifie le micro choisi dans le navigateur.",
  "language-not-supported": "La dictée ne connaît pas cette langue dans ce navigateur (essaie Chrome). L'enregistrement continue.",
};

interface Props {
  lang: string;                        // "en-GB", "de-DE"
  disabled: boolean;
  onText: (text: string) => void;      // a recognised sentence, to add to the answer
}

export function Mic({ lang, disabled, onText }: Props) {
  const [on, setOn] = useState(false);
  const [interim, setInterim] = useState("");
  const [audio, setAudio] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const rec = useRef<Recognition | null>(null);
  const recorder = useRef<MediaRecorder | null>(null);
  const stream = useRef<MediaStream | null>(null);
  const chunks = useRef<Blob[]>([]);
  const fatal = useRef(false);
  const recordingRef = useRef(false);
  const [dictating, setDictating] = useState(false);

  useEffect(() => () => stop(), []);  // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => { if (disabled && on) stop(); }, [disabled]);  // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => () => { if (audio) URL.revokeObjectURL(audio); }, [audio]);

  async function start() {
    setError(null);
    setInterim("");
    fatal.current = false;
    recordingRef.current = true;
    if (recordingSupported) {
      try {
        stream.current = await navigator.mediaDevices.getUserMedia({ audio: true });
        chunks.current = [];
        const r = new MediaRecorder(stream.current);
        r.ondataavailable = e => { if (e.data.size) chunks.current.push(e.data); };
        r.onstop = () => {
          if (!chunks.current.length) return;  // nothing recorded: no empty player
          const blob = new Blob(chunks.current, { type: r.mimeType || "audio/webm" });
          setAudio(old => { if (old) URL.revokeObjectURL(old); return URL.createObjectURL(blob); });
        };
        r.start(250);  // a chunk every 250 ms, so a short answer is not lost
        recorder.current = r;
      } catch {
        setError("Micro refusé : autorise le micro dans le navigateur (icône à gauche de l'adresse).");
        return;
      }
    }
    if (RecognitionCtor) startDictation();
    setOn(true);
  }

  // Dictation can fail on its own (no network, browser without the service): the recording goes on,
  // and the student can still listen to it and type. Chrome ends dictation after a silence: restart it.
  function startDictation() {
    const r = new RecognitionCtor!();
    r.lang = lang;
    r.continuous = true;
    r.interimResults = true;
    r.onresult = (e: any) => {
      let live = "";
      for (let i = e.resultIndex; i < e.results.length; i++) {
        const res = e.results[i];
        if (res.isFinal) onText(res[0].transcript.trim());
        else live += res[0].transcript;
      }
      setInterim(live);
    };
    r.onerror = (e: any) => {
      if (e.error === "no-speech" || e.error === "aborted") return;
      fatal.current = true;
      setError(DICTATION_ERRORS[e.error] ?? `La dictée ne marche pas ici (${e.error}). L'enregistrement continue : réécoute-toi, puis écris ta réponse.`);
    };
    r.onend = () => {
      if (rec.current !== r) return;
      if (fatal.current || !recordingRef.current) { rec.current = null; setDictating(false); if (!recorder.current) stop(); return; }
      try { r.start(); } catch { rec.current = null; setDictating(false); }
    };
    try { r.start(); rec.current = r; setDictating(true); } catch { setDictating(false); }
  }

  function stop() {
    recordingRef.current = false;
    setDictating(false);
    const r = rec.current;
    rec.current = null;
    try { r?.stop(); } catch { /* ignore */ }
    try { if (recorder.current?.state === "recording") recorder.current.stop(); } catch { /* ignore */ }
    recorder.current = null;
    stream.current?.getTracks().forEach(t => t.stop());
    stream.current = null;
    setInterim("");
    setOn(false);
  }

  if (!dictationSupported && !recordingSupported) {
    return <p className="muted small-note">Ce navigateur ne peut pas utiliser le micro : écris ta réponse, et dis-la à voix haute.</p>;
  }
  return (
    <div className="mic">
      <button type="button" className={`btn ${on ? "rec" : "ghost"}`} disabled={disabled && !on}
        onClick={() => (on ? stop() : start())} aria-pressed={on}>
        {on ? "⏹ Arrêter" : "🎤 Parler"}
      </button>
      {on && <span className="mic-live">{interim || (dictating ? "J'écoute…" : "🔴 Enregistrement… (appuie sur Arrêter quand tu as fini)")}</span>}
      {!on && audio && <audio controls src={audio} aria-label="Réécouter ma réponse" />}
      {!dictationSupported && !on && (
        <span className="muted small-note">Dictée non disponible ici (essaie Chrome, Edge ou Safari) : enregistre-toi, puis écris ce que tu as dit.</span>
      )}
      {error && <span className="muted small-note">{error}</span>}
    </div>
  );
}
