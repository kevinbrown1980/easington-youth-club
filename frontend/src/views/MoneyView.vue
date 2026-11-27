<template>
	<div class="space-y-5">
		<!-- Tabs + month -->
		<div class="flex flex-wrap items-center gap-3">
			<div class="flex rounded-full bg-navy/5 p-1">
				<button
					v-for="tab in tabs"
					:key="tab.value"
					class="rounded-full px-4 py-1.5 text-xs font-semibold transition"
					:class="activeTab === tab.value ? 'bg-white text-navy shadow-sm' : 'text-navy/50'"
					@click="activeTab = tab.value"
				>
					{{ tab.label }}
				</button>
			</div>

			<div class="ml-auto flex items-center gap-2">
				<button class="rounded-full bg-white px-3 py-1.5 text-sm font-bold text-navy/60 shadow-sm" @click="shiftMonth(-1)" aria-label="Previous month">
					‹
				</button>
				<span class="min-w-[9rem] text-center text-sm font-semibold text-navy">{{ monthLabel }}</span>
				<button class="rounded-full bg-white px-3 py-1.5 text-sm font-bold text-navy/60 shadow-sm" @click="shiftMonth(1)" aria-label="Next month">
					›
				</button>
			</div>
		</div>

		<!-- Cashbook -->
		<template v-if="activeTab === 'cashbook'">
			<div class="grid gap-4 sm:grid-cols-3">
				<div class="card p-5">
					<p class="text-[11px] font-semibold uppercase tracking-wide text-navy/45">In this month</p>
					<p class="mt-2 text-3xl font-bold text-teal">{{ money(data.income) }}</p>
				</div>
				<div class="card p-5">
					<p class="text-[11px] font-semibold uppercase tracking-wide text-navy/45">Out this month</p>
					<p class="mt-2 text-3xl font-bold text-coral">{{ money(data.expense) }}</p>
				</div>
				<div class="card p-5">
					<p class="text-[11px] font-semibold uppercase tracking-wide text-navy/45">Net</p>
					<p class="mt-2 text-3xl font-bold text-navy">{{ money(data.net) }}</p>
					<p v-if="data.month_end?.locked" class="mt-1 text-xs font-semibold text-sun">Month locked</p>
				</div>
			</div>

			<div class="flex items-center justify-between">
				<h2 class="section-title">Entries</h2>
				<div class="flex flex-wrap gap-2">
					<button class="btn-ghost !px-4 !py-2 text-xs" @click="exportCsv('month')">Export month</button>
					<button v-if="canMonth" class="btn-ghost !px-4 !py-2 text-xs" @click="openOpening">Opening balance</button>
					<button v-if="canManage" class="btn-primary !px-4 !py-2 text-xs" @click="showForm = !showForm">
						{{ showForm ? "Close" : "+ Record money" }}
					</button>
				</div>
			</div>

			<div v-if="showForm && canManage" class="card p-5">
				<div class="grid gap-3 sm:grid-cols-2">
					<div>
						<label class="field-label">Money</label>
						<select v-model="form.entry_type" class="field">
							<option value="Income">Money in</option>
							<option value="Expense">Money out</option>
						</select>
					</div>
					<div>
						<label class="field-label">Date</label>
						<input v-model="form.date" type="date" class="field" />
					</div>
					<div>
						<label class="field-label">Category</label>
						<select v-model="form.category" class="field">
							<option v-for="c in categoriesForType" :key="c.name" :value="c.name">{{ c.name }}</option>
						</select>
					</div>
					<div>
						<label class="field-label">Amount</label>
						<input v-model="form.amount" type="number" step="0.01" min="0" class="field" />
					</div>
					<div>
						<label class="field-label">Method</label>
						<select v-model="form.method" class="field">
							<option>Cash</option>
							<option>Bank Transfer</option>
							<option>Card</option>
							<option>Cheque</option>
							<option>Other</option>
						</select>
					</div>
					<div>
						<label class="field-label">Reference</label>
						<input v-model="form.reference" class="field" placeholder="Receipt or transfer ref" />
					</div>
					<div class="sm:col-span-2">
						<label class="field-label">What was it for?</label>
						<input v-model="form.description" class="field" />
					</div>
				</div>

				<div class="mt-3 flex flex-wrap items-center gap-3">
					<input ref="receiptInput" type="file" accept="image/*,application/pdf" class="hidden" @change="uploadReceipt" />
					<button class="btn-ghost !px-4 !py-2 text-xs" :disabled="uploading" @click="pickReceipt">
						{{ uploading ? "Uploading…" : form.receipt ? "Replace receipt" : "Attach receipt" }}
					</button>
					<span v-if="form.receipt" class="text-xs font-medium text-teal">✓ {{ receiptName || "Receipt attached" }}</span>
					<span v-if="uploadError" class="text-xs text-coral">{{ uploadError }}</span>
				</div>

				<p v-if="formError" class="mt-3 text-sm text-coral">{{ formError }}</p>

				<button class="btn-primary mt-4" :disabled="saving" @click="saveEntry">
					{{ saving ? "Saving…" : "Save entry" }}
				</button>
			</div>

			<div class="card overflow-hidden">
				<ul class="divide-y divide-navy/5">
					<li v-for="entry in data.entries" :key="entry.name" class="flex items-center gap-3 px-5 py-4">
						<span
							class="grid h-9 w-9 shrink-0 place-items-center rounded-full text-sm font-bold"
							:class="entry.entry_type === 'Income' ? 'bg-teal/10 text-teal' : 'bg-coral/10 text-coral'"
						>
							{{ entry.entry_type === "Income" ? "↓" : "↑" }}
						</span>
						<span class="min-w-0 flex-1">
							<span class="block truncate font-medium">{{ entry.category }}</span>
							<span class="block text-xs text-navy/45">
								{{ prettyDate(entry.date) }} · {{ entry.method }}
								<template v-if="entry.description"> · {{ entry.description }}</template>
							</span>
						</span>
						<a v-if="entry.receipt" :href="entry.receipt" target="_blank" class="text-xs text-navy/40 underline">Receipt</a>
						<span
							v-if="entry.entry_type === 'Income' && entry.method === 'Cash' && !entry.banked_on"
							class="chip bg-sun/25 text-navy"
						>
							Not banked
						</span>
						<span class="shrink-0 font-semibold" :class="entry.entry_type === 'Income' ? 'text-teal' : 'text-coral'">
							{{ entry.entry_type === "Income" ? "+" : "−" }}{{ money(entry.amount) }}
						</span>
					</li>
					<li v-if="!data.entries?.length" class="px-5 py-10 text-center text-sm text-navy/40">
						No entries in {{ monthLabel }}.
					</li>
				</ul>
			</div>
		</template>

		<!-- Banking -->
		<template v-else-if="activeTab === 'banking'">
			<div class="card p-5">
				<div class="flex flex-wrap items-end justify-between gap-3">
					<div>
						<p class="text-[11px] font-semibold uppercase tracking-wide text-navy/45">Cash waiting to be banked</p>
						<p class="mt-1 text-3xl font-bold text-navy">{{ money(data.unbanked_total) }}</p>
					</div>
					<p class="max-w-sm text-xs text-navy/50">
						Tick the takings that went to the bank together, then record one deposit. This marks each entry as banked.
					</p>
				</div>

				<ul v-if="data.unbanked?.length" class="mt-4 divide-y divide-navy/5 rounded-2xl border border-navy/10">
					<li v-for="entry in data.unbanked" :key="entry.name" class="flex items-center gap-3 px-4 py-3">
						<input v-model="selectedEntries" type="checkbox" :value="entry.name" :disabled="!canBank" class="h-4 w-4" />
						<span class="min-w-0 flex-1">
							<span class="block truncate text-sm font-medium">{{ entry.category }}</span>
							<span class="block text-xs text-navy/45">{{ prettyDate(entry.date) }} · {{ entry.description || "Session takings" }}</span>
						</span>
						<span class="font-semibold text-navy">{{ money(entry.amount) }}</span>
					</li>
				</ul>
				<p v-else class="mt-4 rounded-2xl bg-teal/5 px-4 py-3 text-sm text-teal">
					Everything taken in cash has been banked.
				</p>

				<div v-if="data.unbanked?.length && canBank" class="mt-4 grid gap-3 sm:grid-cols-3">
					<div>
						<label class="field-label">Deposit date</label>
						<input v-model="depositForm.deposit_date" type="date" class="field" />
					</div>
					<div>
						<label class="field-label">Bank reference</label>
						<input v-model="depositForm.reference" class="field" />
					</div>
					<div class="flex items-end">
						<button class="btn-primary w-full" :disabled="depositSaving || !selectedEntries.length" @click="saveDeposit">
							{{ depositSaving ? "Saving…" : `Bank ${money(selectedTotal)}` }}
						</button>
					</div>
				</div>

				<p v-if="depositNote" class="mt-2 text-sm text-teal">{{ depositNote }}</p>
				<p v-if="depositError" class="mt-2 text-sm text-coral">{{ depositError }}</p>
			</div>

			<div>
				<h2 class="section-title mb-3">Recent deposits</h2>
				<div class="card overflow-hidden">
					<ul class="divide-y divide-navy/5">
						<li v-for="deposit in deposits" :key="deposit.name" class="flex items-center gap-3 px-5 py-4">
							<span class="grid h-9 w-9 place-items-center rounded-full bg-navy/5 text-sm">🏦</span>
							<span class="min-w-0 flex-1">
								<span class="block font-medium">{{ prettyDate(deposit.deposit_date) }}</span>
								<span class="block text-xs text-navy/45">
									{{ deposit.entry_count }} entr{{ deposit.entry_count === 1 ? "y" : "ies" }}
									<template v-if="deposit.reference"> · {{ deposit.reference }}</template>
								</span>
							</span>
							<span class="font-semibold text-navy">{{ money(deposit.amount) }}</span>
						</li>
						<li v-if="!deposits.length" class="px-5 py-8 text-center text-sm text-navy/40">No deposits recorded yet.</li>
					</ul>
				</div>
			</div>
		</template>

		<!-- Month end -->
		<template v-else>
			<div class="card p-5">
				<div class="flex flex-wrap items-center justify-between gap-3">
					<div>
						<p class="text-[11px] font-semibold uppercase tracking-wide text-navy/45">{{ monthLabel }} reconciliation</p>
						<p class="mt-1 text-lg font-bold text-navy">Cashbook balance {{ money(monthEnd.balance) }}</p>
					</div>
					<span class="chip" :class="monthEnd.record?.locked ? 'bg-teal/10 text-teal' : 'bg-sun/25 text-navy'">
						{{ monthEnd.record?.locked ? "Locked" : "Open" }}
					</span>
				</div>

				<div class="mt-4 grid gap-4 sm:grid-cols-3">
					<div class="rounded-2xl bg-cream px-4 py-3">
						<p class="text-xs text-navy/45">Income</p>
						<p class="text-xl font-bold text-teal">{{ money(monthEnd.income) }}</p>
					</div>
					<div class="rounded-2xl bg-cream px-4 py-3">
						<p class="text-xs text-navy/45">Expenditure</p>
						<p class="text-xl font-bold text-coral">{{ money(monthEnd.expense) }}</p>
					</div>
					<div class="rounded-2xl bg-cream px-4 py-3">
						<p class="text-xs text-navy/45">Bank balance</p>
						<input v-model="monthForm.bank_balance" type="number" step="0.01" class="mt-1 w-full rounded-xl border border-navy/10 px-3 py-1.5 text-lg font-bold text-navy outline-none focus:border-teal" placeholder="0.00" />
					</div>
				</div>

				<div class="mt-4 flex flex-wrap items-center gap-4">
					<p class="text-sm text-navy/60">
						Difference:
						<strong :class="difference === 0 ? 'text-teal' : 'text-coral'">{{ money(difference) }}</strong>
					</p>
					<input v-model="monthForm.notes" class="field max-w-sm" placeholder="Notes for the treasurer" />
				</div>

				<div class="mt-4 flex flex-wrap gap-2">
					<button v-if="canMonth" class="btn-primary" :disabled="monthSaving" @click="saveMonthEnd(false)">
						{{ monthSaving ? "Saving…" : "Save reconciliation" }}
					</button>
					<button v-if="canMonth && !monthEnd.record?.locked" class="btn-dark" :disabled="monthSaving" @click="saveMonthEnd(true)">
						Lock month
					</button>
					<button v-if="canMonth && monthEnd.record?.locked" class="btn-ghost" :disabled="monthSaving" @click="saveMonthEnd(false)">Reopen month</button>
					<button class="btn-ghost" @click="exportCsv('ytd')">Export year to date</button>
				</div>

				<p v-if="monthNote" class="mt-2 text-sm text-teal">{{ monthNote }}</p>
				<p v-if="monthError" class="mt-2 text-sm text-coral">{{ monthError }}</p>
				<p v-if="!data.can_manage_money" class="mt-2 text-xs text-navy/40">
					Only the treasurer can change or lock a month.
				</p>
			</div>
		</template>

		<!-- Opening balance -->
		<Sheet
			:open="showOpening"
			title="Opening balance"
			subtitle="One-off: what the club already holds on the day it moves onto the app."
			@close="showOpening = false"
		>
			<div class="space-y-3">
				<p class="rounded-2xl bg-sun/10 px-4 py-3 text-xs text-navy/60">
					This posts a single income entry, "Opening balance carried forward". It counts towards the
					cashbook balance but not as a session taking, so it is not treated as cash waiting to be banked.
				</p>
				<div>
					<label class="field-label">Amount held</label>
					<input v-model="openingForm.amount" type="number" step="0.01" min="0" class="field" placeholder="0.00" />
				</div>
				<div>
					<label class="field-label">As at</label>
					<input v-model="openingForm.date" type="date" class="field" />
				</div>
				<div>
					<label class="field-label">Reference</label>
					<input v-model="openingForm.note" class="field" placeholder="e.g. Barclays current account + cash tin" />
				</div>
				<p v-if="openingNote" class="text-sm text-teal">{{ openingNote }}</p>
				<p v-if="openingError" class="text-sm text-coral">{{ openingError }}</p>
			</div>

			<template #footer>
				<div class="flex gap-3">
					<button class="btn-primary" :disabled="openingSaving" @click="saveOpening">
						{{ openingSaving ? "Saving…" : "Record opening balance" }}
					</button>
					<button class="btn-ghost" @click="showOpening = false">Close</button>
				</div>
			</template>
		</Sheet>
	</div>
