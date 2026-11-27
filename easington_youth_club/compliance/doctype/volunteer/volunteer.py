import frappe
from frappe.model.document import Document
from frappe.utils import today


class Volunteer(Document):
	def validate(self):
		self.set_end_date()

	def on_update(self):
		self.sync_access()

	def set_end_date(self) -> None:
		if self.status == "Left":
			if not self.end_date:
				self.end_date = today()
		else:
			self.end_date = None

	def sync_access(self) -> None:
		"""Remove desk access when a volunteer leaves.

		The Data Protection Policy asks for access to be removed promptly when
		someone stops volunteering, so this runs on every save.
		"""
		if not self.user or self.status != "Left" or not frappe.db.exists("User", self.user):
			return

		frappe.db.set_value("User", self.user, "enabled", 0)
		for role in ("Club Manager", "Management Committee", "Youth Club Leader", "Treasurer"):
			frappe.db.delete("Has Role", {"parent": self.user, "role": role})

		frappe.msgprint(
			frappe._("Login disabled and club roles removed for {0}.").format(self.user),
			indicator="orange",
			alert=True,
		)
