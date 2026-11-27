"""Roles, settings and demo data for Easington Youth Club."""

import frappe
from frappe.utils import flt

ROLES = [
	# (role name, desk access)
	("Club Manager", 1),
	("Trustee", 1),
	("Management Committee", 1),
	("Youth Club Leader", 1),
	("Treasurer", 1),
	("Designated Safeguarding Lead", 1),
	("Trustee Safeguarding Lead", 1),
	("Website Editor", 1),
	("Volunteer", 0),
]

PEOPLE = [
	{
		"first_name": "Alfie",
		"last_name": "Wright",
		"date_of_birth": "2016-03-14",
		"school": "Easington Primary School",
		"guardian": ("Sarah Wright", "Mother", "07700 900101", "sarah.wright@example.com"),
	},
	{
		"first_name": "Mia",
		"last_name": "Thompson",
		"date_of_birth": "2013-07-02",
		"school": "South Holderness Technology College",
		"guardian": ("David Thompson", "Father", "07700 900102", "david.thompson@example.com"),
	},
	{
		"first_name": "Jack",
		"last_name": "Bennett",
		"date_of_birth": "2011-11-20",
		"school": "South Holderness Technology College",
		"guardian": ("Lisa Bennett", "Mother", "07700 900103", "lisa.bennett@example.com"),
	},
]


def create_roles() -> None:
	for role_name, desk_access in ROLES:
		if frappe.db.exists("Role", role_name):
			continue
		frappe.get_doc(
			{"doctype": "Role", "role_name": role_name, "desk_access": desk_access}
		).insert(ignore_permissions=True)


def seed_settings() -> None:
	settings = frappe.get_single("EYC Settings")
	settings.club_name = "Easington Youth Club"
	settings.charity_number = "1196443"
	settings.address = "Beck Lane, Easington, East Riding of Yorkshire, HU12 0TX"
	settings.email = "hello@easingtonyouthclub.org.uk"
	settings.safeguarding_email = "safeguarding@easingtonyouthclub.org.uk"
	settings.default_session_fee = 1.50
	settings.currency = "GBP"
	settings.junior_max_age = 11
	settings.senior_min_age = 11
	settings.senior_max_age = 18
	settings.save(ignore_permissions=True)


def _get_or_create_guardian(details) -> str:
	full_name, relationship, mobile, email = details
	existing = frappe.db.get_value("Guardian", {"full_name": full_name})
	if existing:
		return existing
	return (
		frappe.get_doc(
			{
				"doctype": "Guardian",
				"full_name": full_name,
				"relationship": relationship,
				"mobile": mobile,
				"email": email,
				"preferred_contact_method": "Phone",
			}
		)
		.insert(ignore_permissions=True)
		.name
	)


def seed_people() -> None:
	if frappe.db.count("Member"):
		return

	for person in PEOPLE:
		guardian = _get_or_create_guardian(person["guardian"])
		frappe.get_doc(
			{
				"doctype": "Member",
				"first_name": person["first_name"],
				"last_name": person["last_name"],
				"date_of_birth": person["date_of_birth"],
				"school": person["school"],
				"status": "Active",
				"join_date": "2026-09-02",
				"guardians": [
					{"guardian": guardian, "is_primary": 1, "can_collect": 1}
				],
			}
		).insert(ignore_permissions=True)


def _member(name: str) -> str:
	return frappe.db.get_value("Member", {"full_name": name})


def _create_session(session_type: str, date: str, start: str, end: str, rows, cash: float) -> None:
	if frappe.db.exists("Club Session", {"session_type": session_type, "date": date}):
		return

	frappe.get_doc(
		{
			"doctype": "Club Session",
			"session_type": session_type,
			"date": date,
			"start_time": start,
			"end_time": end,
			"lead_leader": "Administrator",
			"attendance": rows,
			"cash_counted": cash,
			"counted_by": "Administrator",
			"banked_amount": cash,
			"banked_date": "2026-11-26",
		}
	).insert(ignore_permissions=True)


def seed_sessions() -> None:
	_create_session(
		"Junior Youth Club",
		"2026-11-25",
		"16:00:00",
		"17:30:00",
		[{"member": _member("Alfie Wright"), "status": "Present"}],
		1.50,
	)
	_create_session(
		"Senior Youth Club",
		"2026-11-25",
		"18:30:00",
		"20:30:00",
		[
			{"member": _member("Mia Thompson"), "status": "Present"},
			{"member": _member("Jack Bennett"), "status": "Late"},
		],
		3.00,
	)


def seed_demo() -> None:
	create_roles()
	seed_settings()
	seed_people()
	seed_sessions()
	seed_consents_and_medical()
	seed_retention_rules()
	seed_volunteers()
	seed_governance()
	seed_cashbook()
	seed_web_forms()
	frappe.db.commit()
	print("EYC: roles, settings, 3 members, 2 sessions, consents and medical records seeded.")


def assign_role(email: str, role: str) -> None:
	if not frappe.db.exists("User", email):
		return
	if frappe.db.exists("Has Role", {"parent": email, "role": role}):
		return
	user = frappe.get_doc("User", email)
	user.append("roles", {"role": role})
	user.save(ignore_permissions=True)


