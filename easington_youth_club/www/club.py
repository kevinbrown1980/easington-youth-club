import json

import frappe


def get_context(context):
	"""Serve the club app (Vue + frappe-ui) with a CSRF token in the page."""
	if frappe.session.user == "Guest":
		frappe.local.flags.redirect_location = "/login?redirect-to=/club"
		raise frappe.Redirect

	context.no_cache = 1
	context.title = "Easington Youth Club"

	manifest_path = frappe.get_app_path(
		"easington_youth_club", "public", "club", ".vite", "manifest.json"
	)
	manifest = json.load(open(manifest_path))
	entry = manifest["index.html"]

	base = "/assets/easington_youth_club/club/"
	context.script = base + entry["file"]
	context.styles = [
		base + (item if isinstance(item, str) else item["file"])
		for item in entry.get("css", [])
	]
	context.eyc_csrf = frappe.sessions.get_csrf_token()
