"""Medical information, kept behind its own permissions.

Per the club's Data Protection Policy, medical and safeguarding information is
held separately from general membership records. Full records are readable by
the Designated Safeguarding Lead and the Trustee Safeguarding Lead only. A
session leader gets the brief for the session they are running, not the full
record.
"""

import frappe
from frappe import _

MEDICAL_ROLES = {"System Manager", "Designated Safeguarding Lead", "Trustee Safeguarding Lead"}


def can_see_full_record(user: str | None = None) -> bool:
	return bool(MEDICAL_ROLES & set(frappe.get_roles(user)))


@frappe.whitelist()
def session_medical_brief(session: str) -> list[dict]:
	"""Allergies and medication for the young people on tonight's register.

	Allowed for the medical roles, and for the leaders running this session
	(which is the "activity leader for a specific activity" case in the policy).
	"""
	doc = frappe.get_doc("Club Session", session)
	doc.check_permission("read")

	user = frappe.session.user
	is_session_leader = user in {doc.lead_leader, doc.second_leader}
	if not (can_see_full_record() or is_session_leader):
		frappe.throw(
			_("You can only view the medical brief for a session you are leading."),
			frappe.PermissionError,
		)

	brief = []
	for row in doc.attendance:
		if row.status == "Absent":
			continue

		record = frappe.db.get_value(
			"Member Medical Record",
			row.member,
			["allergies", "medical_conditions", "medication", "medication_instructions"],
			as_dict=True,
		) or {}

		brief.append(
			{
				"member": row.member,
				"member_name": row.member_name,
				"status": row.status,
				"allergies": record.get("allergies"),
				"medical_conditions": record.get("medical_conditions"),
				"medication": record.get("medication"),
				"medication_instructions": record.get("medication_instructions"),
			}
		)

	return brief
