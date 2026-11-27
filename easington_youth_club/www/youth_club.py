import frappe


def get_context(context):
	context.no_cache = 1
	context.title = "Youth Club — Easington Youth Club"
	context.description = (
		"Junior and Senior youth club sessions every Wednesday at Easington Youth Club. "
		"Junior up to age 11, 4:00-5:30pm. Senior ages 11-18, 6:30-8:30pm."
	)
	context.fee = frappe.db.get_single_value("EYC Settings", "default_session_fee") or 1.5
