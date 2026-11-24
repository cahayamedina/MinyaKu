"use client";

import React from "react";
import Link from "next/link";
import { useApp } from "@/context/AppContext";
import {
  Card,
  EmptyState,
  ProofBadgeButton,
  RoleDeniedBanner,
  StatCard,
  StatusBadge,
  formatLiters,
} from "@/components/ui";
import { OilTrendChart } from "@/components/CollectionCharts";
import {
  AlertCircle,
  ArrowRight,
  BarChart3,
  CalendarCheck,
  CheckCircle2,
  ClipboardCheck,
  Clock,
  Droplets,
} from "lucide-react";

export default function RTAdminDashboardPage() {
  const { currentUser, deposits } = useApp();

  if (currentUser.role !== "ADMIN_RT") {
    return (
      <RoleDeniedBanner
        allowedRoleText="Admin RT (Relawan Pencatat RT)"
        switchHref={currentUser.role === "WARGA" ? "/warga" : "/rw"}
      />
    );
  }

  // FR-06, FR-15 & Aturan Bisnis #5: Admin RT hanya mengakses data & grafik RT yang ditugaskan
  const rtDeposits = deposits.filter((d) => d.rt === currentUser.rt);

  const totalVerifiedLiters = rtDeposits
    .filter((d) => d.status === "Terverifikasi")
    .reduce((acc, d) => acc + d.volumeLiters, 0);

  const waitingConfirmationDeposits = rtDeposits.filter(
    (d) => d.status === "Menunggu konfirmasi"
  );

  const todayPrefix = new Date().toISOString().slice(0, 10);
  const todayDepositsCount = rtDeposits.filter(
    (d) =>
      (d.submittedAt || d.recordedAt).startsWith(todayPrefix) ||
      (d.confirmedAt || "").startsWith(todayPrefix)
  ).length;

  const needCheckDeposits = rtDeposits.filter(
    (d) => d.status === "Perlu diperiksa"
  );

  return (
    <div className="space-y-5">
      {/* Banner Utama & Aksi Utama "Konfirmasi Setoran" (FR-06) */}
      <div className="bg-forest text-white rounded-card p-5 sm:p-6 shadow-soft">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <span className="inline-block text-xs font-bold uppercase tracking-wider px-2.5 py-0.5 rounded-full bg-white/15 text-sage">
              Dashboard Operasional • {currentUser.rt} (FR-06)
            </span>
            <h1 className="text-xl sm:text-2xl font-bold mt-2">
              {currentUser.name}
            </h1>
            <p className="text-xs sm:text-sm text-cream/90 mt-1">
              Periksa pengajuan setoran warga beserta foto bukti unggahan warga,
              lalu konfirmasi volume aktual (Liter) dan status setoran di titik
              pengumpulan <strong>{currentUser.rt}</strong> tanpa perlu
              mengunggah foto ulang.
            </p>
          </div>

          <Link
            href="/rt/catat"
            className="inline-flex items-center justify-center gap-2 px-5 py-3.5 rounded-xl bg-cream text-forest font-bold text-sm hover:bg-white transition shadow-sm shrink-0"
          >
            <CheckCircle2 className="w-5 h-5" />
            Konfirmasi Setoran ({waitingConfirmationDeposits.length})
          </Link>
        </div>
      </div>

      {/* 4 KPI Utama Dashboard Admin RT (FR-06 Baris 494-498) */}
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-3.5">
        <StatCard
          highlight
          label={`Total Volume Terverifikasi (${currentUser.rt})`}
          value={formatLiters(totalVerifiedLiters)}
          subtext={`Dari ${
            rtDeposits.filter((d) => d.status === "Terverifikasi").length
          } setoran terverifikasi`}
          icon={<Droplets className="w-5 h-5" />}
        />
        <StatCard
          label="Menunggu Konfirmasi"
          value={`${waitingConfirmationDeposits.length} Pengajuan`}
          subtext={
            waitingConfirmationDeposits.length > 0
              ? "Periksa foto warga & konfirmasi liter aktual"
              : "Seluruh pengajuan warga sudah dikonfirmasi"
          }
          icon={<Clock className="w-5 h-5" />}
        />
        <StatCard
          label="Catatan Setoran Hari Ini"
          value={`${todayDepositsCount} Setoran`}
          subtext={`Tanggal ${todayPrefix}`}
          icon={<CalendarCheck className="w-5 h-5" />}
        />
        <StatCard
          label="Setoran Perlu Diperiksa"
          value={`${needCheckDeposits.length} Catatan`}
          subtext={
            needCheckDeposits.length > 0
              ? "Segera tinjau ulang bersama warga"
              : "Tidak ada catatan bermasalah"
          }
          icon={<AlertCircle className="w-5 h-5" />}
        />
      </div>

      {/* Daftar Pengajuan Warga yang Menunggu Konfirmasi (FR-06) */}
      {waitingConfirmationDeposits.length > 0 && (
        <Card className="border-2 border-forest bg-sage/30">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div>
              <h2 className="text-sm sm:text-base font-bold text-forest flex items-center gap-2">
                <Clock className="w-4 h-4 text-forest" />
                Pengajuan Setoran Warga Menunggu Konfirmasi (
                {waitingConfirmationDeposits.length})
              </h2>
              <p className="text-xs text-ink-muted mt-0.5">
                Warga telah mengunggah foto bukti setoran. Silakan periksa fisik
                minyak di titik pengumpulan {currentUser.rt} dan konfirmasi
                volume aktualnya tanpa perlu mengunggah foto baru.
              </p>
            </div>
            <Link
              href="/rt/catat"
              className="inline-flex items-center gap-1.5 px-4 py-2.5 rounded-xl bg-forest text-white text-xs font-bold shrink-0"
            >
              Buka Konfirmasi Setoran <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>
        </Card>
      )}

      {/* Peringatan Catatan Perlu Diperiksa bila ada (FR-06) */}
      {needCheckDeposits.length > 0 && (
        <Card className="border-amber-300 bg-amber-50/70">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div>
              <h2 className="text-sm font-bold text-amber-950 flex items-center gap-2">
                <AlertCircle className="w-4 h-4 text-amber-700" />
                Setoran yang Perlu Diperiksa ({needCheckDeposits.length})
              </h2>
              <p className="text-xs text-amber-900 mt-0.5">
                Terdapat catatan setoran di {currentUser.rt} yang ditandai perlu
                diperiksa ulang takaran atau kondisi minyaknya.
              </p>
            </div>
            <Link
              href="/rt/catat"
              className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-amber-800 text-white text-xs font-semibold shrink-0"
            >
              Periksa Sekarang <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>
        </Card>
      )}

      {/* Grafik Tren Pengumpulan Khusus RT Ini (FR-15 & Bab 10.2) */}
      <OilTrendChart
        title={`Grafik Tren Pengumpulan Minyak Jelantah ${currentUser.rt} (Liter)`}
        subtitle={`Menampilkan volume pengumpulan berstatus Terverifikasi khusus untuk wilayah tanggung jawab ${currentUser.rt} (Harian, Mingguan, Bulanan).`}
        deposits={rtDeposits}
      />

      {/* Pengajuan & Setoran Terbaru di RT ini beserta Akses Foto Bukti Warga (FR-06) */}
      <Card>
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 mb-3">
          <div>
            <h2 className="text-sm sm:text-base font-bold text-forest">
              Pengajuan & Setoran Terbaru di {currentUser.rt}
            </h2>
            <p className="text-xs text-ink-muted">
              Dilengkapi akses langsung untuk memeriksa foto bukti yang diunggah
              warga (FR-04 & FR-06)
            </p>
          </div>
          <div className="flex items-center gap-3">
            <Link
              href="/rt/rekap"
              className="text-xs font-semibold text-forest hover:underline flex items-center gap-1"
            >
              <BarChart3 className="w-3.5 h-3.5" /> Rekap RT
            </Link>
            <Link
              href="/rt/riwayat"
              className="text-xs font-bold text-forest hover:underline flex items-center gap-1"
            >
              <ClipboardCheck className="w-3.5 h-3.5" /> Semua Riwayat
            </Link>
          </div>
        </div>

        {rtDeposits.length === 0 ? (
          <EmptyState
            title={`Belum Ada Pengajuan atau Catatan Setoran di ${currentUser.rt}`}
            description="Pengajuan setoran dari warga beserta foto buktinya akan muncul di sini untuk Anda konfirmasi."
            action={
              <Link
                href="/rt/catat"
                className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-forest text-white text-xs font-semibold"
              >
                <CheckCircle2 className="w-4 h-4" />
                Halaman Konfirmasi Setoran
              </Link>
            }
          />
        ) : (
          <div className="divide-y divide-line">
            {rtDeposits.slice(0, 6).map((dep) => (
              <div
                key={dep.id}
                className="py-3.5 flex flex-col sm:flex-row sm:items-center justify-between gap-3"
              >
                <div className="space-y-1">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="text-xs font-bold text-forest">
                      {dep.id}
                    </span>
                    <span className="text-xs font-semibold text-ink">
                      • {dep.residentName}
                    </span>
                    <StatusBadge status={dep.status} />
                  </div>
                  <p className="text-xs text-ink-muted">
                    Diajukan:{" "}
                    {new Date(
                      dep.submittedAt || dep.recordedAt
                    ).toLocaleString("id-ID", {
                      dateStyle: "medium",
                      timeStyle: "short",
                    })}
                    {dep.confirmedAt
                      ? ` • Dikonfirmasi oleh ${
                          dep.confirmedByName || dep.recordedByName
                        }`
                      : ""}
                  </p>
                  {(dep.residentNotes || dep.adminNotes || dep.notes) && (
                    <p className="text-xs text-ink">
                      {dep.adminNotes || dep.residentNotes || dep.notes}
                    </p>
                  )}
                </div>

                <div className="flex flex-wrap sm:flex-col sm:items-end justify-between gap-2">
                  <div className="sm:text-right">
                    {dep.status === "Menunggu konfirmasi" ? (
                      <span className="text-xs font-bold text-blue-900">
                        Perkiraan Warga:{" "}
                        {dep.estimatedVolumeLiters
                          ? `~${formatLiters(dep.estimatedVolumeLiters)}`
                          : "Menunggu Takar"}
                      </span>
                    ) : (
                      <p className="text-base font-bold text-forest">
                        Aktual: {formatLiters(dep.volumeLiters)}
                      </p>
                    )}
                  </div>
                  <div className="flex items-center gap-2">
                    <ProofBadgeButton
                      fileName={dep.proofFileName}
                      proofUrl={dep.proofUrl}
                    />
                    {dep.status === "Menunggu konfirmasi" && (
                      <Link
                        href="/rt/catat"
                        className="px-2.5 py-1 rounded-lg bg-forest text-white text-xs font-semibold hover:bg-forest-dark"
                      >
                        Konfirmasi
                      </Link>
                    )}
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </Card>
    </div>
  );
}
