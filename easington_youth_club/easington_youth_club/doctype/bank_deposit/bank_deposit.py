import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt


class BankDeposit(Document):
	def validate(self):
		for line in self.entries:
			if not line.amount:
				line.amount = frappe.db.get_value("Cashbook Entry", line.cashbook_entry, "amount")
		self.amount = flt(sum(flt(line.amount) for line in self.entries), 2)

		if self.amount <= 0:
			frappe.throw(_("Add at least one cash entry to this deposit."))

	def on_submit(self):
		for line in self.entries:
			frappe.db.set_value(
				"Cashbook Entry",
				line.cashbook_entry,
				{
					"banked_on": self.deposit_date,
					"bank_reference": self.reference,
				},
			)

	def on_cancel(self):
		for line in self.entries:
			frappe.db.set_value(
				"Cashbook Entry",
				line.cashbook_entry,
				{"banked_on": None, "bank_reference": None},
			)
