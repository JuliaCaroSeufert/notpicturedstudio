"""Faces are let in only on proof of synthetic origin (intake/synthetic.py)."""

import io
import re
from types import SimpleNamespace

import pytest
from PIL import Image

from nps.engine.mock import MockEngine
from nps.intake.synthetic import AI_SOURCE_TYPE, OwnImageIndex, review_face_rejection
from nps.intake.upload import DetectorUploadGate, UploadDecision, UploadVerdict
from nps.pipeline import Pipeline
from nps.provenance.c2pa_sign import C2paConfig, C2paSigner, read_credentials
from nps.provenance.devcert import generate_dev_chain
from nps.safety.gate import MockOnlyGate
from tests.fakes import FakeFaces, FakePersons, open_upload_gate

C = "test-campaign"
FACE = [(1, 1, 9, 9)]
COMPOSITE = "http://cv.iptc.org/newscodes/digitalsourcetype/compositeWithTrainedAlgorithmicMedia"


def face_gate():
    return DetectorUploadGate(FakeFaces(FACE), FakePersons())


def work_with_shooting(tmp_path, brief, product):
    """A work folder with one generated shooting; returns (folder, records of motif 1)."""
    work = tmp_path / "work"
    pipe = Pipeline(work, MockEngine(), MockOnlyGate(), upload_gate=open_upload_gate())
    records = pipe.generate_shooting(brief, product)
    return work, pipe, [r for r in records if r.motif_id == records[0].motif_id]


def face_pipeline(work):
    return Pipeline(work, MockEngine(), MockOnlyGate(), upload_gate=face_gate())


def test_approved_own_image_with_face_is_accepted(tmp_path, brief, product):
    work, pipe, m1 = work_with_shooting(tmp_path, brief, product)
    version = pipe.approve_variant(C, m1[0].asset_id, "Julia")
    sha, verdict = face_pipeline(work).register_upload(C, version.path, purpose="reference", uploaded_by="Julia")
    assert verdict.decision is UploadDecision.ACCEPTED
    assert verdict.details["synthetic_proof"] == "own_audit_chain"
    assert face_pipeline(work).state(C).uploads[sha].usable


def test_own_image_survives_reencoding_of_the_same_pixels(tmp_path, brief, product):
    work, pipe, m1 = work_with_shooting(tmp_path, brief, product)
    version = pipe.approve_variant(C, m1[0].asset_id, "Julia")
    copy = tmp_path / "kopie.png"
    Image.open(version.path).convert("RGB").save(copy, optimize=True)  # other bytes, same pixels
    _, verdict = face_pipeline(work).register_upload(C, copy, purpose="reference", uploaded_by="Julia")
    assert verdict.decision is UploadDecision.ACCEPTED


def test_changed_own_image_is_no_longer_proof(tmp_path, brief, product):
    work, pipe, m1 = work_with_shooting(tmp_path, brief, product)
    version = pipe.approve_variant(C, m1[0].asset_id, "Julia")
    image = Image.open(version.path).convert("RGB")
    image.putpixel((0, 0), (1, 2, 3))
    changed = tmp_path / "geaendert.png"
    image.save(changed)
    _, verdict = face_pipeline(work).register_upload(C, changed, purpose="reference", uploaded_by="Julia")
    assert verdict.decision is UploadDecision.REJECTED


def test_own_image_not_yet_approved_goes_to_a_human(tmp_path, brief, product):
    work, _, m1 = work_with_shooting(tmp_path, brief, product)
    _, verdict = face_pipeline(work).register_upload(C, m1[1].path, purpose="reference", uploaded_by="Julia")
    assert verdict.decision is UploadDecision.NEEDS_REVIEW
    assert "no human has approved" in verdict.reasons[0]


def test_rejected_own_image_stays_rejected(tmp_path, brief, product):
    work, pipe, m1 = work_with_shooting(tmp_path, brief, product)
    pipe.reject_variant(C, m1[2].asset_id, "Julia", "Hand falsch")
    _, verdict = face_pipeline(work).register_upload(C, m1[2].path, purpose="reference", uploaded_by="Julia")
    assert verdict.decision is UploadDecision.REJECTED
    assert "rejected" in verdict.reasons[0]


