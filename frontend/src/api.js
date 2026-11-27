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

/** Turn a frappe-ui failure into an Error whose message reads like a sentence. */
export async function request(options) {
	const headers = {
		...(options.headers || {}),
		"X-Frappe-CSRF-Token": window.csrf_token || "",
	};

	try {
		return unwrap(await frappeRequest({ ...options, headers }));
	} catch (error) {
		const message =
			(error?.messages && error.messages[0]) ||
			error?.message ||
			"Something went wrong. Please try again.";
		const wrapped = new Error(message);
		wrapped.status = error?.status;
		wrapped.messages = error?.messages;
		throw wrapped;
	}
}
