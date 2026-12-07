"use client";

import React from "react";
import { useApp } from "@/context/AppContext";
import { RoleDeniedBanner } from "@/components/ui";
import { RTLeaderboardView } from "@/components/RTLeaderboardView";

export default function RTLeaderboardPage() {
  const { currentUser } = useApp();

  if (currentUser.role !== "ADMIN_RT") {
    return (
      <RoleDeniedBanner
        allowedRoleText="Admin RT (Relawan Pencatat RT)"
        switchHref={currentUser.role === "WARGA" ? "/warga" : "/rw"}
      />
    );
  }

  return <RTLeaderboardView />;
}

