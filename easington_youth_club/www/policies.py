import frappe
from frappe.utils import formatdate


def get_context(context):
	context.no_cache = 1
	context.title = "Policies — Easington Youth Club"
	context.description = (
		"The club's published policies, with the version, approval date and next review date for each."
	)

	policies = frappe.get_all(
		"Policy",
		filters={"is_public": 1},
		fields=["title", "version", "status", "approved_on", "next_review_on", "summary", "public_route"],
		order_by="title asc",
	)

	approved, drafts = [], []
	for policy in policies:
		policy["is_approved"] = policy.status in ("Approved", "Published")
		policy["status_label"] = "Approved" if policy["is_approved"] else "Draft for trustee approval"
		policy["approved_label"] = formatdate(policy.approved_on) if policy.approved_on else None
		policy["review_label"] = formatdate(policy.next_review_on) if policy.next_review_on else None
		(approved if policy["is_approved"] else drafts).append(policy)

	context.approved_policies = approved
	context.draft_policies = drafts