</template>

<script setup>
import { computed, onMounted, ref, watch } from "vue";

import { request } from "../api";
import { access, can } from "../access";
import { downloadCsv, money, prettyDate } from "../format";
import { uploadFile } from "../upload";
import Sheet from "../components/Sheet.vue";

const tabs = computed(() => {
	const out = [{ label: "Cashbook", value: "cashbook" }];
	if (access.money.bank_view) out.push({ label: "Banking", value: "banking" });
	if (access.money.month_end_view) out.push({ label: "Month end", value: "month" });
	return out;
});

const activeTab = ref("cashbook");
const month = ref(new Date().toISOString().slice(0, 7));
const data = ref({ entries: [], unbanked: [], month_end: null });
const deposits = ref([]);
const monthEnd = ref({ balance: 0, income: 0, expense: 0, record: null });

const showForm = ref(false);
const form = ref(defaultForm());
const saving = ref(false);
const formError = ref("");
const uploading = ref(false);
const uploadError = ref("");
const receiptName = ref("");
const receiptInput = ref(null);

const selectedEntries = ref([]);
const depositForm = ref({ deposit_date: new Date().toISOString().slice(0, 10), reference: "" });
const depositSaving = ref(false);
const depositNote = ref("");
const depositError = ref("");

const monthForm = ref({ bank_balance: "", notes: "" });
const monthSaving = ref(false);
const monthNote = ref("");
const monthError = ref("");

