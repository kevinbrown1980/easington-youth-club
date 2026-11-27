"""Scheduled compliance checks.

Nothing here deletes anything. Expiry checks raise a notification, and the
retention review reports what is now due so a human can decide.
"""

import frappe
from frappe.utils import add_days, add_months, add_years, date_diff, getdate, today

WATCHERS = ("System Manager", "Trustee Safeguarding Lead", "Designated Safeguarding Lead", "Club Manager")


def _watchers() -> list[str]:
	users = frappe.get_all(
		"Has Role",
		filters={"role": ("in", WATCHERS), "parenttype": "User"},
		pluck="parent",
		distinct=True,
	)
	return [u for u in users if frappe.db.get_value("User", u, "enabled")]


def _notify(subject: str, message: str) -> None:
	for user in _watchers():
		frappe.get_doc(
			{
				"doctype": "Notification Log",
				"for_user": user,
				"type": "Alert",
				"subject": subject,
				"email_content": message,
			}
		).insert(ignore_permissions=True)


def expiring_checks(days: int = 60) -> list[dict]:
	"""DBS re-checks, training renewals and certificate copies due for destruction."""
	rows = []
	horizon = add_days(today(), days)

	for volunteer in frappe.get_all(
		"Volunteer", filters={"status": ("in", ["Active", "In Training"])}, fields=["name", "full_name"]
	):
		doc = frappe.get_doc("Volunteer", volunteer.name)

		for dbs in doc.dbs_checks:
			if dbs.expiry_date and getdate(dbs.expiry_date) <= getdate(horizon):
				rows.append(
					{
						"volunteer": doc.name,
						"name": doc.full_name,
						"type": "DBS re-check",
						"due": str(dbs.expiry_date),
						"days": date_diff(dbs.expiry_date, today()),
					}
				)
			if dbs.copy_uploaded_on and not dbs.copy_destroyed_on:
				destroy_by = add_months(getdate(dbs.copy_uploaded_on), 6)
				if destroy_by <= getdate(horizon):
					rows.append(
						{
							"volunteer": doc.name,
							"name": doc.full_name,
							"type": "DBS copy to destroy",
							"due": str(destroy_by),
							"days": date_diff(destroy_by, today()),
						}
					)

		for training in doc.training:
			if training.expires_on and getdate(training.expires_on) <= getdate(horizon):
				rows.append(
					{
						"volunteer": doc.name,
						"name": doc.full_name,
						"type": f"{training.course} renewal",
						"due": str(training.expires_on),
						"days": date_diff(training.expires_on, today()),
					}
				)

	return rows


def retention_due() -> list[dict]:
	"""Records past their retention period, per rule."""
	due = []
	for rule in frappe.get_all("Retention Rule", filters={"enabled": 1}, fields=["*"]):
		if not frappe.db.has_column(rule.record_type, rule.anchor_field):
			continue

		cutoff = _cutoff(rule)
		filters = {rule.anchor_field: ("<", cutoff)}
		if rule.get("stop_field") and frappe.db.has_column(rule.record_type, rule.stop_field):
			filters[rule.stop_field] = ("is", "not set")

		count = frappe.db.count(rule.record_type, filters)
		if count:
			due.append(
				{
					"rule": rule.name,
					"record_type": rule.record_type,
					"description": rule.description,
					"count": count,
					"cutoff": str(getdate(cutoff)),
					"disposal": rule.disposal,
				}
			)
	return due


def _cutoff(rule):
	value = int(rule.retention_value or 0)
	unit = (rule.retention_unit or "Years").lower()
	if unit.startswith("day"):
		return add_days(today(), -value)
	if unit.startswith("month"):
		return add_months(today(), -value)
	return add_years(today(), -value)


def daily() -> None:
	rows = expiring_checks()
	if not rows:
		return

	lines = [f"- {r['name']}: {r['type']} due {r['due']}" for r in rows]
	_notify(
		f"{len(rows)} volunteer checks due",
		"These need attention within 60 days:\n\n" + "\n".join(lines),
	)


def monthly() -> None:
	due = retention_due()
	if not due:
		return

	lines = [f"- {r['count']} x {r['record_type']} ({r['description']}) - {r['disposal']}" for r in due]
	_notify(
		"Retention review due",
		"These records have passed their retention period and need a decision:\n\n"
		+ "\n".join(lines),
	)


@frappe.whitelist()
def run_now() -> dict:
	"""Run both checks on demand, for testing."""
	daily()
	monthly()
	return {"expiring": expiring_checks(), "retention": retention_due()}
