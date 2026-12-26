"""Authenticated, strictly owner-scoped private Evidence Organiser routes."""
import uuid
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.api.deps import get_current_user, verify_csrf
from app.core.config import Settings, get_settings
from app.core.security import utc_now
from app.db.session import get_db
from app.models import EvidenceFile, Incident, IncidentEvent, User
from app.schemas import EvidenceNoteCreate, EvidencePublic
from app.services.evidence_storage import (
    delete_evidence_blob,
    resolve_evidence_path,
    save_private_evidence,
)

router = APIRouter(tags=["evidence"])


def _verify_incident_owner(db: Session, incident_id: str, user_id: str) -> Incident:
    inc = db.scalar(select(Incident).where(Incident.id == incident_id, Incident.owner_id == user_id))
    if not inc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Incident not found.")
    return inc


@router.get("/evidence", response_model=list[EvidencePublic])
def list_all_my_evidence(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[EvidencePublic]:
    rows = db.scalars(
        select(EvidenceFile)
        .where(EvidenceFile.owner_id == user.id)
        .order_by(EvidenceFile.created_at.desc())
    ).all()
    return [EvidencePublic.model_validate(r) for r in rows]


@router.post(
    "/incidents/{incident_id}/evidence/upload",
    response_model=EvidencePublic,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_csrf)],
)
async def upload_evidence_file(
    incident_id: str,
    file: UploadFile = File(...),
    evidence_type: str = Form("screenshot"),
    description: str = Form(""),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> EvidencePublic:
    incident = _verify_incident_owner(db, incident_id, user.id)
    original_name, stored_name, content_type, size_bytes, sha256_hex = await save_private_evidence(file, settings)

    evidence = EvidenceFile(
        incident_id=incident.id,
        owner_id=user.id,
        evidence_type=evidence_type[:48],
        original_filename=original_name,
        stored_filename=stored_name,
        content_type=content_type,
        file_size_bytes=size_bytes,
        sha256_hash=sha256_hex,
        description=description.strip()[:2000] if description else None,
        scan_status="unchecked_local_dev",
    )
    db.add(evidence)
    db.add(
        IncidentEvent(
            incident_id=incident.id,
            owner_id=user.id,
            event_type="evidence_added",
            title=f"Evidence uploaded: {original_name}",
            details=f"Type: {evidence_type} · Size: {size_bytes} bytes · SHA-256 recorded.",
            event_time=utc_now(),
            is_auto_generated=True,
        )
    )
    db.commit()
    db.refresh(evidence)
    return EvidencePublic.model_validate(evidence)


@router.post(
    "/incidents/{incident_id}/evidence/note",
    response_model=EvidencePublic,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_csrf)],
)
def add_evidence_reference(
    incident_id: str,
    payload: EvidenceNoteCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> EvidencePublic:
    """Record non-file evidence such as UTR/transaction refs, URLs, or acknowledgement numbers."""
    incident = _verify_incident_owner(db, incident_id, user.id)
    evidence = EvidenceFile(
        incident_id=incident.id,
        owner_id=user.id,
        evidence_type=payload.evidence_type,
        original_filename=payload.title.strip(),
        stored_filename=f"note:{uuid.uuid4().hex}",
        content_type="text/reference",
        file_size_bytes=0,
        sha256_hash=None,
        reference_value=payload.reference_value.strip(),
        description=payload.description.strip() if payload.description else None,
        scan_status="not_applicable",
    )
    db.add(evidence)
    db.add(
        IncidentEvent(
            incident_id=incident.id,
            owner_id=user.id,
            event_type="evidence_added",
            title=f"Reference recorded: {payload.title.strip()}",
            details=f"Type: {payload.evidence_type.replace('_', ' ')}",
            event_time=utc_now(),
            is_auto_generated=True,
        )
    )
    db.commit()
    db.refresh(evidence)
    return EvidencePublic.model_validate(evidence)


@router.get("/evidence/{evidence_id}/download")
def download_evidence(
    evidence_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
):
    ev = db.scalar(
        select(EvidenceFile).where(EvidenceFile.id == evidence_id, EvidenceFile.owner_id == user.id)
    )
    if not ev:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Evidence item not found.")
    if ev.stored_filename.startswith("note:"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="This item is a text reference, not a downloadable file.")

    file_path = resolve_evidence_path(ev.stored_filename, settings)
    if not file_path.exists():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Stored file is unavailable.")

    return FileResponse(
        path=str(file_path),
        media_type="application/octet-stream",
        filename=ev.original_filename,
        headers={"X-Content-Type-Options": "nosniff"},
    )


@router.delete("/evidence/{evidence_id}", status_code=status.HTTP_200_OK, dependencies=[Depends(verify_csrf)])
def delete_evidence(
    evidence_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> dict:
    ev = db.scalar(
        select(EvidenceFile).where(EvidenceFile.id == evidence_id, EvidenceFile.owner_id == user.id)
    )
    if not ev:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Evidence item not found.")
    delete_evidence_blob(ev.stored_filename, settings)
    db.delete(ev)
    db.commit()
    return {"message": "Evidence item deleted."}
