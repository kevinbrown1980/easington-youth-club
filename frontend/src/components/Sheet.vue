<template>
	<Teleport to="body">
		<div v-if="open" class="fixed inset-0 z-30 flex justify-end bg-navy/30" @click.self="$emit('close')">
			<div class="flex h-full w-full max-w-lg flex-col bg-cream shadow-2xl">
				<header class="flex items-start gap-3 border-b border-navy/10 px-6 py-4">
					<div class="min-w-0 flex-1">
						<h2 class="text-lg font-bold text-navy">{{ title }}</h2>
						<p v-if="subtitle" class="mt-0.5 text-sm text-navy/50">{{ subtitle }}</p>
					</div>
					<button
						class="rounded-full p-2 text-navy/40 transition hover:bg-navy/5 hover:text-navy"
						aria-label="Close"
						@click="$emit('close')"
					>
						✕
					</button>
				</header>

				<div class="flex-1 overflow-y-auto px-6 py-5">
					<slot />
				</div>

				<footer v-if="$slots.footer" class="border-t border-navy/10 bg-cream px-6 py-4">
					<slot name="footer" />
				</footer>
			</div>
		</div>
	</Teleport>
</template>

<script setup>
defineProps({
	open: { type: Boolean, default: false },
	title: { type: String, default: "" },
	subtitle: { type: String, default: "" },
});
defineEmits(["close"]);
</script>
