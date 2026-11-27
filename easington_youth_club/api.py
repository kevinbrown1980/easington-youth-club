"""Register API for the frappe-ui front end."""

import frappe
from frappe import _
from frappe.utils import flt, getdate, today


@frappe.whitelist()
def get_sessions(limit: int = 12) -> list[dict]:
	"""Recent sessions, newest first, for the session picker."""
	sessions = frappe.get_all(
		"Club Session",
		fields=[
			"name",
			"session_type",
			"date",
			"start_time",
			"fee_per_attendee",
			"expected_attendance",
			"cash_counted",
			"banked_date",
		],
		order_by="date desc, start_time desc",
		limit=int(limit),
	)
	for row in sessions:
		row["is_today"] = getdate(row.date) == getdate(today())
	return sessions


@frappe.whitelist()
def get_register(session: str) -> dict:
	"""Everything the register screen needs for one session."""
	doc = frappe.get_doc("Club Session", session)
	doc.check_permission("read")

	rows = [
		{
			"member": row.member,
			"member_name": row.member_name,
			"age_band": row.age_band,
			"status": row.status,
			"fee_due": flt(row.fee_due),
			"paid": bool(row.paid),
			"check_in_time": str(row.check_in_time or ""),
			"check_out_time": str(row.check_out_time or ""),
			"collected_by": row.collected_by or "",
		}
		for row in doc.attendance
	]

	on_register = {row["member"] for row in rows}
	candidates = frappe.get_all(
		"Member",
		filters={"status": "Active"},
		fields=["name", "full_name", "age_band"],
		order_by="full_name asc",
	)
	candidates = [m for m in candidates if m.name not in on_register]

	return {
		"session": {
			"name": doc.name,
			"session_type": doc.session_type,
			"date": str(doc.date),
			"start_time": str(doc.start_time or ""),
			"end_time": str(doc.end_time or ""),
			"fee": flt(doc.fee_per_attendee),
			"cash_counted": flt(doc.cash_counted) if doc.cash_counted is not None else None,
			"float_amount": flt(doc.float_amount or 0),
			"banked_date": str(doc.banked_date or ""),
			"notes": doc.notes or "",
		},
		"rows": rows,
		"candidates": candidates,
	}


@frappe.whitelist()
def save_register(session: str, rows, cash_counted=None) -> dict:
	"""Replace the register for a session and record the cash counted."""
	doc = frappe.get_doc("Club Session", session)
	doc.check_permission("write")

	if isinstance(rows, str):
		rows = frappe.parse_json(rows)

	doc.attendance = []
	for row in rows or []:
		doc.append(
			"attendance",
			{
				"member": row.get("member"),
				"status": row.get("status") or "Present",
				"fee_due": flt(row.get("fee_due")),
				"paid": 1 if row.get("paid") else 0,
				"check_in_time": row.get("check_in_time") or None,
				"check_out_time": row.get("check_out_time") or None,
				"collected_by": row.get("collected_by") or None,
			},
		)

	if cash_counted in ("", None):
		doc.cash_counted = None
	else:
		doc.cash_counted = flt(cash_counted)
		if not doc.counted_by:
			doc.counted_by = frappe.session.user

	doc.save()

	return {
		"session": doc.name,
		"expected_attendance": doc.expected_attendance,
		"expected_takings": flt(doc.expected_takings),
		"variance": flt(doc.variance) if doc.variance is not None else None,
		"message": _("Register saved"),
	}
