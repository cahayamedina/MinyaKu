"use client";

import React from "react";
import { useApp } from "@/context/AppContext";
import { RoleDeniedBanner } from "@/components/ui";
import { RTLeaderboardView } from "@/components/RTLeaderboardView";

export default function RWLeaderboardPage() {
  const { currentUser } = useApp();

  if (currentUser.role !== "SUPER_ADMIN_RW") {
    return (
      <RoleDeniedBanner
        allowedRoleText="Super Admin RW"
        switchHref={currentUser.role === "WARGA" ? "/warga" : "/rt"}
      />
    );
  }

  return <RTLeaderboardView />;
}

