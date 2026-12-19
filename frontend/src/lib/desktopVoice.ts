import type { HistoryEntry } from './phone';

export function desktopPhase(state: string): 'idle' | 'listening' | 'thinking' | 'speaking' {
  if (state === 'hearing' || state === 'follow') return 'listening';
  if (state === 'thinking' || state === 'speaking') return state;
  return 'idle';
}

export function newDesktopEntries(entries: HistoryEntry[], seen: Set<string>, includeHistory: boolean) {
  const added = [];
  for (const entry of entries) {
    if (seen.has(entry.id)) continue;
    seen.add(entry.id);
    if (includeHistory || entry.from === 'desktop') added.push(entry);
  }
  return added;
}
