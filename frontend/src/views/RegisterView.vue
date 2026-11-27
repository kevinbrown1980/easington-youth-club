<template>
	<div v-if="loadError" class="rounded-2xl border border-coral/40 bg-white p-6 text-sm text-coral">
		{{ loadError }}
	</div>

	<div v-else-if="loading" class="py-24 text-center text-sm text-navy/50">Loading register…</div>

	<div v-else class="space-y-5">
		<!-- Session bar -->
		<section class="flex flex-wrap items-center gap-3">
			<label class="hidden text-xs font-semibold uppercase tracking-wide text-navy/50 sm:block">Session</label>
			<select v-model="sessionName" class="field w-full sm:w-64" @change="loadRegister">
				<option value="">Choose a session…</option>
				<option v-for="s in sessions" :key="s.name" :value="s.name">
					{{ s.session_type }} · {{ prettyDate(s.date) }}<template v-if="s.is_today"> · today</template>
				</option>
			</select>

			<div class="flex gap-2">
				<button v-if="sessionName && canManage" class="btn-ghost !px-4 !py-2 text-xs" @click="openEditSession">Edit</button>
				<button v-if="canCreate" class="btn-primary !px-4 !py-2 text-xs" @click="openNewSession">+ New session</button>
			</div>

			<span v-if="sessionName" class="w-full text-sm text-navy/50 sm:ml-auto sm:w-auto">
				{{ attending }} attending · {{ money(expected) }} expected
			</span>
		</section>

		<!-- No session chosen -->
		<section v-if="!sessionName" class="card p-6">
			<p class="text-lg font-bold text-navy">No register open</p>
			<p class="mt-1 text-sm text-navy/55">
				Start tonight's session and the register is ready to fill in. Nothing is created until you press start.
			</p>
			<button v-if="canCreate" class="btn-primary mt-4" @click="openNewSession">Start tonight's session</button>
			<p v-else class="mt-4 text-sm text-navy/40">Ask a club manager or leader to open tonight's session.</p>

			<div v-if="sessions.length" class="mt-6">
				<p class="section-title">Recent sessions</p>
				<div class="mt-2 flex flex-wrap gap-2">
					<button
						v-for="s in sessions.slice(0, 8)"
						:key="s.name"
						class="btn-ghost !px-4 !py-2 text-xs"
						@click="pick(s.name)"
					>
						{{ s.session_type }} · {{ prettyDate(s.date) }}
					</button>
				</div>
			</div>
		</section>

		<template v-else>
			<!-- Register -->
			<section class="card overflow-hidden shadow-sm">
				<div v-if="!rows.length" class="px-6 py-10 text-center text-sm text-navy/50">
					Nobody on the register yet. Add young people below.
				</div>

				<ul v-else class="divide-y divide-navy/5">
					<li v-for="row in rows" :key="row.member" class="flex flex-wrap items-center gap-3 px-5 py-4">
						<img
							v-if="row.photo"
							:src="row.photo"
							alt=""
							class="h-9 w-9 shrink-0 rounded-full object-cover"
						/>
						<span
							v-else
							class="grid h-9 w-9 shrink-0 place-items-center rounded-full bg-navy/5 text-xs font-bold text-navy"
						>
							{{ initials(row.member_name) }}
						</span>
						<div class="min-w-0 flex-1">
							<p class="truncate text-base font-semibold text-navy">{{ row.member_name }}</p>
							<p class="text-xs text-navy/45">{{ row.age_band || "—" }}</p>
						</div>

						<div v-if="canManage" class="flex items-center gap-2">
							<button
								v-for="option in states"
								:key="option.value"
								class="rounded-full px-4 py-2 text-sm font-semibold transition"
								:class="
									row.status === option.value
										? option.active
										: 'bg-navy/5 text-navy/60 hover:bg-navy/10'
								"
								@click="row.status = option.value"
							>
								{{ option.label }}
							</button>
						</div>
						<span
							v-else
							class="chip"
							:class="
								row.status === 'Present'
									? 'bg-teal/10 text-teal'
									: row.status === 'Late'
										? 'bg-sun/25 text-navy'
										: 'bg-navy/5 text-navy/60'
							"
						>
							{{ row.status }}
						</span>

						<button
							v-if="canManage"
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
			<section v-if="canManage" class="card p-5 shadow-sm">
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
			<section class="card p-5 shadow-sm">
				<div class="grid gap-4 sm:grid-cols-3">
					<div>
						<p class="text-xs font-semibold uppercase tracking-wide text-navy/50">Expected takings</p>
						<p class="mt-1 text-2xl font-bold text-navy">{{ money(expected) }}</p>
						<p class="text-xs text-navy/40">{{ attending }} × {{ money(fee) }}</p>
					</div>

					<div>
						<label class="text-xs font-semibold uppercase tracking-wide text-navy/50">Cash counted</label>
						<div class="mt-1 flex items-center gap-2">
							<span class="text-2xl font-bold text-navy">£</span>
							<input
								v-model="cash"
								type="number"
								step="0.01"
								min="0"
								inputmode="decimal"
								placeholder="0.00"
								:disabled="!canManage"
								class="w-full rounded-xl border border-navy/10 px-3 py-2 text-2xl font-bold text-navy outline-none focus:border-teal disabled:bg-navy/5"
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
					<button v-if="canManage" class="btn-primary" :disabled="saving || !sessionName" @click="save">
						{{ saving ? "Saving…" : "Save register" }}
					</button>
					<span v-if="savedMessage" class="text-sm font-medium text-teal">{{ savedMessage }}</span>
					<span v-if="saveError" class="text-sm text-coral">{{ saveError }}</span>
					<span v-if="variance !== null && variance !== 0" class="text-sm text-coral">
						Count doesn't match — please double-check before saving.
					</span>
				</div>
			</section>
		</template>

		<!-- Session sheet -->
		<Sheet
			:open="formOpen"
			:title="form.name ? 'Edit session' : 'Start a session'"
			:subtitle="form.name ? 'Change the details for this register.' : 'Open a register for tonight.'"
			@close="formOpen = false"
		>
			<div class="space-y-3">
				<div>
					<label class="field-label">Session</label>
					<select v-model="form.session_type" class="field">
						<option v-for="type in options.types" :key="type" :value="type">{{ type }}</option>
					</select>
				</div>

				<div class="grid grid-cols-2 gap-3">
					<div>
						<label class="field-label">Date</label>
						<input v-model="form.date" type="date" class="field" :max="options.today" />
					</div>
					<div>
						<label class="field-label">Fee per person</label>
						<input v-model="form.fee_per_attendee" type="number" step="0.01" min="0" class="field" />
					</div>
				</div>

				<div class="grid grid-cols-2 gap-3">
					<div>
						<label class="field-label">Starts</label>
						<input v-model="form.start_time" type="time" class="field" />
					</div>
					<div>
						<label class="field-label">Ends</label>
						<input v-model="form.end_time" type="time" class="field" />
					</div>
				</div>

				<div>
					<label class="field-label">Venue</label>
					<input v-model="form.venue" class="field" />
				</div>

				<div class="grid grid-cols-2 gap-3">
					<div>
						<label class="field-label">Lead</label>
						<select v-model="form.lead_leader" class="field">
							<option value="">Not set</option>
							<option v-for="leader in options.leaders" :key="leader.name" :value="leader.name">
								{{ leader.full_name || leader.name }}
							</option>
						</select>
					</div>
					<div>
						<label class="field-label">Second</label>
						<select v-model="form.second_leader" class="field">
							<option value="">Not set</option>
							<option v-for="leader in options.leaders" :key="leader.name" :value="leader.name">
								{{ leader.full_name || leader.name }}
							</option>
						</select>
					</div>
				</div>

				<div>
					<label class="field-label">Notes</label>
					<textarea v-model="form.notes" rows="2" class="field"></textarea>
				</div>
			</div>

			<p v-if="formError" class="mt-3 text-sm text-coral">{{ formError }}</p>

			<template #footer>
				<div class="flex flex-wrap items-center gap-3">
					<button class="btn-primary" :disabled="formSaving" @click="submitSession">
						{{ formSaving ? "Saving…" : form.name ? "Save session" : "Start session" }}
					</button>
					<button class="btn-ghost" @click="formOpen = false">Cancel</button>
					<button
						v-if="form.name"
						class="btn-danger ml-auto"
						:disabled="formSaving"
						@click="removeSession"
					>
						Delete
					</button>
				</div>
			</template>
		</Sheet>
	</div>
