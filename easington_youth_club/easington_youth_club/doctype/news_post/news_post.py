import re

from frappe.model.document import Document
from frappe.utils import today


class NewsPost(Document):
	def validate(self):
		self.set_slug()
		self.route = f"news/{self.slug}"
		if not self.publish_date:
			self.publish_date = today()

	def set_slug(self) -> None:
		if self.slug:
			self.slug = self._slugify(self.slug)
			return
		self.slug = self._slugify(self.title or "")

	def _slugify(self, value: str) -> str:
		value = value.lower().strip()
		value = re.sub(r"[^a-z0-9\s-]", "", value)
		value = re.sub(r"[\s-]+", "-", value)
		return value.strip("-")
