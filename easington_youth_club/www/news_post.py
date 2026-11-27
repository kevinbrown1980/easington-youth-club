import frappe
from frappe import _
from frappe.utils import formatdate


def get_context(context):
	slug = (frappe.form_dict.get("slug") or "").strip("/")
	post = frappe.db.get_value(
		"News Post", {"slug": slug, "published": 1}, ["name", "title", "summary", "content", "publish_date", "category", "cover_image"], as_dict=True
	)

	if not post:
		raise frappe.DoesNotExistError(_("That news post could not be found."))

	context.no_cache = 1
	context.post = post
	context.date_label = formatdate(post.publish_date)
	context.title = f"{post.title} — Easington Youth Club"
	context.description = post.summary or post.title
