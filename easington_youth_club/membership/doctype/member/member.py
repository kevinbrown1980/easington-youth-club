import frappe
from frappe.model.document import Document
from frappe.utils import getdate, today


class Member(Document):
	def validate(self):
		self.set_full_name()
		self.set_age_and_band()
		self.set_status_dates()

	def set_full_name(self) -> None:
		parts = (self.first_name, self.last_name)
		self.full_name = " ".join(part.strip() for part in parts if part and part.strip())

	def set_age_and_band(self) -> None:
		if not self.date_of_birth:
			self.age = None
			self.age_band = None
			return

		dob = getdate(self.date_of_birth)
		today_date = getdate(today())
		if dob > today_date:
			frappe.throw("Date of birth cannot be in the future.")

		age = today_date.year - dob.year - ((today_date.month, today_date.day) < (dob.month, dob.day))
		self.age = age

		settings = frappe.get_cached_doc("EYC Settings")
		if age <= (settings.junior_max_age or 11):
			self.age_band = "Junior"
		elif age <= (settings.senior_max_age or 18):
			self.age_band = "Senior"
		else:
			self.age_band = "Out of range"

	def set_status_dates(self) -> None:
		if self.status == "Left":
			if not self.left_date:
				self.left_date = today()
		else:
			self.left_date = None
