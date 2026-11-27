import frappe


def get_context(context):
	context.no_cache = 1
	context.title = "Easington Youth Club — a place to belong"
	context.description = (
		"A welcoming place for young people in Easington to meet, learn new skills, "
		"have fun and spend time with friends. Junior and Senior youth club every Wednesday."
	)
	context.fee = frappe.db.get_single_value("EYC Settings", "default_session_fee") or 1.5

	context.latest_news = frappe.get_all(
		"News Post",
		filters={"published": 1},
		fields=["title", "slug", "route", "summary", "publish_date"],
		order_by="publish_date desc",
		limit=2,
	)
