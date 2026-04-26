"""Ticket creation and weight capture logic."""
from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from weighmaster.database.connection import get_session
from weighmaster.database.models import Commodity, User, WeighTicket
from weighmaster.config import MAX_WEIGHT_KG, TICKET_PREFIX, TICKET_ZERO_PAD

log = logging.getLogger(__name__)


class WeighingError(Exception):
    pass


@dataclass
class TicketSummary:
    id: int
    ticket_number: str
    vehicle_plate: str
    driver_name: str
    company_name: str
    commodity_name: str
    deduction_kg: float
    tare_weight: Optional[float]
    gross_weight: Optional[float]
    net_weight: Optional[float]
    tare_datetime: Optional[datetime]
    gross_datetime: Optional[datetime]
    tare_source: str
    gross_source: Optional[str]
    status: str
    is_void: bool
    void_reason: Optional[str]
    operator_id: int
    notes: Optional[str]
    created_at: datetime


def _next_ticket_number(session, prefix: str) -> str:
    today = datetime.now().strftime("%Y%m%d")
    pattern = f"{prefix}-{today}-%"
    count = (
        session.query(WeighTicket)
        .filter(WeighTicket.ticket_number.like(pattern))
        .count()
    )
    seq = str(count + 1).zfill(TICKET_ZERO_PAD)
    return f"{prefix}-{today}-{seq}"


def capture_tare(
    operator: User,
    vehicle_plate: str,
    driver_name: str,
    commodity_id: int,
    company_name: str,
    weight_kg: float,
    source: str = "auto",
    notes: str = "",
) -> TicketSummary:
    from weighmaster.services import audit_service
    from weighmaster.database.models import Company

    if weight_kg <= 0:
        raise WeighingError("Tare weight must be greater than zero — check scale zeroing")
    if weight_kg > MAX_WEIGHT_KG:
        raise WeighingError(f"Weight {weight_kg:.2f} kg exceeds maximum {MAX_WEIGHT_KG:.2f} kg")

    with get_session() as session:
        company = session.query(Company).first()
        prefix = company.ticket_prefix if company else TICKET_PREFIX
        commodity = session.query(Commodity).filter_by(id=commodity_id, is_active=True).first()
        if commodity is None:
            raise WeighingError("Commodity not found")

        ticket_number = _next_ticket_number(session, prefix)
        ticket = WeighTicket(
            ticket_number=ticket_number,
            vehicle_plate=vehicle_plate.strip().upper(),
            driver_name=driver_name.strip(),
            company_name=company_name.strip(),
            commodity_id=commodity_id,
            commodity_name=commodity.name_en,
            deduction_kg=commodity.deduction_kg,
            tare_weight=weight_kg,
            tare_datetime=datetime.now(),
            tare_source=source,
            operator_id=operator.id,
            notes=notes.strip() or None,
            status="tare_captured",
        )
        session.add(ticket)
        session.flush()
        ticket_id = ticket.id
        ticket_no = ticket.ticket_number

    audit_service.log_action(
        operator, "TICKET_CREATE_TARE", "WeighTicket", entity_id=ticket_id,
        details={"ticket_number": ticket_no, "plate": vehicle_plate, "tare_kg": weight_kg},
    )
    if source == "manual":
        audit_service.log_action(
            operator, "TICKET_MANUAL_WEIGHT", "WeighTicket", entity_id=ticket_id,
            details={"stage": "tare", "weight_kg": weight_kg},
        )

    with get_session() as session:
        t = session.query(WeighTicket).filter_by(id=ticket_id).first()
        return _to_summary(t)


def capture_gross(
    operator: User,
    ticket_id: int,
    weight_kg: float,
    source: str = "auto",
) -> TicketSummary:
    from weighmaster.services import audit_service

    with get_session() as session:
        ticket = session.query(WeighTicket).filter_by(id=ticket_id).first()
        if ticket is None:
            raise WeighingError("Ticket not found")
        if ticket.status != "tare_captured":
            raise WeighingError("Ticket is not awaiting gross weight")
        if ticket.is_void:
            raise WeighingError("Cannot capture gross on a voided ticket")
        if weight_kg <= ticket.tare_weight:
            raise WeighingError(
                f"Gross weight ({weight_kg:.2f} kg) must be greater than tare ({ticket.tare_weight:.2f} kg)"
            )
        if weight_kg > MAX_WEIGHT_KG:
            raise WeighingError(f"Weight {weight_kg:.2f} kg exceeds maximum {MAX_WEIGHT_KG:.2f} kg")

        net = weight_kg - ticket.tare_weight - ticket.deduction_kg
        ticket.gross_weight = weight_kg
        ticket.gross_datetime = datetime.now()
        ticket.gross_source = source
        ticket.net_weight = net
        ticket.status = "complete"

    audit_service.log_action(
        operator, "TICKET_CAPTURE_GROSS", "WeighTicket", entity_id=ticket_id,
        details={"gross_kg": weight_kg, "net_kg": net},
    )
    if source == "manual":
        audit_service.log_action(
            operator, "TICKET_MANUAL_WEIGHT", "WeighTicket", entity_id=ticket_id,
            details={"stage": "gross", "weight_kg": weight_kg},
        )

    with get_session() as session:
        t = session.query(WeighTicket).filter_by(id=ticket_id).first()
        return _to_summary(t)