const canManage = computed(() => can("money", "manage"));
const canBank = computed(() => can("money", "bank"));
const canMonth = computed(() => can("money", "month_end"));

const showOpening = ref(false);
const openingForm = ref({ amount: "", date: new Date().toISOString().slice(0, 10), note: "" });
const openingSaving = ref(false);
const openingError = ref("");
const openingNote = ref("");

const monthLabel = computed(() => {
	const [year, mon] = month.value.split("-").map(Number);
	return new Date(year, mon - 1, 1).toLocaleDateString("en-GB", { month: "long", year: "numeric" });
});

const categoriesForType = computed(() =>
	(data.value.categories || []).filter((c) => c.entry_type === form.value.entry_type)
);

const selectedTotal = computed(() =>
	(data.value.unbanked || [])
		.filter((entry) => selectedEntries.value.includes(entry.name))
		.reduce((sum, entry) => sum + Number(entry.amount || 0), 0)
);

const difference = computed(() => {
	const bank = monthForm.value.bank_balance === "" ? 0 : Number(monthForm.value.bank_balance);
	return Math.round((bank - Number(monthEnd.value.balance || 0)) * 100) / 100;
});

function defaultForm() {
	return {
		entry_type: "Income",
		date: new Date().toISOString().slice(0, 10),
		category: "",
		amount: "",
		method: "Cash",
		description: "",
		reference: "",
		receipt: "",
	};
}