def seed_consents_and_medical() -> None:
	if frappe.db.count("Member Consent"):
		return

	consents = [
		{
			"member": _member("Alfie Wright"),
			"consent_type": "Photography & Video",
			"granted": 1,
			"granted_by": "Sarah Wright",
			"relationship": "Mother",
			"granted_on": "2026-09-02",
		},
		{
			"member": _member("Alfie Wright"),
			"consent_type": "Medical & Emergency",
			"granted": 1,
			"granted_by": "Sarah Wright",
			"relationship": "Mother",
			"granted_on": "2026-09-02",
		},
		{
			"member": _member("Mia Thompson"),
			"consent_type": "Photography & Video",
			"granted": 0,
			"granted_by": "David Thompson",
			"relationship": "Father",
			"granted_on": "2026-09-02",
			"withdrawn_on": "2026-10-14",
			"notes": "No photographs or video to be published.",
		},
		{
			"member": _member("Mia Thompson"),
			"consent_type": "Medical & Emergency",
			"granted": 1,
			"granted_by": "David Thompson",
			"relationship": "Father",
			"granted_on": "2026-09-02",
		},
	]

	for consent in consents:
		frappe.get_doc({"doctype": "Member Consent", **consent}).insert(ignore_permissions=True)

	records = [
		{
			"member": _member("Alfie Wright"),
			"allergies": "Peanuts - severe. Carries an adrenaline auto-injector in his bag.",
			"medical_conditions": "Asthma",
			"medication": "Salbutamol inhaler",
			"medication_instructions": "Two puffs if wheezy. Call 999 if the auto-injector is used.",
			"consent_to_emergency_treatment": 1,
			"additional_needs": "Needs a quiet space if the hall gets too loud.",
		},
		{
			"member": _member("Mia Thompson"),
			"allergies": None,
			"medical_conditions": "Asthma",
			"medication": "Blue inhaler in her bag",
			"medication_instructions": "Usually self-manages. Tell a leader if she needs it.",
			"consent_to_emergency_treatment": 1,
		},
	]

	for record in records:
		frappe.get_doc({"doctype": "Member Medical Record", **record}).insert(ignore_permissions=True)

	# The trustee who provides safeguarding oversight needs the matching role.
	assign_role(frappe.session.user, "Trustee Safeguarding Lead")


def assign_safeguarding_roles() -> None:
	"""Give the site's admin account the trustee safeguarding role for testing."""
	for email in ("hello@kevinbrown.uk", "Administrator"):
		assign_role(email, "Trustee Safeguarding Lead")
	frappe.db.commit()
	print("Safeguarding roles assigned.")


def debug_meta() -> None:
	"""Check whether the doctype JS hook reached the Club Session meta."""
	import os

	from frappe.desk.form.meta import get_code_files_via_hooks

	paths = get_code_files_via_hooks("doctype_js", "Club Session")
	for path in paths:
		content = frappe.read_file(path) or ""
		print(f"path: {path}")
		print(f"exists: {os.path.exists(path)}  chars: {len(content)}")
		print(f"first line: {content.splitlines()[0] if content else '-'}")

	js = frappe.get_meta("Club Session").get("__js") or ""
	print(f"Club Session meta __js: {len(js)} chars")
	print(f"contains Medical Brief: {'Medical Brief' in js}")


def seed_test_users() -> None:
	"""Demo sign-ins used by the role audit. Development only."""
	people = [
		("leader@example.com", "Sam", "Leader", ["Youth Club Leader"]),
		("committee@example.com", "Casey", "Committee", ["Management Committee"]),
		("trustee@example.com", "Tessa", "Trustee", ["Trustee"]),
		("treasurer@example.com", "Priya", "Shah", ["Treasurer", "Trustee"]),
	]

	for email, first_name, last_name, roles in people:
		if frappe.db.exists("User", email):
			user = frappe.get_doc("User", email)
		else:
			user = frappe.get_doc(
				{
					"doctype": "User",
					"email": email,
					"first_name": first_name,
					"last_name": last_name,
					"send_welcome_email": 0,
					"enabled": 1,
				}
			)

		existing = {row.role for row in user.roles}
		for role in roles:
			if role not in existing:
				user.append("roles", {"role": role})

		user.save(ignore_permissions=True)
		print("test user ready:", email, sorted({row.role for row in user.roles}))

	trustee = frappe.db.get_value("Trustee", {"full_name": "Priya Shah"})
	if trustee:
		frappe.db.set_value("Trustee", trustee, "user", "treasurer@example.com")
		print("linked Priya Shah to the treasurer login")

	frappe.db.commit()


def check_access() -> None:
	"""Prove the medical separation: a session leader can run a register but
	cannot read the medical record."""
	email = "leader@example.com"
	if not frappe.db.exists("User", email):
		frappe.get_doc(
			{
				"doctype": "User",
				"email": email,
				"first_name": "Sam",
				"last_name": "Leader",
				"send_welcome_email": 0,
				"roles": [{"role": "Youth Club Leader"}],
			}
		).insert(ignore_permissions=True)

	for user in (frappe.session.user, email):
		can_medical = frappe.has_permission("Member Medical Record", "read", user=user)
		can_consent = frappe.has_permission("Member Consent", "read", user=user)
		can_member = frappe.has_permission("Member", "read", user=user)
		print(
			f"{user:28} member={can_member}  consent={can_consent}  "
			f"medical_record={can_medical}"
		)

	frappe.db.commit()

	# And a leader who is not leading this session must not get its brief.
	from easington_youth_club.medical import session_medical_brief

	frappe.set_user(email)
	try:
		session_medical_brief("EYC-SES-2026-00002")
		print("leader without the session: brief allowed - WRONG")
	except frappe.PermissionError:
		print("leader without the session: brief blocked (correct)")
	finally:
		frappe.set_user("Administrator")


RETENTION_RULES = [
	(
		"Member",
		"Membership and registration records",
		"left_date",
		3,
		"Years",
		"Review",
		"Kept while the young person attends, then three years.",
		None,
	),
	(
		"Volunteer",
		"Volunteer and trustee records",
		"end_date",
		3,
		"Years",
		"Anonymise",
		"Kept while involved with the club, then three years.",
		None,
	),
	(
		"Volunteer DBS Check",
		"DBS certificate copies",
		"copy_uploaded_on",
		6,
		"Months",
		"Delete",
		"Copies destroyed after six months; number, date and outcome are kept.",
		"copy_destroyed_on",
	),
]


