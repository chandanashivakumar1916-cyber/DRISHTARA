"""Authenticated, strictly owner-scoped Fraud Incident Manager & Timeline routes."""
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload
from app.api.deps import get_current_user, verify_csrf
from app.core.config import Settings, get_settings
from app.core.security import utc_now
from app.db.session import get_db
from app.models import Incident, IncidentEvent, User
from app.schemas import (
    EvidencePublic,
    IncidentCreate,
    IncidentDetail,
    IncidentEventCreate,
    IncidentEventPublic,
    IncidentSummary,
    IncidentUpdate,
)
from app.services.evidence_storage import delete_evidence_blob

router = APIRouter(prefix="/incidents", tags=["incidents"])


def _get_owned_incident(db: Session, incident_id: str, user_id: str, load_children: bool = False) -> Incident:
    stmt = select(Incident).where(Incident.id == incident_id, Incident.owner_id == user_id)
    if load_children:
        stmt = stmt.options(selectinload(Incident.events), selectinload(Incident.evidence_files))
    incident = db.scalar(stmt)
    if not incident:
        # Return 404 for both missing and non-owned records to avoid leaking record existence
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Incident not found.")
    return incident


def _to_summary(inc: Incident) -> IncidentSummary:
    return IncidentSummary(
        id=inc.id,
        title=inc.title,
        category=inc.category,
        incident_date=inc.incident_date,
        platform=inc.platform,
        amount_inr=float(inc.amount_inr) if inc.amount_inr is not None else None,
        status=inc.status,
        acknowledgement_ref=inc.acknowledgement_ref,
        created_at=inc.created_at,
        updated_at=inc.updated_at,
        evidence_count=len(inc.evidence_files),
        events_count=len(inc.events),
    )


def _to_detail(inc: Incident) -> IncidentDetail:
    return IncidentDetail(
        id=inc.id,
        title=inc.title,
        category=inc.category,
        incident_date=inc.incident_date,
        platform=inc.platform,
        description=inc.description,
        amount_inr=float(inc.amount_inr) if inc.amount_inr is not None else None,
        status=inc.status,
        actions_taken=inc.actions_taken,
        recommended_next_steps=inc.recommended_next_steps,
        acknowledgement_ref=inc.acknowledgement_ref,
        created_at=inc.created_at,
        updated_at=inc.updated_at,
        events=[IncidentEventPublic.model_validate(e) for e in inc.events],
        evidence_files=[EvidencePublic.model_validate(f) for f in inc.evidence_files],
    )


@router.get("", response_model=list[IncidentSummary])
def list_incidents(
    status_filter: str | None = Query(default=None, alias="status"),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[IncidentSummary]:
    stmt = (
        select(Incident)
        .where(Incident.owner_id == user.id)
        .options(selectinload(Incident.events), selectinload(Incident.evidence_files))
        .order_by(Incident.updated_at.desc())
    )
    if status_filter:
        stmt = stmt.where(Incident.status == status_filter)
    rows = db.scalars(stmt).all()
    return [_to_summary(row) for row in rows]


@router.post("", response_model=IncidentDetail, status_code=status.HTTP_201_CREATED, dependencies=[Depends(verify_csrf)])
def create_incident(
    payload: IncidentCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> IncidentDetail:
    incident = Incident(
        owner_id=user.id,
        title=payload.title.strip(),
        category=payload.category,
        incident_date=payload.incident_date,
        platform=payload.platform.strip() if payload.platform else None,
        description=payload.description.strip(),
        amount_inr=payload.amount_inr,
        status=payload.status,
        actions_taken=payload.actions_taken.strip() if payload.actions_taken else None,
        recommended_next_steps=payload.recommended_next_steps.strip() if payload.recommended_next_steps else None,
        acknowledgement_ref=payload.acknowledgement_ref.strip() if payload.acknowledgement_ref else None,
    )
    db.add(incident)
    db.flush()

    db.add(
        IncidentEvent(
            incident_id=incident.id,
            owner_id=user.id,
            event_type="status_change",
            title="Incident created",
            details=f"Logged with status '{incident.status}' under category '{incident.category.replace('_', ' ')}'.",
            event_time=utc_now(),
            is_auto_generated=True,
        )
    )
    db.commit()

    fresh = _get_owned_incident(db, incident.id, user.id, load_children=True)
    return _to_detail(fresh)


@router.get("/{incident_id}", response_model=IncidentDetail)
def get_incident(
    incident_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> IncidentDetail:
    incident = _get_owned_incident(db, incident_id, user.id, load_children=True)
    return _to_detail(incident)


@router.patch("/{incident_id}", response_model=IncidentDetail, dependencies=[Depends(verify_csrf)])
def update_incident(
    incident_id: str,
    payload: IncidentUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> IncidentDetail:
    incident = _get_owned_incident(db, incident_id, user.id, load_children=False)
    old_status = incident.status

    data = payload.model_dump(exclude_unset=True)
    for key, value in data.items():
        if isinstance(value, str):
            value = value.strip()
        setattr(incident, key, value)

    if "status" in data and data["status"] != old_status:
        db.add(
            IncidentEvent(
                incident_id=incident.id,
                owner_id=user.id,
                event_type="status_change",
                title=f"Status changed: {old_status} → {incident.status}",
                details="Automatically recorded when incident status was updated.",
                event_time=utc_now(),
                is_auto_generated=True,
            )
        )

    db.commit()
    fresh = _get_owned_incident(db, incident.id, user.id, load_children=True)
    return _to_detail(fresh)


@router.delete("/{incident_id}", status_code=status.HTTP_200_OK, dependencies=[Depends(verify_csrf)])
def delete_incident(
    incident_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> dict:
    incident = _get_owned_incident(db, incident_id, user.id, load_children=True)
    for ev in list(incident.evidence_files):
        delete_evidence_blob(ev.stored_filename, settings)
    db.delete(incident)
    db.commit()
    return {"message": "Incident and associated evidence records deleted."}


@router.post(
    "/{incident_id}/events",
    response_model=IncidentEventPublic,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_csrf)],
)
def add_timeline_event(
    incident_id: str,
    payload: IncidentEventCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> IncidentEventPublic:
    incident = _get_owned_incident(db, incident_id, user.id)
    event = IncidentEvent(
        incident_id=incident.id,
        owner_id=user.id,
        event_type=payload.event_type,
        title=payload.title.strip(),
        details=payload.details.strip() if payload.details else None,
        event_time=payload.event_time or utc_now(),
        is_auto_generated=False,
    )
    db.add(event)
    db.commit()
    db.refresh(event)
    return IncidentEventPublic.model_validate(event)
