<template>
	<div v-if="loadError" class="rounded-2xl border border-coral/40 bg-white p-6 text-sm text-coral">
		{{ loadError }}
	</div>

	<div v-else-if="loading" class="py-24 text-center text-sm text-navy/50">Loading register…</div>

	<div v-else class="space-y-5">
		<!-- Session picker -->
		<section class="flex flex-wrap items-center gap-3">
			<label class="text-xs font-semibold uppercase tracking-wide text-navy/50">Session</label>
			<select
				v-model="sessionName"
				class="rounded-xl border border-navy/10 bg-white px-4 py-2.5 text-sm font-medium text-navy shadow-sm outline-none focus:border-teal"
				@change="loadRegister"
			>
				<option v-for="s in sessions" :key="s.name" :value="s.name">
					{{ s.session_type }} · {{ prettyDate(s.date) }}<template v-if="s.is_today"> · today</template>
				</option>
			</select>

			<span class="ml-auto text-sm text-navy/50">
				{{ attending }} attending · {{ money(expected) }} expected
			</span>
		</section>

		<!-- Register -->
		<section class="overflow-hidden rounded-3xl border border-navy/10 bg-white shadow-sm">
			<div
				v-if="!rows.length"
				class="px-6 py-10 text-center text-sm text-navy/50"
			>
				Nobody on the register yet. Add young people below.
			</div>

			<ul v-else class="divide-y divide-navy/5">
				<li
					v-for="row in rows"
					:key="row.member"
					class="flex flex-wrap items-center gap-3 px-5 py-4"
				>
					<div class="min-w-0 flex-1">
						<p class="truncate text-base font-semibold text-navy">{{ row.member_name }}</p>
						<p class="text-xs text-navy/45">{{ row.age_band || "—" }}</p>
					</div>

					<div class="flex items-center gap-2">
						<button
							v-for="option in states"
							:key="option.value"
							class="rounded-full px-4 py-2 text-sm font-semibold transition"
							:class="
								row.status === option.value
									? option.active
									: 'bg-navy/5 text-navy/60 hover:bg-navy/10'
							"
							@click="setStatus(row, option.value)"
						>
							{{ option.label }}
						</button>
					</div>

					<button
						class="rounded-full p-2 text-navy/30 transition hover:bg-coral/10 hover:text-coral"
						title="Remove from register"
						@click="remove(row)"
					>
						✕
					</button>
				</li>
			</ul>
		</section>

		<!-- Add someone -->
		<section class="rounded-3xl border border-navy/10 bg-white p-5 shadow-sm">
			<p class="mb-3 text-xs font-semibold uppercase tracking-wide text-navy/50">
				Add to tonight's register
			</p>
			<div class="flex flex-wrap gap-2">
				<button
					v-for="member in candidates"
					:key="member.name"
					class="rounded-full border border-navy/10 px-4 py-2 text-sm font-medium text-navy transition hover:border-teal hover:bg-teal/5"
					@click="add(member)"
				>
					+ {{ member.full_name }}
				</button>
				<p v-if="!candidates.length" class="text-sm text-navy/40">
					Everyone active is already on the register.
				</p>
			</div>
		</section>

		<!-- Cash -->
		<section class="rounded-3xl border border-navy/10 bg-white p-5 shadow-sm">
			<div class="grid gap-4 sm:grid-cols-3">
				<div>
					<p class="text-xs font-semibold uppercase tracking-wide text-navy/50">Expected takings</p>
					<p class="mt-1 text-2xl font-bold text-navy">{{ money(expected) }}</p>
					<p class="text-xs text-navy/40">{{ attending }} × {{ money(fee) }}</p>
				</div>

				<div>
					<label class="text-xs font-semibold uppercase tracking-wide text-navy/50">
						Cash counted
					</label>
					<div class="mt-1 flex items-center gap-2">
						<span class="text-2xl font-bold text-navy">£</span>
						<input
							v-model="cash"
							type="number"
							step="0.01"
							min="0"
							inputmode="decimal"
							placeholder="0.00"
							class="w-full rounded-xl border border-navy/10 px-3 py-2 text-2xl font-bold text-navy outline-none focus:border-teal"
						/>
					</div>
				</div>

				<div>
					<p class="text-xs font-semibold uppercase tracking-wide text-navy/50">Variance</p>
					<p
						class="mt-1 text-2xl font-bold"
						:class="variance === null ? 'text-navy/30' : variance === 0 ? 'text-teal' : 'text-coral'"
					>
						{{ variance === null ? "—" : money(variance) }}
					</p>
					<p class="text-xs" :class="variance === 0 ? 'text-teal' : 'text-coral'">
						{{ varianceText }}
					</p>
				</div>
			</div>

			<div class="mt-5 flex flex-wrap items-center gap-3">
				<button
					class="rounded-full bg-teal px-6 py-3 text-sm font-bold text-white transition hover:bg-teal-dark disabled:opacity-50"
					:disabled="saving"
					@click="save"
				>
					{{ saving ? "Saving…" : "Save register" }}
				</button>
				<span v-if="savedMessage" class="text-sm font-medium text-teal">{{ savedMessage }}</span>
				<span v-if="saveError" class="text-sm text-coral">{{ saveError }}</span>
				<span v-if="variance !== null && variance !== 0" class="text-sm text-coral">
					Count doesn't match — please double-check before saving.
				</span>
			</div>
		</section>
	</div>
