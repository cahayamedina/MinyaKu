from typing import Literal, Optional
from pydantic import BaseModel, Field

DepositStatusType = Literal[
    "Menunggu konfirmasi",
    "Terverifikasi",
    "Perlu diperiksa",
]


class SubmitDepositRequest(BaseModel):
    """
    FR-03: Alur pengajuan setoran oleh Warga.
    Warga wajib mengunggah foto bukti minyak jelantah saat mengajukan setoran.
    Volume perkiraan warga bersifat opsional dan tidak otomatis menjadi volume resmi.
    """

    proof_file_name: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Nama berkas foto bukti setoran yang diunggah warga (Wajib)",
    )
    proof_path: str = Field(
        ...,
        min_length=1,
        max_length=500,
        description="Path berkas hasil POST /api/deposits/upload-proof (Wajib, harus milik akun pengaju)",
    )
    estimated_volume_liters: Optional[float] = Field(
        default=None,
        ge=0,
        le=1000,
        description="Volume perkiraan dari warga dalam liter (bila diperlukan)",
    )
    resident_notes: Optional[str] = Field(
        default=None,
        max_length=500,
        description="Catatan tambahan dari warga penyetor",
    )


class ConfirmDepositRequest(BaseModel):
    """
    FR-03 & Bab 5.2: Alur konfirmasi oleh Admin RT.
    Admin RT hanya memeriksa foto yang diunggah warga dan mengonfirmasi volume aktual
    serta status setoran; Admin RT tidak perlu mengunggah foto penyetoran.
    """

    actual_volume_liters: float = Field(
        ...,
        ge=0,
        le=1000,
        description="Volume aktual dalam liter yang diisi/dikonfirmasi oleh Admin RT",
    )
    status: Literal["Terverifikasi", "Perlu diperiksa"] = Field(
        default="Terverifikasi",
        description="Status hasil pemeriksaan Admin RT",
    )
    admin_notes: Optional[str] = Field(
        default=None,
        max_length=500,
        description="Catatan Admin RT (Wajib diisi bila status 'Perlu diperiksa')",
    )


class UpdateDepositStatusAuditRequest(BaseModel):
    """
    FR-03 & FR-04: Perubahan status atau koreksi setelah verifikasi wajib
    memiliki alasan dan jejak audit.
    """

    status: DepositStatusType
    actual_volume_liters: Optional[float] = Field(default=None, ge=0, le=1000)
    reason: str = Field(
        ...,
        min_length=3,
        max_length=500,
        description="Alasan perubahan status untuk jejak audit (Wajib)",
    )


class DepositResponse(BaseModel):
    id: str
    resident_id: str
    resident_name: str
    rt: str
    estimated_volume_liters: Optional[float] = None
    volume_liters: float = 0.0
    submitted_at: str
    confirmed_at: Optional[str] = None
    confirmed_by_id: Optional[str] = None
    confirmed_by_name: Optional[str] = None
    status: DepositStatusType
    resident_notes: Optional[str] = None
    admin_notes: Optional[str] = None
    proof_file_name: str
    proof_url: Optional[str] = None
