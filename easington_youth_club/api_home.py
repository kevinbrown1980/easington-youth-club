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

	can_view_money = frappe.has_permission("Cashbook Entry")
	can_view_compliance = frappe.has_permission("Volunteer")
	can_view_governance = frappe.has_permission("Policy")

	compliance = get_compliance_summary() if can_view_compliance else {
		"dbs_expired": 0,
		"dbs_due": 0,
		"dbs_missing": 0,
		"training_due": 0,
	}

	return {
		"members_active": frappe.db.count("Member", {"status": "Active"}),
		"members_waiting": frappe.db.count("Member", {"status": "Waiting List"}),
		"volunteers_active": (
			frappe.db.count("Volunteer", {"status": "Active"}) if can_view_compliance else None
		),
		"policies_approved": (
			frappe.db.count("Policy", {"status": ("in", ["Approved", "Published"])})
			if can_view_governance
			else None
		),
		"policies_draft": (
			frappe.db.count("Policy", {"status": ("in", ["Draft", "Rejected"])})
			if can_view_governance
			else None
		),
		"policies_submitted": (
			frappe.db.count("Policy", {"status": "Submitted for Approval"})
			if can_view_governance
			else None
		),
		"income_this_month": flt(income) if can_view_money else None,
		"enquiries_open": frappe.db.count("Membership Enquiry", {"status": "New"})
		+ frappe.db.count("Venue Hire Enquiry", {"status": "New"}),
		"next_session": next_session[0] if next_session else None,
		"dbs_alerts": compliance["dbs_expired"] + compliance["dbs_due"] + compliance["dbs_missing"],
		"training_alerts": compliance["training_due"],
	}