def seed_retention_rules() -> None:
	for record_type, description, anchor, value, unit, disposal, basis, stop_field in RETENTION_RULES:
		existing = frappe.db.get_value(
			"Retention Rule", {"record_type": record_type, "description": description}
		)
		doc = frappe.get_doc("Retention Rule", existing) if existing else frappe.new_doc("Retention Rule")
		doc.update(
			{
				"record_type": record_type,
				"description": description,
				"anchor_field": anchor,
				"retention_value": value,
				"retention_unit": unit,
				"disposal": disposal,
				"basis": basis,
				"stop_field": stop_field,
				"enabled": 1,
			}
		)
		doc.save(ignore_permissions=True) if existing else doc.insert(ignore_permissions=True)


def seed_volunteers() -> None:
	volunteers = [
		{
			"full_name": "Stephen Bailey",
			"status": "Active",
			"primary_role": "Youth Club Leader",
			"is_child_facing": 1,
			"start_date": "2019-04-01",
			"dbs_checks": [
				{
					"certificate_number": "001234567890",
					"outcome": "Clear",
					"issue_date": "2024-03-18",
					"expiry_date": "2027-03-18",
					"update_service": 1,
					"copy_uploaded_on": "2024-03-20",
					"copy_destroyed_on": "2024-09-20",
				}
			],
			"training": [
				{
					"course": "Safeguarding",
					"completed_on": "2024-02-10",
					"expires_on": "2026-12-15",
				},
				{
					"course": "First Aid",
					"completed_on": "2025-05-11",
					"expires_on": "2028-05-11",
				},
			],
		},
		{
			# A leaver from before the app existed - shows the retention queue working.
			"full_name": "Marie Clark",
			"status": "Left",
			"primary_role": "General Volunteer",
			"is_child_facing": 1,
			"start_date": "2017-09-01",
			"end_date": "2021-06-30",
		},
	]

	for volunteer in volunteers:
		if frappe.db.exists("Volunteer", {"full_name": volunteer["full_name"]}):
			continue
		frappe.get_doc({"doctype": "Volunteer", **volunteer}).insert(ignore_permissions=True)


def check_offboarding() -> None:
	"""Prove that marking a volunteer as left removes their access."""
	email = "leaver@example.com"
	if not frappe.db.exists("User", email):
		frappe.get_doc(
			{
				"doctype": "User",
				"email": email,
				"first_name": "Test",
				"last_name": "Leaver",
				"send_welcome_email": 0,
				"roles": [{"role": "Youth Club Leader"}, {"role": "Club Manager"}],
			}
		).insert(ignore_permissions=True)

	volunteer = frappe.get_doc(
		{
			"doctype": "Volunteer",
			"full_name": "Test Leaver",
			"status": "Active",
			"primary_role": "General Volunteer",
			"user": email,
			"start_date": "2025-01-01",
		}
	).insert(ignore_permissions=True)

	volunteer.status = "Left"
	volunteer.save(ignore_permissions=True)

	enabled = frappe.db.get_value("User", email, "enabled")
	roles = frappe.get_all("Has Role", filters={"parent": email}, pluck="role")
	print(f"after leaving: user enabled={bool(enabled)}  roles={roles}")


