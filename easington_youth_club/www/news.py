import frappe
from frappe.utils import formatdate, today


def get_context(context):
	context.no_cache = 1
	context.title = "News — Easington Youth Club"
	context.description = "News, updates and stories from Easington Youth Club."

	posts = frappe.get_all(
		"News Post",
		filters={"published": 1, "publish_date": ("<=", today())},
		fields=["title", "slug", "route", "summary", "publish_date", "category", "cover_image"],
		order_by="publish_date desc",
		limit=30,
	)

	for post in posts:
		post.date_label = formatdate(post.publish_date)
		post.url = f"/{post.route}" if post.route else f"/news/{post.slug}"

	context.posts = posts
