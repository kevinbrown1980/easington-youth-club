"""News, events and the enquiries that come from the website."""

import frappe
from frappe import _
from frappe.utils import getdate, today


# ------------------------------------------------------------------- news


@frappe.whitelist()
def get_news(limit: int = 40) -> list[dict]:
	posts = frappe.get_all(
		"News Post",
		fields=["name", "title", "slug", "route", "publish_date", "category", "published", "summary"],
		order_by="publish_date desc",
		limit=int(limit),
	)
	for row in posts:
		row["is_future"] = bool(row.publish_date and getdate(row.publish_date) > getdate(today()))
	return posts


@frappe.whitelist()
def get_news_post(name: str) -> dict:
	doc = frappe.get_doc("News Post", name)
	doc.check_permission("read")
	return {
		"name": doc.name,
		"title": doc.title,
		"slug": doc.slug,
		"route": doc.route,
		"summary": doc.summary,
		"content": doc.content,
		"category": doc.category,
		"publish_date": str(doc.publish_date or ""),
		"published": bool(doc.published),
	}


def _unique_slug(title: str, exclude: str = "") -> str:
	from easington_youth_club.api_governance import _slug

	base = _slug(title) or "news"
	slug = base
	suffix = 2
	while frappe.db.exists("News Post", {"slug": slug, "name": ("!=", exclude or "")}):
		slug = f"{base}-{suffix}"
		suffix += 1
	return slug


@frappe.whitelist(methods=["POST"])
def save_news_post(
	name: str = "",
	title: str = "",
	summary: str = "",
	content: str = "",
	category: str = "News",
	publish_date: str = "",
	published: int = 1,
) -> dict:
	if not title:
		frappe.throw(_("Give the story a title."))

	if name:
		doc = frappe.get_doc("News Post", name)
		doc.check_permission("write")
		if doc.title != title:
			doc.slug = _unique_slug(title, exclude=name)
	else:
		doc = frappe.new_doc("News Post")
		doc.slug = _unique_slug(title)

	doc.title = title
	doc.summary = summary or None
	doc.content = content or None
	doc.category = category or "News"
	doc.publish_date = publish_date or today()
	doc.published = int(bool(published))
	doc.save()

	return {"name": doc.name, "slug": doc.slug, "published": bool(doc.published)}


@frappe.whitelist(methods=["POST"])
def set_news_published(name: str, published: int = 1) -> dict:
	doc = frappe.get_doc("News Post", name)
	doc.check_permission("write")
	doc.published = int(bool(published))
	doc.save()
	return {"name": doc.name, "published": bool(doc.published)}


# ----------------------------------------------------------------- events


@frappe.whitelist()
def get_events(limit: int = 60) -> list[dict]:
	events = frappe.get_all(
		"Club Event",
		fields=[
			"name",
			"title",
			"status",
			"category",
			"published",
			"start_date",
			"end_date",
			"start_time",
			"end_time",
			"location",
			"summary",
			"requires_booking",
			"price",
		],
		order_by="start_date desc",
		limit=int(limit),
	)
	for row in events:
		row["is_upcoming"] = bool(row.start_date and getdate(row.start_date) >= getdate(today()))
	return events


@frappe.whitelist()
def get_event(name: str) -> dict:
	doc = frappe.get_doc("Club Event", name)
	doc.check_permission("read")
	return {
		"name": doc.name,
		"title": doc.title,
		"status": doc.status,
		"category": doc.category,
		"published": bool(doc.published),
		"start_date": str(doc.start_date or ""),
		"end_date": str(doc.end_date or ""),
		"start_time": str(doc.start_time or ""),
		"end_time": str(doc.end_time or ""),
		"location": doc.location,
		"summary": doc.summary,
		"requires_booking": bool(doc.requires_booking),
		"price": doc.price,
	}


@frappe.whitelist(methods=["POST"])
def save_event(
	name: str = "",
	title: str = "",
	status: str = "Scheduled",
	category: str = "Club event",
	published: int = 1,
	start_date: str = "",
	end_date: str = "",
	start_time: str = "",
	end_time: str = "",
	location: str = "",
	summary: str = "",
	requires_booking: int = 0,
	price: str = "",
) -> dict:
	if not (title and start_date):
		frappe.throw(_("An event needs a title and a start date."))

	if name:
		doc = frappe.get_doc("Club Event", name)
		doc.check_permission("write")
	else:
		doc = frappe.new_doc("Club Event")

	doc.title = title
	doc.status = status
	doc.category = category
	doc.published = int(bool(published))
	doc.start_date = start_date
	doc.end_date = end_date or None
	doc.start_time = start_time or None
	doc.end_time = end_time or None
	doc.location = location or None
	doc.summary = summary or None
	doc.requires_booking = int(bool(requires_booking))
	doc.price = price or None
	doc.save()

	return {"name": doc.name}


