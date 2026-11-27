/** Tiny helpers for the plain-text editors that sit over HTML fields. */

function escape(value) {
	return value
		.replace(/&/g, "&amp;")
		.replace(/</g, "&lt;")
		.replace(/>/g, "&gt;");
}

/** Plain text in, paragraphs out. Existing HTML is left alone. */
export function textToHtml(text) {
	const value = (text || "").trim();
	if (!value) return "";
	if (/<[a-z][\s\S]*>/i.test(value)) return value;

	return value
		.split(/\n{2,}/)
		.map((block) => `<p>${escape(block).split("\n").join("<br>")}</p>`)
		.join("");
}

/** A readable approximation of the HTML, for editing it again. */
export function htmlToText(html) {
	if (!html) return "";
	return html
		.replace(/<br\s*\/?>/gi, "\n")
		.replace(/<\/(p|div|li|h[1-6]|blockquote)>/gi, "\n\n")
		.replace(/<[^>]+>/g, "")
		.replace(/&nbsp;/g, " ")
		.replace(/&amp;/g, "&")
		.replace(/&lt;/g, "<")
		.replace(/&gt;/g, ">")
		.replace(/\n{3,}/g, "\n\n")
		.trim();
}

export function money(value) {
	return `£${Number(value || 0).toFixed(2)}`;
}

export function prettyDate(iso, style = "short") {
	if (!iso) return "";
	const date = new Date(iso);
	if (Number.isNaN(date.getTime())) return iso;
	const options =
		style === "long"
			? { weekday: "long", day: "numeric", month: "long", year: "numeric" }
			: { day: "numeric", month: "short", year: "numeric" };
	return date.toLocaleDateString("en-GB", options);
}

/** A small RFC-4180-ish parser: quotes, escaped quotes, commas, newlines. */
export function parseCsv(text) {
	const rows = [];
	let row = [];
	let field = "";
	let quoted = false;

	const value = text.replace(/^\uFEFF/, "");

	for (let i = 0; i < value.length; i++) {
		const char = value[i];
		if (quoted) {
			if (char === '"' && value[i + 1] === '"') {
				field += '"';
				i++;
			} else if (char === '"') {
				quoted = false;
			} else {
				field += char;
			}
		} else if (char === '"') {
			quoted = true;
		} else if (char === ",") {
			row.push(field);
			field = "";
		} else if (char === "\n") {
			row.push(field);
			rows.push(row);
			row = [];
			field = "";
		} else if (char !== "\r") {
			field += char;
		}
	}

	if (field !== "" || row.length) {
		row.push(field);
		rows.push(row);
	}

	const nonEmpty = rows.filter((line) => line.some((cell) => cell.trim() !== ""));
	if (!nonEmpty.length) return [];

	const keys = nonEmpty[0].map((header) =>
		header
			.trim()
			.toLowerCase()
			.replace(/\s+/g, "_")
			.replace(/[^a-z0-9_]/g, "")
	);

	return nonEmpty.slice(1).map((line) => {
		const record = {};
		keys.forEach((key, index) => {
			record[key] = (line[index] || "").trim();
		});
		return record;
	});
}

export function downloadCsv(filename, rows) {	const escapeCell = (cell) => {
		const value = cell === null || cell === undefined ? "" : String(cell);
		return /[",\n]/.test(value) ? `"${value.replace(/"/g, '""')}"` : value;
	};
	const csv = rows.map((row) => row.map(escapeCell).join(",")).join("\r\n");
	const blob = new Blob([csv], { type: "text/csv;charset=utf-8" });
	const url = URL.createObjectURL(blob);
	const link = document.createElement("a");
	link.href = url;
	link.download = filename;
	document.body.appendChild(link);
	link.click();
	link.remove();
	URL.revokeObjectURL(url);
}