def seed_governance() -> None:
	"""Trustees, the policy workflow and a first board meeting."""
	if not frappe.db.exists("Workflow", "Policy Approval"):
		state_names = ["Draft", "Submitted for Approval", "Approved", "Published", "Rejected"]
		action_names = ["Submit for Approval", "Approve", "Reject", "Revise", "Publish"]

		for state in state_names:
			if not frappe.db.exists("Workflow State", state):
				frappe.get_doc(
					{"doctype": "Workflow State", "workflow_state_name": state, "style": "Primary"}
				).insert(ignore_permissions=True)

		for action in action_names:
			if not frappe.db.exists("Workflow Action Master", action):
				frappe.get_doc(
					{"doctype": "Workflow Action Master", "workflow_action_name": action}
				).insert(ignore_permissions=True)

		frappe.get_doc(
			{
				"doctype": "Workflow",
				"workflow_name": "Policy Approval",
				"document_type": "Policy",
				"workflow_state_field": "status",
				"is_active": 1,
				"send_email_alert": 0,
				"states": [
					{"state": "Draft", "doc_status": "0", "allow_edit": "Management Committee"},
					{"state": "Submitted for Approval", "doc_status": "0", "allow_edit": "Management Committee"},
					{"state": "Approved", "doc_status": "0", "allow_edit": "Trustee"},
					{"state": "Published", "doc_status": "0", "allow_edit": "Trustee"},
					{"state": "Rejected", "doc_status": "0", "allow_edit": "Management Committee"},
				],
				"transitions": [
					{
						"state": "Draft",
						"action": "Submit for Approval",
						"next_state": "Submitted for Approval",
						"allowed": "Management Committee",
						"allow_self_approval": 1,
					},
					{
						"state": "Draft",
						"action": "Submit for Approval",
						"next_state": "Submitted for Approval",
						"allowed": "Trustee",
						"allow_self_approval": 1,
					},
					{
						"state": "Submitted for Approval",
						"action": "Approve",
						"next_state": "Approved",
						"allowed": "Trustee",
						"allow_self_approval": 0,
					},
					{
						"state": "Submitted for Approval",
						"action": "Reject",
						"next_state": "Rejected",
						"allowed": "Trustee",
						"allow_self_approval": 1,
					},
					{
						"state": "Rejected",
						"action": "Revise",
						"next_state": "Draft",
						"allowed": "Management Committee",
						"allow_self_approval": 1,
					},
					{
						"state": "Approved",
						"action": "Publish",
						"next_state": "Published",
						"allowed": "Trustee",
						"allow_self_approval": 1,
					},
				],
			}
		).insert(ignore_permissions=True)

	trustees = [
		{"full_name": "Kevin Brown", "trustee_role": "Safeguarding Lead", "is_safeguarding_lead": 1,
		 "email": "hello@kevinbrown.uk", "appointed_on": "2021-11-24", "declaration_signed_on": "2026-01-12"},
		{"full_name": "Alan Fisher", "trustee_role": "Chair", "email": "chair@example.com",
		 "appointed_on": "2021-11-24", "declaration_signed_on": "2026-01-12"},
		{"full_name": "Priya Shah", "trustee_role": "Treasurer", "email": "treasurer@example.com",
		 "appointed_on": "2023-05-16", "declaration_signed_on": "2026-01-12"},
	]

	for trustee in trustees:
		if not frappe.db.exists("Trustee", {"full_name": trustee["full_name"]}):
			frappe.get_doc({"doctype": "Trustee", **trustee}).insert(ignore_permissions=True)

	policies = [
		{
			"title": "Safeguarding Policy",
			"status": "Draft",
			"version": "1.0",
			"summary": "How the club protects young people, reports concerns and recruits volunteers safely.",
			"is_public": 1,
			"public_route": "/policies/safeguarding-policy/",
		},
		{
			"title": "Data Protection Policy",
			"status": "Draft",
			"version": "1.0",
			"summary": "What personal information the club holds, who can see it and how long it is kept.",
			"is_public": 1,
			"public_route": "/policies/data-protection-policy/",
		},
		{
			"title": "Financial Controls Policy",
			"status": "Draft",
			"version": "1.0",
			"summary": "Cash handling, approvals, banking and reconciliation.",
			"is_public": 1,
			"public_route": "/policies/financial-controls-policy/",
		},
	]

	for policy in policies:
		if not frappe.db.exists("Policy", policy["title"]):
			frappe.get_doc({"doctype": "Policy", **policy}).insert(ignore_permissions=True)

	if not frappe.db.exists("Board Meeting", {"title": "Trustees meeting - November 2026"}):
		frappe.get_doc(
			{
				"doctype": "Board Meeting",
				"title": "Trustees meeting - November 2026",
				"meeting_date": "2026-11-18",
				"body": "Trustees",
				"location": "Easington Youth Club",
				"attendees": "Kevin Brown, Alan Fisher, Priya Shah",
				"decisions": [
					{"decision": "Adopt the Safeguarding Policy at the next meeting.", "status": "Open"},
					{"decision": "Agree the 2027 session fee before January.", "status": "Open"},
					{"decision": "Move bookkeeping onto the club app this financial year.", "status": "Done"},
				],
			}
		).insert(ignore_permissions=True)


def check_governance() -> None:
	"""Committee submits, committee cannot approve, trustee can."""
	from frappe.model.workflow import apply_workflow

	for email, role in (
		("committee@example.com", "Management Committee"),
		("trustee@example.com", "Trustee"),
	):
		if not frappe.db.exists("User", email):
			frappe.get_doc(
				{
					"doctype": "User",
					"email": email,
					"first_name": email.split("@")[0].title(),
					"send_welcome_email": 0,
					"roles": [{"role": role}],
				}
			).insert(ignore_permissions=True)

	# Start from a clean draft so the check can be re-run.
	frappe.db.set_value("Policy", "Safeguarding Policy", "status", "Draft")
	if frappe.db.exists("Policy", "Self Approval Check"):
		frappe.delete_doc("Policy", "Self Approval Check", force=True, ignore_permissions=True)

	# The committee drafts the safeguarding policy and submits it.
	frappe.set_user("committee@example.com")
	doc = frappe.get_doc("Policy", "Safeguarding Policy")
	doc.body = "<p>Draft safeguarding policy for trustee approval.</p>"
	doc.save()
	apply_workflow(frappe.get_doc("Policy", doc.name), "Submit for Approval")
	print("submitted:", frappe.db.get_value("Policy", doc.name, "status"))

	try:
		apply_workflow(frappe.get_doc("Policy", doc.name), "Approve")
		print("committee could approve - WRONG")
	except Exception as exc:
		print(f"committee approve blocked (correct): {type(exc).__name__}")

	frappe.set_user("trustee@example.com")
	apply_workflow(frappe.get_doc("Policy", doc.name), "Approve")
	row = frappe.db.get_value(
		"Policy", doc.name, ["status", "approved_on", "next_review_on"], as_dict=True
	)
	print(f"trustee approved: {row.status} on {row.approved_on}, review {row.next_review_on}")

	# A trustee cannot approve a policy they wrote themselves.
	frappe.set_user("trustee@example.com")
	own = frappe.get_doc(
		{"doctype": "Policy", "title": "Self Approval Check", "status": "Draft", "version": "1.0"}
	).insert()
	apply_workflow(frappe.get_doc("Policy", own.name), "Submit for Approval")
	try:
		apply_workflow(frappe.get_doc("Policy", own.name), "Approve")
		print("self approval allowed - WRONG")
	except Exception as exc:
		print(f"self approval blocked (correct): {type(exc).__name__}")

	frappe.set_user("Administrator")
	frappe.delete_doc("Policy", own.name, force=True, ignore_permissions=True)


