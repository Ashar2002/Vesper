import '../styles/vesper-theme.css';
import { createContext, useContext, useEffect, useState, type ReactNode } from 'react';

import product from '../../product.json';

export const productName = product.name;
export const localAppearance = import.meta.env.VITE_LOCAL_VOICE === '1';
export const defaultAppearance = { name: 'Ultron', color: '#ff2a1f' };
type Appearance = typeof defaultAppearance;
const path = '/v1/ultron/appearance';
const AppearanceContext = createContext<{
  appearance: Appearance;
  saveAppearance: (value: Appearance) => Promise<void>;
}>({
  appearance: defaultAppearance,
  saveAppearance: async () => { throw new Error('Appearance settings are unavailable.'); },
});

export function AppearanceProvider({ children }: { children: ReactNode }) {
  const [appearance, setAppearance] = useState(defaultAppearance);
  const [ready, setReady] = useState(!localAppearance);
  useEffect(() => {
    if (!localAppearance) return;
    const controller = new AbortController();
    fetch(path, { signal: AbortSignal.any([controller.signal, AbortSignal.timeout(2500)]) })
      .then((response) => response.ok ? response.json() : null)
      .then((value) => { if (value && !controller.signal.aborted) setAppearance(value); })
      .catch(() => {})
      .finally(() => { if (!controller.signal.aborted) setReady(true); });
    return () => controller.abort();
  }, []);

  useEffect(() => {
    document.title = productName;
  }, []);

  useEffect(() => {
    if (!localAppearance) return;
    const root = document.documentElement;
    root.classList.add('vesper-edition');
    root.style.setProperty('--vesper-accent', appearance.color);
    return () => {
      root.classList.remove('vesper-edition');
      root.style.removeProperty('--vesper-accent');
    };
  }, [appearance.color]);

  async function saveAppearance(value: Appearance) {
    const response = await fetch(path, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(value),
    });
    if (!response.ok) {
      const error = await response.json().catch(() => null);
      throw new Error(typeof error?.detail === 'string' ? error.detail : 'Appearance could not be saved.');
    }
    setAppearance(await response.json());
  }

  if (!ready) return null;

  return <AppearanceContext.Provider value={{ appearance, saveAppearance }}>{children}</AppearanceContext.Provider>;
}

export function useAppearance() {
  return useContext(AppearanceContext);
}
