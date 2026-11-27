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
					v-if="access.desk"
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
				v-for="item in primaryNav"
				:key="item.to"
				:to="item.to"
				class="flex min-w-0 flex-1 flex-col items-center gap-0.5 py-2.5 text-[10px] font-semibold text-white/55"
				active-class="!text-teal"
			>
				<NavIcon :path="item.icon" />
				<span class="truncate">{{ item.short }}</span>
			</RouterLink>
			<button
				v-if="secondaryNav.length"
				class="flex min-w-0 flex-1 flex-col items-center gap-0.5 py-2.5 text-[10px] font-semibold text-white/55"
				:class="moreOpen ? '!text-teal' : ''"
				@click="moreOpen = true"
			>
				<NavIcon path="M4 7h16M4 12h16M4 17h16" />
				<span>More</span>
			</button>
		</nav>

		<!-- Mobile more sheet -->
		<Teleport to="body">
			<div v-if="moreOpen" class="fixed inset-0 z-30 flex items-end bg-navy/40 sm:hidden" @click.self="moreOpen = false">
				<div class="w-full rounded-t-3xl bg-cream px-5 pb-8 pt-4">
					<div class="mx-auto mb-4 h-1 w-10 rounded-full bg-navy/15"></div>
					<RouterLink
						v-for="item in secondaryNav"
						:key="item.to"
						:to="item.to"
						class="flex items-center gap-3 rounded-2xl px-3 py-3 text-base font-semibold text-navy"
						@click="moreOpen = false"
					>
						<NavIcon :path="item.icon" class="h-5 w-5" />
						{{ item.label }}
					</RouterLink>
					<a v-if="access.desk" href="/app" class="mt-2 flex items-center gap-3 rounded-2xl px-3 py-3 text-sm font-medium text-navy/50">
						Open Desk (admin) →
					</a>
				</div>
			</div>
		</Teleport>
	</div>
</template>

<script setup>
import { computed, h, onMounted, ref } from "vue";
import { useRoute } from "vue-router";

import { access, can, loadAccess } from "./access";

const logo = "/assets/easington_youth_club/images/eyc-logo-light.png";
const user = ref("");
const moreOpen = ref(false);
const route = useRoute();

const NavIcon = (props, { attrs }) =>
	h(
		"svg",
		{
			...attrs,
			class: attrs.class || "h-6 w-6",
			fill: "none",
			stroke: "currentColor",
			"stroke-width": "1.8",
			"stroke-linecap": "round",
			"stroke-linejoin": "round",
			viewBox: "0 0 24 24",
		},
		[h("path", { d: props.path })]
	);

const nav = [
	{
		to: "/",
		label: "Home",
		short: "Home",
		primary: true,
		icon: "M3 10.5 12 3l9 7.5V20a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z",
	},
	{
		to: "/register",
		label: "Register",
		short: "Register",
		primary: true,
		section: "sessions",
		icon: "M9 4h6a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H9a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2Zm0 8 2 2 4-4",
	},
	{
		to: "/members",
		label: "Members",
		short: "Members",
		primary: true,
		section: "members",
		icon: "M16 20v-1.5a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4V20M9 10.5a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7ZM17 4.2a3.5 3.5 0 0 1 0 6.6M22 20v-1.5a4 4 0 0 0-3-3.87",
	},
	{
		to: "/money",
		label: "Money",
		short: "Money",
		primary: true,
		section: "money",
		icon: "M3 7h18v10H3zM12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6Z",
	},
	{
		to: "/compliance",
		label: "Compliance",
		short: "Checks",
		section: "compliance",
		icon: "M12 3l7 3v5.5c0 4.4-2.9 7.4-7 9-4.1-1.6-7-4.6-7-9V6zM9 12l2 2 4-4",
	},
	{
		to: "/governance",
		label: "Governance",
		short: "Board",
		section: "governance",
		icon: "M5 3h9l5 5v13H5zM14 3v5h5M8.5 13h7M8.5 17h4.5",
	},
	{
		to: "/website",
		label: "Website",
		short: "Website",
		section: "website",
		icon: "M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18ZM3 12h18M12 3c2.5 2.5 3.5 5.5 3.5 9s-1 6.5-3.5 9c-2.5-2.5-3.5-5.5-3.5-9S9.5 5.5 12 3Z",
	},
];

const visibleNav = computed(() => nav.filter((item) => !item.section || can(item.section)));
const primaryNav = computed(() => visibleNav.value.filter((item) => item.primary));
const secondaryNav = computed(() => visibleNav.value.filter((item) => !item.primary));

const copy = {
	home: ["Overview", "The club at a glance."],
	register: ["Register", "Who's in, what's taken."],
	members: ["Members", "Young people and their families."],
	money: ["Money", "Cash in, cash out, receipts."],
	compliance: ["Compliance", "DBS, training and policy checks."],
	governance: ["Governance", "The board and its policies."],
	website: ["Website", "News, events and enquiries."],
};

const title = computed(() => copy[route.name]?.[0] || "Easington Youth Club");
const subtitle = computed(() => copy[route.name]?.[1] || "");

onMounted(async () => {
	await loadAccess();
	user.value = access.user && access.user !== "Guest" ? access.user : "";
});
</script>
