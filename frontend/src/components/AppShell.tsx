"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { motion } from "motion/react";
import { useApp } from "@/context/AppContext";
import { LenisProvider } from "@/components/LenisProvider";
import { LottiePulse } from "@/components/LottiePulse";
import {
  Award,
  BarChart3,
  BookOpen,
  ClipboardCheck,
  Coins,
  Droplets,
  FileSpreadsheet,
  HeartHandshake,
  History,
  Home,
  Layers,
  LogOut,
  MapPin,
  Menu,
  Package,
  PlusCircle,
  ShoppingBag,
  SlidersHorizontal,
  Truck,
  User,
  Users,
  X,
} from "lucide-react";

interface NavItem {
  href: string;
  label: string;
  shortLabel?: string;
  icon: React.ReactNode;
}

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const router = useRouter();
  const {
    currentUser,
    jwtToken,
    hydrated,
    logout,
    users,
    setCurrentUserById,
    isIllustrativeMode,
    toggleDataMode,
  } = useApp();
  const [mobileDrawerOpen, setMobileDrawerOpen] = useState(false);

  useEffect(() => {
    if (hydrated && !jwtToken && pathname !== "/login") {
      router.replace("/login");
    }
  }, [hydrated, jwtToken, pathname, router]);

  // Bab 7.1 PRD: Navigasi Warga (termasuk Dana Program)
  const wargaNav: NavItem[] = [
    {
      href: "/warga",
      label: "Beranda",
      shortLabel: "Beranda",
      icon: <Home className="w-4 h-4" />,
    },
    {
      href: "/warga/setor",
      label: "Setor Minyak Jelantah",
      shortLabel: "Titik RT",
      icon: <MapPin className="w-4 h-4" />,
    },
    {
      href: "/warga/riwayat",
      label: "Riwayat Setoran",
      shortLabel: "Riwayat",
      icon: <History className="w-4 h-4" />,
    },
    {
      href: "/warga/kontribusi",
      label: "Kontribusi Saya",
      shortLabel: "Kontribusi",
      icon: <Droplets className="w-4 h-4" />,
    },
    {
      href: "/warga/leaderboard",
      label: "Leaderboard",
      shortLabel: "Peringkat",
      icon: <Award className="w-4 h-4" />,
    },
    {
      href: "/warga/dana",
      label: "Dana Program",
      shortLabel: "Dana",
      icon: <Coins className="w-4 h-4" />,
    },
    {
      href: "/warga/profil",
      label: "Profil",
      shortLabel: "Profil",
      icon: <User className="w-4 h-4" />,
    },
  ];

  // Bab 7.2 PRD: Navigasi Admin RT (termasuk Dana Program)
  const rtNav: NavItem[] = [
    {
      href: "/rt",
      label: "Dashboard RT",
      shortLabel: "Dashboard",
      icon: <Home className="w-4 h-4" />,
    },
    {
      href: "/rt/catat",
      label: "Konfirmasi Setoran",
      shortLabel: "Konfirmasi",
      icon: <PlusCircle className="w-4 h-4" />,
    },
    {
      href: "/rt/riwayat",
      label: "Riwayat Pengumpulan",
      shortLabel: "Riwayat",
      icon: <ClipboardCheck className="w-4 h-4" />,
    },
    {
      href: "/rt/rekap",
      label: "Rekap RT",
      shortLabel: "Rekap",
      icon: <BarChart3 className="w-4 h-4" />,
    },
    {
      href: "/rt/leaderboard",
      label: "Leaderboard RT",
      shortLabel: "Peringkat",
      icon: <Award className="w-4 h-4" />,
    },
    {
      href: "/rt/dana",
      label: "Dana Program",
      shortLabel: "Dana",
      icon: <Coins className="w-4 h-4" />,
    },
    {
      href: "/rt/profil",
      label: "Profil",
      shortLabel: "Profil",
      icon: <User className="w-4 h-4" />,
    },
  ];

  // Bab 7.3 PRD: Navigasi Super Admin RW
  const rwNav: NavItem[] = [
    {
      href: "/rw",
      label: "Dashboard RW",
      shortLabel: "Dashboard",
      icon: <Home className="w-4 h-4" />,
    },
    {
      href: "/rw/pengumpulan",
      label: "Pengumpulan 7 RT",
      shortLabel: "Pengumpulan",
      icon: <Layers className="w-4 h-4" />,
    },
    {
      href: "/rw/leaderboard",
      label: "Leaderboard RT",
      shortLabel: "Peringkat",
      icon: <Award className="w-4 h-4" />,
    },
    {
      href: "/rw/penyerahan",
      label: "Penyerahan ke Dinas",
      shortLabel: "Dinas",
      icon: <Truck className="w-4 h-4" />,
    },
    {
      href: "/rw/dana",
      label: "Dana Program",
      shortLabel: "Dana",
      icon: <Coins className="w-4 h-4" />,
    },
    {
      href: "/rw/pembelian",
      label: "Pembelian Sembako",
      shortLabel: "Pembelian",
      icon: <ShoppingBag className="w-4 h-4" />,
    },
    {
      href: "/rw/paket-inventaris",
      label: "Paket Standar",
      shortLabel: "Paket",
      icon: <Package className="w-4 h-4" />,
    },
    {
      href: "/rw/distribusi",
      label: "Distribusi Sembako",
      shortLabel: "Distribusi",
      icon: <HeartHandshake className="w-4 h-4" />,
    },
    {
      href: "/rw/pengguna",
      label: "Data Warga & Admin",
      shortLabel: "Pengguna",
      icon: <Users className="w-4 h-4" />,
    },
    {
      href: "/rw/laporan",
      label: "Laporan & Audit",
      shortLabel: "Laporan",
      icon: <FileSpreadsheet className="w-4 h-4" />,
    },
  ];

  const activeNav =
    currentUser.role === "WARGA"
      ? wargaNav
      : currentUser.role === "ADMIN_RT"
      ? rtNav
      : rwNav;

  const handleSwitchUser = (userId: string) => {
    const selected = users.find((u) => u.id === userId);
    if (!selected) return;
    setCurrentUserById(userId);
    if (selected.role === "WARGA") router.push("/warga");
    else if (selected.role === "ADMIN_RT") router.push("/rt");
    else router.push("/rw");
  };

  const roleBadgeLabel =
    currentUser.role === "WARGA"
      ? `Warga • ${currentUser.rt}`
      : currentUser.role === "ADMIN_RT"
      ? `Admin Relawan • ${currentUser.rt}`
      : "Super Admin RW (7 RT)";

  if (pathname === "/login") {
    return (
      <div className="min-h-dvh w-full flex flex-col bg-cream text-ink overflow-x-hidden px-3 sm:px-6 lg:px-10 py-6">
        <main className="w-full max-w-7xl mx-auto">{children}</main>
      </div>
    );
  }

  if (hydrated && !jwtToken) {
    return (
      <div className="min-h-dvh w-full flex items-center justify-center bg-cream text-ink-muted text-sm">
        Mengarahkan ke halaman login...
      </div>
    );
  }

  return (
    <div className="relative min-h-dvh lg:h-dvh lg:overflow-hidden w-full flex flex-col bg-cream/90 text-ink overflow-x-hidden">
      {/* Top Header Bar (Full-Width, Glassy) */}
      <header className="sticky top-0 z-30 w-full shrink-0 bg-white/65 backdrop-blur-xl border-b border-white/60 shadow-sm px-3 sm:px-6 lg:px-8 py-3">
        <div className="w-full flex items-center justify-between gap-3">
          <div className="flex items-center gap-3 min-w-0">
            <button
              type="button"
              onClick={() => setMobileDrawerOpen(true)}
              className="lg:hidden p-2 rounded-xl border border-line text-ink hover:bg-sage/40 shrink-0"
              aria-label="Buka Menu Navigasi"
            >
              <Menu className="w-5 h-5" />
            </button>

            <Link
              href={
                currentUser.role === "WARGA"
                  ? "/warga"
                  : currentUser.role === "ADMIN_RT"
                  ? "/rt"
                  : "/rw"
              }
              className="flex items-center gap-2.5 min-w-0"
            >
              <div className="w-9 h-9 rounded-xl bg-forest text-white flex items-center justify-center font-bold shadow-sm shrink-0">
                <Droplets className="w-5 h-5" />
              </div>
              <div className="min-w-0">
                <div className="flex items-center gap-2">
                  <span className="font-bold text-base sm:text-lg text-forest tracking-tight truncate">
                    MinyaKu
                  </span>
                </div>
                <p className="text-[11px] text-ink-muted hidden sm:block truncate">
                  Platform Pengelolaan Minyak Jelantah & Program Sosial RW
                </p>
              </div>
            </Link>
          </div>

          <div className="flex items-center gap-2.5 shrink-0">
            <div className="text-right">
              <p className="text-xs sm:text-sm font-semibold text-ink leading-tight max-w-[140px] sm:max-w-none truncate">
                {currentUser.name}
              </p>
              <p className="text-[11px] font-medium text-forest">
                {roleBadgeLabel}
              </p>
            </div>
            <button
              type="button"
              onClick={() => {
                logout();
                router.push("/login");
              }}
              className="p-2 rounded-xl border border-line text-ink-muted hover:text-forest hover:bg-sage/40 transition"
              title="Keluar / Halaman Login"
            >
              <LogOut className="w-4 h-4" />
            </button>
          </div>
        </div>
      </header>

      {/* Main Full-Screen Layout Container (Bab 10.4 PRD: Full-Width & Full-Height Viewport) */}
      <div className="flex-1 w-full min-h-0 flex flex-col lg:flex-row">
        {/* Sidebar Desktop Full-Height — Glassy Navigation Tabs */}
        <aside className="hidden lg:flex lg:flex-col lg:justify-between lg:w-64 xl:w-72 shrink-0 bg-white/50 backdrop-blur-2xl border-r border-white/60 shadow-[4px_0_24px_rgba(34,74,51,0.06)] overflow-y-auto p-4 relative z-20">
          <div className="space-y-1.5">
            <div className="px-3 py-2.5 rounded-2xl bg-white/60 backdrop-blur-md border border-white/70 mb-3 flex items-center justify-between">
              <div>
                <p className="text-[10px] uppercase tracking-wider font-bold text-ink-muted">
                  CRM Navigation
                </p>
                <p className="text-xs font-semibold text-forest mt-0.5">
                  {roleBadgeLabel}
                </p>
              </div>
              <LottiePulse className="w-7 h-7" />
            </div>

            <nav className="space-y-1 relative">
              {activeNav.map((item) => {
                const isActive = pathname === item.href;
                return (
                  <Link
                    key={item.href}
                    href={item.href}
                    className={`relative flex items-center gap-3 px-3.5 py-2.5 rounded-2xl text-sm font-medium transition-colors duration-200 ${
                      isActive
                        ? "text-white"
                        : "text-ink/85 hover:text-forest hover:bg-white/60"
                    }`}
                  >
                    {isActive && (
                      <motion.div
                        layoutId="glassy-sidebar-active-tab"
                        transition={{ type: "spring", stiffness: 380, damping: 32 }}
                        className="absolute inset-0 rounded-2xl bg-gradient-to-r from-forest to-forest/85 shadow-[0_6px_20px_rgba(34,74,51,0.28)] border border-white/25 backdrop-blur-md"
                      />
                    )}
                    <span className="relative z-10 flex items-center gap-3">
                      {item.icon}
                      <span>{item.label}</span>
                    </span>
                  </Link>
                );
              })}
            </nav>
          </div>

          <div className="pt-3 mt-4 border-t border-white/60 px-3.5 py-3 bg-white/55 backdrop-blur-md border border-white/70 rounded-2xl shadow-sm">
            <p className="text-[11px] font-semibold text-forest flex items-center gap-1.5">
              <BookOpen className="w-3.5 h-3.5" />
              Prinsip Program
            </p>
            <p className="text-[11px] text-ink-muted mt-1 leading-relaxed">
              Hanya mengelola sedekah minyak jelantah (Liter). Hasil penyerahan
              ke Dinas Kebersihan Kota Bekasi disalurkan menjadi paket sembako
              seragam bagi satpam.
            </p>
          </div>
        </aside>

        {/* Drawer Navigasi Mobile & Tablet */}
        {mobileDrawerOpen && (
          <div className="fixed inset-0 z-50 lg:hidden flex">
            <div
              className="fixed inset-0 bg-black/40"
              onClick={() => setMobileDrawerOpen(false)}
            />
            <div className="relative w-72 max-w-[82vw] bg-white h-full shadow-xl p-4 flex flex-col justify-between z-10 overflow-y-auto">
              <div>
                <div className="flex items-center justify-between pb-3 border-b border-line">
                  <div>
                    <p className="font-bold text-forest">MinyaKu</p>
                    <p className="text-xs text-ink-muted">{roleBadgeLabel}</p>
                  </div>
                  <button
                    type="button"
                    onClick={() => setMobileDrawerOpen(false)}
                    className="p-1.5 rounded-lg border border-line"
                  >
                    <X className="w-4 h-4" />
                  </button>
                </div>

                <nav className="mt-3 space-y-1">
                  {activeNav.map((item) => {
                    const isActive = pathname === item.href;
                    return (
                      <Link
                        key={item.href}
                        href={item.href}
                        onClick={() => setMobileDrawerOpen(false)}
                        className={`flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium ${
                          isActive
                            ? "bg-forest text-white"
                            : "text-ink hover:bg-sage/50"
                        }`}
                      >
                        {item.icon}
                        <span>{item.label}</span>
                      </Link>
                    );
                  })}
                </nav>
              </div>

              <div className="pt-4 border-t border-line">
                <button
                  type="button"
                  onClick={() => {
                    setMobileDrawerOpen(false);
                    logout();
                    router.push("/login");
                  }}
                  className="flex items-center justify-center gap-2 w-full py-2.5 rounded-xl border border-line text-xs font-semibold text-ink hover:bg-sage/40"
                >
                  <LogOut className="w-4 h-4" />
                  Keluar / Ganti Akun
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Area Konten Utama Full-Width & Viewport-Scrollable */}
        <main
          id="main-scroll-area"
          className="relative z-10 flex-1 min-w-0 w-full lg:overflow-y-auto px-3 sm:px-6 lg:px-8 pt-4 sm:pt-6 pb-24 lg:pb-8 space-y-5"
        >
          <LenisProvider wrapperSelector="#main-scroll-area">
            {children}
          </LenisProvider>
        </main>
      </div>

      {/* Bottom Navigation Bar untuk Layar HP/Mobile & Tablet */}
      <nav className="lg:hidden fixed bottom-0 inset-x-0 z-30 bg-white/95 backdrop-blur border-t border-line px-1.5 py-1.5">
        <div className="grid grid-cols-6 gap-1 w-full">
          {activeNav.slice(0, 6).map((item) => {
            const isActive = pathname === item.href;
            return (
              <Link
                key={item.href}
                href={item.href}
                className={`flex flex-col items-center justify-center py-1.5 px-1 rounded-xl text-[10px] sm:text-xs font-medium transition ${
                  isActive
                    ? "bg-forest text-white"
                    : "text-ink-muted hover:text-forest"
                }`}
              >
                {item.icon}
                <span className="mt-1 truncate max-w-full">
                  {item.shortLabel || item.label}
                </span>
              </Link>
            );
          })}
        </div>
      </nav>
    </div>
  );
}
