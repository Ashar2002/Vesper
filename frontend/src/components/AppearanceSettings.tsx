import { useEffect, useState, type FormEvent } from 'react';
import { defaultAppearance, useAppearance } from '../lib/appearance';

export function AppearanceSettings() {
  const { appearance, saveAppearance } = useAppearance();
  const [draft, setDraft] = useState(appearance);
  const [busy, setBusy] = useState(false);
  const [feedback, setFeedback] = useState('');
  useEffect(() => setDraft(appearance), [appearance]);

  async function apply(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    setFeedback('');
    try {
      await saveAppearance(draft);
      setFeedback('Saved. The floating orb updates in a moment.');
    } catch (error) {
      setFeedback(error instanceof Error ? error.message : 'Appearance could not be saved.');
    } finally {
      setBusy(false);
    }
  }

  return (
    <form className="jv-appearance" onSubmit={apply}>
      <fieldset disabled={busy}>
        <legend>Appearance</legend>
        <label>
          Assistant name
          <input
            value={draft.name}
            onChange={(event) => setDraft({ ...draft, name: event.target.value })}
            maxLength={24}
            required
          />
        </label>
        <label>
          Accent color
          <input
            type="color"
            value={draft.color}
            onChange={(event) => setDraft({ ...draft, color: event.target.value })}
          />
        </label>
        <div className="jv-appearance-actions">
          <button type="submit">Save appearance</button>
          <button type="button" onClick={() => setDraft(defaultAppearance)}>Use defaults</button>
        </div>
        <small>The desktop wake phrase is “Hey {appearance.name}”.</small>
        {feedback && <div role="status">{feedback}</div>}
      </fieldset>
    </form>
  );
}
