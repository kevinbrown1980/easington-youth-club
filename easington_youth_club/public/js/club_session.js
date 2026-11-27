frappe.ui.form.on("Club Session", {
	refresh(frm) {
		if (frm.is_new()) return;

		frm.add_custom_button(__("Medical Brief"), () => {
			frappe.call({
				method: "easington_youth_club.medical.session_medical_brief",
				args: { session: frm.doc.name },
				callback: (r) => {
					if (!r.message) return;
					show_brief(frm, r.message);
				},
			});
		}, __("Actions"));

		frm.add_custom_button(__("Post Takings"), () => {
			frappe.confirm(
				__("Post {0} of counted cash to the cashbook?", [format_currency(frm.doc.cash_counted || 0)]),
				() => {
					frappe.call({
						method: "easington_youth_club.cashbook.post_session_takings",
						args: { session: frm.doc.name },
						callback: (r) => {
							if (r.message) {
								frappe.show_alert({ message: __("Posted as {0}", [r.message]), indicator: "green" });
								frm.reload_doc();
							}
						},
					});
				}
			);
		}, __("Actions"));
	},
});

function show_brief(frm, rows) {
	const cell = (value) =>
		value ? frappe.utils.escape_html(value).replace(/\n/g, "<br>") : "<span class='text-muted'>—</span>";

	const body = rows
		.map(
			(row) => `<tr>
				<td>${frappe.utils.escape_html(row.member_name || row.member)}<br>
					<span class="text-muted small">${row.status}</span></td>
				<td>${cell(row.allergies)}</td>
				<td>${cell(row.medical_conditions)}</td>
				<td>${cell(row.medication)}${row.medication_instructions ? "<br><span class='text-muted small'>" + frappe.utils.escape_html(row.medication_instructions) + "</span>" : ""}</td>
			</tr>`
		)
		.join("");

	frappe.msgprint({
		title: __("Medical brief: {0}", [frm.doc.name]),
		wide: true,
		message: `
			<table class="table table-bordered" style="margin-top: 8px">
				<thead>
					<tr>
						<th style="width: 22%">${__("Young person")}</th>
						<th style="width: 24%">${__("Allergies")}</th>
						<th style="width: 24%">${__("Conditions")}</th>
						<th style="width: 30%">${__("Medication")}</th>
					</tr>
				</thead>
				<tbody>${body || `<tr><td colspan="4" class="text-muted">${__("Nobody on the register.")}</td></tr>`}</tbody>
			</table>
			<p class="text-muted small">${__("This brief is for this session only. Do not photograph, copy or share it.")}</p>
		`,
	});
}
