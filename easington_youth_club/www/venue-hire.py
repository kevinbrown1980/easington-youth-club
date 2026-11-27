import frappe


def get_context(context):
	context.no_cache = 1
	context.title = "Venue Hire — Easington Youth Club"
	context.description = (
		"Hire the youth club building, kitchen, playing field, play park or large marquee "
		"for parties, community groups and events in Easington. Every booking supports the club."
	)
