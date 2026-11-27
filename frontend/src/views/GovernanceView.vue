<template>
	<div class="space-y-6">
		<div class="grid gap-4 sm:grid-cols-2">
			<div class="rounded-3xl border border-navy/10 bg-white p-5">
				<p class="text-[11px] font-semibold uppercase tracking-wide text-navy/45">Next board meeting</p>
				<template v-if="meeting">
					<p class="mt-2 text-lg font-bold text-navy">{{ meeting.title }}</p>
					<p class="mt-0.5 text-sm text-navy/50">
						{{ pretty(meeting.meeting_date) }}<template v-if="meeting.location"> · {{ meeting.location }}</template>
					</p>
				</template>
				<p v-else class="mt-2 text-sm text-navy/45">Nothing scheduled yet.</p>
			</div>

			<div class="rounded-3xl border border-navy/10 bg-white p-5">
				<p class="text-[11px] font-semibold uppercase tracking-wide text-navy/45">Trustees</p>
				<p class="mt-2 text-3xl font-bold text-navy">{{ trustees.length }}</p>
				<p class="text-xs text-navy/40">in office</p>
			</div>
		</div>

		<section>
			<h2 class="mb-3 text-sm font-semibold uppercase tracking-wide text-navy/45">The board</h2>
			<div class="overflow-hidden rounded-3xl border border-navy/10 bg-white">
				<ul class="divide-y divide-navy/5">
					<li v-for="t in trustees" :key="t.name" class="flex items-center gap-3 px-5 py-4">
						<span class="min-w-0 flex-1">
							<span class="block truncate font-semibold text-navy">{{ t.full_name }}</span>
							<span class="block text-xs text-navy/45">
								{{ t.trustee_role }}<template v-if="t.term_ends"> · term ends {{ pretty(t.term_ends) }}</template>
							</span>
						</span>
						<span
							v-if="t.is_safeguarding_lead"
							class="rounded-full bg-teal/10 px-3 py-1 text-[11px] font-semibold text-teal"
						>
							Safeguarding
						</span>
						<span
							class="rounded-full px-3 py-1 text-[11px] font-semibold"
							:class="t.status === 'Active' ? 'bg-navy/5 text-navy/60' : 'bg-sun/25 text-navy'"
						>
							{{ t.status }}
						</span>
					</li>
					<li v-if="!trustees.length" class="px-5 py-8 text-center text-sm text-navy/40">
						No trustees recorded yet.
					</li>
				</ul>
			</div>
		</section>

		<section>
			<h2 class="mb-3 text-sm font-semibold uppercase tracking-wide text-navy/45">Policies</h2>
			<div class="overflow-hidden rounded-3xl border border-navy/10 bg-white">
				<ul class="divide-y divide-navy/5">
					<li v-for="policy in policies" :key="policy.name" class="flex items-center gap-3 px-5 py-4">
						<span class="min-w-0 flex-1">
							<span class="block truncate font-semibold text-navy">{{ policy.title }}</span>
							<span class="block text-xs text-navy/45">
								Version {{ policy.version }}
								<template v-if="policy.approved_on"> · approved {{ pretty(policy.approved_on) }}</template>
							</span>
						</span>
						<span
							class="rounded-full px-3 py-1 text-[11px] font-semibold"
							:class="
								['Approved', 'Published'].includes(policy.status)
									? 'bg-teal/10 text-teal'
									: 'bg-sun/25 text-navy'
							"
						>
							{{ policy.status }}
						</span>
					</li>
					<li v-if="!policies.length" class="px-5 py-8 text-center text-sm text-navy/40">
						No policies yet.
					</li>
				</ul>
			</div>
		</section>

		<a href="/app/policy" class="inline-block text-sm font-semibold text-teal underline">
			Write and approve policies in Desk →
		</a>
	</div>
</template>

<script setup>
import { onMounted, ref } from "vue";

import { request } from "../api";

const policies = ref([]);
const trustees = ref([]);
const meeting = ref(null);

function pretty(iso) {
	if (!iso) return "";
	return new Date(iso).toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" });
}

onMounted(async () => {
	const [policyRows, trusteeRows, nextMeeting] = await Promise.all([
		request({ url: "/api/method/easington_youth_club.api.get_policies" }),
		request({ url: "/api/method/easington_youth_club.api.get_trustees" }),
		request({ url: "/api/method/easington_youth_club.api.get_next_meeting" }),
	]);
	policies.value = Array.isArray(policyRows) ? policyRows : [];
	trustees.value = Array.isArray(trusteeRows) ? trusteeRows : [];
	meeting.value = nextMeeting && nextMeeting.name ? nextMeeting : null;
});
</script>
