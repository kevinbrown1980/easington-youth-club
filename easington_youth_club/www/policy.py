import frappe
from frappe import _
from frappe.utils import formatdate


def get_context(context):
	slug = (frappe.form_dict.get("slug") or "").strip("/")

	policy = frappe.db.get_value(
		"Policy",
		{"public_route": ("in", [f"/policies/{slug}", f"/policies/{slug}/"])},
		[
			"title",
			"summary",
			"body",
			"version",
			"status",
			"approved_on",
			"next_review_on",
			"document",
		],
		as_dict=True,
	)

	if not policy:
		raise frappe.DoesNotExistError(_("That policy could not be found."))

	context.no_cache = 1
	context.policy = policy
	context.title = f"{policy.title} — Easington Youth Club"
	context.description = policy.summary or policy.title
	context.approved_label = formatdate(policy.approved_on) if policy.approved_on else None
	context.review_label = formatdate(policy.next_review_on) if policy.next_review_on else None
	context.status_label = (
		"Approved" if policy.status in ("Approved", "Published") else "Draft for trustee approval"
	)
