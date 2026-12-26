import React, { createContext, useCallback, useContext, useEffect, useState } from 'react';
import { apiFetch, setCsrfToken } from '../services/api';
import { LanguageCode, translations } from '../i18n/translations';

export interface UserProfile {
  id: string;
  email: string;
  full_name: string;
  role: string;
  preferred_language: LanguageCode;
  preferred_theme: 'dark' | 'light';
  is_active: boolean;
  is_email_verified: boolean;
  created_at: string;
}

type TextSize = 'normal' | 'large' | 'xlarge';
type ContrastMode = 'normal' | 'high';

interface AppContextValue {
  user: UserProfile | null;
  authLoading: boolean;
  refreshAuth: () => Promise<void>;
  login: (email: string, password: string) => Promise<void>;
  register: (fullName: string, email: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
  theme: 'dark' | 'light';
  toggleTheme: () => void;
  language: LanguageCode;
  setLanguage: (lang: LanguageCode) => void;
  t: (key: string) => string;
  textSize: TextSize;
  setTextSize: (size: TextSize) => void;
  contrastMode: ContrastMode;
  setContrastMode: (mode: ContrastMode) => void;
}

const AppContext = createContext<AppContextValue | undefined>(undefined);

function detectInitialLanguage(): LanguageCode {
  const stored = localStorage.getItem('drishtara_lang');
  if (stored === 'en' || stored === 'kn' || stored === 'hi') return stored;
  const nav = (navigator.language || 'en').toLowerCase();
  if (nav.startsWith('kn')) return 'kn';
  if (nav.startsWith('hi')) return 'hi';
  return 'en';
}

export function AppProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<UserProfile | null>(null);
  const [authLoading, setAuthLoading] = useState(true);
  const [theme, setTheme] = useState<'dark' | 'light'>(() => {
    const saved = localStorage.getItem('drishtara_theme');
    return saved === 'light' ? 'light' : 'dark';
  });
  const [language, setLanguageState] = useState<LanguageCode>(detectInitialLanguage);
  const [textSize, setTextSizeState] = useState<TextSize>(() => {
    const saved = localStorage.getItem('drishtara_text_size');
    return saved === 'large' || saved === 'xlarge' ? saved : 'normal';
  });
  const [contrastMode, setContrastModeState] = useState<ContrastMode>(() => {
    return localStorage.getItem('drishtara_contrast') === 'high' ? 'high' : 'normal';
  });

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme);
    localStorage.setItem('drishtara_theme', theme);
  }, [theme]);

  useEffect(() => {
    document.documentElement.lang = language;
    localStorage.setItem('drishtara_lang', language);
  }, [language]);

  useEffect(() => {
    document.documentElement.setAttribute('data-text-size', textSize);
    localStorage.setItem('drishtara_text_size', textSize);
  }, [textSize]);

  useEffect(() => {
    document.documentElement.setAttribute('data-contrast', contrastMode);
    localStorage.setItem('drishtara_contrast', contrastMode);
  }, [contrastMode]);

  const refreshAuth = useCallback(async () => {
    try {
      const data = await apiFetch<{
        authenticated: boolean;
        user: UserProfile | null;
        csrf_token: string | null;
      }>('/auth/session');
      if (data.authenticated && data.user && data.csrf_token) {
        setUser(data.user);
        setCsrfToken(data.csrf_token);
      } else {
        setUser(null);
        setCsrfToken('');
      }
    } catch {
      setUser(null);
      setCsrfToken('');
    } finally {
      setAuthLoading(false);
    }
  }, []);

  useEffect(() => {
    refreshAuth();
  }, [refreshAuth]);

  const login = async (email: string, password: string) => {
    const data = await apiFetch<{ user: UserProfile; csrf_token: string }>('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    });
    setUser(data.user);
    setCsrfToken(data.csrf_token);
  };

  const register = async (fullName: string, email: string, password: string) => {
    const data = await apiFetch<{ user: UserProfile; csrf_token: string }>('/auth/register', {
      method: 'POST',
      body: JSON.stringify({
        full_name: fullName,
        email,
        password,
        preferred_language: language,
      }),
    });
    setUser(data.user);
    setCsrfToken(data.csrf_token);
  };

  const logout = async () => {
    try {
      await apiFetch('/auth/logout', { method: 'POST' });
    } finally {
      setUser(null);
      setCsrfToken('');
    }
  };

  const toggleTheme = () => {
    setTheme((prev) => {
      const next = prev === 'dark' ? 'light' : 'dark';
      if (user) {
        apiFetch('/auth/me/preferences', {
          method: 'PATCH',
          body: JSON.stringify({ preferred_theme: next }),
        }).catch(() => undefined);
      }
      return next;
    });
  };

  const setLanguage = (lang: LanguageCode) => {
    setLanguageState(lang);
    if (user) {
      apiFetch('/auth/me/preferences', {
        method: 'PATCH',
        body: JSON.stringify({ preferred_language: lang }),
      }).catch(() => undefined);
    }
  };

  const t = useCallback(
    (key: string) => translations[language]?.[key] || translations.en[key] || key,
    [language],
  );

  return (
    <AppContext.Provider
      value={{
        user,
        authLoading,
        refreshAuth,
        login,
        register,
        logout,
        theme,
        toggleTheme,
        language,
        setLanguage,
        t,
        textSize,
        setTextSize: setTextSizeState,
        contrastMode,
        setContrastMode: setContrastModeState,
      }}
    >
      {children}
    </AppContext.Provider>
  );
}

export function useApp() {
  const ctx = useContext(AppContext);
  if (!ctx) throw new Error('useApp must be used inside AppProvider');
  return ctx;
}
