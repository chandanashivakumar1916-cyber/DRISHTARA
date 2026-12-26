"""User Dashboard summary & consolidated Timeline (real DB records only, ZERO fake stats)."""
from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload
from app.api.deps import get_current_user
from app.db.session import get_db
from app.models import EvidenceFile, Incident, IncidentEvent, User
from app.schemas import DashboardSummaryResponse, IncidentSummary

router = APIRouter(tags=["dashboard"])


@router.get("/dashboard/summary", response_model=DashboardSummaryResponse)
def get_dashboard_summary(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DashboardSummaryResponse:
    incidents = db.scalars(
        select(Incident)
        .where(Incident.owner_id == user.id)
        .options(selectinload(Incident.events), selectinload(Incident.evidence_files))
        .order_by(Incident.updated_at.desc())
    ).all()

    total_evidence = db.scalar(
        select(func.count(EvidenceFile.id)).where(EvidenceFile.owner_id == user.id)
    ) or 0

    recent_events_rows = db.execute(
        select(IncidentEvent, Incident.title)
        .join(Incident, IncidentEvent.incident_id == Incident.id)
        .where(IncidentEvent.owner_id == user.id)
        .order_by(IncidentEvent.event_time.desc())
        .limit(10)
    ).all()

    recent_incidents = [
        IncidentSummary(
            id=i.id,
            title=i.title,
            category=i.category,
            incident_date=i.incident_date,
            platform=i.platform,
            amount_inr=float(i.amount_inr) if i.amount_inr is not None else None,
            status=i.status,
            acknowledgement_ref=i.acknowledgement_ref,
            created_at=i.created_at,
            updated_at=i.updated_at,
            evidence_count=len(i.evidence_files),
            events_count=len(i.events),
        )
        for i in incidents[:5]
    ]

    recent_events = [
        {
            "id": ev.id,
            "incident_id": ev.incident_id,
            "incident_title": inc_title,
            "event_type": ev.event_type,
            "title": ev.title,
            "details": ev.details,
            "event_time": ev.event_time.isoformat(),
            "is_auto_generated": ev.is_auto_generated,
        }
        for ev, inc_title in recent_events_rows
    ]

    return DashboardSummaryResponse(
        total_incidents=len(incidents),
        open_incidents=sum(1 for i in incidents if i.status == "open"),
        investigating_incidents=sum(1 for i in incidents if i.status == "investigating"),
        reported_incidents=sum(1 for i in incidents if i.status == "reported"),
        resolved_incidents=sum(1 for i in incidents if i.status == "resolved"),
        total_evidence_items=int(total_evidence),
        recent_incidents=recent_incidents,
        recent_events=recent_events,
        is_new_account=(len(incidents) == 0 and total_evidence == 0),
        privacy_note="All statistics shown are calculated strictly from your private account records. No simulated counts are displayed.",
    )


@router.get("/timeline")
def get_consolidated_timeline(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[dict]:
    rows = db.execute(
        select(IncidentEvent, Incident.title, Incident.status)
        .join(Incident, IncidentEvent.incident_id == Incident.id)
        .where(IncidentEvent.owner_id == user.id)
        .order_by(IncidentEvent.event_time.desc())
    ).all()
    return [
        {
            "id": ev.id,
            "incident_id": ev.incident_id,
            "incident_title": inc_title,
            "incident_status": inc_status,
            "event_type": ev.event_type,
            "title": ev.title,
            "details": ev.details,
            "event_time": ev.event_time.isoformat(),
            "is_auto_generated": ev.is_auto_generated,
        }
        for ev, inc_title, inc_status in rows
    ]
