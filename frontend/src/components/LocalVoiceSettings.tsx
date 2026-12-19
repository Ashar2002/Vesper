import { useEffect, useRef, useState } from 'react';

const endpoint = '/v1/ultron/local-voices';
type Voice = { id: string; label: string; installed: boolean };

export async function offlineSpeech(text: string, rate: number, signal?: AbortSignal, voiceId?: string) {
  const response = await fetch(`${endpoint}/speech`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text, rate, voice_id: voiceId }),
    signal,
  });
  if (!response.ok) throw new Error('Offline voice unavailable.');
  return response.blob();
}

export function LocalVoiceSettings({ name, rate }: { name: string; rate: number }) {
  const [voices, setVoices] = useState<Voice[]>([]);
  const [selected, setSelected] = useState('');
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState('');
  const [sample, setSample] = useState<string>();
  const previewRequest = useRef<AbortController | null>(null);

  useEffect(() => {
    const abort = new AbortController();
    fetch(endpoint, { signal: abort.signal })
      .then((response) => {
        if (!response.ok) throw new Error();
        return response.json() as Promise<{ selected: string; voices: Voice[] }>;
      })
      .then((data) => {
        if (abort.signal.aborted) return;
        setVoices(data.voices);
        setSelected(data.selected);
      })
      .catch(() => { if (!abort.signal.aborted) setNotice('Could not load the installed voices.'); });
    return () => {
      abort.abort();
      previewRequest.current?.abort();
    };
  }, []);

  useEffect(() => () => { if (sample) URL.revokeObjectURL(sample); }, [sample]);

  async function choose(voiceId: string) {
    setBusy(true);
    setNotice('');
    previewRequest.current?.abort();
    setSample(undefined);
    try {
      const response = await fetch(endpoint, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ voice_id: voiceId }),
      });
      if (!response.ok) throw new Error();
      setSelected(voiceId);
      setNotice('Voice saved for this window and the desktop assistant.');
    } catch {
      setNotice('Could not save that voice.');
    } finally {
      setBusy(false);
    }
  }

  async function preview() {
    previewRequest.current?.abort();
    const request = new AbortController();
    previewRequest.current = request;
    setSample(undefined);
    setNotice('Preparing preview…');
    try {
      const clip = await offlineSpeech(
        `Hello, I’m ${name}. Take your time. Tell me what you’d like to work on.`,
        rate, request.signal, selected
      );
      if (request.signal.aborted) return;
      setSample(URL.createObjectURL(clip));
      setNotice('');
    } catch {
      if (!request.signal.aborted) setNotice('Could not play this voice.');
    }
  }

  return (
    <fieldset className="jv-offline-voice">
      <legend>Offline voice</legend>
      <label>
        Voice
        <select value={selected} disabled={busy || !voices.some((voice) => voice.installed)} onChange={(event) => void choose(event.target.value)}>
          {voices.map((voice) => (
            <option key={voice.id} value={voice.id} disabled={!voice.installed}>
              {voice.label}{voice.installed ? '' : ' (not installed)'}
            </option>
          ))}
        </select>
      </label>
      <button type="button" className="jv-reset" disabled={!selected || busy} onClick={() => void preview()}>
        Preview voice
      </button>
      {sample && <audio controls autoPlay src={sample} aria-label="Offline voice preview" />}
      {notice && <div role="status">{notice}</div>}
    </fieldset>
  );
}
