import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import add_years, today


class Policy(Document):
	def validate(self):
		self.enforce_separation_of_duties()
		self.stamp_approval()
		self.set_review_date()

	def enforce_separation_of_duties(self) -> None:
		"""The author of a policy cannot be the person who approves it."""
		if self.status != "Approved":
			return
		if self.approved_by and self.owner and self.approved_by == self.owner:
			frappe.throw(
				_("A policy cannot be approved by the person who wrote it. "
				  "Ask another trustee to approve {0}.").format(self.title)
			)

	def stamp_approval(self) -> None:
		if self.status == "Approved" and not self.approved_on:
			self.approved_on = today()
			self.approved_by = frappe.session.user
			if not self.effective_from:
				self.effective_from = today()

	def set_review_date(self) -> None:
		if self.approved_on and not self.next_review_on:
			self.next_review_on = add_years(self.approved_on, 1)
