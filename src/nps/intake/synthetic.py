"""Uploads with faces that are provably synthetic (decided 2026-12-07).

The upload gate rejects every image with a face, because a photo of a real
person (above all a real child) must never enter the system. An AI-generated
face cannot be told apart from a real one by looking, and detectors for
"AI-made" are unreliable, so a face is let through only on proof of origin:

Stage 1, own images: the exact file or its exact pixels are recorded in our
  audit chain as a variant or version this pipeline generated, and a human
  approved that variant. -> accepted. An own image no human has approved yet
  -> a human decides. Blocked or rejected own images stay rejected.
Stage 2, other AI tools: the file carries C2PA Content Credentials whose
  signature is intact AND chains to a recognised trust list ("Trusted"), and
  whose source type is purely AI-generated (trainedAlgorithmicMedia; not a
  composite, which may contain a photo). -> a human decides; never accepted
  automatically. A test or self-made certificate ("Valid") is not enough.

Everything else with a face stays rejected. A user's statement "this is AI"
is not proof and is not asked for.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

from PIL import Image

from nps.audit.chain import AuditLog
from nps.core.hashing import sha256_image
from nps.core.models import AssetState
from nps.intake.upload import UploadDecision, UploadVerdict
from nps.state import read_campaign

AI_SOURCE_TYPE = "http://cv.iptc.org/newscodes/digitalsourcetype/trainedAlgorithmicMedia"
TRUSTED_STATE = "Trusted"

_APPROVED_STATES = {AssetState.APPROVED, AssetState.SEALED}
_PENDING_STATES = {AssetState.IN_REVIEW, AssetState.GENERATED}


@dataclass(frozen=True)
class OwnImage:
    campaign_id: str
    asset_id: str
    state: str  # asset state, or "version"
    approved: bool
    pending: bool

    def as_dict(self) -> dict[str, Any]:
        return {"campaign_id": self.campaign_id, "asset_id": self.asset_id, "state": self.state}


class OwnImageIndex:
    """Hashes of every image this pipeline generated, read from the verified chain."""

    def __init__(self, log: AuditLog) -> None:
        self._by_hash: dict[str, OwnImage] = {}
        campaigns: list[str] = []
        for entry in log.verify():
            if entry.campaign_id not in campaigns:
                campaigns.append(entry.campaign_id)
        for campaign_id in campaigns:
            state = read_campaign(log, campaign_id)
            for shooting in state.shootings.values():
                for motif in shooting.motifs.values():
                    for variant in motif.variants:
                        if variant.composed_sha256:
                            self._add(
                                variant.composed_sha256,
                                OwnImage(
                                    campaign_id,
                                    variant.asset_id,
                                    variant.state.value,
                                    approved=variant.state in _APPROVED_STATES,
                                    pending=variant.state in _PENDING_STATES,
                                ),
                            )
                    for version in motif.versions:
                        own = OwnImage(campaign_id, version.asset_id, "version", approved=True, pending=False)
                        self._add(version.final_sha256, own)
                        self._add(version.final_pixels_sha256, own)

    def _add(self, digest: str, own: OwnImage) -> None:
        # An approved record wins over a pending one for the same pixels.
        known = self._by_hash.get(digest)
        if known is None or (own.approved and not known.approved):
            self._by_hash[digest] = own

    def lookup(self, file_sha256: str, pixels_sha256: str | None) -> OwnImage | None:
        return self._by_hash.get(file_sha256) or (self._by_hash.get(pixels_sha256) if pixels_sha256 else None)


def _pixel_hashes(path: Path) -> list[str]:
    """Pixel hashes as stored by the pipeline (RGB), plus the file's own mode."""
    with Image.open(path) as image:
        image.load()
        hashes = [sha256_image(image)]
        if image.mode != "RGB":
            hashes.append(sha256_image(image.convert("RGB")))
    return hashes


CredentialReader = Callable[[Path], Any]  # returns an object like CredentialReport, or None


def read_file_credentials(path: Path) -> Any:
    from nps.provenance.c2pa_sign import read_credentials

    return read_credentials(Path(path).read_bytes(), mime=_mime_for(path))


def _mime_for(path: Path) -> str:
    return {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".webp": "image/webp",
        ".avif": "image/avif",
        ".heic": "image/heic",
        ".tif": "image/tiff",
        ".tiff": "image/tiff",
    }.get(Path(path).suffix.lower(), "image/png")


def review_face_rejection(
    verdict: UploadVerdict,
    path: Path,
    file_sha256: str,
    index: OwnImageIndex,
    credential_reader: CredentialReader = read_file_credentials,
) -> UploadVerdict:
    """Re-decide an upload the gate rejected for faces, on proof of synthetic origin.

    Any other rejection (unreadable file, detector failure) is returned unchanged.
    """
    if verdict.decision is not UploadDecision.REJECTED or not verdict.details.get("faces"):
        return verdict

    try:
        pixels = _pixel_hashes(path)
    except Exception:  # noqa: BLE001 - unreadable here means no proof
        pixels = []
    own = index.lookup(file_sha256, None)
    for digest in pixels:
        own = own or index.lookup("", digest)
    if own is not None:
        details = {**verdict.details, "synthetic_proof": "own_audit_chain", "own_image": own.as_dict()}
        if own.approved:
            return UploadVerdict(
                UploadDecision.ACCEPTED,
                ("face is synthetic: image generated and approved in this pipeline",),
                details,
            )
        if own.pending:
            return UploadVerdict(
                UploadDecision.NEEDS_REVIEW,
                ("face is synthetic (own image), but no human has approved that image yet",),
                details,
            )
        return UploadVerdict(
            UploadDecision.REJECTED,
            (f"own image, but it was {own.state}",),
            details,
        )

    try:
        report = credential_reader(path)
    except Exception as error:  # noqa: BLE001 - unreadable credentials are no proof
        return UploadVerdict(
            verdict.decision,
            verdict.reasons + (f"content credentials unreadable: {type(error).__name__}",),
            verdict.details,
        )
    if report is None:
        return verdict
    c2pa = {
        "state": report.state,
        "issuer": report.issuer,
        "common_name": report.common_name,
        "digital_source_type": report.digital_source_type,
    }
    details = {**verdict.details, "c2pa": c2pa}
    if report.state == TRUSTED_STATE and report.digital_source_type == AI_SOURCE_TYPE:
        return UploadVerdict(
            UploadDecision.NEEDS_REVIEW,
            (
                f"face; trusted content credentials from {report.common_name or report.issuer} "
                "say the image is AI-generated; a human must confirm",
            ),
            {**details, "synthetic_proof": "c2pa_trusted"},
        )
    why = "signer not on a trust list" if report.state != TRUSTED_STATE else "not marked as purely AI-generated"
    return UploadVerdict(verdict.decision, verdict.reasons + (f"content credentials are no proof: {why}",), details)
