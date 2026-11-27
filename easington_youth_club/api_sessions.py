"""Sessions and the register."""

import frappe
from frappe import _
from frappe.utils import flt, getdate, today


@frappe.whitelist()
def get_sessions(limit: int = 40) -> list[dict]:
	sessions = frappe.get_all(
		"Club Session",
		fields=[
			"name",
			"session_type",
			"date",
			"start_time",
			"end_time",
			"fee_per_attendee",
			"expected_attendance",
			"cash_counted",
			"banked_date",
			"venue",
		],
		order_by="date desc, start_time desc",
		limit=int(limit),
	)
	for row in sessions:
		row["is_today"] = getdate(row.date) == getdate(today())
	return sessions


@frappe.whitelist()
def get_session_form_options() -> dict:
	settings = frappe.get_cached_doc("EYC Settings")
	meta = frappe.get_meta("Club Session")
	session_type = meta.get_field("session_type")
	types = [value for value in (session_type.options or "").split("\n") if value]

	leaders = frappe.get_all(
		"Has Role",
		filters={"role": ("in", ["Youth Club Leader", "Club Manager"]), "parenttype": "User"},
		fields=["parent"],
		distinct=True,
	)
	leader_ids = [row.parent for row in leaders]
	users = (
		frappe.get_all(
			"User",
			filters={"name": ("in", leader_ids), "enabled": 1},
			fields=["name", "full_name"],
			order_by="full_name asc",
		)
		if leader_ids
		else []
	)

	return {
		"types": types,
		"default_fee": flt(settings.default_session_fee),
		"default_venue": settings.address or "",
		"leaders": users,
		"today": today(),
	}


@frappe.whitelist(methods=["POST"])
def create_session(
	session_type: str,
	date: str,
	start_time: str = "",
	end_time: str = "",
	fee_per_attendee: float | None = None,
	venue: str = "",
	lead_leader: str = "",
	second_leader: str = "",
	notes: str = "",
) -> dict:
	if not (session_type and date):
		frappe.throw(_("Choose a session type and a date."))
	if date > today():
		frappe.throw(_("A register cannot be opened for a future date."))

	doc = frappe.get_doc(
		{
			"doctype": "Club Session",
			"session_type": session_type,
			"date": date,
			"start_time": start_time or None,
			"end_time": end_time or None,
			"venue": venue or None,
			"lead_leader": lead_leader or None,
			"second_leader": second_leader or None,
			"notes": notes or None,
		}
	)
	if fee_per_attendee is not None:
		doc.fee_per_attendee = flt(fee_per_attendee)
	doc.insert()

	return {
		"name": doc.name,
		"session_type": doc.session_type,
		"date": str(doc.date),
		"fee": flt(doc.fee_per_attendee),
	}


@frappe.whitelist(methods=["POST"])
def update_session(name: str, **fields) -> dict:
	doc = frappe.get_doc("Club Session", name)
	doc.check_permission("write")

	allowed = {
		"session_type",
		"date",
		"start_time",
		"end_time",
		"fee_per_attendee",
		"venue",
		"lead_leader",
		"second_leader",
		"notes",
	}
	old_fee = flt(doc.fee_per_attendee)

	for key, value in fields.items():
		if key in allowed:
			doc.set(key, value if value != "" else None)

	if flt(doc.fee_per_attendee) != old_fee:
		for row in doc.attendance:
			if row.status != "Absent" and flt(row.fee_due) == old_fee:
				row.fee_due = flt(doc.fee_per_attendee)

	doc.save()
	return {"name": doc.name, "fee": flt(doc.fee_per_attendee)}


@frappe.whitelist(methods=["POST"])
def delete_session(name: str) -> dict:
	doc = frappe.get_doc("Club Session", name)
	doc.check_permission("delete")

	if doc.attendance:
		frappe.throw(_("This session has a register. Remove the young people first if it was opened by mistake."))
	if doc.cash_counted or doc.banked_date:
		frappe.throw(_("This session has cash recorded against it and cannot be deleted."))

	frappe.delete_doc("Club Session", name)
	return {"deleted": name}


@frappe.whitelist()
def get_register(session: str) -> dict:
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

	member_names = list(on_register | {member.name for member in candidates})
	photos = {}
	if member_names:
		for record in frappe.get_all(
			"Member",
			filters={"name": ("in", member_names)},
			fields=["name", "photo"],
		):
			photos[record.name] = record.photo

	for row in rows:
		row["photo"] = photos.get(row["member"])
	for member in candidates:
		member["photo"] = photos.get(member.name)

	return {
		"session": {
			"name": doc.name,
			"session_type": doc.session_type,
			"date": str(doc.date),
			"start_time": str(doc.start_time or ""),
			"end_time": str(doc.end_time or ""),
			"venue": doc.venue or "",
			"fee": flt(doc.fee_per_attendee),
			"cash_counted": (
				flt(doc.cash_counted)
				if (doc.cash_counted or doc.counted_by)
				else None
			),
			"float_amount": flt(doc.float_amount or 0),
			"banked_date": str(doc.banked_date or ""),
			"lead_leader": doc.lead_leader or "",
			"second_leader": doc.second_leader or "",
			"notes": doc.notes or "",
			"is_today": getdate(doc.date) == getdate(today()),
		},
		"rows": rows,
		"candidates": [m for m in candidates if m.name not in on_register],
	}


@frappe.whitelist(methods=["POST"])
def save_register(session: str, rows, cash_counted=None) -> dict:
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
