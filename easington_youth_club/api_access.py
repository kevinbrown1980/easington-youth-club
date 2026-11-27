"""What the signed-in user may see and do in the club app."""

import frappe

EYC_ROLES = [
	"Club Manager",
	"Trustee",
	"Management Committee",
	"Youth Club Leader",
	"Treasurer",
	"Designated Safeguarding Lead",
	"Trustee Safeguarding Lead",
	"Website Editor",
	"Volunteer",
]


@frappe.whitelist()
def get_my_access() -> dict:
	"""Capabilities for the app shell, derived from Frappe permissions."""

	def can(doctype: str, ptype: str = "read") -> bool:
		return frappe.has_permission(doctype, ptype)

	roles = [role for role in frappe.get_roles() if role in EYC_ROLES]

	return {
		"user": frappe.session.user,
		"roles": roles,
		"desk": "Desk User" in frappe.get_roles() or "System Manager" in frappe.get_roles(),
		"sessions": {
			"view": can("Club Session"),
			"manage": can("Club Session", "write"),
			"create": can("Club Session", "create"),
		},
		"members": {
			"view": can("Member"),
			"manage": can("Member", "write"),
			"create": can("Member", "create"),
			"consent": can("Member Consent", "create"),
			"medical": can("Member Medical Record"),
		},
		"money": {
			"view": can("Cashbook Entry"),
			"manage": can("Cashbook Entry", "create"),
			"bank": can("Bank Deposit", "create"),
			"bank_view": can("Bank Deposit"),
			"month_end": can("Month End", "create"),
			"month_end_view": can("Month End"),
		},
		"compliance": {
			"view": can("Volunteer"),
			"manage": can("Volunteer", "write"),
		},
		"governance": {
			"view": can("Policy"),
			"manage": can("Policy", "write"),
			"meetings": can("Board Meeting", "write"),
			"meetings_view": can("Board Meeting"),
			"trustee": "Trustee" in roles,
		},
		"website": {
			"view": can("News Post"),
			"news": can("News Post", "write"),
			"events": can("Club Event", "write"),
			"enquiries": can("Membership Enquiry", "write"),
			"enquiries_view": can("Membership Enquiry"),
		},
	}
