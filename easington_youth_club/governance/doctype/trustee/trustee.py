import frappe
from frappe.model.document import Document


class Trustee(Document):
	def on_update(self):
		if self.status == "Resigned" and self.user and frappe.db.exists("User", self.user):
			frappe.db.set_value("User", self.user, "enabled", 0)
			frappe.db.delete("Has Role", {"parent": self.user, "role": "Trustee"})
			frappe.msgprint(
				frappe._("Login disabled and Trustee role removed for {0}.").format(self.user),
				indicator="orange",
				alert=True,
			)