@frappe.whitelist(methods=["POST"])
def set_event_published(name: str, published: int = 1) -> dict:
	doc = frappe.get_doc("Club Event", name)
	doc.check_permission("write")
	doc.published = int(bool(published))
	doc.save()
	return {"name": doc.name, "published": bool(doc.published)}


# -------------------------------------------------------------- enquiries


@frappe.whitelist()
def get_enquiries() -> dict:
	membership = frappe.get_all(
		"Membership Enquiry",
		fields=[
			"name",
			"young_person_name",
			"date_of_birth",
			"status",
			"session_interest",
			"school",
			"guardian_name",
			"relationship",
			"email",
			"phone",
			"message",
			"source",
			"notes",
			"creation",
		],
		order_by="creation desc",
		limit=100,
	)
	venue = frappe.get_all(
		"Venue Hire Enquiry",
		fields=[
			"name",
			"contact_name",
			"organisation",
			"status",
			"event_type",
			"preferred_date",
			"start_time",
			"end_time",
			"attendees",
			"email",
			"phone",
			"message",
			"quoted_amount",
			"notes",
			"creation",
		],
		order_by="creation desc",
		limit=100,
	)
	return {"membership": membership, "venue": venue}


@frappe.whitelist(methods=["POST"])
def update_enquiry(
	kind: str,
	name: str,
	status: str = "",
	notes: str = "",
	quoted_amount: float | None = None,
	**fields,
) -> dict:
	allowed = {
		"membership": {
			"young_person_name",
			"date_of_birth",
			"guardian_name",
			"relationship",
			"email",
			"phone",
			"school",
			"session_interest",
			"message",
		},
		"venue": {
			"contact_name",
			"organisation",
			"email",
			"phone",
			"event_type",
			"preferred_date",
			"start_time",
			"end_time",
			"attendees",
			"message",
		},
	}

	if kind == "membership":
		doc = frappe.get_doc("Membership Enquiry", name)
	elif kind == "venue":
		doc = frappe.get_doc("Venue Hire Enquiry", name)
	else:
		frappe.throw(_("Unknown enquiry type."))

	doc.check_permission("write")
	if status:
		doc.status = status
	if notes is not None:
		doc.notes = notes or None
	if quoted_amount not in (None, "") and kind == "venue":
		doc.quoted_amount = quoted_amount

	for key, value in fields.items():
		if key in allowed[kind]:
			doc.set(key, value if value != "" else None)

	doc.save()
	return {"name": doc.name, "status": doc.status}


@frappe.whitelist(methods=["POST"])
def convert_enquiry(name: str) -> dict:
	"""Turn a membership enquiry into a member and their guardian."""
	enquiry = frappe.get_doc("Membership Enquiry", name)
	enquiry.check_permission("write")

	if enquiry.status == "Enrolled":
		frappe.throw(_("That enquiry has already been enrolled."))
	if not enquiry.date_of_birth:
		frappe.throw(_("Add the young person's date of birth to the enquiry before enrolling them."))

	first_name, _, last_name = (enquiry.young_person_name or "").strip().partition(" ")
	if not first_name:
		frappe.throw(_("The enquiry needs the young person's name."))

	member = frappe.get_doc(
		{
			"doctype": "Member",
			"first_name": first_name,
			"last_name": last_name or first_name,
			"date_of_birth": enquiry.date_of_birth,
			"status": "Active",
			"join_date": today(),
			"school": enquiry.school,
			"notes": f"From website enquiry {enquiry.name}.",
		}
	)

	if enquiry.guardian_name:
		from easington_youth_club.api_members import _find_or_create_guardian

		guardian = _find_or_create_guardian(
			enquiry.guardian_name.strip(), mobile=enquiry.phone, email=enquiry.email
		)
		member.append("guardians", {"guardian": guardian, "is_primary": 1, "can_collect": 1})

	member.insert()

	enquiry.status = "Enrolled"
	enquiry.notes = ((enquiry.notes or "") + f"\nEnrolled as {member.name}.").strip()
	enquiry.save()

	return {"member": member.name, "full_name": member.full_name}


@frappe.whitelist()
def get_web_summary() -> dict:
	return {
		"news_unpublished": frappe.db.count("News Post", {"published": 0}),
		"events_upcoming": frappe.db.count(
			"Club Event", {"published": 1, "start_date": (">=", today())}
		),
		"enquiries_new": frappe.db.count("Membership Enquiry", {"status": "New"})
		+ frappe.db.count("Venue Hire Enquiry", {"status": "New"}),
	}