async function loadMonth() {
	const cashbook = await request({
		url: "/api/method/easington_youth_club.api.get_cashbook",
		params: { month: month.value },
	});

	const monthDetail = access.money.month_end_view
		? await request({
				url: "/api/method/easington_youth_club.api.get_month_end",
				params: { month: month.value },
			}).catch(() => null)
		: null;

	const depositRows = access.money.bank_view
		? await request({ url: "/api/method/easington_youth_club.api.get_deposits" }).catch(() => [])
		: [];

	data.value = cashbook;
	monthEnd.value = monthDetail || { balance: cashbook.net || 0, income: cashbook.income, expense: cashbook.expense, record: null };
	deposits.value = Array.isArray(depositRows) ? depositRows : [];
	selectedEntries.value = (cashbook.unbanked || []).map((entry) => entry.name);
	monthForm.value = {
		bank_balance: monthDetail?.record?.bank_balance ?? "",
		notes: monthDetail?.record?.notes || "",
	};

	if (!form.value.category) {
		const first = (cashbook.categories || []).find((c) => c.entry_type === form.value.entry_type);
		form.value.category = first?.name || "";
	}
}

function shiftMonth(delta) {
	const [year, mon] = month.value.split("-").map(Number);
	const date = new Date(year, mon - 1 + delta, 1);
	month.value = `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, "0")}`;
}

