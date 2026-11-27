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
		<div class="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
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
		<div class="grid gap-4 sm:grid-cols-3">
			<RouterLink to="/register" class="card p-5 transition hover:-translate-y-0.5 hover:shadow-lg">
				<p class="text-xs font-semibold uppercase tracking-wide text-teal">Tonight</p>
				<p class="mt-1 text-lg font-bold text-navy">Run the register</p>
				<p class="mt-1 text-sm text-navy/50">Mark who's in, take the subs, bank the cash.</p>
			</RouterLink>

			<RouterLink to="/members" class="card p-5 transition hover:-translate-y-0.5 hover:shadow-lg">
				<p class="text-xs font-semibold uppercase tracking-wide text-teal">Members</p>
				<p class="mt-1 text-lg font-bold text-navy">Add a young person</p>
				<p class="mt-1 text-sm text-navy/50">Name, date of birth and a parent contact.</p>
			</RouterLink>

			<RouterLink to="/money" class="card p-5 transition hover:-translate-y-0.5 hover:shadow-lg">
				<p class="text-xs font-semibold uppercase tracking-wide text-teal">Money</p>
				<p class="mt-1 text-lg font-bold text-navy">Record cash in or out</p>
				<p class="mt-1 text-sm text-navy/50">Session subs, hire fees, or a receipt.</p>
			</RouterLink>
		</div>

		<p v-if="summary.enquiries_open" class="rounded-3xl border border-sun/60 bg-sun/10 px-5 py-4 text-sm text-navy">
			<strong>{{ summary.enquiries_open }} new enquir{{ summary.enquiries_open === 1 ? "y" : "ies" }}</strong>
			waiting on the website.
			<RouterLink to="/website" class="underline">Open enquiries →</RouterLink>
		</p>
	</div>
</template>

<script setup>
import { computed, onMounted, ref } from "vue";

import { request } from "../api";
import { money, prettyDate } from "../format";

const summary = ref({});

const isTonight = computed(() => {
	if (!summary.value.next_session) return false;
	const today = new Date().toISOString().slice(0, 10);
	return summary.value.next_session.date === today;
});

const stats = computed(() => [
	{ label: "Active members", value: summary.value.members_active ?? "—" },
	{ label: "Waiting list", value: summary.value.members_waiting ?? "—", note: "young people" },
	{ label: "Volunteers", value: summary.value.volunteers_active ?? "—", note: "active" },
	{
		label: "Income this month",
		value: money(summary.value.income_this_month),
		note: `${summary.value.policies_approved ?? 0} policies approved`,
	},
]);

const alerts = computed(() => {
	const out = [];
	const value = summary.value;
	if (value.dbs_alerts) {
		out.push({
			to: "/compliance",
			tone: "coral",
			title: `${value.dbs_alerts} DBS check${value.dbs_alerts === 1 ? "" : "s"} need attention.`,
			detail: " Missing, expiring or expired for an active volunteer.",
		});
	}
	if (value.training_alerts) {
		out.push({
			to: "/compliance",
			tone: "sun",
			title: `${value.training_alerts} training record${value.training_alerts === 1 ? "" : "s"} due or expired.`,
			detail: " Check safeguarding and first aid renewals.",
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
