from typing import Optional

from pydantic import BaseModel


class UploadProofResponse(BaseModel):
    proof_file_name: str
    proof_path: str


class SignedProofUrlResponse(BaseModel):
    signed_url: Optional[str] = None
    expires_in: Optional[int] = None
    proof_file_name: Optional[str] = None