watch(month, () => {
	loadMonth();
});

watch(
	() => form.value.entry_type,
	(type) => {
		const first = (data.value.categories || []).find((c) => c.entry_type === type);
		form.value.category = first?.name || "";
	}
);

function pickReceipt() {
	receiptInput.value?.click();
}

async function uploadReceipt(event) {
	const file = event.target.files?.[0];
	if (!file) return;

	uploadError.value = "";
	uploading.value = true;
	try {
		form.value.receipt = await uploadFile(file, "Cashbook Entry");
		receiptName.value = file.name;
	} catch (e) {
		uploadError.value = e?.message || "The receipt could not be uploaded.";
	} finally {
		uploading.value = false;
		event.target.value = "";
	}
}

async function saveEntry() {
	formError.value = "";
	if (!form.value.category) {
		formError.value = "Choose a category first.";
		return;
	}
	saving.value = true;
	try {
		await request({
			url: "/api/method/easington_youth_club.api.add_cashbook_entry",
			method: "POST",
			params: form.value,
		});
		showForm.value = false;
		form.value = defaultForm();
		receiptName.value = "";
		await loadMonth();
	} catch (e) {
		formError.value = e?.message || "Could not record that entry.";
	} finally {
		saving.value = false;
	}
}

async function saveDeposit() {
	depositNote.value = "";
	depositError.value = "";
	depositSaving.value = true;
	try {
		const result = await request({
			url: "/api/method/easington_youth_club.api.create_deposit",
			method: "POST",
			params: {
				entries: JSON.stringify(selectedEntries.value),
				deposit_date: depositForm.value.deposit_date,
				reference: depositForm.value.reference,
			},
		});
		depositNote.value = `${money(result.amount)} marked as banked.`;
		depositForm.value.reference = "";
		await loadMonth();
	} catch (e) {
		depositError.value = e?.message || "Could not record the deposit.";
	} finally {
		depositSaving.value = false;
	}
}

