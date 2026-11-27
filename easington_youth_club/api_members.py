"""Members, guardians, consents and medical notes."""

import frappe
from frappe import _
from frappe.utils import flt, today


@frappe.whitelist()
def get_members(search: str = "", status: str = "") -> list[dict]:
	filters = {}
	if search:
		filters["full_name"] = ("like", f"%{search}%")
	if status:
		filters["status"] = status

	members = frappe.get_all(
		"Member",
		filters=filters,
		fields=[
			"name",
			"full_name",
			"age",
			"age_band",
			"status",
			"date_of_birth",
			"join_date",
			"left_date",
			"photo",
		],
		order_by="full_name asc",
		limit=300,
	)

	for member in members:
		guardian = frappe.get_all(
			"Member Guardian",
			filters={"parent": member.name, "parenttype": "Member"},
			fields=["guardian"],
			limit=1,
		)
		member["guardian"] = None
		member["guardian_mobile"] = None
		if guardian:
			details = frappe.db.get_value(
				"Guardian", guardian[0].guardian, ["full_name", "mobile"], as_dict=True
			)
			member["guardian"] = details.full_name if details else None
			member["guardian_mobile"] = details.mobile if details else None

	return members


@frappe.whitelist()
def get_member(name: str) -> dict:
	doc = frappe.get_doc("Member", name)
	doc.check_permission("read")

	guardians = []
	for row in doc.guardians:
		details = frappe.db.get_value(
			"Guardian",
			row.guardian,
			["name", "full_name", "relationship", "mobile", "email", "preferred_contact_method"],
			as_dict=True,
		)
		if details:
			details["is_primary"] = bool(row.is_primary)
			details["can_collect"] = bool(row.can_collect)
			guardians.append(details)

	consents = frappe.get_all(
		"Member Consent",
		filters={"member": name},
		fields=[
			"name",
			"consent_type",
			"granted",
			"granted_by",
			"relationship",
			"granted_on",
			"expires_on",
			"withdrawn_on",
		],
		order_by="consent_type asc, granted_on desc",
	)

	can_edit_medical = frappe.has_permission("Member Medical Record", "write")
	medical = None
	if can_edit_medical:
		record = frappe.get_all(
			"Member Medical Record",
			filters={"member": name},
			fields=[
				"name",
				"allergies",
				"medical_conditions",
				"medication",
				"medication_instructions",
				"additional_needs",
				"consent_to_emergency_treatment",
				"doctor_name",
				"doctor_phone",
				"last_reviewed_on",
				"notes",
			],
			limit=1,
		)
		medical = record[0] if record else None

	consent_meta = frappe.get_meta("Member Consent").get_field("consent_type")

	return {
		"name": doc.name,
		"full_name": doc.full_name,
		"first_name": doc.first_name,
		"last_name": doc.last_name,
		"date_of_birth": str(doc.date_of_birth or ""),
		"age": doc.age,
		"age_band": doc.age_band,
		"status": doc.status,
		"school": doc.school,
		"join_date": str(doc.join_date or ""),
		"left_date": str(doc.left_date or ""),
		"address": doc.address,
		"postcode": doc.postcode,
		"photo": doc.photo,
		"notes": doc.notes,
		"guardians": guardians,
		"consents": consents,
		"medical": medical,
		"can_edit_medical": can_edit_medical,
		"consent_types": [v for v in (consent_meta.options or "").split("\n") if v],
	}


@frappe.whitelist(methods=["POST"])
def create_member(
	first_name: str,
	last_name: str,
	date_of_birth: str,
	guardian_name: str = "",
	guardian_mobile: str = "",
	guardian_email: str = "",
	status: str = "Active",
) -> dict:
	if not (first_name and last_name and date_of_birth):
		frappe.throw(_("First name, last name and date of birth are required."))

	member = frappe.get_doc(
		{
			"doctype": "Member",
			"first_name": first_name.strip(),
			"last_name": last_name.strip(),
			"date_of_birth": date_of_birth,
			"status": status,
			"join_date": today(),
		}
	)

	if guardian_name:
		guardian = _find_or_create_guardian(
			guardian_name.strip(), mobile=guardian_mobile, email=guardian_email
		)
		member.append("guardians", {"guardian": guardian, "is_primary": 1, "can_collect": 1})

	member.insert()
	return {"name": member.name, "full_name": member.full_name}