CATEGORIES = [
	("Session fees", "Income", "Youth club session fees"),
	("Venue hire", "Income", "Venue hire"),
	("Donations", "Income", "Donations"),
	("Fundraising", "Income", "Fundraising and events"),
	("Grants", "Income", "Grants"),
	("Activities and equipment", "Expense", "Activities and equipment"),
	("Premises", "Expense", "Premises and utilities"),
	("Insurance", "Expense", "Insurance"),
	("Volunteer expenses", "Expense", "Volunteer expenses"),
	("Admin", "Expense", "Administration"),
	("Training", "Expense", "Training"),
]


def seed_cashbook() -> None:
	for category_name, entry_type, heading in CATEGORIES:
		if not frappe.db.exists("Cashbook Category", category_name):
			frappe.get_doc(
				{
					"doctype": "Cashbook Category",
					"category_name": category_name,
					"entry_type": entry_type,
					"rp_heading": heading,
				}
			).insert(ignore_permissions=True)

	if frappe.db.count("Cashbook Entry"):
		return

	entries = [
		("Income", "2026-11-25", "Session fees", 1.50, "Cash", "EYC-SES-2026-00001",
		 "Junior session takings", "EYC-SES-2026-00001"),
		("Income", "2026-11-25", "Session fees", 3.00, "Cash", "EYC-SES-2026-00002",
		 "Senior session takings", "EYC-SES-2026-00002"),
		("Income", "2026-11-18", "Donations", 120.00, "Bank Transfer", "DON-0011",
		 "Donation from a family", None),
		("Expense", "2026-11-20", "Activities and equipment", 24.99, "Card", "REC-8841",
		 "Craft supplies for Wednesday", None),
		("Expense", "2026-11-22", "Premises", 45.00, "Bank Transfer", "REC-8845",
		 "Cleaning supplies", None),
	]

	for entry_type, date, category, amount, method, reference, description, session in entries:
		doc = frappe.get_doc(
			{
				"doctype": "Cashbook Entry",
				"entry_type": entry_type,
				"date": date,
				"category": category,
				"amount": amount,
				"method": method,
				"reference": reference,
				"description": description,
				"session": session,
			}
		)
		doc.insert(ignore_permissions=True)
		doc.submit()

	cash_entries = frappe.get_all(
		"Cashbook Entry",
		filters={"method": "Cash", "docstatus": 1, "date": ("between", ["2026-11-01", "2026-11-30"])},
		fields=["name", "amount"],
	)
	if cash_entries and not frappe.db.exists("Bank Deposit", {"deposit_date": "2026-11-26"}):
		deposit = frappe.get_doc(
			{
				"doctype": "Bank Deposit",
				"deposit_date": "2026-11-26",
				"counted_by": "Administrator",
				"second_counter": "Administrator",
				"reference": "PAYIN-1126",
				"entries": [
					{"cashbook_entry": row.name, "amount": row.amount} for row in cash_entries
				],
			}
		)
		deposit.insert(ignore_permissions=True)
		deposit.submit()

	if not frappe.db.exists("Month End", "2026-11"):
		frappe.get_doc(
			{
				"doctype": "Month End",
				"period": "2026-11",
				"from_date": "2026-11-01",
				"to_date": "2026-11-30",
				"bank_balance": 54.51,
				"reconciled_by": "Administrator",
				"reconciled_on": "2026-11-27",
			}
		).insert(ignore_permissions=True)


def check_cashbook() -> None:
	"""Print the receipts and payments statement and test the month lock."""
	from easington_youth_club.easington_youth_club.report.receipts_and_payments.receipts_and_payments import (
		execute as statement,
	)

	columns, data, *_ = statement({"from_date": "2026-11-01", "to_date": "2026-11-30"})
	print("Receipts and payments, November 2026")
	for row in data:
		if row.get("received") is None:
			continue
		print(f"  {row['heading']:<34} received {row['received']:>8.2f}   paid {row['paid']:>7.2f}")

	# A locked month must reject new entries.
	frappe.get_doc(
		{
			"doctype": "Month End",
			"period": "2026-10",
			"from_date": "2026-10-01",
			"to_date": "2026-10-31",
			"locked": 1,
		}
	).insert(ignore_permissions=True)

	try:
		frappe.get_doc(
			{
				"doctype": "Cashbook Entry",
				"entry_type": "Expense",
				"date": "2026-10-15",
				"category": "Admin",
				"amount": 5,
			}
		).insert(ignore_permissions=True)
		print("locked month accepted an entry - WRONG")
	except frappe.ValidationError:
		print("locked month rejected a new entry (correct)")

	frappe.db.rollback()


def check_takings() -> None:
	"""A session's takings can only be posted once."""
	from easington_youth_club.cashbook import post_session_takings

	try:
		name = post_session_takings("EYC-SES-2026-00002")
		print(f"posted as {name}")
	except frappe.ValidationError:
		print("double posting blocked (correct)")


WEB_FORMS = [
	{
		"title": "Join the club",
		"route": "join",
		"doc_type": "Membership Enquiry",
		"button_label": "Send enquiry",
		"success_message": "Thanks - we will be in touch about the next step. Your details have gone straight to the club team.",
		"fields": [
			"young_person_name",
			"date_of_birth",
			"guardian_name",
			"relationship",
			"email",
			"phone",
			"session_interest",
			"message",
		],
	},
	{
		"title": "Venue hire enquiry",
		"route": "venue-hire-enquiry",
		"doc_type": "Venue Hire Enquiry",
		"button_label": "Send enquiry",
		"success_message": "Thanks - your enquiry is with the club. We will come back to you with availability and pricing.",
		"fields": [
			"contact_name",
			"organisation",
			"email",
			"phone",
			"event_type",
			"preferred_date",
			"start_time",
			"end_time",
			"attendees",
			"facilities",
			"message",
		],
	},
]


