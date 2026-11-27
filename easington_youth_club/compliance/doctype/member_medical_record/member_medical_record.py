import frappe
from frappe.model.document import Document
from frappe.utils import today


class MemberMedicalRecord(Document):
	def validate(self):
		if not self.last_reviewed_on:
			self.last_reviewed_on = today()
			self.reviewed_by = frappe.session.user
