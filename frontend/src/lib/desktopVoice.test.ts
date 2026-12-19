import { describe, expect, it } from 'vitest';
import { desktopPhase, newDesktopEntries } from './desktopVoice';
import type { HistoryEntry } from './phone';

const line = (id: string, from: string): HistoryEntry => ({
  id, ts: 1, from, role: 'user', text: id,
});

describe('desktop voice sync', () => {
  it('reflects desktop activity without treating an armed wake listener as an open window mic', () => {
    expect(desktopPhase('idle')).toBe('idle');
    expect(desktopPhase('hearing')).toBe('listening');
    expect(desktopPhase('thinking')).toBe('thinking');
    expect(desktopPhase('speaking')).toBe('speaking');
    expect(desktopPhase('paused')).toBe('idle');
  });

  it('loads saved history once and appends only new desktop lines afterwards', () => {
    const seen = new Set<string>();
    const first = [line('old-hud', 'pc'), line('old-desktop', 'desktop')];
    expect(newDesktopEntries(first, seen, true)).toEqual(first);
    const user = line('new-desktop-user', 'desktop');
    const reply = { ...line('new-desktop-reply', 'desktop'), role: 'ultron' as const };
    expect(newDesktopEntries([...first, line('already-shown-hud', 'pc'), user], seen, false)).toEqual([user]);
    expect(newDesktopEntries([...first, user, reply], seen, false)).toEqual([reply]);
    expect(newDesktopEntries([...first, user, reply], seen, false)).toEqual([]);
  });
});