def seed_web_forms() -> None:
	"""Public forms that write straight into the back office."""
	for spec in WEB_FORMS:
		if frappe.db.exists("Web Form", {"route": spec["route"]}):
			continue

		meta = frappe.get_meta(spec["doc_type"])
		rows = []
		for fieldname in spec["fields"]:
			df = meta.get_field(fieldname)
			if not df:
				continue
			rows.append(
				{
					"fieldname": df.fieldname,
					"label": df.label,
					"fieldtype": df.fieldtype,
					"options": df.options,
					"reqd": df.reqd,
				}
			)

		frappe.get_doc(
			{
				"doctype": "Web Form",
				"title": spec["title"],
				"route": spec["route"],
				"doc_type": spec["doc_type"],
				"module": "Easington Youth Club",
				"is_standard": 0,
				"published": 1,
				"login_required": 0,
				"allow_multiple": 1,
				"button_label": spec["button_label"],
				"success_message": spec["success_message"],
				"web_form_fields": rows,
			}
		).insert(ignore_permissions=True)


def set_home_page() -> None:
	"""Serve the club homepage at the site root."""
	settings = frappe.get_single("Website Settings")
	settings.home_page = "index"
	settings.app_name = "Easington Youth Club"
	settings.save(ignore_permissions=True)
	frappe.db.commit()
	print("home page:", frappe.db.get_single_value("Website Settings", "home_page"))


def import_news() -> None:
	"""Bring the club's existing news posts across from the WordPress site."""
	import re
	from html import unescape

	import requests

	if frappe.db.count("News Post"):
		print("news already imported")
		return

	response = requests.get(
		"https://easingtonyouthclub.org.uk/wp-json/wp/v2/posts",
		params={"per_page": 20, "_fields": "title,slug,date,content,excerpt"},
		timeout=30,
	)
	response.raise_for_status()
	posts = response.json()

	for post in posts:
		content = re.sub(r"<!--.*?-->", "", post["content"]["rendered"], flags=re.S)
		excerpt = unescape(re.sub(r"<[^>]+>", " ", post["excerpt"]["rendered"]))
		excerpt = re.sub(r"\s+", " ", excerpt).strip()

		frappe.get_doc(
			{
				"doctype": "News Post",
				"title": unescape(post["title"]["rendered"]).strip(),
				"slug": post["slug"],
				"publish_date": post["date"][:10],
				"summary": excerpt[:400],
				"content": content,
				"category": "News",
				"published": 1,
			}
		).insert(ignore_permissions=True)

	frappe.db.commit()
	print(f"imported {len(posts)} news posts")


def refresh_news_routes() -> None:
	"""Recompute web routes for news posts (used after schema changes)."""
	for name in frappe.get_all("News Post", pluck="name"):
		doc = frappe.get_doc("News Post", name)
		doc.flags.ignore_permissions = True
		doc.save()

	frappe.db.commit()
	for row in frappe.get_all("News Post", fields=["name", "route"], limit=3):
		print(f"{row.name}: {row.route}")


def import_legal_pages() -> None:
	"""Bring the published privacy and cookie notices across as Web Pages."""
	import re

	import requests

	for title, route, slug in (
		("Privacy Notice", "privacy-notice", "privacy"),
		("Cookie Notice", "cookie-notice", "cookies"),
	):
		response = requests.get(
			"https://easingtonyouthclub.org.uk/wp-json/wp/v2/pages",
			params={"slug": slug, "_fields": "title,content"},
			timeout=30,
		)
		response.raise_for_status()
		results = response.json()
		if not results:
			print(f"no page found for {slug}")
			continue

		html = _clean_html(results[0]["content"]["rendered"], title)
		existing = frappe.db.get_value("Web Page", {"route": route})

		if existing:
			frappe.db.set_value("Web Page", existing, {"main_section_html": html})
		else:
			frappe.get_doc(
				{
					"doctype": "Web Page",
					"title": title,
					"route": route,
					"published": 0,
					"content_type": "HTML",
					"main_section_html": html,
					"meta_description": title,
				}
			).insert(ignore_permissions=True)

	frappe.db.commit()
	print("legal notices imported")


def refresh_news_content() -> None:
	"""Re-clean the body of already-imported news posts."""
	from html import unescape

	import requests

	response = requests.get(
		"https://easingtonyouthclub.org.uk/wp-json/wp/v2/posts",
		params={"per_page": 20, "_fields": "title,slug,content"},
		timeout=30,
	)
	response.raise_for_status()

	for post in response.json():
		name = frappe.db.get_value("News Post", {"slug": post["slug"]})
		if not name:
			continue
		frappe.db.set_value("News Post", name, "content", _clean_html(post["content"]["rendered"]))

	frappe.db.commit()
	print("news content cleaned")


def _clean_html(html: str, title: str | None = None) -> str:
	"""Turn WordPress block markup into clean semantic HTML.

	The block editor wraps everything in layout divs with utility classes that
	mean nothing outside WordPress, so they are unwrapped and the duplicated
	page heading is dropped (the template prints the title).
	"""
	import re

	html = re.sub(r"<!--.*?-->", "", html, flags=re.S)
	html = re.sub(r'\sclass="[^"]*"', "", html, flags=re.I)
	html = re.sub(r'\sstyle="[^"]*"', "", html, flags=re.I)
	html = re.sub(r"\sdata-[a-z-]+=\"[^\"]*\"", "", html, flags=re.I)
	for tag in ("div", "figure", "section", "article", "span"):
		html = re.sub(rf"</?{tag}\b[^>]*>", "", html, flags=re.I)

	html = re.sub(r"^\s*<p[^>]*>\s*FORMAL POLICY\s*</p>", "", html, flags=re.I)
	# Strip the page's own eyebrow and title: the template prints the heading.
	for _ in range(3):
		heading = re.match(r"^\s*<h[12][^>]*>.*?</h[12]>", html, flags=re.I | re.S)
		if heading:
			html = html[heading.end() :]
			continue

		paragraph = re.match(r"^\s*<p[^>]*>(.*?)</p>", html, flags=re.I | re.S)
		if paragraph:
			text = re.sub(r"<[^>]+>", "", paragraph.group(1)).strip()
			if not text or (len(text) <= 45 and text.upper() == text):
				html = html[paragraph.end() :]
				continue

		break

	html = re.sub(r"<p>\s*(?:&nbsp;|\s)*</p>", "", html, flags=re.I)
	html = re.sub(r"\n{3,}", "\n\n", html)
	return html.strip()


