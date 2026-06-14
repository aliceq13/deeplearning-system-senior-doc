"use client";
import { createContext, useContext, useEffect, useState, ReactNode } from "react";

type FontScale = "normal" | "large";
type Contrast = "normal" | "high";

interface A11yCtx {
  fontScale: FontScale;
  contrast: Contrast;
  toggleFontScale: () => void;
  toggleContrast: () => void;
}

const Ctx = createContext<A11yCtx | null>(null);

export function useA11y() {
  const v = useContext(Ctx);
  if (!v) throw new Error("useA11y must be used within Providers");
  return v;
}

export function Providers({ children }: { children: ReactNode }) {
  const [fontScale, setFontScale] = useState<FontScale>("normal");
  const [contrast, setContrast] = useState<Contrast>("normal");

  // <html>에 data 속성 반영 → globals.css가 스타일 적용
  useEffect(() => {
    document.documentElement.dataset.fontscale = fontScale;
  }, [fontScale]);
  useEffect(() => {
    document.documentElement.dataset.contrast = contrast;
  }, [contrast]);

  return (
    <Ctx.Provider
      value={{
        fontScale,
        contrast,
        toggleFontScale: () => setFontScale((s) => (s === "normal" ? "large" : "normal")),
        toggleContrast: () => setContrast((c) => (c === "normal" ? "high" : "normal")),
      }}
    >
      {children}
    </Ctx.Provider>
  );
}
