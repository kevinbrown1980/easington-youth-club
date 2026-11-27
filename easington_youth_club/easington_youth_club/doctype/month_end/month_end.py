import frappe
from frappe.model.document import Document
from frappe.utils import flt


class MonthEnd(Document):
	def validate(self):
		self.calculate_totals()

	def calculate_totals(self) -> None:
		rows = frappe.db.sql(
			"""
			select entry_type, sum(amount) as total
			from `tabCashbook Entry`
			where docstatus = 1 and date between %(from_date)s and %(to_date)s
			group by entry_type
			""",
			{"from_date": self.from_date, "to_date": self.to_date},
			as_dict=True,
		)

		totals = {row.entry_type: flt(row.total) for row in rows}
		self.income_total = totals.get("Income", 0)
		self.expense_total = totals.get("Expense", 0)
		self.cashbook_balance = flt(self.income_total - self.expense_total, 2)

		if self.bank_balance is not None:
			self.difference = flt(flt(self.bank_balance) - flt(self.cashbook_balance), 2)