def void_ticket(
    admin: User,
    ticket_id: int,
    reason: str,
) -> None:
    from weighmaster.services import audit_service
    if not reason.strip():
        raise WeighingError("Void reason is required")

    with get_session() as session:
        ticket = session.query(WeighTicket).filter_by(id=ticket_id).first()
        if ticket is None:
            raise WeighingError("Ticket not found")
        if ticket.is_void:
            raise WeighingError("Ticket is already voided")
        ticket.is_void = True
        ticket.status = "void"
        ticket.void_reason = reason.strip()
        ticket.voided_by = admin.id
        ticket.void_datetime = datetime.now()

    audit_service.log_action(
        admin, "TICKET_VOID", "WeighTicket", entity_id=ticket_id,
        details={"reason": reason},
    )


def get_ticket(ticket_id: int) -> Optional[TicketSummary]:
    with get_session() as session:
        t = session.query(WeighTicket).filter_by(id=ticket_id).first()
        return _to_summary(t) if t else None


def get_pending_tickets() -> list[TicketSummary]:
    with get_session() as session:
        tickets = (
            session.query(WeighTicket)
            .filter_by(status="tare_captured", is_void=False)
            .order_by(WeighTicket.tare_datetime.asc())
            .all()
        )
        return [_to_summary(t) for t in tickets]


def get_ticket_history(
    date_from: Optional[datetime] = None,
    date_to: Optional[datetime] = None,
    search: str = "",
    commodity_id: Optional[int] = None,
    status: Optional[str] = None,
    operator_id: Optional[int] = None,
    limit: int = 50,
    offset: int = 0,
) -> tuple[list[TicketSummary], int]:
    with get_session() as session:
        q = session.query(WeighTicket)
        if date_from:
            q = q.filter(WeighTicket.created_at >= date_from)
        if date_to:
            q = q.filter(WeighTicket.created_at <= date_to)
        if search:
            like = f"%{search}%"
            q = q.filter(
                WeighTicket.vehicle_plate.ilike(like)
                | WeighTicket.ticket_number.ilike(like)
                | WeighTicket.driver_name.ilike(like)
            )
        if commodity_id:
            q = q.filter(WeighTicket.commodity_id == commodity_id)
        if status and status != "all":
            if status == "void":
                q = q.filter(WeighTicket.is_void == True)
            else:
                q = q.filter(WeighTicket.status == status, WeighTicket.is_void == False)
        if operator_id:
            q = q.filter(WeighTicket.operator_id == operator_id)

        total = q.count()
        tickets = q.order_by(WeighTicket.created_at.desc()).offset(offset).limit(limit).all()
        return [_to_summary(t) for t in tickets], total


def get_todays_kpis(operator_id: Optional[int] = None) -> dict:
    from datetime import date
    with get_session() as session:
        today_start = datetime.combine(date.today(), datetime.min.time())
        q = session.query(WeighTicket).filter(
            WeighTicket.created_at >= today_start,
            WeighTicket.is_void == False,
        )
        if operator_id:
            q = q.filter(WeighTicket.operator_id == operator_id)
        tickets = q.all()
        total = len(tickets)
        complete = [t for t in tickets if t.status == "complete"]
        pending = [t for t in tickets if t.status == "tare_captured"]
        net_sum = sum(t.net_weight or 0.0 for t in complete)
        return {
            "total_tickets": total,
            "net_weight_kg": net_sum,
            "pending_count": len(pending),
            "complete_count": len(complete),
        }


def _to_summary(t: WeighTicket) -> TicketSummary:
    return TicketSummary(
        id=t.id,
        ticket_number=t.ticket_number,
        vehicle_plate=t.vehicle_plate,
        driver_name=t.driver_name,
        company_name=t.company_name,
        commodity_name=t.commodity_name,
        deduction_kg=t.deduction_kg,
        tare_weight=t.tare_weight,
        gross_weight=t.gross_weight,
        net_weight=t.net_weight,
        tare_datetime=t.tare_datetime,
        gross_datetime=t.gross_datetime,
        tare_source=t.tare_source,
        gross_source=t.gross_source,
        status=t.status,
        is_void=t.is_void,
        void_reason=t.void_reason,
        operator_id=t.operator_id,
        notes=t.notes,
        created_at=t.created_at,
    )
