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

  useEffect(() => () => stop(), []);  // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => { if (disabled && on) stop(); }, [disabled]);  // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => () => { if (audio) URL.revokeObjectURL(audio); }, [audio]);

  async function start() {
    setError(null);
    setInterim("");
    if (recordingSupported) {
      try {
        stream.current = await navigator.mediaDevices.getUserMedia({ audio: true });
        chunks.current = [];
        const r = new MediaRecorder(stream.current);
        r.ondataavailable = e => { if (e.data.size) chunks.current.push(e.data); };
        r.onstop = () => {
          const blob = new Blob(chunks.current, { type: r.mimeType || "audio/webm" });
          setAudio(old => { if (old) URL.revokeObjectURL(old); return URL.createObjectURL(blob); });
        };
        r.start();
        recorder.current = r;
      } catch {
        setError("Micro refusé : autorise le micro dans le navigateur (icône à gauche de l'adresse).");
        return;
      }
    }
    if (RecognitionCtor) {
      const r = new RecognitionCtor();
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
        if (e.error === "not-allowed") setError("Micro refusé : autorise le micro dans le navigateur.");
        else if (e.error !== "no-speech" && e.error !== "aborted") setError("La dictée s'est arrêtée : réessaie, ou écris ta réponse.");
      };
      r.onend = () => { if (rec.current === r) stop(); };
      try { r.start(); } catch { /* already started */ }
      rec.current = r;
    }
    setOn(true);
  }

  function stop() {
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
      {on && <span className="mic-live">{interim || (dictationSupported ? "J'écoute…" : "Enregistrement…")}</span>}
      {!on && audio && <audio controls src={audio} aria-label="Réécouter ma réponse" />}
      {!dictationSupported && !on && (
        <span className="muted small-note">Dictée non disponible ici (essaie Chrome, Edge ou Safari) : enregistre-toi, puis écris ce que tu as dit.</span>
      )}
      {error && <span className="muted small-note">{error}</span>}
    </div>
  );
}
