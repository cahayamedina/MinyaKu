"use client";

import React, { useEffect, useState } from "react";
import { useApp } from "@/context/AppContext";
import {
  Card,
  EmptyState,
  ProofBadgeButton,
  RoleDeniedBanner,
  StatusBadge,
  formatLiters,
} from "@/components/ui";
import { OilDeposit } from "@/lib/types";
import {
  AlertCircle,
  CheckCircle2,
  ClipboardCheck,
  Clock,
  Droplets,
  Eye,
  ShieldCheck,
  UserCheck,
} from "lucide-react";

const QUICK_VOLUMES = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 5.0];

export default function ConfirmDonationPage() {
  const { currentUser, deposits, confirmRtDeposit } = useApp();

  // Filter hanya pengajuan setoran pada RT yang menjadi tanggung jawab Admin RT ini
  const rtDeposits = deposits.filter((d) => d.rt === currentUser.rt);
  const pendingDeposits = rtDeposits.filter(
    (d) =>
      d.status === "Menunggu konfirmasi" || d.status === "Perlu diperiksa"
  );

  const [selectedDepositId, setSelectedDepositId] = useState<string>("");
  const [actualVolumeStr, setActualVolumeStr] = useState<string>("1.5");
  const [decisionStatus, setDecisionStatus] = useState<
    "Terverifikasi" | "Perlu diperiksa"
  >("Terverifikasi");
  const [adminNotes, setAdminNotes] = useState<string>("");
  const [reviewStep, setReviewStep] = useState<boolean>(false);
  const [isSubmitting, setIsSubmitting] = useState<boolean>(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [confirmedRecord, setConfirmedRecord] = useState<OilDeposit | null>(
    null
  );

  useEffect(() => {
    if (!selectedDepositId && pendingDeposits.length > 0) {
      const first = pendingDeposits[0];
      setSelectedDepositId(first.id);
      setActualVolumeStr(
        String(
          first.volumeLiters > 0
            ? first.volumeLiters
            : first.estimatedVolumeLiters || 1.5
        )
      );
      setAdminNotes(first.adminNotes || "");
    }
  }, [pendingDeposits, selectedDepositId]);

  if (currentUser.role !== "ADMIN_RT") {
    return (
      <RoleDeniedBanner
        allowedRoleText="Admin RT (Relawan Konfirmasi RT)"
        switchHref={currentUser.role === "WARGA" ? "/warga" : "/rw"}
      />
    );
  }

  const selectedDeposit = rtDeposits.find((d) => d.id === selectedDepositId);

  const handleSelectSubmission = (dep: OilDeposit) => {
    setSelectedDepositId(dep.id);
    setActualVolumeStr(
      String(
        dep.volumeLiters > 0
          ? dep.volumeLiters
          : dep.estimatedVolumeLiters || 1.5
      )
    );
    setDecisionStatus("Terverifikasi");
    setAdminNotes(dep.adminNotes || "");
    setReviewStep(false);
    setErrorMsg(null);
  };

  const handleProceedReview = (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMsg(null);

    if (!selectedDeposit) {
      setErrorMsg("Pilih pengajuan setoran warga terlebih dahulu.");
      return;
    }

    const vol = parseFloat(actualVolumeStr);
    if (
      decisionStatus === "Terverifikasi" &&
      (Number.isNaN(vol) || vol <= 0)
    ) {
      setErrorMsg(
        "Masukkan volume aktual (liter) lebih dari 0 untuk menyetujui dan memverifikasi setoran."
      );
      return;
    }

    if (decisionStatus === "Perlu diperiksa" && !adminNotes.trim()) {
      setErrorMsg(
        "Harap isi alasan/catatan pemeriksaan jika menandai pengajuan sebagai 'Perlu diperiksa' (FR-03)."
      );
      return;
    }

    setReviewStep(true);
  };

  const handleConfirmSubmit = async () => {
    if (isSubmitting || !selectedDeposit) return; // FR-03: Mencegah pengiriman formulir ganda
    setIsSubmitting(true);
    setErrorMsg(null);

    const vol = parseFloat(actualVolumeStr);
    const res = await confirmRtDeposit({
      depositId: selectedDeposit.id,
      actualVolumeLiters: Number.isNaN(vol) ? 0 : vol,
      status: decisionStatus,
      adminNotes,
    });

    setIsSubmitting(false);
    if (!res.ok) {
      setErrorMsg(res.message);
      setReviewStep(false);
      return;
    }

    setConfirmedRecord(res.record || null);
    setReviewStep(false);
    setSelectedDepositId("");
    setAdminNotes("");
  };

  return (
    <div className="w-full space-y-5">
      <div>
        <span className="text-xs font-bold uppercase tracking-wider text-forest">
          Bab 5.2, FR-03 & FR-06 • Titik Pengumpulan Tetap {currentUser.rt}
        </span>
        <h1 className="text-xl sm:text-2xl font-bold text-forest mt-0.5">
          Konfirmasi Pengajuan Setoran Warga ({currentUser.rt})
        </h1>
        <p className="text-xs sm:text-sm text-ink-muted mt-1">
          Alur konfirmasi Admin RT (FR-03): Pilih pengajuan warga → Periksa
          identitas & foto bukti yang telah diunggah warga → Periksa fisik
          minyak di titik pengumpulan → Masukkan volume aktual (Liter) →
          Verifikasi atau tandai Perlu diperiksa.{" "}
          <strong>
            Admin RT tidak perlu mengunggah foto bukti penyetoran.
          </strong>
        </p>
      </div>

      {/* Feedback Konfirmasi Sukses */}
      {confirmedRecord && (
        <Card className="border-2 border-forest bg-sage/40">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div className="flex items-start gap-3">
              <CheckCircle2 className="w-6 h-6 text-forest shrink-0 mt-0.5" />
              <div>
                <div className="flex flex-wrap items-center gap-2">
                  <h2 className="text-sm sm:text-base font-bold text-forest">
                    Pengajuan {confirmedRecord.id} Berhasil Dikonfirmasi!
                  </h2>
                  <StatusBadge status={confirmedRecord.status} />
                </div>
                <p className="text-xs text-ink mt-1">
                  Warga: <strong>{confirmedRecord.residentName}</strong> •
                  Volume Aktual Resmi:{" "}
                  <strong>{formatLiters(confirmedRecord.volumeLiters)}</strong>{" "}
                  • Dikonfirmasi otomatis atas nama{" "}
                  <strong>{confirmedRecord.confirmedByName}</strong>.
                </p>
              </div>
            </div>
            <button
              type="button"
              onClick={() => setConfirmedRecord(null)}
              className="px-3.5 py-2 rounded-xl bg-forest text-white text-xs font-semibold shrink-0"
            >
              Tutup Notifikasi
            </button>
          </div>
        </Card>
      )}

      {errorMsg && (
        <div className="p-3.5 rounded-xl bg-red-50 border border-red-300 text-red-900 text-xs sm:text-sm font-medium">
          {errorMsg}
        </div>
      )}

      {/* Layout 2 Kolom Proporsional di Desktop (Bab 10.4 Full-Screen Layout) */}
      <div className="grid grid-cols-1 xl:grid-cols-12 gap-5 items-start">
        {/* Kolom Kiri (5 Kolom): Daftar Pengajuan Warga yang Menunggu Konfirmasi / Perlu Diperiksa */}
        <div className="xl:col-span-5 space-y-4">
          <Card className="space-y-3">
            <div className="flex items-center justify-between pb-2.5 border-b border-line">
              <div className="flex items-center gap-2">
                <Clock className="w-4 h-4 text-forest" />
                <h2 className="text-sm sm:text-base font-bold text-forest">
                  1. Daftar Pengajuan Warga {currentUser.rt} (
                  {pendingDeposits.length})
                </h2>
              </div>
              <span className="text-[11px] font-semibold px-2 py-0.5 rounded-full bg-sage text-forest">
                {currentUser.rt}
              </span>
            </div>

            {pendingDeposits.length === 0 ? (
              <EmptyState
                title={`Tidak Ada Pengajuan yang Menunggu Konfirmasi di ${currentUser.rt}`}
                description="Seluruh pengajuan setoran dari warga di RT Anda telah dikonfirmasi. Anda tetap dapat memilih catatan dari tabel di bawah jika ingin meninjau ulang."
              />
            ) : (
              <div className="space-y-2.5">
                {pendingDeposits.map((dep) => {
                  const isSelected = dep.id === selectedDepositId;
                  return (
                    <div
                      key={dep.id}
                      onClick={() => handleSelectSubmission(dep)}
                      className={`cursor-pointer p-3.5 rounded-xl border transition ${
                        isSelected
                          ? "border-2 border-forest bg-sage/40 shadow-sm"
                          : "border-line bg-cream/40 hover:bg-cream/80"
                      }`}
                    >
                      <div className="flex items-center justify-between gap-2">
                        <span className="text-xs font-bold text-forest">
                          {dep.id}
                        </span>
                        <StatusBadge status={dep.status} />
                      </div>
                      <p className="text-sm font-bold text-ink mt-1">
                        {dep.residentName}
                      </p>
                      <p className="text-[11px] text-ink-muted mt-0.5">
                        Waktu Pengajuan:{" "}
                        {new Date(
                          dep.submittedAt || dep.recordedAt
                        ).toLocaleString("id-ID", {
                          dateStyle: "medium",
                          timeStyle: "short",
                        })}
                      </p>
                      <div className="mt-2 pt-2 border-t border-line/80 flex flex-wrap items-center justify-between gap-2 text-xs">
                        <span className="font-semibold text-ink">
                          Perkiraan Warga:{" "}
                          <strong className="text-forest">
                            {dep.estimatedVolumeLiters
                              ? `~${formatLiters(dep.estimatedVolumeLiters)}`
                              : "Belum diisi"}
                          </strong>
                        </span>
                        <ProofBadgeButton
                          fileName={dep.proofFileName}
                          proofUrl={dep.proofUrl}
                        />
                      </div>
                      {dep.residentNotes && (
                        <p className="text-[11px] text-ink-muted mt-1.5 italic">
                          Catatan warga: &ldquo;{dep.residentNotes}&rdquo;
                        </p>
                      )}
                    </div>
                  );
                })}
              </div>
            )}
          </Card>
        </div>

        {/* Kolom Kanan (7 Kolom): Panel Pemeriksaan Foto Warga & Konfirmasi Volume Aktual Tanpa Unggah Foto */}
        <div className="xl:col-span-7">
          {!selectedDeposit ? (
            <Card>
              <EmptyState
                title="Pilih Pengajuan Setoran Warga di Sisi Kiri"
                description={`Pilih salah satu pengajuan warga ${currentUser.rt} untuk memeriksa foto bukti yang diunggah warga dan mengonfirmasi volume aktual dalam liter.`}
              />
            </Card>
          ) : reviewStep ? (
            <Card className="border-2 border-forest space-y-4">
              <div className="flex items-center gap-2 pb-3 border-b border-line">
                <Eye className="w-5 h-5 text-forest" />
                <h2 className="text-base font-bold text-forest">
                  Tinjau Konfirmasi Setoran Sebelum Disimpan (FR-03)
                </h2>
              </div>

              <div className="p-4 rounded-xl bg-cream/70 border border-line space-y-2.5 text-xs sm:text-sm">
                <div className="flex justify-between">
                  <span className="text-ink-muted">ID Pengajuan:</span>
                  <span className="font-bold text-forest">
                    {selectedDeposit.id}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-ink-muted">Warga Penyetor:</span>
                  <span className="font-bold text-ink">
                    {selectedDeposit.residentName} ({selectedDeposit.rt})
                  </span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-ink-muted">
                    Foto Bukti (Diunggah Warga):
                  </span>
                  <ProofBadgeButton
                    fileName={selectedDeposit.proofFileName}
                    proofUrl={selectedDeposit.proofUrl}
                  />
                </div>
                <div className="flex justify-between">
                  <span className="text-ink-muted">
                    Volume Perkiraan Warga:
                  </span>
                  <span className="font-medium text-ink-muted">
                    {selectedDeposit.estimatedVolumeLiters
                      ? `~${formatLiters(selectedDeposit.estimatedVolumeLiters)}`
                      : "-"}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-ink-muted">
                    Volume Aktual Dikonfirmasi Admin RT:
                  </span>
                  <span className="font-bold text-forest text-base">
                    {formatLiters(parseFloat(actualVolumeStr) || 0)}
                  </span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-ink-muted">Keputusan Status:</span>
                  <StatusBadge status={decisionStatus} />
                </div>
                <div className="flex justify-between">
                  <span className="text-ink-muted">
                    Admin Konfirmator & Waktu Otomatis:
                  </span>
                  <span className="font-semibold text-ink">
                    {currentUser.name} • Sekarang
                  </span>
                </div>
                {adminNotes.trim() && (
                  <div className="flex justify-between">
                    <span className="text-ink-muted">Catatan Admin RT:</span>
                    <span className="font-medium text-ink">{adminNotes}</span>
                  </div>
                )}
              </div>

              <div className="flex flex-col sm:flex-row gap-2.5">
                <button
                  type="button"
                  disabled={isSubmitting}
                  onClick={handleConfirmSubmit}
                  className="flex-1 py-3 rounded-xl bg-forest hover:bg-forest-dark disabled:opacity-50 text-white font-bold text-sm flex items-center justify-center gap-2 transition"
                >
                  <CheckCircle2 className="w-4 h-4" />
                  {isSubmitting
                    ? "Menyimpan Konfirmasi..."
                    : "Simpan Konfirmasi Setoran"}
                </button>
                <button
                  type="button"
                  onClick={() => setReviewStep(false)}
                  className="px-4 py-3 rounded-xl border border-line text-xs sm:text-sm font-semibold text-ink hover:bg-cream"
                >
                  Kembali Ubah
                </button>
              </div>
            </Card>
          ) : (
            <Card className="space-y-5">
              <div className="pb-3 border-b border-line flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                <div>
                  <span className="text-[11px] font-bold uppercase tracking-wider text-forest">
                    Langkah 2–6 Konfirmasi Admin RT (FR-03)
                  </span>
                  <h2 className="text-base sm:text-lg font-bold text-forest">
                    Pemeriksaan & Konfirmasi Pengajuan {selectedDeposit.id}
                  </h2>
                </div>
                <StatusBadge status={selectedDeposit.status} />
              </div>

              {/* Detail Pengajuan & Pemeriksaan Foto Bukti yang Diunggah Warga */}
              <div className="p-4 rounded-xl bg-cream/60 border border-line space-y-3 text-xs sm:text-sm">
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  <div>
                    <p className="text-xs text-ink-muted">
                      Identitas Warga Penyetor
                    </p>
                    <p className="font-bold text-ink flex items-center gap-1.5 mt-0.5">
                      <UserCheck className="w-4 h-4 text-forest" />
                      {selectedDeposit.residentName} ({selectedDeposit.rt})
                    </p>
                  </div>
                  <div>
                    <p className="text-xs text-ink-muted">
                      Waktu Pengajuan Otomatis
                    </p>
                    <p className="font-semibold text-ink mt-0.5">
                      {new Date(
                        selectedDeposit.submittedAt ||
                          selectedDeposit.recordedAt
                      ).toLocaleString("id-ID", {
                        dateStyle: "medium",
                        timeStyle: "short",
                      })}
                    </p>
                  </div>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 pt-2 border-t border-line">
                  <div>
                    <p className="text-xs text-ink-muted">
                      Volume Perkiraan dari Warga
                    </p>
                    <p className="font-bold text-ink mt-0.5">
                      {selectedDeposit.estimatedVolumeLiters
                        ? `~${formatLiters(
                            selectedDeposit.estimatedVolumeLiters
                          )} (Belum Resmi)`
                        : "Tidak diisi warga (Takar langsung)"}
                    </p>
                  </div>
                  <div>
                    <p className="text-xs text-ink-muted mb-1">
                      Foto Bukti yang Diunggah Warga (Klik untuk Periksa)
                    </p>
                    <ProofBadgeButton
                      fileName={selectedDeposit.proofFileName}
                      proofUrl={selectedDeposit.proofUrl}
                    />
                  </div>
                </div>

                {selectedDeposit.residentNotes && (
                  <div className="pt-2 border-t border-line">
                    <p className="text-xs text-ink-muted">Catatan Warga:</p>
                    <p className="font-medium text-ink mt-0.5">
                      {selectedDeposit.residentNotes}
                    </p>
                  </div>
                )}

                <div className="p-2.5 rounded-lg bg-sage/50 text-forest text-xs flex items-center gap-2">
                  <ShieldCheck className="w-4 h-4 shrink-0" />
                  <span>
                    Sesuai Bab 5.2 & FR-03 PRD: Foto bukti berasal dari unggahan
                    warga. Admin RT hanya memeriksa foto di atas dan fisik
                    minyak tanpa perlu mengunggah foto baru.
                  </span>
                </div>
              </div>

              <form onSubmit={handleProceedReview} className="space-y-4">
                {/* Input Volume Aktual dalam Liter (Dikonfirmasi Admin RT) */}
                <div>
                  <label className="block text-xs sm:text-sm font-semibold text-ink mb-1.5">
                    Masukkan / Konfirmasi Volume Aktual Hasil Penakaran (Liter){" "}
                    <span className="text-red-600">*</span>
                  </label>
                  <div className="relative">
                    <Droplets className="w-5 h-5 text-forest absolute left-3.5 top-3.5" />
                    <input
                      type="number"
                      step="0.1"
                      min="0"
                      required
                      value={actualVolumeStr}
                      onChange={(e) => setActualVolumeStr(e.target.value)}
                      className="w-full rounded-xl border border-line pl-11 pr-16 py-3 text-lg font-bold text-forest focus:outline-none focus:ring-2 focus:ring-forest"
                    />
                    <span className="absolute right-4 top-3.5 text-sm font-bold text-ink-muted">
                      Liter Aktual
                    </span>
                  </div>

                  <div className="mt-2">
                    <p className="text-[11px] font-medium text-ink-muted mb-1.5">
                      Tombol Cepat Takaran Aktual (Meminimalkan pengetikan di
                      HP):
                    </p>
                    <div className="flex flex-wrap gap-1.5">
                      {QUICK_VOLUMES.map((v) => (
                        <button
                          key={v}
                          type="button"
                          onClick={() => setActualVolumeStr(String(v))}
                          className={`px-3 py-1.5 rounded-xl text-xs font-bold border transition ${
                            parseFloat(actualVolumeStr) === v
                              ? "bg-forest text-white border-forest"
                              : "bg-cream/60 text-ink border-line hover:bg-sage/50"
                          }`}
                        >
                          {v} L
                        </button>
                      ))}
                    </div>
                  </div>
                </div>

                {/* Pilihan Keputusan Konfirmasi: Terverifikasi vs Perlu diperiksa */}
                <div>
                  <label className="block text-xs sm:text-sm font-semibold text-ink mb-1.5">
                    Keputusan Verifikasi Admin {currentUser.rt}{" "}
                    <span className="text-red-600">*</span>
                  </label>
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                    <button
                      type="button"
                      onClick={() => setDecisionStatus("Terverifikasi")}
                      className={`p-3.5 rounded-xl border text-left transition flex items-start gap-2.5 ${
                        decisionStatus === "Terverifikasi"
                          ? "border-2 border-forest bg-sage/50 text-forest"
                          : "border-line bg-white text-ink hover:bg-cream/50"
                      }`}
                    >
                      <CheckCircle2 className="w-5 h-5 text-forest shrink-0 mt-0.5" />
                      <div>
                        <p className="text-xs sm:text-sm font-bold">
                          Setujui & Verifikasi (&ldquo;Terverifikasi&rdquo;)
                        </p>
                        <p className="text-[11px] text-ink-muted mt-0.5">
                          Minyak telah diterima di titik RT dan volume aktual
                          resmi dihitung sebagai kontribusi & stok.
                        </p>
                      </div>
                    </button>

                    <button
                      type="button"
                      onClick={() => setDecisionStatus("Perlu diperiksa")}
                      className={`p-3.5 rounded-xl border text-left transition flex items-start gap-2.5 ${
                        decisionStatus === "Perlu diperiksa"
                          ? "border-2 border-amber-600 bg-amber-50 text-amber-950"
                          : "border-line bg-white text-ink hover:bg-cream/50"
                      }`}
                    >
                      <AlertCircle className="w-5 h-5 text-amber-700 shrink-0 mt-0.5" />
                      <div>
                        <p className="text-xs sm:text-sm font-bold">
                          Tandai &ldquo;Perlu diperiksa&rdquo;
                        </p>
                        <p className="text-[11px] text-ink-muted mt-0.5">
                          Wajib disertai alasan/catatan (misal minyak bercampur
                          air/endapan atau belum diserahkan).
                        </p>
                      </div>
                    </button>
                  </div>
                </div>

                {/* Catatan / Alasan Admin RT */}
                <div>
                  <label className="block text-xs sm:text-sm font-semibold text-ink mb-1.5">
                    Catatan / Alasan Pemeriksaan Admin RT{" "}
                    {decisionStatus === "Perlu diperiksa" ? (
                      <span className="text-red-600">
                        * (Wajib untuk status Perlu diperiksa)
                      </span>
                    ) : (
                      "(Opsional)"
                    )}
                  </label>
                  <input
                    type="text"
                    required={decisionStatus === "Perlu diperiksa"}
                    placeholder={
                      decisionStatus === "Perlu diperiksa"
                        ? "Wajib diisi: Contoh: Masih ada endapan di dasar botol, perlu disaring ulang"
                        : "Contoh: Takaran fisik sesuai, minyak bersih sudah diterima di pos RT"
                    }
                    value={adminNotes}
                    onChange={(e) => setAdminNotes(e.target.value)}
                    className="w-full rounded-xl border border-line px-3.5 py-2.5 text-xs sm:text-sm text-ink"
                  />
                </div>

                <div className="p-3 rounded-xl bg-cream/70 border border-line text-xs text-ink-muted flex flex-col sm:flex-row sm:items-center justify-between gap-1">
                  <span>
                    Admin Konfirmator Otomatis:{" "}
                    <strong>{currentUser.name}</strong> ({currentUser.rt})
                  </span>
                  <span>Waktu Konfirmasi: Otomatis saat disimpan</span>
                </div>

                <button
                  type="submit"
                  className="w-full py-3.5 rounded-xl bg-forest hover:bg-forest-dark text-white font-bold text-sm flex items-center justify-center gap-2 transition shadow-sm"
                >
                  <ClipboardCheck className="w-5 h-5" />
                  Tinjau & Konfirmasi Setoran Ini
                </button>
              </form>
            </Card>
          )}
        </div>
      </div>
    </div>
  );
}
