<template>
	<div class="space-y-5">
		<div class="grid gap-4 sm:grid-cols-3">
			<div class="rounded-3xl border border-navy/10 bg-white p-5">
				<p class="text-[11px] font-semibold uppercase tracking-wide text-navy/45">In this month</p>
				<p class="mt-2 text-3xl font-bold text-teal">{{ money(income) }}</p>
			</div>
			<div class="rounded-3xl border border-navy/10 bg-white p-5">
				<p class="text-[11px] font-semibold uppercase tracking-wide text-navy/45">Out this month</p>
				<p class="mt-2 text-3xl font-bold text-coral">{{ money(expense) }}</p>
			</div>
			<div class="rounded-3xl border border-navy/10 bg-white p-5">
				<p class="text-[11px] font-semibold uppercase tracking-wide text-navy/45">Net</p>
				<p class="mt-2 text-3xl font-bold text-navy">{{ money(net) }}</p>
			</div>
		</div>

		<div class="flex items-center justify-between">
			<h2 class="text-sm font-semibold uppercase tracking-wide text-navy/45">Recent entries</h2>
			<button
				class="rounded-full bg-teal px-5 py-2.5 text-sm font-bold text-white transition hover:bg-teal-dark"
				@click="showForm = !showForm"
			>
				{{ showForm ? "Close" : "+ Record money" }}
			</button>
		</div>

		<div v-if="showForm" class="rounded-3xl border border-navy/10 bg-white p-5">
			<div class="grid gap-3 sm:grid-cols-2">
				<select v-model="form.entry_type" class="field">
					<option value="Income">Money in</option>
					<option value="Expense">Money out</option>
				</select>
				<input v-model="form.date" type="date" class="field" />
				<select v-model="form.category" class="field">
					<option v-for="c in categoriesForType" :key="c.name" :value="c.name">{{ c.name }}</option>
				</select>
				<input v-model="form.amount" type="number" step="0.01" min="0" placeholder="Amount" class="field" />
				<select v-model="form.method" class="field">
					<option>Cash</option>
					<option>Bank Transfer</option>
					<option>Card</option>
					<option>Cheque</option>
				</select>
				<input v-model="form.description" placeholder="What was it for?" class="field" />
			</div>
			<button
				class="mt-4 rounded-full bg-navy px-6 py-3 text-sm font-bold text-white disabled:opacity-50"
				:disabled="saving"
				@click="save"
			>
				{{ saving ? "Saving…" : "Save entry" }}
			</button>
			<p v-if="error" class="mt-2 text-sm text-coral">{{ error }}</p>
		</div>

		<div class="overflow-hidden rounded-3xl border border-navy/10 bg-white">
			<ul class="divide-y divide-navy/5">
				<li v-for="entry in entries" :key="entry.name" class="flex items-center gap-3 px-5 py-4">
					<span
						class="grid h-9 w-9 place-items-center rounded-full text-sm font-bold"
						:class="entry.entry_type === 'Income' ? 'bg-teal/10 text-teal' : 'bg-coral/10 text-coral'"
					>
						{{ entry.entry_type === "Income" ? "↓" : "↑" }}
					</span>
					<span class="min-w-0 flex-1">
						<span class="block truncate font-medium">{{ entry.category }}</span>
						<span class="block text-xs text-navy/45">
							{{ pretty(entry.date) }} · {{ entry.method }}<template v-if="entry.description"> · {{ entry.description }}</template>
						</span>
					</span>
					<span
						class="shrink-0 font-semibold"
						:class="entry.entry_type === 'Income' ? 'text-teal' : 'text-coral'"
					>
						{{ entry.entry_type === "Income" ? "+" : "−" }}{{ money(entry.amount) }}
					</span>
				</li>
				<li v-if="!entries.length" class="px-5 py-10 text-center text-sm text-navy/40">
					No entries yet.
				</li>
			</ul>
		</div>
	</div>
</template>

<script setup>
import { computed, onMounted, ref } from "vue";

import { request } from "../api";

const entries = ref([]);
const categories = ref([]);
const income = ref(0);
const expense = ref(0);
const net = ref(0);
const showForm = ref(false);
const saving = ref(false);
const error = ref("");

const today = new Date().toISOString().slice(0, 10);
const form = ref({
	entry_type: "Income",
	date: today,
	category: "",
	amount: "",
	method: "Cash",
	description: "",
});

const categoriesForType = computed(() =>
	categories.value.filter((c) => c.entry_type === form.value.entry_type)
);

function money(value) {
	return `£${Number(value || 0).toFixed(2)}`;
}

function pretty(iso) {
	return new Date(iso).toLocaleDateString("en-GB", { day: "numeric", month: "short" });
}

async function load() {
	const data = await request({ url: "/api/method/easington_youth_club.api.get_cashbook" });
	entries.value = data.entries || [];
	categories.value = data.categories || [];
	income.value = data.income;
	expense.value = data.expense;
	net.value = data.net;
	if (!form.value.category && categories.value.length) {
		form.value.category = categoriesForType.value[0]?.name || "";
	}
}

async function save() {
	error.value = "";
	saving.value = true;
	try {
		await request({
			url: "/api/method/easington_youth_club.api.add_cashbook_entry",
			method: "POST",
			params: form.value,
		});
		showForm.value = false;
		form.value.amount = "";
		form.value.description = "";
		await load();
	} catch (e) {
		error.value = e?.message || "Could not record that entry.";
	} finally {
		saving.value = false;
	}
}

onMounted(load);
</script>

<style scoped>
.field {
	width: 100%;
	border-radius: 14px;
	border: 1px solid rgba(23, 33, 58, 0.1);
	background: #fff;
	padding: 12px 16px;
	font-size: 14px;
	outline: none;
}
.field:focus {
	border-color: #00a6a6;
}
</style>
