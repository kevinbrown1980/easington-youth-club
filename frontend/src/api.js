import { frappeRequest } from "frappe-ui";

/** frappe-ui unwraps `message` for us, but older shapes still arrive wrapped. */
export function unwrap(data) {
	if (data && typeof data === "object" && "message" in data && !Array.isArray(data)) {
		return data.message;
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
