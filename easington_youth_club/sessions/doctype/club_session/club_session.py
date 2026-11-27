import frappe
from frappe.model.document import Document
from frappe.utils import flt


class ClubSession(Document):
	def validate(self):
		self.set_default_fee()
		self.set_row_fees()
		self.calculate_expected()
		self.calculate_variance()
		self.check_cash_controls()

	def set_default_fee(self) -> None:
		if not self.fee_per_attendee:
			self.fee_per_attendee = frappe.db.get_single_value("EYC Settings", "default_session_fee") or 0

	def set_row_fees(self) -> None:
		for row in self.attendance:
			if row.status == "Absent":
				row.fee_due = 0
			elif not row.fee_due:
				row.fee_due = self.fee_per_attendee

	def calculate_expected(self) -> None:
		paying = [row for row in self.attendance if row.status in ("Present", "Late")]
		self.expected_attendance = len(paying)
		self.expected_takings = flt(
			sum(flt(row.fee_due) for row in paying if row.paid), 2
		)

	def calculate_variance(self) -> None:
		if self.cash_counted is None:
			self.variance = None
			return
		self.variance = flt(flt(self.cash_counted) - flt(self.expected_takings), 2)

	def check_cash_controls(self) -> None:
		"""Warn where the club's financial controls policy expects more detail."""
		if self.cash_counted is None:
			return

		if not self.counted_by:
			frappe.msgprint(
				"Record who counted the cash before this session is banked.",
				title="Cash counted by nobody",
				indicator="orange",
			)

		if flt(self.variance) and not self.second_counter:
			frappe.msgprint(
				f"Cash counted differs from expected takings by {self.variance}. "
				"A second counter should be recorded when the count does not match.",
				title="Variance without a second counter",
				indicator="orange",
			)
