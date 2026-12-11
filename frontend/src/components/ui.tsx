"use client";

import React, { useEffect, useState } from "react";
import { useApp } from "@/context/AppContext";
import {
  ALLOWED_PROOF_TYPES,
  MAX_PROOF_BYTES,
  fetchProofSignedUrl,
  parseDepositProofRef,
} from "@/lib/depositApi";
import { DepositStatus } from "@/lib/types";
import {
  AlertCircle,
  CheckCircle2,
  Clock,
  FileImage,
  Info,
  ShieldAlert,
} from "lucide-react";

export function StatusBadge({ status }: { status: DepositStatus }) {
  if (status === "Terverifikasi") {
    return (
      <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold bg-sage text-forest border border-forest/20">
        <CheckCircle2 className="w-3.5 h-3.5 text-forest" />
        Terverifikasi
      </span>
    );
  }
  if (status === "Perlu diperiksa") {
    return (
      <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold bg-amber-100 text-amber-900 border border-amber-300">
        <AlertCircle className="w-3.5 h-3.5 text-amber-700" />
        Perlu diperiksa
      </span>
    );
  }
  return (
    <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold bg-blue-50 text-blue-900 border border-blue-200">
      <Clock className="w-3.5 h-3.5 text-blue-700" />
      Menunggu konfirmasi
    </span>
  );
}

export function Card({
  children,
  className = "",
}: {
  children: React.ReactNode;
  className?: string;
}) {
  return (
    <div
      className={`bg-white rounded-card border border-line shadow-soft p-4 sm:p-5 ${className}`}
    >
      {children}
    </div>
  );
}

export function StatCard({
  label,
  value,
  subtext,
  icon,
  highlight = false,
}: {
  label: string;
  value: string;
  subtext?: string;
  icon?: React.ReactNode;
  highlight?: boolean;
}) {
  return (
    <div
      className={`rounded-card border p-4 sm:p-5 shadow-soft transition-all ${
        highlight
          ? "bg-forest text-white border-forest"
          : "bg-white text-ink border-line"
      }`}
    >
      <div className="flex items-start justify-between gap-3">
        <div>
          <p
            className={`text-xs sm:text-sm font-medium ${
              highlight ? "text-sage" : "text-ink-muted"
            }`}
          >
            {label}
          </p>
          <p className="text-xl sm:text-2xl font-bold mt-1 tracking-tight">
            {value}
          </p>
          {subtext && (
            <p
              className={`text-xs mt-1.5 ${
                highlight ? "text-cream/90" : "text-ink-muted"
              }`}
            >
              {subtext}
            </p>
          )}
        </div>
        {icon && (
          <div
            className={`p-2.5 rounded-xl shrink-0 ${
              highlight ? "bg-white/15 text-white" : "bg-sage/60 text-forest"
            }`}
          >
            {icon}
          </div>
        )}
      </div>
    </div>
  );
}

export function EmptyState({
  title,
  description,
  action,
}: {
  title: string;
  description: string;
  action?: React.ReactNode;
}) {
  return (
    <div className="bg-white rounded-card border border-dashed border-line p-6 sm:p-10 text-center">
      <div className="w-11 h-11 rounded-full bg-sage/60 text-forest flex items-center justify-center mx-auto mb-3">
        <Info className="w-5 h-5" />
      </div>
      <h3 className="text-base font-semibold text-ink">{title}</h3>
      <p className="text-xs sm:text-sm text-ink-muted max-w-md mx-auto mt-1">
        {description}
      </p>
      {action && <div className="mt-4">{action}</div>}
    </div>
  );
}

