import frappe
from frappe.utils import today


def get_context(context):
	context.no_cache = 1
	context.title = "What's On — Easington Youth Club"
	context.description = (
		"Junior and Senior youth club every Wednesday, Duke of Edinburgh's Award on Mondays, "
		"plus events and fundraisers at Easington Youth Club."
	)
	context.fee = frappe.db.get_single_value("EYC Settings", "default_session_fee") or 1.5

	context.events = frappe.get_all(
		"Club Event",
		filters={
			"published": 1,
			"status": "Scheduled",
			"start_date": (">=", today()),
		},
		fields=[
			"title",
			"start_date",
			"end_date",
			"start_time",
			"end_time",
			"location",
			"summary",
			"category",
			"price",
			"requires_booking",
		],
		order_by="start_date asc",
		limit=12,
	)
