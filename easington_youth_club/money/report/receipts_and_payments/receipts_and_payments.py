"""Receipts and payments account - the statement a small charity files."""

import frappe
from frappe import _
from frappe.utils import flt


def execute(filters=None):
	filters = filters or {}
	from_date = filters.get("from_date") or frappe.utils.get_year_start(frappe.utils.today())
	to_date = filters.get("to_date") or frappe.utils.today()

	rows = frappe.db.sql(
		"""
		select c.rp_heading as heading,
			coalesce(sum(case when e.entry_type = 'Income' then e.amount else 0 end), 0) as received,
			coalesce(sum(case when e.entry_type = 'Expense' then e.amount else 0 end), 0) as paid
		from `tabCashbook Entry` e
		join `tabCashbook Category` c on c.name = e.category
		where e.docstatus = 1 and e.date between %(from_date)s and %(to_date)s
		group by c.rp_heading
		order by c.rp_heading
		""",
		{"from_date": from_date, "to_date": to_date},
		as_dict=True,
	)

	columns = [
		{"label": _("Heading"), "fieldname": "heading", "fieldtype": "Data", "width": 320},
		{"label": _("Received"), "fieldname": "received", "fieldtype": "Currency", "width": 140},
		{"label": _("Paid"), "fieldname": "paid", "fieldtype": "Currency", "width": 140},
	]

	data = []
	for row in rows:
		data.append(
			{"heading": row.heading, "received": flt(row.received, 2), "paid": flt(row.paid, 2)}
		)

	total_received = sum(row["received"] for row in data)
	total_paid = sum(row["paid"] for row in data)

	data.append({"heading": _("Total"), "received": total_received, "paid": total_paid, "bold": 1})
	data.append(
		{
			"heading": _("Net movement for the period"),
			"received": None,
			"paid": None,
			"bold": 1,
		}
	)

	report_summary = [
		{"label": _("Receipts"), "value": total_received, "datatype": "Currency", "indicator": "Green"},
		{"label": _("Payments"), "value": total_paid, "datatype": "Currency", "indicator": "Red"},
		{"label": _("Net"), "value": flt(total_received - total_paid, 2), "datatype": "Currency"},
	]

	return columns, data, None, None, report_summary