</template>

<script setup>
import { computed, onMounted, ref } from "vue";
import { request } from "../api";

const loading = ref(true);
const saving = ref(false);
const loadError = ref("");
const saveError = ref("");
const sessions = ref([]);
const sessionName = ref("");
const rows = ref([]);
const candidates = ref([]);
const fee = ref(1.5);
const cash = ref("");
const savedMessage = ref("");

const states = [
	{ value: "Present", label: "Present", active: "bg-teal text-white" },
	{ value: "Late", label: "Late", active: "bg-sun text-navy" },
	{ value: "Absent", label: "Absent", active: "bg-navy/80 text-white" },
];

const attending = computed(() => rows.value.filter((r) => r.status !== "Absent").length);
const expected = computed(() => attending.value * fee.value);
const variance = computed(() => {
	if (cash.value === "" || cash.value === null) return null;
	return Math.round((Number(cash.value) - expected.value) * 100) / 100;
});
const varianceText = computed(() => {
	if (variance.value === null) return "Enter the cash counted";
	return variance.value === 0 ? "Reconciled" : "Does not match expected";
});

function money(value) {
	return `£${Number(value || 0).toFixed(2)}`;
}

function prettyDate(iso) {
	return new Date(iso).toLocaleDateString("en-GB", { weekday: "short", day: "numeric", month: "short" });
}

async function call(method, args = {}) {
	return request({ url: `/api/method/${method}`, params: args, method: "POST" });
}

async function loadSessions() {
	const data = await request({ url: "/api/method/easington_youth_club.api.get_sessions" });
	sessions.value = Array.isArray(data) ? data : [];
	sessionName.value = (sessions.value.find((s) => s.is_today) || sessions.value[0] || {}).name || "";
}

async function loadRegister() {
	if (!sessionName.value) return;
	savedMessage.value = "";
	const data = await request({
		url: "/api/method/easington_youth_club.api.get_register",
		params: { session: sessionName.value },
	});
	const payload = data;
	rows.value = payload.rows.map((row) => ({ ...row, paid: true }));
	candidates.value = payload.candidates;
	fee.value = payload.session.fee || 1.5;
	cash.value = payload.session.cash_counted ?? "";
}

function setStatus(row, status) {
	row.status = status;
}

function add(member) {
	rows.value.push({
		member: member.name,
		member_name: member.full_name,
		age_band: member.age_band,
		status: "Present",
		fee_due: fee.value,
		paid: true,
	});
	candidates.value = candidates.value.filter((m) => m.name !== member.name);
}

function remove(row) {
	rows.value = rows.value.filter((r) => r.member !== row.member);
	if (row.age_band) {
		candidates.value.push({ name: row.member, full_name: row.member_name, age_band: row.age_band });
	}
}

async function save() {
	saving.value = true;
	savedMessage.value = "";
	saveError.value = "";
	try {
		const result = await call("easington_youth_club.api.save_register", {
			session: sessionName.value,
			rows: JSON.stringify(rows.value),
			cash_counted: cash.value === "" ? null : cash.value,
		});
		await loadSessions();
		await loadRegister();
		// Set after the reload, which clears the message.
		savedMessage.value = `${result.expected_attendance} attending · ${money(result.expected_takings)} banked`;
	} catch (e) {
		saveError.value = e?.message || "Could not save the register.";
	} finally {
		saving.value = false;
	}
}

onMounted(async () => {
	try {
		await loadSessions();
		await loadRegister();
	} catch (e) {
		loadError.value = e?.message || "Could not load the register. Are you signed in?";
	} finally {
		loading.value = false;
	}
});
</script>
