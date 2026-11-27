"""Cashbook, banking and month end."""

import calendar
from datetime import date

import frappe
from frappe import _
from frappe.utils import flt, getdate, today


def _month_bounds(month: str | None) -> tuple[date, date, str]:
	if month:
		year, mon = (int(part) for part in month.split("-")[:2])
	else:
		today_date = getdate(today())
		year, mon = today_date.year, today_date.month
	last_day = calendar.monthrange(year, mon)[1]
	return date(year, mon, 1), date(year, mon, last_day), f"{year:04d}-{mon:02d}"


@frappe.whitelist()
def get_cashbook(month: str = "", limit: int = 60) -> dict:
	from_date, to_date, period = _month_bounds(month)

	entries = frappe.get_all(
		"Cashbook Entry",
		filters={"docstatus": 1, "date": ("between", [from_date, to_date])},
		fields=[
			"name",
			"date",
			"entry_type",
			"category",
			"amount",
			"method",
			"description",
			"reference",
			"session",
			"receipt",
			"banked_on",
		],
		order_by="date desc, creation desc",
		limit=int(limit),
	)

	month_rows = frappe.db.sql(
		"""
		select entry_type, sum(amount) as total
		from `tabCashbook Entry`
		where docstatus = 1 and date between %(from_date)s and %(to_date)s
		group by entry_type
		""",
		{"from_date": from_date, "to_date": to_date},
		as_dict=True,
	)
	totals = {row.entry_type: flt(row.total) for row in month_rows}

	unbanked = frappe.get_all(
		"Cashbook Entry",
		filters={
			"docstatus": 1,
			"entry_type": "Income",
			"method": "Cash",
			"banked_on": ("is", "not set"),
		},
		fields=["name", "date", "category", "amount", "description", "session"],
		order_by="date asc",
	)
	for row in unbanked:
		row["amount"] = flt(row.amount)

	month_end = frappe.get_all(
		"Month End",
		filters={"from_date": from_date, "to_date": to_date},
		fields=["name", "locked", "bank_balance", "difference", "reconciled_on", "notes"],
		limit=1,
	)

	return {
		"period": period,
		"from_date": str(from_date),
		"to_date": str(to_date),
		"entries": entries,
		"income": totals.get("Income", 0),
		"expense": totals.get("Expense", 0),
		"net": flt(totals.get("Income", 0) - totals.get("Expense", 0), 2),
		"categories": frappe.get_all(
			"Cashbook Category",
			filters={"enabled": 1},
			fields=["name", "entry_type", "rp_heading"],
			order_by="entry_type, category_name",
		),
		"unbanked": unbanked,
		"unbanked_total": flt(sum(row["amount"] for row in unbanked), 2),
		"month_end": month_end[0] if month_end else None,
		"can_manage_money": frappe.has_permission("Month End", "create"),
		"can_bank": frappe.has_permission("Bank Deposit", "create"),
	}


@frappe.whitelist()
def get_deposits(limit: int = 10) -> list[dict]:
	deposits = frappe.get_all(
		"Bank Deposit",
		filters={"docstatus": 1},
		fields=["name", "deposit_date", "amount", "reference", "bank_account"],
		order_by="deposit_date desc",
		limit=int(limit),
	)
	for row in deposits:
		row["entry_count"] = frappe.db.count("Deposit Line", {"parent": row.name})
	return deposits


@frappe.whitelist(methods=["POST"])
def add_cashbook_entry(
	entry_type: str,
	date: str,
	category: str,
	amount: float,
	method: str = "Cash",
	description: str = "",
	session: str = "",
	reference: str = "",
	receipt: str = "",
) -> dict:
	if flt(amount) <= 0:
		frappe.throw(_("Amount must be more than zero."))

	entry = frappe.get_doc(
		{
			"doctype": "Cashbook Entry",
			"entry_type": entry_type,
			"date": date,
			"category": category,
			"amount": flt(amount),
			"method": method,
			"description": description or None,
			"session": session or None,
			"reference": reference or None,
			"receipt": receipt or None,
		}
	)
	entry.insert()
	entry.submit()
	return {"name": entry.name, "amount": flt(entry.amount)}


@frappe.whitelist(methods=["POST"])
def create_deposit(
	entries,
	deposit_date: str = "",
	reference: str = "",
	notes: str = "",
) -> dict:
	if isinstance(entries, str):
		entries = frappe.parse_json(entries)
	if not entries:
		frappe.throw(_("Choose the cash entries you are banking."))

	rows = []
	for name in entries:
		entry = frappe.get_doc("Cashbook Entry", name)
		if entry.docstatus != 1 or entry.entry_type != "Income" or entry.method != "Cash":
			frappe.throw(_("{0} is not a cash income entry.").format(name))
		if entry.banked_on:
			frappe.throw(_("{0} has already been banked.").format(name))
		rows.append({"cashbook_entry": entry.name, "date": entry.date, "amount": flt(entry.amount)})

	deposit = frappe.get_doc(
		{
			"doctype": "Bank Deposit",
			"deposit_date": deposit_date or today(),
			"reference": reference or None,
			"notes": notes or None,
			"entries": rows,
		}
	)
	deposit.insert()
	deposit.submit()

	return {"name": deposit.name, "amount": flt(deposit.amount)}


