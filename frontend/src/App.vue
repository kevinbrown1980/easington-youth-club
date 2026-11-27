<template>
	<div class="flex min-h-screen bg-cream font-sans text-navy">
		<!-- Sidebar -->
		<aside class="sticky top-0 hidden h-screen w-60 shrink-0 flex-col bg-navy px-3 py-6 sm:flex">
			<RouterLink to="/" class="mb-8 flex items-center gap-2 px-2">
				<img :src="logo" alt="Easington Youth Club" class="h-9" />
			</RouterLink>

			<nav class="space-y-1">
				<RouterLink
					v-for="item in nav"
					:key="item.to"
					:to="item.to"
					class="flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium text-white/65 transition hover:bg-white/10 hover:text-white"
					active-class="!bg-teal !text-white shadow-sm"
				>
					<svg
						class="h-5 w-5 shrink-0"
						fill="none"
						stroke="currentColor"
						stroke-width="1.8"
						stroke-linecap="round"
						stroke-linejoin="round"
						viewBox="0 0 24 24"
					>
						<path :d="item.icon" />
					</svg>
					{{ item.label }}
				</RouterLink>
			</nav>

			<div class="mt-auto space-y-3 px-2 pt-6">
				<p v-if="user" class="truncate text-[11px] text-white/40">{{ user }}</p>
				<a
					href="/app"
					class="flex items-center gap-2 rounded-xl px-3 py-2 text-xs font-medium text-white/50 transition hover:bg-white/10 hover:text-white"
				>
					Open Desk (admin)
					<span aria-hidden="true">→</span>
				</a>
			</div>
		</aside>

		<!-- Main -->
		<div class="flex min-w-0 flex-1 flex-col">
			<header class="flex items-center gap-3 bg-navy px-5 py-4 sm:hidden">
				<img :src="logo" alt="" class="h-8" />
				<h1 class="text-lg font-bold text-white">{{ title }}</h1>
				<span class="ml-auto max-w-[40%] truncate text-[11px] text-white/50">{{ user }}</span>
			</header>

			<header class="hidden items-end justify-between gap-4 px-8 pt-8 sm:flex">
				<div>
					<h1 class="text-2xl font-bold text-navy">{{ title }}</h1>
					<p class="mt-0.5 text-sm text-navy/45">{{ subtitle }}</p>
				</div>
			</header>

			<main class="mx-auto w-full max-w-5xl flex-1 px-4 pb-28 pt-5 sm:px-8 sm:pb-16 sm:pt-6">
				<RouterView />
			</main>
		</div>

		<!-- Mobile nav -->
		<nav class="fixed inset-x-0 bottom-0 z-10 flex border-t border-white/10 bg-navy pb-[env(safe-area-inset-bottom)] sm:hidden">
			<RouterLink
				v-for="item in nav"
				:key="item.to"
				:to="item.to"
				class="flex min-w-0 flex-1 flex-col items-center gap-0.5 py-2.5 text-[10px] font-semibold text-white/55"
				active-class="!text-teal"
			>
				<svg
					class="h-6 w-6"
					fill="none"
					stroke="currentColor"
					stroke-width="1.8"
					stroke-linecap="round"
					stroke-linejoin="round"
					viewBox="0 0 24 24"
				>
					<path :d="item.icon" />
				</svg>
				<span class="truncate">{{ item.short }}</span>
			</RouterLink>
		</nav>
	</div>
</template>

<script setup>
import { computed, onMounted, ref } from "vue";
import { useRoute } from "vue-router";

import { request } from "./api";

const logo = "/assets/easington_youth_club/images/eyc-logo-light.png";
const user = ref("");
const route = useRoute();

const nav = [
	{
		to: "/",
		label: "Home",
		short: "Home",
		icon: "M3 10.5 12 3l9 7.5V20a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z",
	},
	{
		to: "/register",
		label: "Register",
		short: "Register",
		icon: "M9 4h6a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H9a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2Zm0 8 2 2 4-4",
	},
	{
		to: "/members",
		label: "Members",
		short: "Members",
		icon: "M16 20v-1.5a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4V20M9 10.5a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7ZM17 4.2a3.5 3.5 0 0 1 0 6.6M22 20v-1.5a4 4 0 0 0-3-3.87",
	},
	{
		to: "/money",
		label: "Money",
		short: "Money",
		icon: "M3 7h18v10H3zM12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6Z",
	},
	{
		to: "/compliance",
		label: "Compliance",
		short: "Checks",
		icon: "M12 3l7 3v5.5c0 4.4-2.9 7.4-7 9-4.1-1.6-7-4.6-7-9V6zM9 12l2 2 4-4",
	},
	{
		to: "/governance",
		label: "Governance",
		short: "Board",
		icon: "M5 3h9l5 5v13H5zM14 3v5h5M8.5 13h7M8.5 17h4.5",
	},
];

const copy = {
	home: ["Overview", "The club at a glance."],
	register: ["Register", "Who's in, what's taken."],
	members: ["Members", "Young people and their families."],
	money: ["Money", "Cash in, cash out, receipts."],
	compliance: ["Compliance", "DBS, training and policy checks."],
	governance: ["Governance", "The board and its policies."],
};

const title = computed(() => copy[route.name]?.[0] || "Easington Youth Club");
const subtitle = computed(() => copy[route.name]?.[1] || "");

onMounted(async () => {
	try {
		const me = await request({ url: "/api/method/frappe.auth.get_logged_user" });
		user.value = me === "Guest" ? "" : me;
	} catch (e) {
		user.value = "";
	}
});
</script>
