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


@frappe.whitelist()
def debug_apps() -> dict:
	"""Temporary diagnostic: how the apps screen sees this user."""
	return {
		"user": frappe.session.user,
		"roles": frappe.get_roles(),
		"allowed": check_app_permission(),
		"hook": frappe.get_hooks("add_to_apps_screen", app_name="easington_youth_club"),
		"apps": frappe.apps.get_apps(),
		"completed": frappe.core.doctype.installed_applications.installed_applications.get_setup_wizard_completed_apps(),
		"not_required": frappe.core.doctype.installed_applications.installed_applications.get_setup_wizard_not_required_apps(),
	}
