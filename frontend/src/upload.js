/** Upload a private file through Frappe and return its URL. */
export async function uploadFile(file, doctype = "") {
	const body = new FormData();
	body.append("file", file);
	body.append("is_private", "1");
	if (doctype) body.append("doctype", doctype);

	const response = await fetch("/api/method/upload_file", {
		method: "POST",
		headers: { "X-Frappe-CSRF-Token": window.csrf_token || "" },
		body,
	});
	const payload = await response.json();
	if (!response.ok || payload.exc) {
		throw new Error(payload.message || "The file could not be uploaded.");
	}
	return payload.message.file_url;
}
