"""Website helpers."""

import frappe


def legal_page(context, route: str, title: str) -> None:
	"""Render a published notice stored as a Web Page record.

	The record is kept unpublished so Frappe's own document renderer does not
	claim the route; this template owns the layout.
	"""
	page = frappe.db.get_value(
		"Web Page",
		{"route": route},
		["title", "main_section_html", "meta_description"],
		as_dict=True,
	)

	context.no_cache = 1
	context.page = page
	context.title = f"{title} — Easington Youth Club"
	context.description = (page.meta_description if page else None) or title
