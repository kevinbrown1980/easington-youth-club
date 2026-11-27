import { frappeRequest } from "frappe-ui";

/** frappe-ui unwraps `message` for us; only unwrap a bare single-key envelope. */
export function unwrap(data) {
	if (data && typeof data === "object" && !Array.isArray(data)) {
		const keys = Object.keys(data);
		if (keys.length === 1 && keys[0] === "message") {
			return data.message;
		}
	}
	return data;
}

export async function request(options) {
	const headers = {
		...(options.headers || {}),
		"X-Frappe-CSRF-Token": window.csrf_token || "",
	};
	return unwrap(await frappeRequest({ ...options, headers }));
}
