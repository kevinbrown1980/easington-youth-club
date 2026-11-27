<template>
	<div class="space-y-4">
		<div class="flex flex-wrap items-center gap-3">
			<input
				v-model="search"
				type="search"
				placeholder="Search members…"
				class="flex-1 rounded-full border border-navy/10 bg-white px-5 py-3 text-sm outline-none focus:border-teal"
				@input="debouncedLoad"
			/>
			<button
				class="rounded-full bg-teal px-5 py-3 text-sm font-bold text-white transition hover:bg-teal-dark"
				@click="openNew"
			>
				+ New member
			</button>
		</div>

		<div class="overflow-hidden rounded-3xl border border-navy/10 bg-white">
			<div v-if="loading" class="px-5 py-10 text-center text-sm text-navy/40">Loading…</div>
			<div v-else-if="!members.length" class="px-5 py-10 text-center text-sm text-navy/40">
				No members match that search.
			</div>
			<ul v-else class="divide-y divide-navy/5">
				<li v-for="member in members" :key="member.name">
					<button
						class="flex w-full items-center gap-3 px-5 py-4 text-left transition hover:bg-teal/5"
						@click="open(member.name)"
					>
						<span class="grid h-10 w-10 shrink-0 place-items-center rounded-full bg-navy/5 text-sm font-bold text-navy">
							{{ initials(member.full_name) }}
						</span>
						<span class="min-w-0 flex-1">
							<span class="block truncate font-semibold text-navy">{{ member.full_name }}</span>
							<span class="block text-xs text-navy/45">
								{{ member.age_band || "—" }}<template v-if="member.guardian"> · {{ member.guardian }}</template>
							</span>
						</span>
						<span class="rounded-full px-3 py-1 text-xs font-semibold" :class="statusClass(member.status)">
							{{ member.status }}
						</span>
					</button>
				</li>
			</ul>
		</div>

		<!-- New member -->
		<div v-if="showNew" class="fixed inset-0 z-20 flex justify-end bg-navy/30" @click.self="showNew = false">
			<div class="h-full w-full max-w-md overflow-y-auto bg-cream p-6">
				<h2 class="text-lg font-bold">New member</h2>
				<p class="mt-1 text-sm text-navy/50">Just the basics — you can add more later.</p>

				<div class="mt-5 space-y-3">
					<input v-model="form.first_name" placeholder="First name" class="field" />
					<input v-model="form.last_name" placeholder="Last name" class="field" />
					<label class="block text-xs font-semibold uppercase tracking-wide text-navy/45">Date of birth</label>
					<input v-model="form.date_of_birth" type="date" class="field" />
					<input v-model="form.guardian_name" placeholder="Parent or carer name" class="field" />
					<input v-model="form.guardian_mobile" placeholder="Their mobile" class="field" />
				</div>

				<div class="mt-6 flex gap-3">
					<button
						class="rounded-full bg-teal px-5 py-3 text-sm font-bold text-white hover:bg-teal-dark disabled:opacity-50"
						:disabled="saving"
						@click="create"
					>
						{{ saving ? "Saving…" : "Add member" }}
					</button>
					<button class="rounded-full px-4 py-3 text-sm font-semibold text-navy/60" @click="showNew = false">
						Cancel
					</button>
				</div>
				<p v-if="error" class="mt-3 text-sm text-coral">{{ error }}</p>
			</div>
		</div>

		<!-- Member detail -->
		<div v-if="selected" class="fixed inset-0 z-20 flex justify-end bg-navy/30" @click.self="selected = null">
			<div class="h-full w-full max-w-md overflow-y-auto bg-cream p-6">
				<h2 class="text-xl font-bold">{{ selected.full_name }}</h2>
				<p class="mt-1 text-sm text-navy/50">
					{{ selected.age }} · {{ selected.age_band }} · {{ selected.status }}
				</p>

				<div class="mt-5 rounded-2xl border border-navy/10 bg-white p-4 text-sm">
					<p class="text-xs font-semibold uppercase tracking-wide text-navy/45">Date of birth</p>
					<p class="mt-1 font-medium">{{ selected.date_of_birth || "—" }}</p>
					<p class="mt-3 text-xs font-semibold uppercase tracking-wide text-navy/45">Joined</p>
					<p class="mt-1 font-medium">{{ selected.join_date || "—" }}</p>
				</div>

				<div class="mt-4 rounded-2xl border border-navy/10 bg-white p-4">
					<p class="text-xs font-semibold uppercase tracking-wide text-navy/45">Parents and carers</p>
					<ul class="mt-2 space-y-2 text-sm">
						<li v-for="g in selected.guardians" :key="g.full_name">
							<span class="font-medium">{{ g.full_name }}</span>
							<span class="text-navy/45"> · {{ g.mobile || "no number" }}</span>
						</li>
						<li v-if="!selected.guardians.length" class="text-navy/40">None recorded.</li>
					</ul>
				</div>

				<div class="mt-4 rounded-2xl border border-navy/10 bg-white p-4">
					<p class="text-xs font-semibold uppercase tracking-wide text-navy/45">Consents</p>
					<ul class="mt-2 space-y-1 text-sm">
						<li v-for="c in selected.consents" :key="c.consent_type" class="flex justify-between gap-3">
							<span>{{ c.consent_type }}</span>
							<span :class="c.granted ? 'text-teal' : 'text-coral'" class="font-semibold">
								{{ c.granted ? "Granted" : "Not given" }}
							</span>
						</li>
						<li v-if="!selected.consents.length" class="text-navy/40">No consents recorded.</li>
					</ul>
				</div>

				<a
					:href="`/app/member/${selected.name}`"
					class="mt-5 inline-block text-sm font-semibold text-teal underline"
				>
					Edit in Desk →
				</a>
			</div>
		</div>
	</div>
</template>

<script setup>
import { onMounted, ref } from "vue";

import { request } from "../api";

const members = ref([]);
const search = ref("");
const loading = ref(true);
const showNew = ref(false);
const saving = ref(false);
const error = ref("");
const selected = ref(null);

const form = ref({
	first_name: "",
	last_name: "",
	date_of_birth: "",
	guardian_name: "",
	guardian_mobile: "",
});

let timer;

function debouncedLoad() {
	clearTimeout(timer);
	timer = setTimeout(load, 250);
}

function initials(name) {
	return (name || "")
		.split(" ")
		.map((part) => part[0])
		.join("")
		.slice(0, 2)
		.toUpperCase();
}

function statusClass(status) {
	if (status === "Active") return "bg-teal/10 text-teal";
	if (status === "Waiting List") return "bg-sun/25 text-navy";
	if (status === "Left") return "bg-navy/10 text-navy/50";
	return "bg-navy/5 text-navy/60";
}

async function load() {
	loading.value = true;
	try {
		const data = await request({
			url: "/api/method/easington_youth_club.api.get_members",
			params: { search: search.value },
		});
		members.value = Array.isArray(data) ? data : [];
	} finally {
		loading.value = false;
	}
}

async function open(name) {
	selected.value = await request({
		url: "/api/method/easington_youth_club.api.get_member",
		params: { name },
	});
}

function openNew() {
	error.value = "";
	form.value = { first_name: "", last_name: "", date_of_birth: "", guardian_name: "", guardian_mobile: "" };
	showNew.value = true;
}

async function create() {
	error.value = "";
	saving.value = true;
	try {
		await request({
			url: "/api/method/easington_youth_club.api.create_member",
			method: "POST",
			params: form.value,
		});
		showNew.value = false;
		await load();
	} catch (e) {
		error.value = e?.message || "Could not add that member.";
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
