"""Query and aggregate data for all reports."""
from __future__ import annotations

from datetime import datetime, date, timedelta
from typing import Optional

from weighmaster.database.connection import get_session
from weighmaster.database.models import WeighTicket, Commodity, User


def daily_summary(target_date: date) -> list[dict]:
    start = datetime.combine(target_date, datetime.min.time())
    end = datetime.combine(target_date, datetime.max.time())
    with get_session() as session:
        tickets = (
            session.query(WeighTicket)
            .filter(
                WeighTicket.created_at >= start,
                WeighTicket.created_at <= end,
                WeighTicket.is_void == False,
                WeighTicket.status == "complete",
            )
            .all()
        )
        by_commodity: dict[str, dict] = {}
        for t in tickets:
            key = t.commodity_name
            if key not in by_commodity:
                by_commodity[key] = {"commodity": key, "count": 0, "net_kg": 0.0}
            by_commodity[key]["count"] += 1
            by_commodity[key]["net_kg"] += t.net_weight or 0.0
        return sorted(by_commodity.values(), key=lambda x: x["net_kg"], reverse=True)


def vehicle_report(plate: str, date_from: Optional[date] = None, date_to: Optional[date] = None) -> list[dict]:
    with get_session() as session:
        q = session.query(WeighTicket).filter(WeighTicket.vehicle_plate == plate.upper())
        if date_from:
            q = q.filter(WeighTicket.created_at >= datetime.combine(date_from, datetime.min.time()))
        if date_to:
            q = q.filter(WeighTicket.created_at <= datetime.combine(date_to, datetime.max.time()))
        tickets = q.order_by(WeighTicket.created_at.desc()).all()
        return [_ticket_dict(t) for t in tickets]


def commodity_report(date_from: date, date_to: date) -> list[dict]:
    start = datetime.combine(date_from, datetime.min.time())
    end = datetime.combine(date_to, datetime.max.time())
    with get_session() as session:
        tickets = (
            session.query(WeighTicket)
            .filter(
                WeighTicket.created_at >= start,
                WeighTicket.created_at <= end,
                WeighTicket.is_void == False,
                WeighTicket.status == "complete",
            )
            .all()
        )
        by_commodity: dict[str, dict] = {}
        for t in tickets:
            key = t.commodity_name
            if key not in by_commodity:
                by_commodity[key] = {"commodity": key, "count": 0, "net_kg": 0.0}
            by_commodity[key]["count"] += 1
            by_commodity[key]["net_kg"] += t.net_weight or 0.0
        return sorted(by_commodity.values(), key=lambda x: x["net_kg"], reverse=True)


def operator_activity(date_from: date, date_to: date) -> list[dict]:
    start = datetime.combine(date_from, datetime.min.time())
    end = datetime.combine(date_to, datetime.max.time())
    with get_session() as session:
        tickets = (
            session.query(WeighTicket, User.full_name)
            .join(User, WeighTicket.operator_id == User.id)
            .filter(
                WeighTicket.created_at >= start,
                WeighTicket.created_at <= end,
                WeighTicket.is_void == False,
            )
            .all()
        )
        by_op: dict[int, dict] = {}
        for t, name in tickets:
            if t.operator_id not in by_op:
                by_op[t.operator_id] = {
                    "operator": name, "count": 0, "net_kg": 0.0, "complete": 0
                }
            by_op[t.operator_id]["count"] += 1
            if t.status == "complete":
                by_op[t.operator_id]["complete"] += 1
                by_op[t.operator_id]["net_kg"] += t.net_weight or 0.0
        return sorted(by_op.values(), key=lambda x: x["count"], reverse=True)


def full_export(date_from: date, date_to: date) -> list[dict]:
    start = datetime.combine(date_from, datetime.min.time())
    end = datetime.combine(date_to, datetime.max.time())
    with get_session() as session:
        tickets = (
            session.query(WeighTicket)
            .filter(WeighTicket.created_at >= start, WeighTicket.created_at <= end)
            .order_by(WeighTicket.created_at.asc())
            .all()
        )
        return [_ticket_dict(t) for t in tickets]


def admin_kpis() -> dict:
    from datetime import date as dt
    today = dt.today()
    return {
        "daily": daily_summary(today),
        **_summary_stats(today),
    }


def _summary_stats(target_date: date) -> dict:
    start = datetime.combine(target_date, datetime.min.time())
    end = datetime.combine(target_date, datetime.max.time())
    with get_session() as session:
        all_today = (
            session.query(WeighTicket)
            .filter(WeighTicket.created_at >= start, WeighTicket.created_at <= end)
            .all()
        )
        complete = [t for t in all_today if t.status == "complete" and not t.is_void]
        voided = [t for t in all_today if t.is_void]
        pending = [t for t in all_today if t.status == "tare_captured" and not t.is_void]
        net_sum = sum(t.net_weight or 0.0 for t in complete)
        return {
            "total_today": len(all_today),
            "complete_today": len(complete),
            "voided_today": len(voided),
            "pending_today": len(pending),
            "net_kg_today": net_sum,
        }


def _ticket_dict(t: WeighTicket) -> dict:
    return {
        "ticket_number": t.ticket_number,
        "vehicle_plate": t.vehicle_plate,
        "driver_name": t.driver_name,
        "company_name": t.company_name,
        "commodity": t.commodity_name,
        "tare_kg": t.tare_weight,
        "gross_kg": t.gross_weight,
        "deduction_kg": t.deduction_kg,
        "net_kg": t.net_weight,
        "tare_datetime": t.tare_datetime,
        "gross_datetime": t.gross_datetime,
        "status": t.status,
        "is_void": t.is_void,
        "void_reason": t.void_reason,
        "created_at": t.created_at,
    }
