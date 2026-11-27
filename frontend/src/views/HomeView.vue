<template>
	<div class="space-y-5">
		<!-- Next session -->
		<RouterLink
			v-if="summary.next_session"
			to="/register"
			class="block rounded-3xl border p-5 transition hover:-translate-y-0.5 hover:shadow-lg"
			:class="isTonight ? 'border-teal/30 bg-teal/5' : 'border-navy/10 bg-white'"
		>
			<div class="flex flex-wrap items-center gap-3">
				<div class="min-w-0 flex-1">
					<p class="text-[11px] font-semibold uppercase tracking-wide" :class="isTonight ? 'text-teal' : 'text-navy/45'">
						{{ isTonight ? "Tonight" : "Next session" }}
					</p>
					<p class="mt-1 text-lg font-bold text-navy">
						{{ summary.next_session.session_type }} · {{ prettyDate(summary.next_session.date, "long") }}
					</p>
					<p class="text-sm text-navy/50">
						{{ summary.next_session.start_time ? summary.next_session.start_time.slice(0, 5) : "Time not set" }}
					</p>
				</div>
				<span class="btn-primary">{{ isTonight ? "Open the register" : "View session" }}</span>
			</div>
		</RouterLink>

		<div v-else class="rounded-3xl border border-dashed border-navy/15 bg-white p-5">
			<p class="text-[11px] font-semibold uppercase tracking-wide text-navy/45">No session scheduled</p>
			<p class="mt-1 text-sm text-navy/55">Nothing on the calendar yet.</p>
			<RouterLink to="/register" class="btn-primary mt-3">Start a session</RouterLink>
		</div>

		<!-- Stats -->
		<div
			class="grid gap-4"
			:class="stats.length === 3 ? 'sm:grid-cols-3' : 'sm:grid-cols-2 lg:grid-cols-4'"
		>
			<div v-for="stat in stats" :key="stat.label" class="card p-5">
				<p class="text-[11px] font-semibold uppercase tracking-wide text-navy/45">{{ stat.label }}</p>
				<p class="mt-2 text-3xl font-bold text-navy">{{ stat.value }}</p>
				<p v-if="stat.note" class="text-xs text-navy/40">{{ stat.note }}</p>
			</div>
		</div>

		<!-- Alerts -->
		<div v-if="alerts.length" class="space-y-2">
			<RouterLink
				v-for="alert in alerts"
				:key="alert.to"
				:to="alert.to"
				class="block rounded-3xl border px-5 py-4 text-sm"
				:class="alert.tone === 'coral' ? 'border-coral/30 bg-coral/10 text-navy' : 'border-sun/60 bg-sun/10 text-navy'"
			>
				<strong>{{ alert.title }}</strong>
				<span class="text-navy/60">{{ alert.detail }}</span>
			</RouterLink>
		</div>

		<!-- Quick actions -->
		<div
			class="grid gap-4"
			:class="actions.length === 1 ? 'sm:grid-cols-1' : actions.length === 2 ? 'sm:grid-cols-2' : 'sm:grid-cols-3'"
		>
			<RouterLink
				v-for="action in actions"
				:key="action.to"
				:to="action.to"
				class="card p-5 transition hover:-translate-y-0.5 hover:shadow-lg"
			>
				<p class="text-xs font-semibold uppercase tracking-wide text-teal">{{ action.kicker }}</p>
				<p class="mt-1 text-lg font-bold text-navy">{{ action.title }}</p>
				<p class="mt-1 text-sm text-navy/50">{{ action.body }}</p>
			</RouterLink>
		</div>

		<p v-if="summary.enquiries_open && can('website')" class="rounded-3xl border border-sun/60 bg-sun/10 px-5 py-4 text-sm text-navy">
			<strong>{{ summary.enquiries_open }} new enquir{{ summary.enquiries_open === 1 ? "y" : "ies" }}</strong>
			waiting on the website.
			<RouterLink to="/website" class="underline">Open enquiries →</RouterLink>
		</p>
	</div>
</template>

<script setup>
import { computed, onMounted, ref } from "vue";

import { request } from "../api";
import { can } from "../access";
import { money, prettyDate } from "../format";

const summary = ref({});

const isTonight = computed(() => {
	if (!summary.value.next_session) return false;
	const today = new Date().toISOString().slice(0, 10);
	return summary.value.next_session.date === today;
});

const stats = computed(() => {
	const out = [
		{ label: "Active members", value: summary.value.members_active ?? "—" },
		{ label: "Waiting list", value: summary.value.members_waiting ?? "—", note: "young people" },
		{ label: "Volunteers", value: summary.value.volunteers_active ?? "—", note: "active" },
	];
	if (can("money")) {
		out.push({
			label: "Income this month",
			value: money(summary.value.income_this_month),
			note: `${summary.value.policies_approved ?? 0} policies approved`,
		});
	}
	return out;
});

const actions = computed(() => {
	const out = [];
	if (can("sessions")) {
		out.push({
			to: "/register",
			kicker: "Tonight",
			title: "Run the register",
			body: "Mark who's in, take the subs, bank the cash.",
		});
	}
	if (can("members", "create")) {
		out.push({
			to: "/members",
			kicker: "Members",
			title: "Add a young person",
			body: "Name, date of birth and a parent contact.",
		});
	} else if (can("members")) {
		out.push({
			to: "/members",
			kicker: "Members",
			title: "Find a young person",
			body: "Contact details, guardians and consents.",
		});
	}
	if (can("money")) {
		out.push({
			to: "/money",
			kicker: "Money",
			title: "Record cash in or out",
			body: "Session subs, hire fees, or a receipt.",
		});
	}
	return out;
});

const alerts = computed(() => {
	const out = [];
	const value = summary.value;
	if (value.dbs_alerts && can("compliance")) {
		out.push({
			to: "/compliance",
			tone: "coral",
			title: `${value.dbs_alerts} DBS check${value.dbs_alerts === 1 ? "" : "s"} need attention.`,
			detail: " Missing, expiring or expired for an active volunteer.",
		});
	}
	if (value.training_alerts && can("compliance")) {
		out.push({
			to: "/compliance",
			tone: "sun",
			title: `${value.training_alerts} training record${value.training_alerts === 1 ? "" : "s"} due or expired.`,
			detail: " Check safeguarding and first aid renewals.",
		});
	}
	if (value.policies_submitted && can("governance")) {
		out.push({
			to: "/governance",
			tone: "sun",
			title: `${value.policies_submitted} polic${value.policies_submitted === 1 ? "y" : "ies"} await trustee approval.`,
			detail: " Open Governance for the board pack.",
		});
	}
	return out;
});

onMounted(async () => {
	try {
		summary.value = await request({ url: "/api/method/easington_youth_club.api.get_summary" });
	} catch (e) {
		summary.value = {};
	}
});
</script>
