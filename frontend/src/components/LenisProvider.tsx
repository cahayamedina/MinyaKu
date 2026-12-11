"use client";

import React, { useEffect } from "react";
import Lenis from "lenis";

export function LenisProvider({
  children,
  wrapperSelector,
}: {
  children: React.ReactNode;
  wrapperSelector?: string;
}) {
  useEffect(() => {
    const wrapperEl = wrapperSelector
      ? (document.querySelector(wrapperSelector) as HTMLElement | null)
      : null;

    const lenis = new Lenis({
      ...(wrapperEl
        ? {
            wrapper: wrapperEl,
            content: (wrapperEl.firstElementChild as HTMLElement) || wrapperEl,
          }
        : {}),
      duration: 1.05,
      easing: (t: number) => Math.min(1, 1.001 - Math.pow(2, -10 * t)),
      smoothWheel: true,
    });

    let rafId = 0;
    function raf(time: number) {
      lenis.raf(time);
      rafId = requestAnimationFrame(raf);
    }
    rafId = requestAnimationFrame(raf);

    return () => {
      cancelAnimationFrame(rafId);
      lenis.destroy();
    };
  }, [wrapperSelector]);

  return <>{children}</>;
}