_MEMBER_FIELDS = {
	"first_name",
	"last_name",
	"date_of_birth",
	"status",
	"join_date",
	"school",
	"address",
	"postcode",
	"photo",
	"notes",
}


@frappe.whitelist(methods=["POST"])
def update_member(name: str, **fields) -> dict:
	doc = frappe.get_doc("Member", name)
	doc.check_permission("write")

	for key, value in fields.items():
		if key in _MEMBER_FIELDS:
			doc.set(key, value if value != "" else None)

	doc.save()
	return {"name": doc.name, "full_name": doc.full_name, "status": doc.status}


def _find_or_create_guardian(name: str, mobile: str = "", email: str = "", relationship: str = "Parent"):
	existing = frappe.db.get_value("Guardian", {"full_name": name, "mobile": mobile or ("is", "not set")})
	if existing:
		return existing

	guardian = frappe.get_doc(
		{
			"doctype": "Guardian",
			"full_name": name,
			"relationship": relationship or "Parent",
			"mobile": mobile or None,
			"email": email or None,
		}
	)
	guardian.insert(ignore_permissions=True)
	return guardian.name


@frappe.whitelist(methods=["POST"])
def add_member_guardian(
	member: str,
	full_name: str,
	relationship: str = "Parent",
	mobile: str = "",
	email: str = "",
	is_primary: int = 0,
	can_collect: int = 1,
) -> dict:
	doc = frappe.get_doc("Member", member)
	doc.check_permission("write")

	if not full_name:
		frappe.throw(_("The guardian needs a name."))

	guardian = _find_or_create_guardian(full_name, mobile=mobile, email=email, relationship=relationship)
	existing = [row.guardian for row in doc.guardians]
	if guardian in existing:
		frappe.throw(_("{0} is already linked to this member.").format(full_name))

	doc.append(
		"guardians",
		{"guardian": guardian, "is_primary": int(bool(is_primary)), "can_collect": int(bool(can_collect))},
	)
	doc.save()
	return {"guardian": guardian}


@frappe.whitelist(methods=["POST"])
def update_guardian(name: str, **fields) -> dict:
	doc = frappe.get_doc("Guardian", name)
	doc.check_permission("write")

	for key in ("full_name", "relationship", "mobile", "email", "preferred_contact_method", "address", "postcode", "notes"):
		if key in fields:
			doc.set(key, fields[key] if fields[key] != "" else None)
	doc.save()
	return {"name": doc.name}


@frappe.whitelist(methods=["POST"])
def remove_member_guardian(member: str, guardian: str) -> dict:
	doc = frappe.get_doc("Member", member)
	doc.check_permission("write")
	doc.guardians = [row for row in doc.guardians if row.guardian != guardian]
	doc.save()
	return {"removed": guardian}


@frappe.whitelist(methods=["POST"])
def set_member_guardian_flags(member: str, guardian: str, is_primary: int = 0, can_collect: int = 1) -> dict:
	doc = frappe.get_doc("Member", member)
	doc.check_permission("write")

	for row in doc.guardians:
		if row.guardian == guardian:
			row.is_primary = int(bool(is_primary))
			row.can_collect = int(bool(can_collect))
			doc.save()
			return {"guardian": guardian}

	frappe.throw(_("That guardian is not linked to this member."))


