import { API_BASE_URL } from "@/lib/api";
import { DepositStatus, OilDeposit, RTCode } from "@/lib/types";

/**
 * Penanda internal pada OilDeposit.proofUrl: foto bukti berada di bucket private
 * Supabase Storage, sehingga tautannya harus diminta ke backend (signed URL sementara)
 * saat foto dibuka. Lihat ProofBadgeButton di components/ui.tsx.
 */
const PROOF_REF_PREFIX = "deposit:";

export function depositProofRef(depositId: string): string {
  return `${PROOF_REF_PREFIX}${depositId}`;
}

export function parseDepositProofRef(proofUrl?: string): string | null {
  return proofUrl && proofUrl.startsWith(PROOF_REF_PREFIX)
    ? proofUrl.slice(PROOF_REF_PREFIX.length)
    : null;
}

interface ApiDeposit {
  id: string;
  resident_id: string;
  resident_name: string;
  rt: string;
  estimated_volume_liters: number | null;
  volume_liters: number;
  submitted_at: string;
  confirmed_at: string | null;
  confirmed_by_id: string | null;
  confirmed_by_name: string | null;
  status: DepositStatus;
  resident_notes: string | null;
  admin_notes: string | null;
  proof_file_name: string;
  proof_url: string | null;
}

export function toOilDeposit(d: ApiDeposit): OilDeposit {
  return {
    id: d.id,
    residentId: d.resident_id,
    residentName: d.resident_name,
    rt: d.rt as RTCode,
    estimatedVolumeLiters: d.estimated_volume_liters ?? undefined,
    volumeLiters: Number(d.volume_liters) || 0,
    submittedAt: d.submitted_at,
    recordedAt: d.confirmed_at ?? d.submitted_at,
    confirmedAt: d.confirmed_at ?? undefined,
    confirmedById: d.confirmed_by_id ?? undefined,
    confirmedByName: d.confirmed_by_name ?? undefined,
    recordedById: d.confirmed_by_id ?? d.resident_id,
    recordedByName: d.confirmed_by_name ?? `Menunggu Konfirmasi Admin ${d.rt}`,
    status: d.status,
    residentNotes: d.resident_notes ?? undefined,
    adminNotes: d.admin_notes ?? undefined,
    notes: d.admin_notes ?? d.resident_notes ?? undefined,
    proofFileName: d.proof_file_name,
    proofUrl: d.proof_url ? depositProofRef(d.id) : undefined,
  };
}

export const MAX_PROOF_BYTES = 2 * 1024 * 1024;
export const ALLOWED_PROOF_TYPES = ["image/jpeg", "image/png", "image/webp"];

async function request<T>(
  token: string,
  path: string,
  init: RequestInit = {}
): Promise<T> {
  let res: Response;
  try {
    res = await fetch(`${API_BASE_URL}${path}`, {
      ...init,
      headers: {
        ...(init.headers || {}),
        Authorization: `Bearer ${token}`,
      },
    });
  } catch {
    throw new Error(
      "Tidak dapat terhubung ke server. Periksa koneksi internet Anda lalu coba lagi."
    );
  }

  const body = await res.json().catch(() => null);
  if (!res.ok) {
    const detail =
      body && typeof body.detail === "string"
        ? body.detail
        : "Permintaan ke server gagal. Silakan coba lagi.";
    throw new Error(detail);
  }
  return body as T;
}

export async function fetchDeposits(token: string): Promise<OilDeposit[]> {
  const rows = await request<ApiDeposit[]>(token, "/api/deposits");
  return rows.map(toOilDeposit);
}

export async function uploadProofFile(
  token: string,
  file: File
): Promise<{ proof_file_name: string; proof_path: string }> {
  if (!ALLOWED_PROOF_TYPES.includes(file.type)) {
    throw new Error("Foto bukti harus berformat JPG, PNG, atau WEBP.");
  }
  if (file.size > MAX_PROOF_BYTES) {
    throw new Error("Ukuran foto bukti maksimal 2 MB.");
  }
  const form = new FormData();
  form.append("file", file);
  return request(token, "/api/deposits/upload-proof", {
    method: "POST",
    body: form,
  });
}

export async function submitDeposit(
  token: string,
  payload: {
    proofFileName: string;
    proofPath: string;
    estimatedVolumeLiters?: number;
    residentNotes?: string;
  }
): Promise<OilDeposit> {
  const row = await request<ApiDeposit>(token, "/api/deposits/submit", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      proof_file_name: payload.proofFileName,
      proof_path: payload.proofPath,
      estimated_volume_liters: payload.estimatedVolumeLiters ?? null,
      resident_notes: payload.residentNotes?.trim() || null,
    }),
  });
  return toOilDeposit(row);
}

export async function confirmDeposit(
  token: string,
  depositId: string,
  payload: {
    actualVolumeLiters: number;
    status: "Terverifikasi" | "Perlu diperiksa";
    adminNotes?: string;
  }
): Promise<OilDeposit> {
  const row = await request<ApiDeposit>(
    token,
    `/api/deposits/${encodeURIComponent(depositId)}/confirm`,
    {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        actual_volume_liters: payload.actualVolumeLiters,
        status: payload.status,
        admin_notes: payload.adminNotes?.trim() || null,
      }),
    }
  );
  return toOilDeposit(row);
}

export async function correctDepositStatus(
  token: string,
  depositId: string,
  payload: {
    status: DepositStatus;
    reason: string;
    actualVolumeLiters?: number;
  }
): Promise<OilDeposit> {
  const row = await request<ApiDeposit>(
    token,
    `/api/deposits/${encodeURIComponent(depositId)}/status`,
    {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        status: payload.status,
        reason: payload.reason.trim(),
        actual_volume_liters: payload.actualVolumeLiters ?? null,
      }),
    }
  );
  return toOilDeposit(row);
}

export async function fetchProofSignedUrl(
  token: string,
  depositId: string
): Promise<string> {
  const res = await request<{ signed_url: string }>(
    token,
    `/api/deposits/${encodeURIComponent(depositId)}/proof-url`
  );
  return res.signed_url;
}

