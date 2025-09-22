import React, { useEffect, useRef, useState } from "react";

type Props = {
  onAudioRecorded: (audio: Blob) => void;
};

export default function RecordButton({ onAudioRecorded }: Props) {
  const [recording, setRecording] = useState(false);
  const [supported, setSupported] = useState(false);
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const chunksRef = useRef<BlobPart[]>([]);

  useEffect(() => {
    setSupported(!!navigator.mediaDevices && !!window.MediaRecorder);
  }, []);

  async function start() {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const mr = new MediaRecorder(stream);
      chunksRef.current = [];
      mr.ondataavailable = (e) => {
        if (e.data.size > 0) chunksRef.current.push(e.data);
      };
      mr.onstop = async () => {
        const blob = new Blob(chunksRef.current, { type: "audio/webm" });
        // Placeholder: local "transcription" stub since STT is not in scope.
        onAudioRecorded(blob);
        stream.getTracks().forEach((t) => t.stop());
      };
      mediaRecorderRef.current = mr;
      mr.start();
      setRecording(true);
    } catch {
      setSupported(false);
    }
  }

  function stop() {
    mediaRecorderRef.current?.stop();
    setRecording(false);
  }

  if (!supported) {
    return (
      <button className="button-secondary" disabled title="Microphone not supported">
        Mic unsupported
      </button>
    );
  }

  return recording ? (
    <button onClick={stop} aria-pressed="true" style={{ background: "var(--danger)" }}>
      Stop recording
    </button>
  ) : (
    <button onClick={start} aria-pressed="false">Record</button>
  );
}