@frappe.whitelist(methods=["POST"])
def import_members(rows) -> dict:
	"""Create members from a CSV-shaped list, one guardian and consents each."""
	if isinstance(rows, str):
		rows = frappe.parse_json(rows)
	if not rows:
		frappe.throw(_("Add some rows to import."))

	created = 0
	skipped = 0
	errors = []

	consent_map = (
		("consent_photo", "Photography & Video"),
		("consent_medical", "Medical & Emergency"),
		("consent_data", "Data Processing"),
	)

	for offset, row in enumerate(rows, start=2):
		first_name = (row.get("first_name") or "").strip()
		last_name = (row.get("last_name") or "").strip()
		date_of_birth = (row.get("date_of_birth") or "").strip()

		try:
			if not (first_name and last_name and date_of_birth):
				raise ValueError("first name, last name and date of birth are required")

			existing = frappe.db.get_value(
				"Member",
				{"first_name": first_name, "last_name": last_name, "date_of_birth": date_of_birth},
			)
			if existing:
				skipped += 1
				continue

			member = frappe.get_doc(
				{
					"doctype": "Member",
					"first_name": first_name,
					"last_name": last_name,
					"date_of_birth": date_of_birth,
					"status": (row.get("status") or "Active").strip(),
					"join_date": (row.get("join_date") or "").strip() or today(),
					"school": (row.get("school") or "").strip() or None,
					"address": (row.get("address") or "").strip() or None,
					"postcode": (row.get("postcode") or "").strip() or None,
					"notes": (row.get("notes") or "").strip() or None,
				}
			)

			guardian_name = (row.get("guardian_name") or "").strip()
			if guardian_name:
				guardian = _find_or_create_guardian(
					guardian_name,
					mobile=(row.get("guardian_mobile") or "").strip(),
					email=(row.get("guardian_email") or "").strip(),
					relationship=(row.get("guardian_relationship") or "Parent").strip(),
				)
				member.append("guardians", {"guardian": guardian, "is_primary": 1, "can_collect": 1})

			member.insert()

			for key, consent_type in consent_map:
				if _truthy(row.get(key)):
					frappe.get_doc(
						{
							"doctype": "Member Consent",
							"member": member.name,
							"consent_type": consent_type,
							"granted": 1,
							"granted_by": guardian_name or None,
							"relationship": (row.get("guardian_relationship") or "").strip() or None,
							"granted_on": today(),
						}
					).insert()

			created += 1
		except Exception as error:
			errors.append(
				{
					"row": offset,
					"name": f"{first_name} {last_name}".strip() or "(no name)",
					"error": str(error),
				}
			)

	return {"created": created, "skipped": skipped, "errors": errors[:25]}


def _truthy(value) -> bool:
	return str(value or "").strip().lower() in ("1", "yes", "y", "true", "x", "✓")


@frappe.whitelist(methods=["POST"])
def add_consent(
	member: str,
	consent_type: str,
	granted: int = 1,
	granted_by: str = "",
	relationship: str = "",
	granted_on: str = "",
	expires_on: str = "",
	notes: str = "",
) -> dict:
	member_doc = frappe.get_doc("Member", member)
	member_doc.check_permission("read")

	if not consent_type:
		frappe.throw(_("Choose what the consent covers."))

	doc = frappe.get_doc(
		{
			"doctype": "Member Consent",
			"member": member,
			"consent_type": consent_type,
			"granted": int(bool(granted)),
			"granted_by": granted_by or None,
			"relationship": relationship or None,
			"granted_on": granted_on or today(),
			"expires_on": expires_on or None,
			"notes": notes or None,
		}
	)
	doc.insert()
	return {"name": doc.name}


@frappe.whitelist(methods=["POST"])
def withdraw_consent(name: str, withdrawn_on: str = "") -> dict:
	doc = frappe.get_doc("Member Consent", name)
	doc.check_permission("write")
	doc.withdrawn_on = withdrawn_on or today()
	doc.granted = 0
	doc.save()
	return {"name": doc.name, "withdrawn_on": str(doc.withdrawn_on)}


_MEDICAL_FIELDS = {
	"allergies",
	"medical_conditions",
	"medication",
	"medication_instructions",
	"additional_needs",
	"consent_to_emergency_treatment",
	"doctor_name",
	"doctor_phone",
	"notes",
}


@frappe.whitelist(methods=["POST"])
def save_medical(member: str, **fields) -> dict:
	member_doc = frappe.get_doc("Member", member)
	member_doc.check_permission("read")

	existing = frappe.db.get_value("Member Medical Record", {"member": member})
	if existing:
		doc = frappe.get_doc("Member Medical Record", existing)
		doc.check_permission("write")
	else:
		if not frappe.has_permission("Member Medical Record", "create"):
			frappe.throw(_("You do not have permission to record medical information."), frappe.PermissionError)
		doc = frappe.new_doc("Member Medical Record")
		doc.member = member

	for key, value in fields.items():
		if key in _MEDICAL_FIELDS:
			if key == "consent_to_emergency_treatment":
				doc.set(key, int(bool(value)))
			else:
				doc.set(key, value if value != "" else None)

	doc.last_reviewed_on = today()
	doc.reviewed_by = frappe.session.user
	doc.save()

	return {"name": doc.name}
