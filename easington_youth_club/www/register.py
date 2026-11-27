import json

import frappe


def get_context(context):
	"""Serve the frappe-ui register app with a CSRF token in the page."""
	context.no_cache = 1
	context.title = "Register — Easington Youth Club"

	manifest_path = frappe.get_app_path(
		"easington_youth_club", "public", "register", ".vite", "manifest.json"
	)
	manifest = json.load(open(manifest_path))
	entry = manifest["index.html"]

	base = "/assets/easington_youth_club/register/"
	context.script = base + entry["file"]
	context.styles = [
		base + (item if isinstance(item, str) else item["file"])
		for item in entry.get("css", [])
	]
	# Named deliberately: "csrf_token" is already used by Frappe's own context.
	context.eyc_csrf = frappe.sessions.get_csrf_token()
