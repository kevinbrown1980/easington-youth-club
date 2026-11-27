"""API for the club app front end (frappe-ui)."""

import frappe
from frappe import _
from frappe.utils import add_months, flt, getdate, today


# ---------------------------------------------------------------- sessions


@frappe.whitelist()
def get_sessions(limit: int = 12) -> list[dict]:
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


# ----------------------------------------------------------------- members


@frappe.whitelist()
def get_members(search: str = "") -> list[dict]:
	filters = {}
	if search:
		filters["full_name"] = ("like", f"%{search}%")

	members = frappe.get_all(
		"Member",
		filters=filters,
		fields=["name", "full_name", "age", "age_band", "status", "date_of_birth"],
		order_by="full_name asc",
		limit=200,
	)

	for member in members:
		guardian = frappe.get_all(
			"Member Guardian",
			filters={"parent": member.name, "parenttype": "Member"},
			fields=["guardian"],
			limit=1,
		)
		member["guardian"] = None
		if guardian:
			details = frappe.db.get_value(
				"Guardian", guardian[0].guardian, ["full_name", "mobile"], as_dict=True
			)
			member["guardian"] = details.full_name if details else None
			member["guardian_mobile"] = details.mobile if details else None

	return members


@frappe.whitelist()
def get_member(name: str) -> dict:
	doc = frappe.get_doc("Member", name)
	doc.check_permission("read")

	guardians = []
	for row in doc.guardians:
		details = frappe.db.get_value(
			"Guardian", row.guardian, ["full_name", "relationship", "mobile", "email"], as_dict=True
		)
		if details:
			guardians.append(details)

	consents = frappe.get_all(
		"Member Consent",
		filters={"member": name},
		fields=["consent_type", "granted", "granted_on", "withdrawn_on"],
		order_by="consent_type",
	)

	return {
		"name": doc.name,
		"full_name": doc.full_name,
		"date_of_birth": str(doc.date_of_birth or ""),
		"age": doc.age,
		"age_band": doc.age_band,
		"status": doc.status,
		"school": doc.school,
		"join_date": str(doc.join_date or ""),
		"guardians": guardians,
		"consents": consents,
	}


@frappe.whitelist(methods=["POST"])
def create_member(
	first_name: str,
	last_name: str,
	date_of_birth: str,
	guardian_name: str = "",
	guardian_mobile: str = "",
	guardian_email: str = "",
	status: str = "Active",
) -> dict:
	if not (first_name and last_name and date_of_birth):
		frappe.throw(_("First name, last name and date of birth are required."))

	member = frappe.get_doc(
		{
			"doctype": "Member",
			"first_name": first_name.strip(),
			"last_name": last_name.strip(),
			"date_of_birth": date_of_birth,
			"status": status,
			"join_date": today(),
		}
	)

	if guardian_name:
		existing = frappe.db.get_value("Guardian", {"full_name": guardian_name.strip()})
		guardian = existing or (
			frappe.get_doc(
				{
					"doctype": "Guardian",
					"full_name": guardian_name.strip(),
					"mobile": guardian_mobile or None,
					"email": guardian_email or None,
					"relationship": "Parent",
				}
			)
			.insert(ignore_permissions=True)
			.name
		)
		member.append("guardians", {"guardian": guardian, "is_primary": 1, "can_collect": 1})

	member.insert()
	return {"name": member.name, "full_name": member.full_name}


# ------------------------------------------------------------------ money


@frappe.whitelist()
def get_cashbook(limit: int = 30) -> dict:
	entries = frappe.get_all(
		"Cashbook Entry",
		filters={"docstatus": 1},
		fields=["name", "date", "entry_type", "category", "amount", "method", "description", "banked_on"],
		order_by="date desc, creation desc",
		limit=int(limit),
	)

	month_start = getdate(today()).replace(day=1)
	month = frappe.db.sql(
		"""
		select entry_type, sum(amount) as total
		from `tabCashbook Entry`
		where docstatus = 1 and date >= %(start)s
		group by entry_type
		""",
		{"start": month_start},
		as_dict=True,
	)
	totals = {row.entry_type: flt(row.total) for row in month}

	return {
		"entries": entries,
		"income": totals.get("Income", 0),
		"expense": totals.get("Expense", 0),
		"net": flt(totals.get("Income", 0) - totals.get("Expense", 0), 2),
		"categories": frappe.get_all(
			"Cashbook Category",
			filters={"enabled": 1},
			fields=["name", "entry_type", "rp_heading"],
			order_by="entry_type, name",
		),
	}


@frappe.whitelist(methods=["POST"])
def add_cashbook_entry(
	entry_type: str, date: str, category: str, amount: float, method: str = "Cash", description: str = ""
) -> dict:
	if flt(amount) <= 0:
		frappe.throw(_("Amount must be more than zero."))

	entry = frappe.get_doc(
		{
			"doctype": "Cashbook Entry",
			"entry_type": entry_type,
			"date": date,
			"category": category,
			"amount": flt(amount),
			"method": method,
			"description": description,
		}
	)
	entry.insert()
	entry.submit()
	return {"name": entry.name, "amount": flt(entry.amount)}


# ------------------------------------------------------------------ people


@frappe.whitelist()
def get_volunteers() -> list[dict]:
	volunteers = frappe.get_all(
		"Volunteer",
		fields=["name", "full_name", "primary_role", "status", "start_date", "is_child_facing"],
		order_by="full_name asc",
	)
	for volunteer in volunteers:
		doc = frappe.get_doc("Volunteer", volunteer.name)
		dbs = [row for row in doc.dbs_checks]
		next_due = min((str(row.expiry_date) for row in dbs if row.expiry_date), default="")
		training = [row.course for row in doc.training]
		volunteer["dbs_due"] = next_due
		volunteer["training"] = training
	return volunteers


@frappe.whitelist()
def get_policies() -> list[dict]:
	return frappe.get_all(
		"Policy",
		fields=["name", "title", "status", "version", "approved_on", "next_review_on"],
		order_by="title asc",
	)


@frappe.whitelist()
def get_trustees() -> list[dict]:
	return frappe.get_all(
		"Trustee",
		fields=["name", "full_name", "trustee_role", "status", "term_ends", "is_safeguarding_lead"],
		order_by="full_name asc",
	)


@frappe.whitelist()
def get_next_meeting() -> dict | None:
	meetings = frappe.get_all(
		"Board Meeting",
		filters={"meeting_date": (">=", today())},
		fields=["name", "title", "meeting_date", "location"],
		order_by="meeting_date asc",
		limit=1,
	)
	return meetings[0] if meetings else None


@frappe.whitelist()
def get_summary() -> dict:
	"""Numbers for the home screen."""
	month_start = getdate(today()).replace(day=1)
	income = frappe.db.sql(
		"""
		select coalesce(sum(amount), 0) from `tabCashbook Entry`
		where docstatus = 1 and entry_type = 'Income' and date >= %s
		""",
		month_start,
	)[0][0]

	return {
		"members_active": frappe.db.count("Member", {"status": "Active"}),
		"members_waiting": frappe.db.count("Member", {"status": "Waiting List"}),
		"volunteers_active": frappe.db.count("Volunteer", {"status": "Active"}),
		"policies_approved": frappe.db.count("Policy", {"status": ("in", ["Approved", "Published"])}),
		"income_this_month": flt(income),
		"enquiries_open": frappe.db.count("Membership Enquiry", {"status": "New"}),
	}