async function saveMonthEnd(lock) {
	monthNote.value = "";
	monthError.value = "";
	monthSaving.value = true;
	try {
		await request({
			url: "/api/method/easington_youth_club.api.save_month_end",
			method: "POST",
			params: {
				month: month.value,
				bank_balance: monthForm.value.bank_balance === "" ? null : monthForm.value.bank_balance,
				notes: monthForm.value.notes,
				lock: lock ? 1 : 0,
			},
		});
		await loadMonth();
		monthNote.value = lock ? "Month locked. New entries for this month are now blocked." : "Saved.";
	} catch (e) {
		monthError.value = e?.message || "Could not save the reconciliation.";
	} finally {
		monthSaving.value = false;
	}
}

async function exportCsv(scope) {
	const from = scope === "ytd" ? `${month.value.slice(0, 4)}-01-01` : data.value.from_date;
	const to = data.value.to_date;
	const result = await request({
		url: "/api/method/easington_youth_club.api.export_cashbook",
		params: { from_date: from, to_date: to },
	});

	const rows = [
		["Date", "Type", "Category", "Description", "Reference", "Method", "Amount", "Session", "Banked on", "Receipt"],
		...(result.rows || []).map((row) => [
			row.date,
			row.entry_type,
			row.category,
			row.description || "",
			row.reference || "",
			row.method,
			row.amount,
			row.session || "",
			row.banked_on || "",
			row.receipt ? "Yes" : "",
		]),
		[],
		["", "", "", "", "", "Income", result.income],
		["", "", "", "", "", "Expense", result.expense],
		["", "", "", "", "", "Net", result.net],
	];

	downloadCsv(`eyc-cashbook-${from}-to-${to}.csv`, rows);
}

function openOpening() {
	openingError.value = "";
	openingNote.value = "";
	openingForm.value = { amount: "", date: new Date().toISOString().slice(0, 10), note: "" };
	showOpening.value = true;
}

async function saveOpening() {
	openingError.value = "";
	openingNote.value = "";
	openingSaving.value = true;
	try {
		const result = await request({
			url: "/api/method/easington_youth_club.api.set_opening_balance",
			method: "POST",
			params: openingForm.value,
		});
		await loadMonth();
		openingNote.value = `${money(result.amount)} recorded as the opening balance.`;
		openingForm.value.amount = "";
	} catch (e) {
		openingError.value = e?.message || "Could not record the opening balance.";
	} finally {
		openingSaving.value = false;
	}
}

onMounted(loadMonth);
</script>
