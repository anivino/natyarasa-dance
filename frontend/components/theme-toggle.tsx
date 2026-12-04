"use client";

import { useSyncExternalStore } from "react";
import { Moon, Sun } from "lucide-react";

type Theme = "light" | "dark";

/** Inline script for <head>: applies a saved choice before first paint, so there is no flash. */
export const themeInitScript = `try{var t=localStorage.getItem("nsa-theme");if(t==="light"||t==="dark")document.documentElement.dataset.theme=t}catch(e){}`;

function currentTheme(): Theme {
  const saved = document.documentElement.dataset.theme;
  if (saved === "light" || saved === "dark") return saved;
  return window.matchMedia?.("(prefers-color-scheme: light)").matches ? "light" : "dark";
}

// The toggle announces changes so every mounted toggle re-reads the theme.
const CHANGE_EVENT = "nsa-theme-change";

function subscribe(onChange: () => void) {
  window.addEventListener(CHANGE_EVENT, onChange);
  return () => window.removeEventListener(CHANGE_EVENT, onChange);
}

/** Switches the public site between light and dark; with no choice saved it follows the device. */
export function ThemeToggle() {
  // null on the server, which cannot know the visitor's theme.
  const theme = useSyncExternalStore(subscribe, currentTheme, () => null);

  function toggle() {
    const next: Theme = currentTheme() === "dark" ? "light" : "dark";
    document.documentElement.dataset.theme = next;
    try {
      localStorage.setItem("nsa-theme", next);
    } catch {
      // Private browsing can refuse storage; the switch still works for this visit.
    }
    window.dispatchEvent(new Event(CHANGE_EVENT));
  }

  const label = theme === "light" ? "Switch to dark theme" : "Switch to light theme";
  return (
    <button aria-label={label} className="nsa-theme-toggle" onClick={toggle} title={label} type="button">
      {theme === "light" ? <Moon size={18} strokeWidth={1.5} /> : <Sun size={18} strokeWidth={1.5} />}
    </button>
  );
}