def test_foreign_image_with_face_and_no_credentials_is_rejected(tmp_path):
    path = tmp_path / "fremd.png"
    Image.new("RGB", (32, 32), "gray").save(path)
    pipe = face_pipeline(tmp_path / "work")
    _, verdict = pipe.register_upload(C, path, purpose="reference", uploaded_by="Julia")
    assert verdict.decision is UploadDecision.REJECTED
    assert not (tmp_path / "work" / "uploads").exists()


# -- stage 2: content credentials of other AI tools ---------------------------


def rejected_for_face():
    return UploadVerdict(UploadDecision.REJECTED, ("1 face(s) found",), {"faces": 1, "persons": 0})


def reader(state, source):
    report = SimpleNamespace(state=state, issuer="Example AI", common_name="Example Signer", digital_source_type=source)
    return lambda path: report


@pytest.fixture
def foreign(tmp_path):
    path = tmp_path / "fremd.png"
    Image.new("RGB", (32, 32), "gray").save(path)
    return path


@pytest.fixture
def empty_index(tmp_path):
    from nps.audit.chain import AuditLog

    return OwnImageIndex(AuditLog(tmp_path / "audit.jsonl"))


def test_trusted_ai_credentials_go_to_a_human_never_straight_in(foreign, empty_index):
    verdict = review_face_rejection(rejected_for_face(), foreign, "x", empty_index, reader("Trusted", AI_SOURCE_TYPE))
    assert verdict.decision is UploadDecision.NEEDS_REVIEW
    assert verdict.details["synthetic_proof"] == "c2pa_trusted"
    assert verdict.details["c2pa"]["common_name"] == "Example Signer"


@pytest.mark.parametrize(
    "state, source, why",
    [
        ("Valid", AI_SOURCE_TYPE, "trust list"),  # self-made or test certificate
        ("Invalid", AI_SOURCE_TYPE, "trust list"),
        ("Trusted", COMPOSITE, "purely AI"),  # may contain a photo
        ("Trusted", None, "purely AI"),
    ],
)
def test_credentials_that_are_no_proof_keep_the_rejection(foreign, empty_index, state, source, why):
    verdict = review_face_rejection(rejected_for_face(), foreign, "x", empty_index, reader(state, source))
    assert verdict.decision is UploadDecision.REJECTED
    assert why in verdict.reasons[-1]


def test_unreadable_credentials_keep_the_rejection(foreign, empty_index):
    def broken(path):
        raise ValueError("kaputt")

    verdict = review_face_rejection(rejected_for_face(), foreign, "x", empty_index, broken)
    assert verdict.decision is UploadDecision.REJECTED


def test_other_rejections_are_not_reopened(foreign, empty_index):
    failed = UploadVerdict(UploadDecision.REJECTED, ("detector failed: X",))
    called = []
    verdict = review_face_rejection(failed, foreign, "x", empty_index, lambda p: called.append(p))
    assert verdict is failed and not called


def test_accepted_and_review_verdicts_pass_unchanged(foreign, empty_index):
    for decision in (UploadDecision.ACCEPTED, UploadDecision.NEEDS_REVIEW):
        verdict = UploadVerdict(decision, (), {"faces": 0})
        assert review_face_rejection(verdict, foreign, "x", empty_index) is verdict


def test_signature_reaches_trusted_only_with_its_root_as_trust_anchor():
    chain, key = generate_dev_chain()
    signer = C2paSigner(C2paConfig(cert_chain_pem=chain, private_key_pem=key))
    buffer = io.BytesIO()
    Image.new("RGB", (64, 64), "gray").save(buffer, "PNG")
    signed = signer.sign_png(buffer.getvalue(), title="t.png", asset={"asset_id": "a"})
    root = re.findall(rb"-----BEGIN CERTIFICATE-----.+?-----END CERTIFICATE-----\n?", chain, re.S)[-1]
    assert read_credentials(signed, trust_anchors_pem="").state == "Valid"
    assert read_credentials(signed, trust_anchors_pem=root.decode()).state == "Trusted"