</template>

<script setup>
import { computed, onMounted, ref } from "vue";

import { request } from "../api";
import { can } from "../access";
import { money, prettyDate } from "../format";
import Sheet from "../components/Sheet.vue";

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

const options = ref({ types: [], default_fee: 1.5, default_venue: "", leaders: [], today: "" });
const formOpen = ref(false);
const formSaving = ref(false);
const formError = ref("");
const form = ref({});

const states = [
	{ value: "Present", label: "Present", active: "bg-teal text-white" },
	{ value: "Late", label: "Late", active: "bg-sun text-navy" },
	{ value: "Absent", label: "Absent", active: "bg-navy/80 text-white" },
];

const canManage = computed(() => can("sessions", "manage"));
const canCreate = computed(() => can("sessions", "create"));

function initials(name) {
	return (name || "")
		.split(" ")
		.map((part) => part[0])
		.join("")
		.slice(0, 2)
		.toUpperCase();
}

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

async function call(method, args = {}) {
	return request({ url: `/api/method/${method}`, params: args, method: "POST" });
}

async function loadOptions() {
	options.value = await request({ url: "/api/method/easington_youth_club.api.get_session_form_options" });
}

async function loadSessions() {
	const data = await request({ url: "/api/method/easington_youth_club.api.get_sessions" });
	sessions.value = Array.isArray(data) ? data : [];

	if (sessionName.value && sessions.value.some((s) => s.name === sessionName.value)) {
		return;
	}

	const todaySession = sessions.value.find((s) => s.is_today);
	sessionName.value = todaySession ? todaySession.name : "";
}

