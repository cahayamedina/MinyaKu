"use client";

import React, { useEffect, useRef } from "react";
import gsap from "gsap";
import { motion } from "motion/react";
import { LottiePulse } from "@/components/LottiePulse";

interface CrmHeaderProps {
  badge: string;
  title: string;
  subtitle: string;
  actions?: React.ReactNode;
}

export function CrmHeroHeader({
  badge,
  title,
  subtitle,
  actions,
}: CrmHeaderProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 14 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.45, ease: "easeOut" }}
      className="relative overflow-hidden rounded-3xl bg-gradient-to-br from-forest via-forest to-[#183725] text-white p-5 sm:p-6 shadow-[0_14px_38px_rgba(34,74,51,0.22)] border border-white/15"
    >
      <div className="pointer-events-none absolute -right-12 -top-12 w-48 h-48 rounded-full bg-white/10 blur-2xl" />
      <div className="pointer-events-none absolute -left-10 -bottom-14 w-40 h-40 rounded-full bg-sage/20 blur-2xl" />

      <div className="relative z-10 flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div>
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-white/15 backdrop-blur-md border border-white/20 text-sage text-xs font-bold uppercase tracking-wider">
            <LottiePulse className="w-4 h-4" />
            <span>{badge}</span>
          </div>
          <h1 className="text-xl sm:text-2xl font-bold mt-2.5 tracking-tight">
            {title}
          </h1>
          <p className="text-xs sm:text-sm text-cream/90 mt-1 max-w-3xl leading-relaxed">
            {subtitle}
          </p>
        </div>
        {actions && <div className="flex flex-wrap gap-2 shrink-0">{actions}</div>}
      </div>
    </motion.div>
  );
}

export function CrmKpiGrid({ children }: { children: React.ReactNode }) {
  const gridRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    if (!gridRef.current) return;
    const ctx = gsap.context(() => {
      gsap.from(".crm-kpi-item", {
        y: 16,
        opacity: 0,
        duration: 0.45,
        stagger: 0.08,
        ease: "power2.out",
        clearProps: "transform,opacity",
      });
    }, gridRef);

    return () => ctx.revert();
  }, []);

  return (
    <div
      ref={gridRef}
      className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-3.5"
    >
      {children}
    </div>
  );
}

interface CrmKpiCardProps {
  label: string;
  value: string;
  sublabel?: string;
  icon: React.ReactNode;
  accent?: "forest" | "amber" | "emerald" | "slate";
}

export function CrmKpiCard({
  label,
  value,
  sublabel,
  icon,
  accent = "forest",
}: CrmKpiCardProps) {
  const accentMap = {
    forest: "bg-forest/10 text-forest border-forest/15",
    amber: "bg-amber-500/10 text-amber-700 border-amber-500/20",
    emerald: "bg-emerald-500/10 text-emerald-700 border-emerald-500/20",
    slate: "bg-slate-500/10 text-slate-700 border-slate-500/20",
  };

  return (
    <motion.div
      whileHover={{ y: -3, transition: { duration: 0.2 } }}
      className="crm-kpi-item rounded-2xl bg-white/70 backdrop-blur-xl border border-white/80 shadow-[0_8px_24px_rgba(34,74,51,0.06)] p-4 flex items-start justify-between gap-3"
    >
      <div className="min-w-0">
        <p className="text-[11px] font-bold uppercase tracking-wider text-ink-muted truncate">
          {label}
        </p>
        <p className="text-xl sm:text-2xl font-bold text-ink mt-1 truncate">
          {value}
        </p>
        {sublabel && (
          <p className="text-[11px] text-ink-muted mt-1 truncate">{sublabel}</p>
        )}
      </div>
      <div
        className={`w-10 h-10 rounded-xl border flex items-center justify-center shrink-0 ${accentMap[accent]}`}
      >
        {icon}
      </div>
    </motion.div>
  );
}

interface PipelineStage {
  label: string;
  count: number;
  total: number;
  colorClass?: string;
}

export function CrmPipelineCard({
  title,
  stages,
}: {
  title: string;
  stages: PipelineStage[];
}) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, delay: 0.1 }}
      className="rounded-2xl bg-white/70 backdrop-blur-xl border border-white/80 shadow-[0_8px_24px_rgba(34,74,51,0.06)] p-4 sm:p-5"
    >
      <div className="flex items-center justify-between mb-3.5">
        <h3 className="text-sm font-bold text-forest">{title}</h3>
        <span className="text-[11px] font-semibold px-2.5 py-0.5 rounded-full bg-forest/10 text-forest">
          CRM Pipeline
        </span>
      </div>
      <div className="space-y-3">
        {stages.map((stage) => {
          const pct =
            stage.total > 0
              ? Math.min(100, Math.round((stage.count / stage.total) * 100))
              : 0;
          return (
            <div key={stage.label} className="space-y-1">
              <div className="flex items-center justify-between text-xs">
                <span className="font-medium text-ink">{stage.label}</span>
                <span className="font-bold text-forest">
                  {stage.count} ({pct}%)
                </span>
              </div>
              <div className="h-2 rounded-full bg-sage/35 overflow-hidden">
                <motion.div
                  initial={{ width: 0 }}
                  animate={{ width: `${pct}%` }}
                  transition={{ duration: 0.7, ease: "easeOut" }}
                  className={`h-full rounded-full ${
                    stage.colorClass || "bg-forest"
                  }`}
                />
              </div>
            </div>
          );
        })}
      </div>
    </motion.div>
  );
}
