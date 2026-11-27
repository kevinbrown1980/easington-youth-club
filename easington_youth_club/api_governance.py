"""Trustees, the policy workflow and board meetings."""

import re

import frappe
from frappe import _
from frappe.model.workflow import apply_workflow, get_transitions, get_workflow
from frappe.utils import getdate, today


def _slug(value: str) -> str:
	value = re.sub(r"[^a-z0-9\s-]", "", (value or "").lower().strip())
	return re.sub(r"[\s-]+", "-", value).strip("-")


def _policy_route(title: str) -> str:
	base = _slug(title) or "policy"
	route = f"/policies/{base}"
	suffix = 2
	while frappe.db.exists("Policy", {"public_route": route}):
		route = f"/policies/{base}-{suffix}"
		suffix += 1
	return route


@frappe.whitelist()
def get_policies() -> list[dict]:
	policies = frappe.get_all(
		"Policy",
		fields=[
			"name",
			"title",
			"status",
			"version",
			"approved_on",
			"approved_by",
			"next_review_on",
			"is_public",
			"policy_owner",
			"summary",
			"owner",
		],
		order_by="title asc",
	)
	for row in policies:
		row["review_overdue"] = bool(
			row.next_review_on
			and getdate(row.next_review_on) < getdate(today())
			and row.status in ("Approved", "Published")
		)
	return policies


@frappe.whitelist()
def get_policy(name: str) -> dict:
	doc = frappe.get_doc("Policy", name)
	doc.check_permission("read")

	actions = []
	for transition in get_transitions(doc):
		if not transition.get("allow_self_approval") and doc.owner == frappe.session.user:
			continue
		actions.append({"action": transition.get("action"), "state": transition.get("next_state")})

	return {
		"name": doc.name,
		"title": doc.title,
		"status": doc.status,
		"version": doc.version,
		"summary": doc.summary,
		"body": doc.body,
		"is_public": bool(doc.is_public),
		"public_route": doc.public_route,
		"approved_on": str(doc.approved_on or ""),
		"approved_by": doc.approved_by or "",
		"effective_from": str(doc.effective_from or ""),
		"next_review_on": str(doc.next_review_on or ""),
		"policy_owner": doc.policy_owner or "",
		"owner": doc.owner,
		"actions": actions,
		"can_edit": doc.status in ("Draft", "Rejected") and frappe.has_permission("Policy", "write", doc),
	}


@frappe.whitelist(methods=["POST"])
def save_policy(
	name: str = "",
	title: str = "",
	summary: str = "",
	body: str = "",
	policy_owner: str = "",
	is_public: int = 1,
) -> dict:
	if not title:
		frappe.throw(_("Give the policy a title."))

	if name:
		doc = frappe.get_doc("Policy", name)
		doc.check_permission("write")
		if doc.status not in ("Draft", "Rejected"):
			frappe.throw(_("Only a draft can be edited. Ask a trustee to revise an approved policy."))
		doc.title = title
		doc.summary = summary or None
		doc.body = body or None
		doc.policy_owner = policy_owner or None
		doc.is_public = int(bool(is_public))
		if doc.is_public and not doc.public_route:
			doc.public_route = _policy_route(doc.title)
		doc.save()
	else:
		doc = frappe.get_doc(
			{
				"doctype": "Policy",
				"title": title,
				"summary": summary or None,
				"body": body or None,
				"policy_owner": policy_owner or None,
				"is_public": int(bool(is_public)),
				"version": "1.0",
				"public_route": _policy_route(title) if is_public else None,
			}
		)
		doc.insert()

	return {"name": doc.name, "status": doc.status}


@frappe.whitelist(methods=["POST"])
def policy_action(name: str, action: str) -> dict:
	doc = frappe.get_doc("Policy", name)

	if doc.owner == frappe.session.user:
		workflow = get_workflow(doc.doctype)
		for transition in workflow.transitions:
			if (
				transition.state == doc.status
				and transition.action == action
				and not transition.allow_self_approval
			):
				frappe.throw(
					_("A policy cannot be approved by the person who wrote it. "
					  "Ask another trustee to approve this one.")
				)

	apply_workflow(doc, action)
	return {"name": name, "status": doc.status}


