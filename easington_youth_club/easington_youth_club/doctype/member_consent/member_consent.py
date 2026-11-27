import frappe
from frappe.model.document import Document


class MemberConsent(Document):
	def validate(self):
		if self.withdrawn_on and not self.granted:
			return
		if self.withdrawn_on:
			self.granted = 0
