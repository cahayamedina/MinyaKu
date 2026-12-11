"use client";

import React from "react";
import { Lottie } from "lottie-react";

// Lightweight inline Lottie JSON (pulsing eco-drop / radar ring)
const pulseAnimationData = {
  v: "5.7.4",
  fr: 30,
  ip: 0,
  op: 60,
  w: 64,
  h: 64,
  nm: "EcoPulse",
  ddd: 0,
  assets: [],
  layers: [
    {
      ddd: 0,
      ind: 1,
      ty: 4,
      nm: "OuterRing",
      sr: 1,
      ks: {
        o: {
          a: 1,
          k: [
            { t: 0, s: [80], e: [0] },
            { t: 55, s: [0] },
          ],
        },
        r: { a: 0, k: 0 },
        p: { a: 0, k: [32, 32, 0] },
        a: { a: 0, k: [0, 0, 0] },
        s: {
          a: 1,
          k: [
            { t: 0, s: [40, 40, 100], e: [100, 100, 100] },
            { t: 55, s: [100, 100, 100] },
          ],
        },
      },
      shapes: [
        {
          ty: "el",
          p: { a: 0, k: [0, 0] },
          s: { a: 0, k: [48, 48] },
          nm: "Ellipse",
        },
        {
          ty: "st",
          c: { a: 0, k: [0.133, 0.29, 0.2, 1] },
          o: { a: 0, k: 100 },
          w: { a: 0, k: 3 },
          nm: "Stroke",
        },
      ],
      ip: 0,
      op: 60,
      st: 0,
    },
    {
      ddd: 0,
      ind: 2,
      ty: 4,
      nm: "CoreDot",
      sr: 1,
      ks: {
        o: { a: 0, k: 100 },
        r: { a: 0, k: 0 },
        p: { a: 0, k: [32, 32, 0] },
        a: { a: 0, k: [0, 0, 0] },
        s: {
          a: 1,
          k: [
            { t: 0, s: [90, 90, 100], e: [110, 110, 100] },
            { t: 30, s: [110, 110, 100], e: [90, 90, 100] },
            { t: 60, s: [90, 90, 100] },
          ],
        },
      },
      shapes: [
        {
          ty: "el",
          p: { a: 0, k: [0, 0] },
          s: { a: 0, k: [20, 20] },
          nm: "Core",
        },
        {
          ty: "fl",
          c: { a: 0, k: [0.133, 0.29, 0.2, 1] },
          o: { a: 0, k: 100 },
          nm: "Fill",
        },
      ],
      ip: 0,
      op: 60,
      st: 0,
    },
  ],
};

export function LottiePulse({ className = "w-7 h-7" }: { className?: string }) {
  return (
    <div className={`inline-flex items-center justify-center ${className}`}>
      <Lottie src={pulseAnimationData} loop autoplay />
    </div>
  );
}
