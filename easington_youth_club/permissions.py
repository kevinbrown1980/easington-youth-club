import frappe

CLUB_ROLES = {
	"System Manager",
	"Club Manager",
	"Trustee",
	"Management Committee",
	"Youth Club Leader",
	"Treasurer",
	"Designated Safeguarding Lead",
	"Website Editor",
}


def check_app_permission() -> bool:
	"""Whether this user should see Easington Youth Club on the apps screen."""
	if frappe.session.user == "Administrator":
		return True
	return bool(CLUB_ROLES & set(frappe.get_roles()))
