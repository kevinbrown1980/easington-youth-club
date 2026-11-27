<template>
	<div class="space-y-5">
		<div class="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
			<div v-for="stat in stats" :key="stat.label" class="rounded-3xl border border-navy/10 bg-white p-5">
				<p class="text-[11px] font-semibold uppercase tracking-wide text-navy/45">{{ stat.label }}</p>
				<p class="mt-2 text-3xl font-bold text-navy">{{ stat.value }}</p>
				<p v-if="stat.note" class="text-xs text-navy/40">{{ stat.note }}</p>
			</div>
		</div>

		<div class="grid gap-4 sm:grid-cols-3">
			<RouterLink
				to="/register"
				class="group rounded-3xl border border-navy/10 bg-white p-5 transition hover:-translate-y-0.5 hover:shadow-lg"
			>
				<p class="text-xs font-semibold uppercase tracking-wide text-teal">Tonight</p>
				<p class="mt-1 text-lg font-bold text-navy">Run the register</p>
				<p class="mt-1 text-sm text-navy/50">Mark who's in, take the subs, bank the cash.</p>
			</RouterLink>

			<RouterLink
				to="/members"
				class="group rounded-3xl border border-navy/10 bg-white p-5 transition hover:-translate-y-0.5 hover:shadow-lg"
			>
				<p class="text-xs font-semibold uppercase tracking-wide text-teal">Members</p>
				<p class="mt-1 text-lg font-bold text-navy">Add a young person</p>
				<p class="mt-1 text-sm text-navy/50">Name, date of birth and a parent contact.</p>
			</RouterLink>

			<RouterLink
				to="/money"
				class="group rounded-3xl border border-navy/10 bg-white p-5 transition hover:-translate-y-0.5 hover:shadow-lg"
			>
				<p class="text-xs font-semibold uppercase tracking-wide text-teal">Money</p>
				<p class="mt-1 text-lg font-bold text-navy">Record cash in or out</p>
				<p class="mt-1 text-sm text-navy/50">Session subs, hire fees, or a receipt.</p>
			</RouterLink>
		</div>

		<p v-if="enquiries" class="rounded-3xl border border-sun/60 bg-sun/10 px-5 py-4 text-sm text-navy">
			<strong>{{ enquiries }} new enquiry</strong> waiting on the website form.
			<a href="/app/membership-enquiry" class="underline">Open in Desk →</a>
		</p>
	</div>
</template>

<script setup>
import { onMounted, ref } from "vue";

import { request } from "../api";

const stats = ref([]);
const enquiries = ref(0);

onMounted(async () => {
	try {
		const data = await request({ url: "/api/method/easington_youth_club.api.get_summary" });
		enquiries.value = data.enquiries_open || 0;
		stats.value = [
			{ label: "Active members", value: data.members_active },
			{ label: "Waiting list", value: data.members_waiting, note: "young people" },
			{ label: "Volunteers", value: data.volunteers_active, note: "active" },
			{
				label: "Income this month",
				value: `£${Number(data.income_this_month || 0).toFixed(2)}`,
				note: data.policies_approved ? `${data.policies_approved} policies approved` : null,
			},
		];
	} catch (e) {
		stats.value = [];
	}
});
</script>