export function ProofUploadField({
  label = "Foto Bukti (Wajib)",
  value,
  onChange,
  onFileSelect,
  onFileDataUrlChange,
  helperText = "Unggah foto bukti minyak jelantah (JPG, PNG, atau WEBP, maks. 2 MB)",
}: {
  label?: string;
  value: string;
  onChange: (fileName: string) => void;
  onFileSelect?: (file: File | null) => void;
  onFileDataUrlChange?: (dataUrl: string) => void;
  helperText?: string;
}) {
  const [fileError, setFileError] = useState<string | null>(null);

  return (
    <div>
      <label className="block text-xs sm:text-sm font-semibold text-ink mb-1.5">
        {label} <span className="text-red-600">*</span>
      </label>
      <div className="border-2 border-dashed border-line rounded-xl p-3.5 bg-cream/40 hover:bg-cream/80 transition">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2.5">
          <div className="flex items-center gap-2.5 min-w-0">
            <div className="p-2 rounded-lg bg-sage text-forest shrink-0">
              <FileImage className="w-4 h-4" />
            </div>
            <div className="min-w-0">
              <p className="text-xs sm:text-sm font-medium text-ink truncate">
                {value ? value : "Belum ada berkas foto bukti dipilih"}
              </p>
              <p className="text-[11px] text-ink-muted">{helperText}</p>
            </div>
          </div>
          <div className="flex items-center gap-2 shrink-0">
            <label className="cursor-pointer inline-flex items-center justify-center px-3 py-1.5 rounded-lg text-xs font-semibold bg-forest text-white hover:bg-forest-dark transition">
              Pilih Foto
              <input
                type="file"
                accept="image/jpeg,image/png,image/webp"
                className="hidden"
                onChange={(e) => {
                  const file = e.target.files?.[0];
                  setFileError(null);
                  if (!file) return;
                  if (!ALLOWED_PROOF_TYPES.includes(file.type)) {
                    setFileError("Format foto harus JPG, PNG, atau WEBP.");
                    onChange("");
                    onFileSelect?.(null);
                    return;
                  }
                  if (file.size > MAX_PROOF_BYTES) {
                    setFileError("Ukuran foto maksimal 2 MB.");
                    onChange("");
                    onFileSelect?.(null);
                    return;
                  }
                  onChange(file.name);
                  onFileSelect?.(file);
                  if (onFileDataUrlChange) {
                    const reader = new FileReader();
                    reader.onload = () => {
                      if (typeof reader.result === "string") {
                        onFileDataUrlChange(reader.result);
                      }
                    };
                    reader.readAsDataURL(file);
                  }
                }}
              />
            </label>
          </div>
        </div>
        {fileError && (
          <p className="mt-2 text-xs font-semibold text-red-700">{fileError}</p>
        )}
      </div>
    </div>
  );
}

