"""Moving session takings into the cashbook."""

import frappe
from frappe import _


@frappe.whitelist()
def post_session_takings(session: str) -> str:
	"""Post the counted cash from a session as a cashbook receipt.

	Idempotent: a session can only be posted once (until the entry is cancelled).
	"""
	doc = frappe.get_doc("Club Session", session)
	doc.check_permission("read")

	if not doc.cash_counted:
		frappe.throw(_("Record the cash counted on the session first."))

	existing = frappe.db.exists("Cashbook Entry", {"session": session, "docstatus": ("<", 2)})
	if existing:
		frappe.throw(_("Takings for {0} are already in the cashbook as {1}.").format(session, existing))

	entry = frappe.get_doc(
		{
			"doctype": "Cashbook Entry",
			"entry_type": "Income",
			"date": doc.date,
			"category": "Session fees",
			"amount": doc.cash_counted,
			"method": "Cash",
			"reference": doc.name,
			"description": f"{doc.session_type} takings",
			"session": doc.name,
			"banked_on": doc.banked_date,
		}
	)
	entry.insert()
	entry.submit()
	return entry.name
