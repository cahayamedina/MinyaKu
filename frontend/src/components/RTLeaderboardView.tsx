"use client";

import React, { useCallback, useEffect, useState } from "react";
import { useApp } from "@/context/AppContext";
import { Card, StatCard, formatLiters } from "@/components/ui";
import { API_BASE_URL } from "@/lib/api";
import {
  AlertCircle,
  Award,
  Droplets,
  RefreshCw,
  Trophy,
  Users,
} from "lucide-react";

interface RTLeaderboardItem {
  rank: number;
  rt: string;
  total_liter: number;
  warga_berpartisipasi: number;
  total_warga: number;
  persentase: number;
}

interface RTLeaderboardResponse {
  total_rw_liter: number;
  total_rt: number;
  items: RTLeaderboardItem[];
}

export function RTLeaderboardView() {
  const { currentUser, jwtToken } = useApp();
  const [data, setData] = useState<RTLeaderboardResponse | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  const fetchLeaderboard = useCallback(async () => {
    if (!jwtToken) {
      setError("Sesi login tidak ditemukan. Silakan login ulang.");
      setLoading(false);
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const res = await fetch(`${API_BASE_URL}/api/leaderboard/rt`, {
        headers: {
          Authorization: `Bearer ${jwtToken}`,
        },
      });
      const body = await res.json();
      if (!res.ok) {
        setError(body.detail || "Gagal memuat leaderboard RT.");
        return;
      }
      setData(body);
    } catch {
      setError(
        `Tidak dapat terhubung ke server (${API_BASE_URL}). Pastikan layanan backend sedang berjalan.`
      );
    } finally {
      setLoading(false);
    }
  }, [jwtToken]);

  useEffect(() => {
    fetchLeaderboard();
  }, [fetchLeaderboard]);

  const topRT = data?.items?.[0];
  const myRTItem =
    currentUser.role === "ADMIN_RT" && currentUser.rt
      ? data?.items.find((item) => item.rt === currentUser.rt)
      : undefined;

  return (
    <div className="space-y-5">
      {/* Header Banner */}
      <div className="bg-forest text-white rounded-card p-5 sm:p-6 shadow-soft flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <span className="inline-block text-xs font-bold uppercase tracking-wider px-2.5 py-0.5 rounded-full bg-white/15 text-sage">
            Peringkat Pengumpulan Minyak Jelantah • 7 RT
          </span>
          <h1 className="text-xl sm:text-2xl font-bold mt-2">
            Leaderboard Pengumpulan Minyak per RT
          </h1>
          <p className="text-xs sm:text-sm text-cream/90 mt-1">
            Perbandingan total volume minyak jelantah (Liter) yang telah
            terkumpul di masing-masing RT berdasarkan data akun warga pada
            database. Khusus akses Admin RT & Super Admin RW.
          </p>
        </div>

        <button
          type="button"
          onClick={fetchLeaderboard}
          disabled={loading}
          className="inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-xl bg-cream text-forest font-bold text-xs sm:text-sm hover:bg-white transition shrink-0 disabled:opacity-60"
        >
          <RefreshCw className={`w-4 h-4 ${loading ? "animate-spin" : ""}`} />
          Muat Ulang
        </button>
      </div>

      {/* Ringkasan KPI */}
      <div
        className={`grid grid-cols-1 ${
          myRTItem ? "sm:grid-cols-3" : "sm:grid-cols-2"
        } gap-3.5`}
      >
        <StatCard
          highlight
          label="Total Minyak Terkumpul (7 RT)"
          value={data ? formatLiters(data.total_rw_liter) : "—"}
          subtext="Akumulasi seluruh RT di lingkungan RW"
          icon={<Droplets className="w-5 h-5" />}
        />
        <StatCard
          label="RT Peringkat #1 Saat Ini"
          value={topRT ? `${topRT.rt} (${formatLiters(topRT.total_liter)})` : "—"}
          subtext={
            topRT
              ? `${topRT.warga_berpartisipasi} dari ${topRT.total_warga} warga berpartisipasi`
              : "Memuat peringkat..."
          }
          icon={<Trophy className="w-5 h-5" />}
        />
        {myRTItem && (
          <StatCard
            label={`Peringkat ${myRTItem.rt} (RT Anda)`}
            value={`Peringkat #${myRTItem.rank}`}
            subtext={`Total ${formatLiters(myRTItem.total_liter)} (${myRTItem.persentase}%)`}
            icon={<Award className="w-5 h-5" />}
          />
        )}
      </div>

      {/* Error State */}
      {error && (
        <Card className="border-red-300 bg-red-50">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-red-900">
            <div className="flex items-start gap-2.5 text-xs sm:text-sm font-medium">
              <AlertCircle className="w-5 h-5 text-red-700 shrink-0 mt-0.5" />
              <span>{error}</span>
            </div>
            <button
              type="button"
              onClick={fetchLeaderboard}
              className="px-3.5 py-2 rounded-xl bg-red-700 text-white text-xs font-semibold hover:bg-red-800 transition shrink-0"
            >
              Coba Lagi
            </button>
          </div>
        </Card>
      )}

      {/* Daftar Peringkat 7 RT */}
      <Card>
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 pb-4 border-b border-line">
          <div>
            <h2 className="text-base sm:text-lg font-bold text-ink">
              Klasemen Pengumpulan 7 RT
            </h2>
            <p className="text-xs text-ink-muted">
              Diurutkan dari total volume liter tertinggi ke terendah
            </p>
          </div>
          {data && (
            <span className="inline-flex items-center gap-1.5 text-xs font-semibold text-forest bg-sage/60 px-3 py-1 rounded-full self-start sm:self-auto">
              <Users className="w-3.5 h-3.5" />
              {data.total_rt} RT Terdaftar
            </span>
          )}
        </div>

        {loading ? (
          <div className="py-12 text-center text-sm text-ink-muted">
            Memuat data leaderboard RT dari server...
          </div>
        ) : data && data.items.length > 0 ? (
          <div className="mt-4 space-y-3">
            {data.items.map((item) => {
              const isMyRT =
                currentUser.role === "ADMIN_RT" && currentUser.rt === item.rt;

              const rankBadgeClass =
                item.rank === 1
                  ? "bg-amber-400 text-ink border-amber-500"
                  : item.rank === 2
                  ? "bg-slate-200 text-slate-900 border-slate-300"
                  : item.rank === 3
                  ? "bg-amber-700 text-white border-amber-800"
                  : "bg-cream text-ink border-line";

              return (
                <div
                  key={item.rt}
                  className={`p-3.5 sm:p-4 rounded-xl border transition ${
                    isMyRT
                      ? "bg-sage/40 border-forest shadow-sm"
                      : "bg-cream/30 border-line hover:bg-cream/60"
                  }`}
                >
                  <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                    <div className="flex items-center gap-3 min-w-0">
                      <div
                        className={`w-9 h-9 rounded-xl border font-bold text-sm flex items-center justify-center shrink-0 ${rankBadgeClass}`}
                      >
                        #{item.rank}
                      </div>
                      <div className="min-w-0">
                        <div className="flex flex-wrap items-center gap-2">
                          <span className="font-bold text-sm sm:text-base text-ink">
                            {item.rt}
                          </span>
                          {isMyRT && (
                            <span className="px-2 py-0.5 rounded-full text-[11px] font-bold bg-forest text-white">
                              RT Anda
                            </span>
                          )}
                          {item.rank === 1 && (
                            <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[11px] font-bold bg-amber-100 text-amber-900 border border-amber-300">
                              <Trophy className="w-3 h-3" />
                              Terbanyak
                            </span>
                          )}
                        </div>
                        <p className="text-xs text-ink-muted mt-0.5">
                          {item.warga_berpartisipasi} dari {item.total_warga}{" "}
                          akun warga berpartisipasi ({item.persentase}% dari
                          total RW)
                        </p>
                      </div>
                    </div>

                    <div className="sm:text-right shrink-0">
                      <p className="text-base sm:text-lg font-bold text-forest">
                        {formatLiters(item.total_liter)}
                      </p>
                    </div>
                  </div>

                  {/* Visual Progress Bar Kontribusi */}
                  <div className="mt-3 w-full h-2 rounded-full bg-sage/50 overflow-hidden">
                    <div
                      className="h-full rounded-full bg-forest transition-all duration-300"
                      style={{ width: `${Math.min(100, item.persentase)}%` }}
                    />
                  </div>
                </div>
              );
            })}
          </div>
        ) : (
          <div className="py-10 text-center text-sm text-ink-muted">
            Belum ada data pengumpulan RT tersedia.
          </div>
        )}
      </Card>
    </div>
  );
}

