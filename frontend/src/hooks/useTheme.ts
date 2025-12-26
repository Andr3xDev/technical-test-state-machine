import { useCallback, useEffect, useState } from 'react';

type Theme = 'light' | 'dark';

/**
 * Custom hook for managing application theme (light/dark mode)
 * 
 * Features:
 * - Persists theme preference to localStorage
 * - Detects system theme preference on initial load
 * - Synchronizes theme changes with document root element
 * 
 * @returns Object containing current theme and toggle function
 * 
 */
export function useTheme() {
  const [theme, setTheme] = useState<Theme>(() => {
    // Check for saved theme preference in localStorage
    const savedTheme = localStorage.getItem('theme') as Theme | null;
    if (savedTheme) {
      return savedTheme;
    }
    // Fallback to system preference
    if (window.matchMedia('(prefers-color-scheme: dark)').matches) {
      return 'dark';
    }
    return 'light';
  });

  useEffect(() => {
    const root = document.documentElement;
    
    // Remove both theme classes first
    root.classList.remove('light', 'dark');
    
    // Add current theme class
    root.classList.add(theme);
    
    // Persist to localStorage
    localStorage.setItem('theme', theme);
  }, [theme]);

  const toggleTheme = useCallback(() => {
    setTheme(prev => prev === 'light' ? 'dark' : 'light');
  }, []);

  return { theme, toggleTheme };
}
