<template>
	<div class="space-y-4">
		<p class="text-sm text-navy/50">
			Who's checked, who's trained, and when it next falls due.
		</p>

		<div class="overflow-hidden rounded-3xl border border-navy/10 bg-white">
			<ul class="divide-y divide-navy/5">
				<li v-for="v in volunteers" :key="v.name" class="px-5 py-4">
					<div class="flex items-center gap-3">
						<span class="min-w-0 flex-1">
							<span class="block truncate font-semibold">{{ v.full_name }}</span>
							<span class="block text-xs text-navy/45">{{ v.primary_role }} · {{ v.status }}</span>
						</span>
						<span
							v-if="v.is_child_facing"
							class="rounded-full px-3 py-1 text-xs font-semibold"
							:class="v.dbs_due ? 'bg-teal/10 text-teal' : 'bg-coral/10 text-coral'"
						>
							{{ v.dbs_due ? `DBS ${v.dbs_due}` : "No DBS" }}
						</span>
					</div>
					<div v-if="v.training && v.training.length" class="mt-2 flex flex-wrap gap-1.5">
						<span
							v-for="course in v.training"
							:key="course"
							class="rounded-full bg-navy/5 px-2.5 py-1 text-[11px] font-medium text-navy/60"
						>
							{{ course }}
						</span>
					</div>
				</li>
				<li v-if="!volunteers.length" class="px-5 py-10 text-center text-sm text-navy/40">
					No volunteers yet.
				</li>
			</ul>
		</div>

		<a href="/app/volunteer" class="inline-block text-sm font-semibold text-teal underline">
			Manage volunteers in Desk →
		</a>
	</div>
</template>

<script setup>
import { onMounted, ref } from "vue";

import { request } from "../api";

const volunteers = ref([]);

onMounted(async () => {
	const data = await request({ url: "/api/method/easington_youth_club.api.get_volunteers" });
	volunteers.value = Array.isArray(data) ? data : [];
});
</script>