@frappe.whitelist()
def get_trustees() -> list[dict]:
	return frappe.get_all(
		"Trustee",
		fields=["name", "full_name", "trustee_role", "status", "term_ends", "is_safeguarding_lead", "user"],
		order_by="full_name asc",
	)


@frappe.whitelist()
def get_next_meeting() -> dict | None:
	meetings = frappe.get_all(
		"Board Meeting",
		filters={"meeting_date": (">=", today())},
		fields=["name", "title", "meeting_date", "location"],
		order_by="meeting_date asc",
		limit=1,
	)
	return meetings[0] if meetings else None


@frappe.whitelist()
def get_board_meetings(limit: int = 20) -> list[dict]:
	meetings = frappe.get_all(
		"Board Meeting",
		fields=["name", "title", "meeting_date", "body", "location"],
		order_by="meeting_date desc",
		limit=int(limit),
	)
	for row in meetings:
		row["open_actions"] = frappe.db.count(
			"Meeting Decision", {"parent": row.name, "status": "Open"}
		)
	return meetings


@frappe.whitelist()
def get_meeting(name: str) -> dict:
	doc = frappe.get_doc("Board Meeting", name)
	doc.check_permission("read")

	return {
		"name": doc.name,
		"title": doc.title,
		"meeting_date": str(doc.meeting_date or ""),
		"body": doc.body,
		"location": doc.location,
		"attendees": doc.attendees,
		"apologies": doc.apologies,
		"minutes": doc.minutes,
		"decisions": [
			{
				"idx": row.idx,
				"decision": row.decision,
				"owner": row.owner,
				"due_on": str(row.due_on or ""),
				"status": row.status,
			}
			for row in doc.decisions
		],
		"can_edit": frappe.has_permission("Board Meeting", "write", doc),
	}


@frappe.whitelist(methods=["POST"])
def save_meeting(
	name: str = "",
	title: str = "",
	meeting_date: str = "",
	body: str = "Trustees",
	location: str = "",
	attendees: str = "",
	apologies: str = "",
	minutes: str = "",
) -> dict:
	if not (title and meeting_date):
		frappe.throw(_("A meeting needs a title and a date."))

	if name:
		doc = frappe.get_doc("Board Meeting", name)
		doc.check_permission("write")
	else:
		doc = frappe.new_doc("Board Meeting")

	doc.title = title
	doc.meeting_date = meeting_date
	doc.body = body
	doc.location = location or None
	doc.attendees = attendees or None
	doc.apologies = apologies or None
	doc.minutes = minutes or None
	doc.save()
	return {"name": doc.name}


@frappe.whitelist(methods=["POST"])
def add_decision(meeting: str, decision: str, owner: str = "", due_on: str = "") -> dict:
	doc = frappe.get_doc("Board Meeting", meeting)
	doc.check_permission("write")

	if not decision:
		frappe.throw(_("Write the decision or action."))

	doc.append("decisions", {"decision": decision, "owner": owner or None, "due_on": due_on or None})
	doc.save()
	return {"meeting": doc.name}


@frappe.whitelist(methods=["POST"])
def set_decision_status(meeting: str, idx: int, status: str) -> dict:
	if status not in ("Open", "Done", "Carried Forward"):
		frappe.throw(_("Unknown action status."))

	doc = frappe.get_doc("Board Meeting", meeting)
	doc.check_permission("write")

	for row in doc.decisions:
		if row.idx == int(idx):
			row.status = status
			doc.save()
			return {"idx": idx, "status": status}

	frappe.throw(_("That action could not be found."))


@frappe.whitelist()
def get_governance_summary() -> dict:
	policies = get_policies()
	return {
		"policies_total": len(policies),
		"policies_draft": sum(1 for p in policies if p.status in ("Draft", "Rejected")),
		"policies_submitted": sum(1 for p in policies if p.status == "Submitted for Approval"),
		"policies_approved": sum(1 for p in policies if p.status in ("Approved", "Published")),
		"reviews_overdue": sum(1 for p in policies if p.get("review_overdue")),
	}


@frappe.whitelist()
def get_governance_options() -> dict:
	return {
		"trustees": get_trustees(),
		"users": frappe.get_all(
			"User",
			filters={"enabled": 1, "user_type": "System User"},
			fields=["name", "full_name"],
			order_by="full_name asc",
		),
	}