export function ProofBadgeButton({
  fileName,
  proofUrl,
  uploadedByLabel = "Diunggah Warga",
}: {
  fileName: string;
  proofUrl?: string;
  uploadedByLabel?: string;
}) {
  const { jwtToken } = useApp();
  const [open, setOpen] = useState(false);
  const [resolvedUrl, setResolvedUrl] = useState<string | null>(null);
  const [loadingUrl, setLoadingUrl] = useState(false);
  const [loadError, setLoadError] = useState<string | null>(null);

  const depositRefId = parseDepositProofRef(proofUrl);

  useEffect(() => {
    if (!open) return;
    if (!depositRefId) {
      setResolvedUrl(proofUrl || null);
      setLoadError(null);
      return;
    }
    if (!jwtToken) {
      setLoadError("Sesi login diperlukan untuk melihat foto bukti.");
      return;
    }
    let cancelled = false;
    setLoadingUrl(true);
    setLoadError(null);
    fetchProofSignedUrl(jwtToken, depositRefId)
      .then((signed) => {
        if (!cancelled) setResolvedUrl(signed);
      })
      .catch((err) => {
        if (!cancelled) {
          setLoadError(
            err instanceof Error ? err.message : "Gagal memuat foto bukti."
          );
        }
      })
      .finally(() => {
        if (!cancelled) setLoadingUrl(false);
      });
    return () => {
      cancelled = true;
    };
  }, [open, depositRefId, proofUrl, jwtToken]);

  return (
    <>
      <button
        type="button"
        onClick={() => setOpen(true)}
        className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-sage/50 hover:bg-sage text-forest text-xs font-semibold border border-forest/20 transition max-w-full"
        title="Klik untuk memeriksa foto bukti yang diunggah warga (FR-03 & FR-04)"
      >
        <FileImage className="w-3.5 h-3.5 shrink-0" />
        <span className="truncate max-w-[170px]">{fileName}</span>
      </button>

      {open && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4">
          <div className="bg-white rounded-card border border-line shadow-xl max-w-md w-full p-5 space-y-4">
            <div className="flex items-start justify-between gap-3 border-b border-line pb-3">
              <div>
                <span className="text-[11px] font-bold uppercase tracking-wider text-forest">
                  Pemeriksaan Foto Bukti Setoran ({uploadedByLabel})
                </span>
                <h3 className="text-sm sm:text-base font-bold text-ink mt-0.5 break-all">
                  {fileName}
                </h3>
              </div>
              <button
                type="button"
                onClick={() => setOpen(false)}
                className="px-2.5 py-1 rounded-lg border border-line text-xs font-bold text-ink hover:bg-cream"
              >
                Tutup
              </button>
            </div>

            {loadingUrl ? (
              <div className="rounded-xl border border-line bg-cream/40 p-8 text-center text-xs text-ink-muted">
                Memuat foto bukti aman dari server...
              </div>
            ) : loadError ? (
              <div className="rounded-xl border border-red-300 bg-red-50 p-4 text-xs text-red-900">
                {loadError}
              </div>
            ) : resolvedUrl ? (
              <div className="rounded-xl overflow-hidden border border-line bg-cream/40 flex items-center justify-center max-h-72">
                {/* eslint-disable-next-line @next/next/no-img-element */}
                <img
                  src={resolvedUrl}
                  alt={fileName}
                  className="max-h-72 w-auto object-contain"
                />
              </div>
            ) : (
              <div className="rounded-xl border-2 border-dashed border-forest/30 bg-sage/30 p-6 text-center space-y-2">
                <div className="w-12 h-12 rounded-2xl bg-forest text-white flex items-center justify-center mx-auto">
                  <FileImage className="w-6 h-6" />
                </div>
                <p className="text-xs sm:text-sm font-bold text-forest">
                  Pratinjau Foto Bukti Setoran Warga
                </p>
                <p className="text-xs text-ink-muted">
                  Berkas: <strong>{fileName}</strong>
                </p>
              </div>
            )}

            <div className="flex justify-end">
              <button
                type="button"
                onClick={() => setOpen(false)}
                className="px-4 py-2 rounded-xl bg-forest text-white text-xs font-semibold"
              >
                Selesai Memeriksa Foto
              </button>
            </div>
          </div>
        </div>
      )}
    </>
  );
}

export function RoleDeniedBanner({
  allowedRoleText,
  switchHref,
}: {
  allowedRoleText: string;
  switchHref?: string;
}) {
  return (
    <div className="bg-amber-50 border border-amber-300 rounded-card p-5 text-amber-950">
      <div className="flex items-start gap-3">
        <ShieldAlert className="w-6 h-6 text-amber-700 shrink-0 mt-0.5" />
        <div>
          <h3 className="font-bold text-sm sm:text-base">
            Otorisasi Ditolak oleh Sistem (FR-01 & Aturan Bisnis #15)
          </h3>
          <p className="text-xs sm:text-sm mt-1">
            Halaman dan operasi ini hanya diizinkan untuk peran{" "}
            <strong>{allowedRoleText}</strong>. Hak akses dibatasi berdasarkan
            peran dan penugasan RT.
          </p>
          {switchHref && (
            <a
              href={switchHref}
              className="inline-block mt-3 px-3.5 py-1.5 rounded-lg bg-forest text-white text-xs font-semibold"
            >
              Kembali ke Beranda Peran Anda
            </a>
          )}
        </div>
      </div>
    </div>
  );
}

export function formatRp(amount: number): string {
  return `Rp ${amount.toLocaleString("id-ID")}`;
}

export function formatLiters(liters: number): string {
  return `${Number(liters).toLocaleString("id-ID", {
    minimumFractionDigits: 1,
    maximumFractionDigits: 2,
  })} L`;
}

