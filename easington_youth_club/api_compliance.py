"""Volunteers, DBS checks and training."""

import frappe
from frappe import _
from frappe.utils import date_diff, getdate, today

DUE_WINDOW = 60


def _dbs_state(checks) -> tuple[str, str | None, int | None]:
	"""Return (state, expiry, days) for the volunteer's most recent DBS."""
	if not checks:
		return "missing", None, None

	latest = max(checks, key=lambda row: getdate(row.expiry_date or row.issue_date or "1900-01-01"))
	if (latest.outcome or "Pending") != "Clear":
		return "pending", str(latest.expiry_date or ""), None

	expiry = latest.expiry_date
	if not expiry:
		return "missing", None, None

	days = date_diff(getdate(expiry), getdate(today()))
	if days < 0:
		return "expired", str(expiry), days
	if days <= DUE_WINDOW:
		return "due", str(expiry), days
	return "ok", str(expiry), days


def _training_rows(rows) -> list[dict]:
	out = []
	for row in rows:
		state = "ok"
		days = None
		if row.expires_on:
			days = date_diff(getdate(row.expires_on), getdate(today()))
			if days < 0:
				state = "expired"
			elif days <= DUE_WINDOW:
				state = "due"
		out.append(
			{
				"course": row.course,
				"completed_on": str(row.completed_on or ""),
				"expires_on": str(row.expires_on or ""),
				"state": state,
				"days": days,
			}
		)
	return out


@frappe.whitelist()
def get_volunteers() -> list[dict]:
	volunteers = frappe.get_all(
		"Volunteer",
		fields=[
			"name",
			"full_name",
			"primary_role",
			"status",
			"start_date",
			"is_child_facing",
			"email",
			"mobile",
			"photo",
		],
		order_by="full_name asc",
	)

	for volunteer in volunteers:
		doc = frappe.get_doc("Volunteer", volunteer.name)
		state, expiry, days = _dbs_state(doc.dbs_checks)
		volunteer["dbs_state"] = state
		volunteer["dbs_expiry"] = expiry
		volunteer["dbs_days"] = days
		volunteer["training"] = _training_rows(doc.training)

	return volunteers


@frappe.whitelist()
def get_volunteer(name: str) -> dict:
	doc = frappe.get_doc("Volunteer", name)
	doc.check_permission("read")

	state, expiry, days = _dbs_state(doc.dbs_checks)

	return {
		"name": doc.name,
		"full_name": doc.full_name,
		"status": doc.status,
		"primary_role": doc.primary_role,
		"email": doc.email,
		"mobile": doc.mobile,
		"photo": doc.photo,
		"is_child_facing": bool(doc.is_child_facing),
		"start_date": str(doc.start_date or ""),
		"notes": doc.notes,
		"dbs_state": state,
		"dbs_expiry": expiry,
		"dbs_days": days,
		"dbs_checks": [
			{
				"certificate_number": row.certificate_number,
				"outcome": row.outcome,
				"issue_date": str(row.issue_date or ""),
				"expiry_date": str(row.expiry_date or ""),
				"update_service": bool(row.update_service),
				"notes": row.notes,
			}
			for row in doc.dbs_checks
		],
		"training": _training_rows(doc.training),
		"courses": [
			value
			for value in (frappe.get_meta("Volunteer Training").get_field("course").options or "").split("\n")
			if value
		],
	}


@frappe.whitelist(methods=["POST"])
def add_dbs_check(
	volunteer: str,
	certificate_number: str = "",
	outcome: str = "Clear",
	issue_date: str = "",
	expiry_date: str = "",
	update_service: int = 0,
	notes: str = "",
) -> dict:
	doc = frappe.get_doc("Volunteer", volunteer)
	doc.check_permission("write")

	if not (issue_date or expiry_date):
		frappe.throw(_("Enter at least the issue or expiry date of the check."))

	doc.append(
		"dbs_checks",
		{
			"certificate_number": certificate_number or None,
			"outcome": outcome,
			"issue_date": issue_date or None,
			"expiry_date": expiry_date or None,
			"update_service": int(bool(update_service)),
			"notes": notes or None,
		},
	)
	doc.save()
	return {"volunteer": doc.name}


@frappe.whitelist(methods=["POST"])
def add_training(
	volunteer: str,
	course: str,
	completed_on: str = "",
	expires_on: str = "",
	notes: str = "",
) -> dict:
	doc = frappe.get_doc("Volunteer", volunteer)
	doc.check_permission("write")

	if not course:
		frappe.throw(_("Choose the course."))

	doc.append(
		"training",
		{
			"course": course,
			"completed_on": completed_on or None,
			"expires_on": expires_on or None,
			"notes": notes or None,
		},
	)
	doc.save()
	return {"volunteer": doc.name}


@frappe.whitelist(methods=["POST"])
def update_volunteer(name: str, **fields) -> dict:
	doc = frappe.get_doc("Volunteer", name)
	doc.check_permission("write")

	for key in ("status", "primary_role", "email", "mobile", "is_child_facing", "notes", "photo"):
		if key in fields:
			if key == "is_child_facing":
				doc.set(key, int(bool(fields[key])))
			else:
				doc.set(key, fields[key] if fields[key] != "" else None)
	doc.save()
	return {"name": doc.name, "status": doc.status}


@frappe.whitelist()
def get_compliance_summary() -> dict:
	volunteers = get_volunteers()
	active = [v for v in volunteers if v["status"] == "Active" and v["is_child_facing"]]

	return {
		"volunteers_active": len(active),
		"dbs_expired": sum(1 for v in active if v["dbs_state"] == "expired"),
		"dbs_due": sum(1 for v in active if v["dbs_state"] == "due"),
		"dbs_missing": sum(1 for v in active if v["dbs_state"] in ("missing", "pending")),
		"training_due": sum(
			1
			for v in active
			for row in v["training"]
			if row["state"] in ("due", "expired")
		),
	}
