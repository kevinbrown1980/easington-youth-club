from frappe.model.document import Document


class ClubEvent(Document):
	def validate(self):
		if self.end_date and self.start_date and self.end_date < self.start_date:
			from frappe import _

			self.end_date = self.start_date
			msg = _("End date cannot be before the start date.")
			import frappe

			frappe.msgprint(msg, indicator="orange", alert=True)
