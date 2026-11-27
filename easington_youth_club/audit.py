"""Role audit for the club app.

Run with:
    bench --site easington.localhost execute easington_youth_club.audit.run

Each check states what the role must be able to do and what Frappe actually
grants. A failure is either a configuration gap (a role not granted to the
person) or a doctype permission that needs widening.
"""

import frappe

USERS = {
	"leader": "leader@example.com",
	"committee": "committee@example.com",
	"trustee": "trustee@example.com",
	"treasurer": "treasurer@example.com",
	"admin": "hello@kevinbrown.uk",
}

# (user key, doctype, permission, expected, why)
CHECKS = [
	("leader", "Club Session", "write", True, "leaders run the register"),
	("leader", "Member", "read", True, "leaders need names and ages"),
	("leader", "Member", "create", False, "members are added by the club manager"),
	("leader", "Member Medical Record", "read", False, "medical notes stay with safeguarding leads"),
	("leader", "Cashbook Entry", "read", False, "leaders do not see the cashbook"),
	("leader", "Policy", "read", False, "leaders do not see board papers"),
	("leader", "Volunteer", "read", False, "leaders do not manage volunteers"),
	("committee", "Member", "read", True, "committee needs to see members"),
	("committee", "Policy", "read", True, "committee drafts policy"),
	("committee", "Policy", "write", True, "committee drafts and submits policy"),
	("committee", "Volunteer", "read", True, "committee oversees safeguarding"),
	("committee", "Cashbook Entry", "read", False, "money is the treasurer's"),
	("committee", "News Post", "write", False, "website editing is a separate role"),
	("committee", "Club Event", "write", True, "committee runs events"),
	("trustee", "Member", "read", True, "trustees see the membership"),
	("trustee", "Member Medical Record", "read", False, "medical notes stay with safeguarding leads"),
	("trustee", "Policy", "read", True, "trustees approve policy"),
	("trustee", "Policy", "write", True, "trustees can revise policy"),
	("trustee", "Cashbook Entry", "read", True, "trustees see the cashbook"),
	("trustee", "Month End", "read", True, "trustees see the reconciliation"),
	("trustee", "News Post", "write", False, "website editing is a separate role"),
	("trustee", "Club Event", "write", False, "trustees read events; committee and website editors write them"),
	("treasurer", "Cashbook Entry", "read", True, "the treasurer keeps the books"),
	("treasurer", "Cashbook Entry", "create", True, "the treasurer records entries"),
	("treasurer", "Bank Deposit", "create", True, "the treasurer banks takings"),
	("treasurer", "Month End", "create", True, "the treasurer closes the month"),
	("admin", "Member", "create", True, "the club manager adds members"),
	("admin", "Member Medical Record", "read", True, "the safeguarding lead holds medical notes"),
	("admin", "Policy", "write", True, "the safeguarding lead is a trustee"),
]

ROLE_GRANTS = [
	("News Post", "Website Editor", "write", "website editors publish news"),
	("Club Event", "Website Editor", "write", "website editors publish What's On"),
	("Member Medical Record", "Designated Safeguarding Lead", "read", "the DSL holds medical notes"),
	("Member Medical Record", "Trustee Safeguarding Lead", "read", "the trustee safeguarding lead holds medical notes"),
]


def role_can(doctype: str, role: str, ptype: str) -> bool:
	rows = frappe.get_all(
		"DocPerm",
		filters={"parent": doctype, "role": role},
		fields=["read", "write", "create", "delete"],
	)
	return any(bool(row.get(ptype)) for row in rows)


def transition_allowed(user: str, action: str, state: str) -> bool:
	workflow = frappe.get_doc("Workflow", "Policy Approval")
	roles = set(frappe.get_roles(user))
	for transition in workflow.transitions:
		if transition.action == action and transition.state == state:
			if transition.allowed in roles:
				return True
	return False