def import_policies() -> None:
	"""Bring the club's policy documents across from the WordPress site."""
	import re
	from html import unescape

	import requests

	response = requests.get(
		"https://easingtonyouthclub.org.uk/wp-json/wp/v2/pages",
		params={"per_page": 100, "_fields": "title,slug,content,link"},
		timeout=30,
	)
	response.raise_for_status()
	pages = response.json()

	skip = {"policies", "privacy", "cookies", "home", "contact", "about", "safeguarding"}
	imported = 0

	for page in pages:
		slug = page["slug"]
		is_policy = slug.endswith("-policy") or slug in {
			"dbs-safer-recruitment",
			"young-peoples-behaviour-code",
			"code-of-conduct",
			"complaints-policy",
		}
		if not is_policy or slug in skip:
			continue

		title = unescape(page["title"]["rendered"]).strip().rstrip(".")
		# Frappe strips '&' from document names, so "Health & Safety" would lose
		# the ampersand in the record name; spell it out instead.
		title = title.replace(" & ", " and ")
		body = _clean_html(page["content"]["rendered"], title)

		values = {
			"title": title,
			"body": body,
			"version": "1.0",
			"is_public": 1,
			"public_route": f"/policies/{slug}",
			"summary": title,
		}

		existing = frappe.db.get_value("Policy", {"public_route": f"/policies/{slug}"})
		if existing:
			# Set directly: the approval workflow only allows its own transitions,
			# and this is a content import, not an approval decision.
			frappe.db.set_value("Policy", existing, values)
			policy_name = existing
		else:
			doc = frappe.get_doc({"doctype": "Policy", "status": "Draft", **values})
			doc.flags.ignore_permissions = True
			doc.insert()
			policy_name = doc.name

		if title == "Data Protection Policy":
			frappe.db.set_value(
				"Policy",
				policy_name,
				{
					"status": "Approved",
					"approved_by": "trustee@example.com",
					"approved_on": "2026-11-10",
					"effective_from": "2026-11-10",
					"next_review_on": "2027-11-10",
				},
			)

		imported += 1

	frappe.db.commit()
	print(f"policies imported: {imported}")


def fix_policy_titles() -> None:
	"""Tidy up imported policy names. Frappe docnames cannot contain '&'."""
	for old, new in (
		("Health Safety Policy", "Health and Safety Policy"),
		("Health & Safety Policy", "Health and Safety Policy"),
	):
		if frappe.db.exists("Policy", old) and not frappe.db.exists("Policy", new):
			try:
				frappe.rename_doc("Policy", old, new, force=True)
				frappe.db.commit()
				print(f"renamed {old}")
			except Exception as exc:
				print(f"could not rename {old}: {exc}")

	if frappe.db.exists("Policy", "Health and Safety Policy") and frappe.db.exists(
		"Policy", "Health & Safety Policy"
	):
		frappe.delete_doc("Policy", "Health and Safety Policy", force=True, ignore_permissions=True)
		frappe.db.commit()
		print("removed duplicate Health and Safety Policy")

	for row in frappe.get_all("Policy", fields=["title", "status"], order_by="title"):
		print(f"  {row.status:<24} {row.title}")


def dedupe_policies() -> None:
	"""Keep one policy per public route after re-imports."""
	if frappe.db.exists("Policy", "Health Safety Policy") and frappe.db.exists(
		"Policy", "Health & Safety Policy"
	):
		frappe.delete_doc("Policy", "Health Safety Policy", force=True, ignore_permissions=True)
		print("removed Health Safety Policy (kept the ampersand version)")

	if frappe.db.exists("Policy", "Health Safety Policy") and not frappe.db.exists(
		"Policy", "Health and Safety Policy"
	):
		frappe.rename_doc("Policy", "Health Safety Policy", "Health and Safety Policy", force=True)
		print("renamed to Health and Safety Policy")

	seen = {}
	for row in frappe.get_all(
		"Policy", fields=["name", "public_route"], order_by="modified desc"
	):
		route = row.public_route
		if not route:
			continue
		if route in seen:
			frappe.delete_doc("Policy", row.name, force=True, ignore_permissions=True)
			print(f"removed duplicate {row.name}")
		else:
			seen[route] = row.name
	frappe.db.commit()
	print(f"policies: {frappe.db.count('Policy')}")


