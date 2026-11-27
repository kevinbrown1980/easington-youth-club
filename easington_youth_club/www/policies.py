import frappe
from frappe.utils import formatdate


def get_context(context):
	context.no_cache = 1
	context.title = "Policies — Easington Youth Club"
	context.description = (
		"The club's published policies, with the version, approval date and next review date for each."
	)
	context.policies = frappe.get_all(
		"Policy",
		filters={"status": ("in", ["Approved", "Published"]), "is_public": 1},
		fields=[
			"title",
			"version",
			"approved_on",
			"next_review_on",
			"summary",
			"document",
			"status",
		],
		order_by="title asc",
	)

	for policy in context.policies:
		policy["approved_label"] = formatdate(policy.approved_on) if policy.approved_on else None
		policy["review_label"] = formatdate(policy.next_review_on) if policy.next_review_on else None