def run() -> None:
	results = []
	skipped = []

	for key, doctype, ptype, expected, why in CHECKS:
		user = USERS[key]
		if not frappe.db.exists("User", user):
			skipped.append(f"{key} ({user})")
			continue
		actual = bool(frappe.has_permission(doctype, ptype, user=user))
		results.append(
			{
				"who": key,
				"check": f"{ptype} {doctype}",
				"expected": expected,
				"actual": actual,
				"pass": actual == expected,
				"why": why,
			}
		)

	# Workflow: committee may submit; trustee may approve; self-approval is off.
	for key, action, state, expected, why in (
		("committee", "Submit for Approval", "Draft", True, "committee submits policy"),
		("committee", "Approve", "Submitted for Approval", False, "committee cannot approve"),
		("trustee", "Approve", "Submitted for Approval", True, "trustees approve policy"),
	):
		if not frappe.db.exists("User", USERS[key]):
			continue
		actual = transition_allowed(USERS[key], action, state)
		results.append(
			{
				"who": key,
				"check": f"workflow {action}",
				"expected": expected,
				"actual": actual,
				"pass": actual == expected,
				"why": why,
			}
		)

	workflow = frappe.get_doc("Workflow", "Policy Approval")
	approve = next(
		transition
		for transition in workflow.transitions
		if transition.action == "Approve" and transition.state == "Submitted for Approval"
	)
	results.append(
		{
			"who": "workflow",
			"check": "self approval disabled",
			"expected": False,
			"actual": bool(approve.allow_self_approval),
			"pass": not approve.allow_self_approval,
			"why": "the author cannot approve their own policy",
		}
	)

	for doctype, role, ptype, why in ROLE_GRANTS:
		actual = role_can(doctype, role, ptype)
		results.append(
			{
				"who": role,
				"check": f"{ptype} {doctype}",
				"expected": True,
				"actual": actual,
				"pass": actual,
				"why": why,
			}
		)

	failures = [row for row in results if not row["pass"]]

	print(f"{'WHO':<26} {'CHECK':<40} {'EXPECT':<7} {'ACTUAL':<7} RESULT")
	for row in results:
		print(
			f"{row['who']:<26} {row['check']:<40} {str(row['expected']):<7} "
			f"{str(row['actual']):<7} {'PASS' if row['pass'] else 'FAIL'}"
		)

	print(f"\n{len(results) - len(failures)} passed, {len(failures)} failed.")
	for row in failures:
		print(f"  FAIL {row['who']}: {row['check']} — {row['why']}")

	if skipped:
		print(f"\nSkipped {len(skipped)} check(s) because the user does not exist:")
		for entry in sorted(set(skipped)):
			print(f"  - {entry}")

	# Data-level observation, not a code permission.
	if frappe.db.exists("User", USERS["treasurer"]):
		treasurer_roles = set(frappe.get_roles(USERS["treasurer"]))
		if "Trustee" not in treasurer_roles:
			print(
				"\nNote: the treasurer login has the Treasurer role but not Trustee. "
				"At a CIO the treasurer is a trustee: grant both roles so they can see "
				"the board papers as well as the books."
			)

	if failures:
		frappe.throw(f"{len(failures)} role checks failed. See the table above.")


@frappe.whitelist()
def access_matrix() -> list[dict]:
	"""For the docs: what each test user can reach."""
	out = []
	for key, user in USERS.items():
		out.append(
			{
				"user": key,
				"email": user,
				"sessions": frappe.has_permission("Club Session", user=user),
				"members": frappe.has_permission("Member", user=user),
				"money": frappe.has_permission("Cashbook Entry", user=user),
				"compliance": frappe.has_permission("Volunteer", user=user),
				"governance": frappe.has_permission("Policy", user=user),
				"website": frappe.has_permission("News Post", user=user),
				"medical": frappe.has_permission("Member Medical Record", user=user),
			}
		)
	return out