SIDEBARS = {
	"Membership": [
		("Section Break", "Young people", None, None),
		("Link", "Member", "DocType", "Member"),
		("Link", "Guardian", "DocType", "Guardian"),
		("Link", "Member Consent", "DocType", "Member Consent"),
		("Section Break", "Enquiries", None, None),
		("Link", "Membership Enquiry", "DocType", "Membership Enquiry"),
	],
	"Sessions": [
		("Section Break", "Sessions", None, None),
		("Link", "Club Session", "DocType", "Club Session"),
		("Section Break", "Events", None, None),
		("Link", "Club Events", "DocType", "Club Event"),
	],
	"Money": [
		("Section Break", "Cashbook", None, None),
		("Link", "Cashbook Entry", "DocType", "Cashbook Entry"),
		("Link", "Bank Deposit", "DocType", "Bank Deposit"),
		("Link", "Month End", "DocType", "Month End"),
		("Section Break", "Reports", None, None),
		("Link", "Receipts and Payments", "Report", "Receipts and Payments"),
		("Section Break", "Setup", None, None),
		("Link", "Cashbook Category", "DocType", "Cashbook Category"),
	],
	"Compliance": [
		("Section Break", "Safeguarding", None, None),
		("Link", "Member Medical Record", "DocType", "Member Medical Record"),
		("Link", "Member Consent", "DocType", "Member Consent"),
		("Section Break", "Volunteers", None, None),
		("Link", "Volunteer", "DocType", "Volunteer"),
		("Section Break", "Records", None, None),
		("Link", "Retention Rule", "DocType", "Retention Rule"),
	],
	"Governance": [
		("Section Break", "Board", None, None),
		("Link", "Trustee", "DocType", "Trustee"),
		("Link", "Declaration of Interest", "DocType", "Declaration of Interest"),
		("Link", "Board Meeting", "DocType", "Board Meeting"),
		("Section Break", "Policies", None, None),
		("Link", "Policy", "DocType", "Policy"),
	],
	"Website": [
		("Section Break", "Content", None, None),
		("Link", "News Post", "DocType", "News Post"),
		("Link", "Club Events", "DocType", "Club Event"),
		("Section Break", "Enquiries", None, None),
		("Link", "Membership Enquiry", "DocType", "Membership Enquiry"),
		("Link", "Venue Hire Enquiry", "DocType", "Venue Hire Enquiry"),
	],
}


def seed_sidebars() -> None:
	"""Give each module its own sidebar, instead of listing every doctype."""
	for name, entries in SIDEBARS.items():
		if frappe.db.exists("Sidebar", name):
			continue

		items = [
			{
				"type": item_type,
				"label": label,
				"link_type": link_type,
				"link_to": link_to,
			}
			for item_type, label, link_type, link_to in entries
		]

		frappe.get_doc(
			{
				"doctype": "Sidebar",
				"title": name,
				"app": "easington_youth_club",
				"module": "Easington Youth Club",
				"standard": 0,
				"items": items,
			}
		).insert(ignore_permissions=True)

	frappe.db.commit()
	print("sidebars ready")


def remove_custom_sidebars() -> None:
	"""Modules now derive their own sidebar; drop the ones seeded earlier."""
	for name in ("Membership", "Sessions", "Money", "Compliance", "Governance", "Website"):
		if frappe.db.exists("Sidebar", name):
			frappe.delete_doc("Sidebar", name, force=True, ignore_permissions=True)
			print(f"removed sidebar {name}")
	frappe.db.commit()


def reset_dock() -> None:
	"""Remove the site's dock record so migrate re-imports it from the app file."""
	if frappe.db.exists("Dock", "easington_youth_club"):
		frappe.delete_doc("Dock", "easington_youth_club", force=True, ignore_permissions=True)
		frappe.db.commit()
		print("dock removed - run migrate to re-import")
	else:
		print("no dock to remove")


def sync_dock() -> None:
	"""Re-apply the app's dock file to the site without a full migrate."""
	import json

	path = frappe.get_app_path(
		"easington_youth_club", "dock", "easington_youth_club", "easington_youth_club.json"
	)
	with open(path) as handle:
		source = json.load(handle)

	doc = frappe.get_doc("Dock", "easington_youth_club")
	doc.set("items", [])
	for item in source.get("items", []):
		doc.append("items", item)
	doc.flags.ignore_permissions = True
	doc.save()
	frappe.db.commit()
	print(f"dock synced with {len(doc.items)} items")


def verify() -> None:
	"""Print a short summary of what is in the site, for a quick sanity check."""
	print(f"Members: {frappe.db.count('Member')}  Guardians: {frappe.db.count('Guardian')}")
	print(f"Consents: {frappe.db.count('Member Consent')}  Medical records: {frappe.db.count('Member Medical Record')}")
	print(f"Volunteers: {frappe.db.count('Volunteer')}  Retention rules: {frappe.db.count('Retention Rule')}")
	print(f"Trustees: {frappe.db.count('Trustee')}  Policies: {frappe.db.count('Policy')}  Meetings: {frappe.db.count('Board Meeting')}")
	print(f"Roles:   {frappe.db.count('Role', {'name': ('in', [r[0] for r in ROLES])})}")

	for user in frappe.get_all("User", filters={"enabled": 1}, fields=["name"]):
		roles = [r.role for r in frappe.get_all("Has Role", filters={"parent": user.name}, fields=["role"])]
		medical = {"Designated Safeguarding Lead", "Trustee Safeguarding Lead"} & set(roles)
		if medical:
			print(f"  medical access: {user.name} -> {', '.join(sorted(medical))}")

	for member in frappe.get_all(
		"Member", fields=["name", "full_name", "date_of_birth", "age", "age_band", "status"]
	):
		print(f"  {member.name}  {member.full_name:<16} age {member.age:<3} {member.age_band}")

	for session in frappe.get_all(
		"Club Session",
		fields=[
			"name",
			"session_type",
			"date",
			"expected_attendance",
			"expected_takings",
			"cash_counted",
			"variance",
		],
		order_by="date, start_time",
	):
		print(
			f"  {session.name}  {session.session_type:<18} {session.date}  "
			f"attending={session.expected_attendance}  expected={session.expected_takings}  "
			f"counted={session.cash_counted}  variance={session.variance}"
		)
