"""Numbers for the home screen."""

import frappe
from frappe.utils import flt, getdate, today


@frappe.whitelist()
def get_summary() -> dict:
	month_start = getdate(today()).replace(day=1)

	income = frappe.db.sql(
		"""
		select coalesce(sum(amount), 0) from `tabCashbook Entry`
		where docstatus = 1 and entry_type = 'Income' and date >= %s
		""",
		month_start,
	)[0][0]

	next_session = frappe.get_all(
		"Club Session",
		filters={"date": (">=", today())},
		fields=["name", "session_type", "date", "start_time"],
		order_by="date asc, start_time asc",
		limit=1,
	)

	from easington_youth_club.api_compliance import get_compliance_summary

	compliance = get_compliance_summary()

	return {
		"members_active": frappe.db.count("Member", {"status": "Active"}),
		"members_waiting": frappe.db.count("Member", {"status": "Waiting List"}),
		"volunteers_active": frappe.db.count("Volunteer", {"status": "Active"}),
		"policies_approved": frappe.db.count("Policy", {"status": ("in", ["Approved", "Published"])}),
		"policies_draft": frappe.db.count("Policy", {"status": ("in", ["Draft", "Rejected"])}),
		"income_this_month": flt(income),
		"enquiries_open": frappe.db.count("Membership Enquiry", {"status": "New"})
		+ frappe.db.count("Venue Hire Enquiry", {"status": "New"}),
		"next_session": next_session[0] if next_session else None,
		"dbs_alerts": compliance["dbs_expired"] + compliance["dbs_due"] + compliance["dbs_missing"],
		"training_alerts": compliance["training_due"],
	}