async function loadRegister() {
	savedMessage.value = "";
	saveError.value = "";
	if (!sessionName.value) {
		rows.value = [];
		candidates.value = [];
		cash.value = "";
		fee.value = options.value.default_fee || 1.5;
		return;
	}

	const data = await request({
		url: "/api/method/easington_youth_club.api.get_register",
		params: { session: sessionName.value },
	});
	rows.value = data.rows.map((row) => ({ ...row, paid: true }));
	candidates.value = data.candidates;
	fee.value = data.session.fee || 1.5;
	cash.value = data.session.cash_counted ?? "";
}

function pick(name) {
	sessionName.value = name;
	loadRegister();
}

function add(member) {
	rows.value.push({
		member: member.name,
		member_name: member.full_name,
		age_band: member.age_band,
		photo: member.photo,
		status: "Present",
		fee_due: fee.value,
		paid: true,
	});
	candidates.value = candidates.value.filter((m) => m.name !== member.name);
}

function remove(row) {
	rows.value = rows.value.filter((r) => r.member !== row.member);
	if (row.age_band) {
		candidates.value.push({
			name: row.member,
			full_name: row.member_name,
			age_band: row.age_band,
			photo: row.photo,
		});
	}
}

function openNewSession() {
	formError.value = "";
	form.value = {
		name: "",
		session_type: options.value.types[0] || "Junior Youth Club",
		date: options.value.today || new Date().toISOString().slice(0, 10),
		start_time: "18:30",
		end_time: "20:00",
		fee_per_attendee: options.value.default_fee || 1.5,
		venue: options.value.default_venue || "",
		lead_leader: "",
		second_leader: "",
		notes: "",
	};
	formOpen.value = true;
}

async function openEditSession() {
	formError.value = "";
	const data = await request({
		url: "/api/method/easington_youth_club.api.get_register",
		params: { session: sessionName.value },
	});
	const session = data.session;
	form.value = {
		name: session.name,
		session_type: session.session_type,
		date: session.date,
		start_time: (session.start_time || "").slice(0, 5),
		end_time: (session.end_time || "").slice(0, 5),
		fee_per_attendee: session.fee,
		venue: session.venue,
		lead_leader: session.lead_leader,
		second_leader: session.second_leader,
		notes: session.notes,
	};
	formOpen.value = true;
}

async function submitSession() {
	formError.value = "";
	formSaving.value = true;
	try {
		const payload = { ...form.value };
		const name = payload.name;
		delete payload.name;
		const result = name
			? await call("easington_youth_club.api.update_session", { name, ...payload })
			: await call("easington_youth_club.api.create_session", payload);
		formOpen.value = false;
		await loadSessions();
		sessionName.value = result.name;
		await loadRegister();
	} catch (e) {
		formError.value = e?.message || "Could not save the session.";
	} finally {
		formSaving.value = false;
	}
}

async function removeSession() {
	if (!window.confirm("Delete this session? This cannot be undone.")) return;
	formSaving.value = true;
	try {
		await call("easington_youth_club.api.delete_session", { name: form.value.name });
		formOpen.value = false;
		sessionName.value = "";
		await loadSessions();
		await loadRegister();
	} catch (e) {
		formError.value = e?.message || "Could not delete the session.";
	} finally {
		formSaving.value = false;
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
		savedMessage.value = `${result.expected_attendance} attending · ${money(result.expected_takings)} banked`;
	} catch (e) {
		saveError.value = e?.message || "Could not save the register.";
	} finally {
		saving.value = false;
	}
}

onMounted(async () => {
	try {
		await Promise.all([loadOptions(), loadSessions()]);
		await loadRegister();
	} catch (e) {
		loadError.value = e?.message || "Could not load the register. Are you signed in?";
	} finally {
		loading.value = false;
	}
});
</script>