@frappe.whitelist()
def get_month_end(month: str = "") -> dict:
	from_date, to_date, period = _month_bounds(month)

	rows = frappe.db.sql(
		"""
		select entry_type, sum(amount) as total
		from `tabCashbook Entry`
		where docstatus = 1 and date between %(from_date)s and %(to_date)s
		group by entry_type
		""",
		{"from_date": from_date, "to_date": to_date},
		as_dict=True,
	)
	totals = {row.entry_type: flt(row.total) for row in rows}
	income = totals.get("Income", 0)
	expense = totals.get("Expense", 0)

	record = frappe.get_all(
		"Month End",
		filters={"from_date": from_date, "to_date": to_date},
		fields=["name", "locked", "bank_balance", "difference", "reconciled_on", "notes"],
		limit=1,
	)

	return {
		"period": period,
		"from_date": str(from_date),
		"to_date": str(to_date),
		"income": income,
		"expense": expense,
		"balance": flt(income - expense, 2),
		"record": record[0] if record else None,
		"can_manage_money": frappe.has_permission("Month End", "create"),
	}


@frappe.whitelist(methods=["POST"])
def save_month_end(month: str, bank_balance: float | None = None, notes: str = "", lock: int = 0) -> dict:
	if not frappe.has_permission("Month End", "create"):
		frappe.throw(_("Only the treasurer can close a month."), frappe.PermissionError)

	from_date, to_date, period = _month_bounds(month)
	existing = frappe.db.get_value("Month End", {"from_date": from_date, "to_date": to_date})

	if existing:
		doc = frappe.get_doc("Month End", existing)
		doc.check_permission("write")
	else:
		doc = frappe.new_doc("Month End")
		doc.period = period
		doc.from_date = from_date
		doc.to_date = to_date

	if bank_balance not in ("", None):
		doc.bank_balance = flt(bank_balance)
	doc.notes = notes or None
	doc.locked = int(bool(lock))
	if doc.locked:
		doc.reconciled_by = frappe.session.user
		doc.reconciled_on = today()

	doc.save()

	return {
		"name": doc.name,
		"locked": bool(doc.locked),
		"difference": flt(doc.difference) if doc.difference is not None else None,
	}


@frappe.whitelist(methods=["POST"])
def set_opening_balance(amount: float, date: str = "", note: str = "") -> dict:
	"""Post the one-off balance brought forward when the club moves onto the app."""
	if not frappe.has_permission("Cashbook Entry", "create"):
		frappe.throw(_("Only the treasurer can set an opening balance."), frappe.PermissionError)

	if flt(amount) <= 0:
		frappe.throw(_("Enter the balance brought forward."))

	if frappe.db.exists(
		"Cashbook Entry",
		{"docstatus": 1, "description": "Opening balance carried forward"},
	):
		frappe.throw(_("An opening balance has already been recorded. Amend that entry instead."))

	category = "Opening balance"
	if not frappe.db.exists("Cashbook Category", category):
		frappe.get_doc(
			{
				"doctype": "Cashbook Category",
				"category_name": category,
				"entry_type": "Income",
				"rp_heading": "Balance brought forward",
				"enabled": 1,
				"notes": "One-off opening balance recorded when the club moved onto the app.",
			}
		).insert(ignore_permissions=True)

	entry = frappe.get_doc(
		{
			"doctype": "Cashbook Entry",
			"entry_type": "Income",
			"date": date or today(),
			"category": category,
			"amount": flt(amount),
			"method": "Other",
			"description": "Opening balance carried forward",
			"reference": note or None,
		}
	)
	entry.insert()
	entry.submit()
	return {"name": entry.name, "amount": flt(entry.amount)}


@frappe.whitelist()
def export_cashbook(from_date: str, to_date: str) -> dict:
	rows = frappe.get_all(
		"Cashbook Entry",
		filters={"docstatus": 1, "date": ("between", [from_date, to_date])},
		fields=[
			"date",
			"entry_type",
			"category",
			"description",
			"reference",
			"method",
			"amount",
			"session",
			"banked_on",
			"receipt",
		],
		order_by="date asc, creation asc",
	)

	income = flt(sum(flt(row.amount) for row in rows if row.entry_type == "Income"), 2)
	expense = flt(sum(flt(row.amount) for row in rows if row.entry_type == "Expense"), 2)

	return {
		"from_date": from_date,
		"to_date": to_date,
		"rows": rows,
		"income": income,
		"expense": expense,
		"net": flt(income - expense, 2),
	}
