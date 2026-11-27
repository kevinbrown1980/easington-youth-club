import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt


class CashbookEntry(Document):
	def validate(self):
		self.recorded_by = self.recorded_by or frappe.session.user
		if flt(self.amount) <= 0:
			frappe.throw(_("Amount must be more than zero."))
		self.check_period_lock()
		self.warn_missing_receipt()

	def check_period_lock(self) -> None:
		"""A reconciled month is closed to new entries."""
		if self.flags.get("ignore_period_lock") or not self.date:
			return

		locked = frappe.db.exists(
			"Month End",
			{"locked": 1, "from_date": ("<=", self.date), "to_date": (">=", self.date)},
		)
		if locked:
			frappe.throw(
				_("The month containing {0} is locked. Reopen the month end, or post a correction in an open month.").format(
					self.date
				),
				title=_("Month locked"),
			)

	def warn_missing_receipt(self) -> None:
		if self.entry_type == "Expense" and not self.receipt:
			frappe.msgprint(
				_("No receipt attached. Your financial controls policy expects evidence for every payment."),
				indicator="orange",
				alert=True,
			)
