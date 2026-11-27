<template>
	<div class="min-h-screen bg-cream font-sans">
		<header class="bg-navy">
			<div class="mx-auto flex max-w-5xl items-center gap-4 px-6 py-4">
				<img
					:src="logo"
					alt="Easington Youth Club"
					class="h-9"
				/>
				<span class="text-sm font-semibold text-white/70">Register</span>
				<div class="ml-auto text-sm text-white/60">{{ userName }}</div>
			</div>
		</header>

		<main class="mx-auto max-w-5xl px-4 py-6 sm:px-6">
			<Register />
		</main>
	</div>
</template>

<script setup>
import { onMounted, ref } from "vue";
import { request } from "./api";

import Register from "./Register.vue";

const userName = ref("");
const logo = "/assets/easington_youth_club/images/eyc-logo-light.png";

onMounted(async () => {
	try {
		const me = await request({ url: "/api/method/frappe.auth.get_logged_user" });
		userName.value = me === "Guest" ? "" : me;
	} catch (e) {
		userName.value = "";
	}
});
</script>
