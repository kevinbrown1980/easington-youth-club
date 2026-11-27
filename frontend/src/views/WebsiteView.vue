<template>
	<div class="space-y-5">
		<div class="flex flex-wrap items-center gap-3">
			<div class="flex rounded-full bg-navy/5 p-1">
				<button
					v-for="tab in tabs"
					:key="tab.value"
					class="rounded-full px-4 py-1.5 text-xs font-semibold transition"
					:class="activeTab === tab.value ? 'bg-white text-navy shadow-sm' : 'text-navy/50'"
					@click="activeTab = tab.value"
				>
					{{ tab.label }}
					<span v-if="tab.badge" class="ml-1 rounded-full bg-sun/40 px-1.5 text-[10px] text-navy">{{ tab.badge }}</span>
				</button>
			</div>
		</div>

		<p v-if="flash" class="rounded-2xl bg-teal/10 px-4 py-3 text-sm text-teal">{{ flash }}</p>

		<!-- News -->
		<template v-if="activeTab === 'news'">
			<div class="flex items-center justify-between">
				<h2 class="section-title">News stories</h2>
				<button v-if="canNews" class="btn-primary !px-4 !py-2 text-xs" @click="newNews">+ New story</button>
			</div>

			<div class="card overflow-hidden">
				<ul class="divide-y divide-navy/5">
					<li v-for="post in news" :key="post.name" class="flex items-center gap-3 px-5 py-4">
						<button class="min-w-0 flex-1 text-left" @click="openNews(post.name)">
							<span class="block truncate font-semibold text-navy">{{ post.title }}</span>
							<span class="block text-xs text-navy/45">
								{{ prettyDate(post.publish_date) }} · {{ post.category }}
								<template v-if="post.is_future"> · scheduled</template>
							</span>
						</button>
						<span class="chip" :class="post.published ? 'bg-teal/10 text-teal' : 'bg-navy/5 text-navy/50'">
							{{ post.published ? "Published" : "Hidden" }}
						</span>
						<button v-if="canNews" class="text-xs font-semibold text-navy/45 underline" @click="toggleNews(post)">
							{{ post.published ? "Hide" : "Publish" }}
						</button>
						<a v-if="post.published" :href="`/news/${post.slug}`" target="_blank" class="text-xs text-navy/40 underline">View</a>
					</li>
					<li v-if="!news.length" class="px-5 py-8 text-center text-sm text-navy/40">No news stories yet.</li>
				</ul>
			</div>
		</template>

		<!-- Events -->
		<template v-else-if="activeTab === 'events'">
			<div class="flex items-center justify-between">
				<h2 class="section-title">What's on</h2>
				<button v-if="canEvents" class="btn-primary !px-4 !py-2 text-xs" @click="newEvent">+ New event</button>
			</div>

			<div class="card overflow-hidden">
				<ul class="divide-y divide-navy/5">
					<li v-for="event in events" :key="event.name" class="flex items-center gap-3 px-5 py-4">
						<button class="min-w-0 flex-1 text-left" @click="openEvent(event.name)">
							<span class="block truncate font-semibold text-navy">{{ event.title }}</span>
							<span class="block text-xs text-navy/45">
								{{ prettyDate(event.start_date) }} · {{ event.category }}
								<template v-if="event.location"> · {{ event.location }}</template>
							</span>
						</button>
						<span v-if="event.status !== 'Scheduled'" class="chip bg-coral/10 text-coral">{{ event.status }}</span>
						<span v-else-if="event.is_upcoming" class="chip bg-sun/25 text-navy">Upcoming</span>
						<span v-else class="chip bg-navy/5 text-navy/50">Past</span>
						<span class="chip" :class="event.published ? 'bg-teal/10 text-teal' : 'bg-navy/5 text-navy/50'">
							{{ event.published ? "Published" : "Hidden" }}
						</span>
						<button v-if="canEvents" class="text-xs font-semibold text-navy/45 underline" @click="toggleEvent(event)">
							{{ event.published ? "Hide" : "Publish" }}
						</button>
					</li>
					<li v-if="!events.length" class="px-5 py-8 text-center text-sm text-navy/40">No events yet.</li>
				</ul>
			</div>

			<a href="/whats-on" target="_blank" class="inline-block text-sm font-semibold text-teal underline">
				See What's On →
			</a>
		</template>

		<!-- Enquiries -->
		<template v-else>
			<div class="flex flex-wrap items-center gap-2">
				<button
					v-for="group in enquiryGroups"
					:key="group.value"
					class="rounded-full border px-4 py-1.5 text-xs font-semibold transition"
					:class="enquiryGroup === group.value ? 'border-navy bg-navy text-white' : 'border-navy/10 bg-white text-navy/60'"
					@click="enquiryGroup = group.value"
				>
					{{ group.label }} ({{ enquiries[group.value]?.length || 0 }})
				</button>
			</div>

			<div class="card overflow-hidden">
				<ul class="divide-y divide-navy/5">
					<li v-for="row in enquiries[enquiryGroup]" :key="row.name" class="flex items-center gap-3 px-5 py-4">
						<button class="min-w-0 flex-1 text-left" @click="openEnquiry(row)">
							<span class="block truncate font-semibold text-navy">
								{{ enquiryGroup === "membership" ? row.young_person_name : row.contact_name }}
							</span>
							<span class="block text-xs text-navy/45">
								{{ enquiryGroup === "membership" ? row.guardian_name : row.organisation || "Venue hire" }}
								<template v-if="row.email"> · {{ row.email }}</template>
							</span>
						</button>
						<span class="chip" :class="enquiryStatusClass(row.status)">{{ row.status }}</span>
					</li>
					<li v-if="!enquiries[enquiryGroup]?.length" class="px-5 py-8 text-center text-sm text-navy/40">
						No enquiries in this list.
					</li>
				</ul>
			</div>
		</template>

		<!-- News sheet -->
		<Sheet
			:open="newsOpen"
			:title="newsForm.name ? 'Edit story' : 'New story'"
			subtitle="Published stories appear on the club website."
			@close="newsOpen = false"
		>
			<div class="space-y-3">
				<div>
					<label class="field-label">Title</label>
					<input v-model="newsForm.title" class="field" />
				</div>
				<div class="grid grid-cols-2 gap-3">
					<div>
						<label class="field-label">Category</label>
						<select v-model="newsForm.category" class="field">
							<option v-for="category in newsCategories" :key="category" :value="category">{{ category }}</option>
						</select>
					</div>
					<div>
						<label class="field-label">Publish date</label>
						<input v-model="newsForm.publish_date" type="date" class="field" />
					</div>
				</div>
				<div>
					<label class="field-label">Summary</label>
					<input v-model="newsForm.summary" class="field" placeholder="One line for the news list" />
				</div>
				<div>
					<label class="field-label">Story</label>
					<textarea v-model="newsForm.content" rows="12" class="field" placeholder="Write the story. Blank line between paragraphs."></textarea>
				</div>
				<label class="flex items-center gap-2 text-sm text-navy/70">
					<input v-model="newsForm.published" type="checkbox" class="h-4 w-4" /> Published
				</label>
			</div>
			<p v-if="newsError" class="mt-3 text-sm text-coral">{{ newsError }}</p>

			<template #footer>
				<div class="flex gap-3">
					<button class="btn-primary" :disabled="newsSaving" @click="saveNews">
						{{ newsSaving ? "Saving…" : "Save story" }}
					</button>
					<button class="btn-ghost" @click="newsOpen = false">Cancel</button>
				</div>
			</template>
		</Sheet>

		<!-- Event sheet -->
		<Sheet
			:open="eventOpen"
			:title="eventForm.name ? 'Edit event' : 'New event'"
			subtitle="Published events appear on What's On."
			@close="eventOpen = false"
		>
			<div class="space-y-3">
				<div>
					<label class="field-label">Title</label>
					<input v-model="eventForm.title" class="field" />
				</div>
				<div class="grid grid-cols-2 gap-3">
					<div>
						<label class="field-label">Category</label>
						<select v-model="eventForm.category" class="field">
							<option v-for="category in eventCategories" :key="category" :value="category">{{ category }}</option>
						</select>
					</div>
					<div>
						<label class="field-label">Status</label>
						<select v-model="eventForm.status" class="field">
							<option>Scheduled</option>
							<option>Cancelled</option>
							<option>Postponed</option>
						</select>
					</div>
				</div>
				<div class="grid grid-cols-2 gap-3">
					<div>
						<label class="field-label">Starts</label>
						<input v-model="eventForm.start_date" type="date" class="field" />
					</div>
					<div>
						<label class="field-label">Ends</label>
						<input v-model="eventForm.end_date" type="date" class="field" />
					</div>
				</div>
				<div class="grid grid-cols-2 gap-3">
					<div>
						<label class="field-label">Start time</label>
						<input v-model="eventForm.start_time" type="time" class="field" />
					</div>
					<div>
						<label class="field-label">End time</label>
						<input v-model="eventForm.end_time" type="time" class="field" />
					</div>
				</div>
				<div>
					<label class="field-label">Location</label>
					<input v-model="eventForm.location" class="field" />
				</div>
				<div>
					<label class="field-label">Summary</label>
					<textarea v-model="eventForm.summary" rows="3" class="field"></textarea>
				</div>
				<div class="grid grid-cols-2 gap-3">
					<div>
						<label class="field-label">Price</label>
						<input v-model="eventForm.price" class="field" placeholder="Free" />
					</div>
					<label class="flex items-end gap-2 pb-2 text-sm text-navy/70">
						<input v-model="eventForm.requires_booking" type="checkbox" class="h-4 w-4" /> Booking needed
					</label>
				</div>
				<label class="flex items-center gap-2 text-sm text-navy/70">
					<input v-model="eventForm.published" type="checkbox" class="h-4 w-4" /> Published
				</label>
			</div>
			<p v-if="eventError" class="mt-3 text-sm text-coral">{{ eventError }}</p>

			<template #footer>
				<div class="flex gap-3">
					<button class="btn-primary" :disabled="eventSaving" @click="saveEvent">
						{{ eventSaving ? "Saving…" : "Save event" }}
					</button>
					<button class="btn-ghost" @click="eventOpen = false">Cancel</button>
				</div>
			</template>
		</Sheet>

		<!-- Enquiry sheet -->
		<Sheet
			:open="!!enquiry"
			:title="enquiry ? (enquiryGroup === 'membership' ? enquiry.row.young_person_name : enquiry.row.contact_name) : ''"
			:subtitle="enquiry ? (enquiryGroup === 'membership' ? 'Membership enquiry' : 'Venue hire enquiry') : ''"
			@close="enquiry = null"
		>
			<template v-if="enquiry">
				<fieldset :disabled="!canEnquiries" class="space-y-3">
					<template v-if="enquiryGroup === 'membership'">
						<div class="grid grid-cols-2 gap-3">
							<div>
								<label class="field-label">Young person</label>
								<input v-model="enquiryForm.young_person_name" class="field" />
							</div>
							<div>
								<label class="field-label">Date of birth</label>
								<input v-model="enquiryForm.date_of_birth" type="date" class="field" />
							</div>
						</div>
						<div class="grid grid-cols-2 gap-3">
							<div>
								<label class="field-label">Parent or carer</label>
								<input v-model="enquiryForm.guardian_name" class="field" />
							</div>
							<div>
								<label class="field-label">Relationship</label>
								<input v-model="enquiryForm.relationship" class="field" />
							</div>
						</div>
						<div class="grid grid-cols-2 gap-3">
							<div>
								<label class="field-label">Email</label>
								<input v-model="enquiryForm.email" type="email" class="field" />
							</div>
							<div>
								<label class="field-label">Phone</label>
								<input v-model="enquiryForm.phone" class="field" />
							</div>
						</div>
						<div>
							<label class="field-label">Interested in</label>
							<input v-model="enquiryForm.session_interest" class="field" />
						</div>
					</template>

					<template v-else>
						<div class="grid grid-cols-2 gap-3">
							<div>
								<label class="field-label">Contact</label>
								<input v-model="enquiryForm.contact_name" class="field" />
							</div>
							<div>
								<label class="field-label">Organisation</label>
								<input v-model="enquiryForm.organisation" class="field" />
							</div>
						</div>
						<div class="grid grid-cols-2 gap-3">
							<div>
								<label class="field-label">Email</label>
								<input v-model="enquiryForm.email" type="email" class="field" />
							</div>
							<div>
								<label class="field-label">Phone</label>
								<input v-model="enquiryForm.phone" class="field" />
							</div>
						</div>
						<div class="grid grid-cols-2 gap-3">
							<div>
								<label class="field-label">Preferred date</label>
								<input v-model="enquiryForm.preferred_date" type="date" class="field" />
							</div>
							<div>
								<label class="field-label">Quoted amount</label>
								<input v-model="enquiryForm.quoted_amount" type="number" step="0.01" class="field" />
							</div>
						</div>
					</template>

					<div>
						<label class="field-label">Message</label>
						<textarea :value="enquiry.row.message" rows="3" class="field" readonly></textarea>
					</div>

					<div class="grid grid-cols-2 gap-3">
						<div>
							<label class="field-label">Status</label>
							<select v-model="enquiryForm.status" class="field">
								<option v-for="status in enquiryStatuses" :key="status" :value="status">{{ status }}</option>
							</select>
						</div>
						<div class="flex items-end">
							<span class="text-xs text-navy/40">Received {{ prettyDate(enquiry.row.creation) }}</span>
						</div>
					</div>

					<div>
						<label class="field-label">Notes</label>
						<textarea v-model="enquiryForm.notes" rows="3" class="field"></textarea>
					</div>
				</fieldset>

				<p v-if="enquiryError" class="mt-3 text-sm text-coral">{{ enquiryError }}</p>
				<p v-if="enquiryNote" class="mt-3 text-sm text-teal">{{ enquiryNote }}</p>
			</template>

			<template #footer>
				<div class="flex flex-wrap items-center gap-3">
					<button v-if="canEnquiries" class="btn-primary" :disabled="enquirySaving" @click="saveEnquiry">
						{{ enquirySaving ? "Saving…" : "Save enquiry" }}
					</button>
					<button
						v-if="canEnquiries && enquiryGroup === 'membership' && enquiry?.row.status !== 'Enrolled'"
						class="btn-dark"
						:disabled="enquirySaving"
						@click="convert"
					>
						Enrol as a member
					</button>
					<span v-if="!canEnquiries" class="text-xs text-navy/40">Read only.</span>
					<button class="btn-ghost" @click="enquiry = null">Close</button>
				</div>
			</template>
		</Sheet>
	</div>
</template>

<script setup>
import { computed, onMounted, ref } from "vue";

import { request } from "../api";
import { access, can } from "../access";
import { htmlToText, prettyDate, textToHtml } from "../format";
import Sheet from "../components/Sheet.vue";

const tabs = computed(() => {
	const out = [];
	if (can("website")) out.push({ label: "News", value: "news" });
	if (can("website", "events") || can("website")) out.push({ label: "Events", value: "events" });
	if (access.website.enquiries_view) {
		out.push({ label: "Enquiries", value: "enquiries", badge: newEnquiries.value || null });
	}
	return out;
});

const canNews = computed(() => can("website", "news"));
const canEvents = computed(() => can("website", "events"));
const canEnquiries = computed(() => can("website", "enquiries"));

const activeTab = ref("news");
const news = ref([]);
const events = ref([]);
const enquiries = ref({ membership: [], venue: [] });
const summary = ref({});
const flash = ref("");

const newEnquiries = computed(
	() =>
		(enquiries.value.membership || []).filter((row) => row.status === "New").length +
		(enquiries.value.venue || []).filter((row) => row.status === "New").length
);

const newsCategories = ["News", "Events", "Fundraising", "DofE", "Venue Hire", "Other"];
const eventCategories = ["Club event", "Fundraiser", "Family event", "DofE", "Venue hire", "Community"];

const newsOpen = ref(false);
const newsForm = ref({});
const newsSaving = ref(false);
const newsError = ref("");

const eventOpen = ref(false);
const eventForm = ref({});
const eventSaving = ref(false);
const eventError = ref("");

const enquiryGroup = ref("membership");
const enquiryGroups = [
	{ label: "Membership", value: "membership" },
	{ label: "Venue hire", value: "venue" },
];
const enquiry = ref(null);
const enquiryForm = ref({});
const enquirySaving = ref(false);
const enquiryError = ref("");
const enquiryNote = ref("");

const enquiryStatuses = computed(() =>
	enquiryGroup.value === "membership"
		? ["New", "Contacted", "Waiting List", "Enrolled", "Closed"]
		: ["New", "Quoted", "Booked", "Declined"]
);

function enquiryStatusClass(status) {
	if (["Enrolled", "Booked"].includes(status)) return "bg-teal/10 text-teal";
	if (["Contacted", "Quoted", "Waiting List"].includes(status)) return "bg-sun/25 text-navy";
	if (["Closed", "Declined"].includes(status)) return "bg-navy/5 text-navy/50";
	return "bg-coral/10 text-coral";
}

async function load() {
	const [newsRows, eventRows, enquiryData, stats] = await Promise.all([
		request({ url: "/api/method/easington_youth_club.api.get_news" }).catch(() => []),
		request({ url: "/api/method/easington_youth_club.api.get_events" }).catch(() => []),
		access.website.enquiries_view
			? request({ url: "/api/method/easington_youth_club.api.get_enquiries" }).catch(() => ({
					membership: [],
					venue: [],
				}))
			: Promise.resolve({ membership: [], venue: [] }),
		request({ url: "/api/method/easington_youth_club.api.get_web_summary" }).catch(() => ({})),
	]);
	news.value = Array.isArray(newsRows) ? newsRows : [];
	events.value = Array.isArray(eventRows) ? eventRows : [];
	enquiries.value = enquiryData || { membership: [], venue: [] };
	summary.value = stats || {};
}

function newNews() {
	newsError.value = "";
	newsForm.value = {
		name: "",
		title: "",
		category: "News",
		publish_date: new Date().toISOString().slice(0, 10),
		summary: "",
		content: "",
		published: true,
	};
	newsOpen.value = true;
}

async function openNews(name) {
	newsError.value = "";
	const data = await request({
		url: "/api/method/easington_youth_club.api.get_news_post",
		params: { name },
	});
	newsForm.value = {
		name: data.name,
		title: data.title,
		category: data.category,
		publish_date: data.publish_date,
		summary: data.summary || "",
		content: htmlToText(data.content),
		published: data.published,
	};
	newsOpen.value = true;
}

async function saveNews() {
	newsError.value = "";
	newsSaving.value = true;
	try {
		const payload = { ...newsForm.value };
		payload.content = textToHtml(payload.content);
		payload.published = payload.published ? 1 : 0;
		await request({
			url: "/api/method/easington_youth_club.api.save_news_post",
			method: "POST",
			params: payload,
		});
		newsOpen.value = false;
		await load();
	} catch (e) {
		newsError.value = e?.message || "Could not save that story.";
	} finally {
		newsSaving.value = false;
	}
}

async function toggleNews(post) {
	await request({
		url: "/api/method/easington_youth_club.api.set_news_published",
		method: "POST",
		params: { name: post.name, published: post.published ? 0 : 1 },
	});
	await load();
}

function newEvent() {
	eventError.value = "";
	eventForm.value = {
		name: "",
		title: "",
		status: "Scheduled",
		category: "Club event",
		published: true,
		start_date: new Date().toISOString().slice(0, 10),
		end_date: "",
		start_time: "",
		end_time: "",
		location: "Easington Youth Club, Beck Lane",
		summary: "",
		requires_booking: false,
		price: "",
	};
	eventOpen.value = true;
}

async function openEvent(name) {
	eventError.value = "";
	const data = await request({
		url: "/api/method/easington_youth_club.api.get_event",
		params: { name },
	});
	eventForm.value = {
		...data,
		start_time: (data.start_time || "").slice(0, 5),
		end_time: (data.end_time || "").slice(0, 5),
	};
	eventOpen.value = true;
}

async function saveEvent() {
	eventError.value = "";
	eventSaving.value = true;
	try {
		const payload = { ...eventForm.value };
		payload.published = payload.published ? 1 : 0;
		payload.requires_booking = payload.requires_booking ? 1 : 0;
		await request({
			url: "/api/method/easington_youth_club.api.save_event",
			method: "POST",
			params: payload,
		});
		eventOpen.value = false;
		await load();
	} catch (e) {
		eventError.value = e?.message || "Could not save that event.";
	} finally {
		eventSaving.value = false;
	}
}

async function toggleEvent(event) {
	await request({
		url: "/api/method/easington_youth_club.api.set_event_published",
		method: "POST",
		params: { name: event.name, published: event.published ? 0 : 1 },
	});
	await load();
}

function openEnquiry(row) {
	enquiryError.value = "";
	enquiryNote.value = "";
	enquiry.value = { row };

	if (enquiryGroup.value === "membership") {
		enquiryForm.value = {
			young_person_name: row.young_person_name,
			date_of_birth: row.date_of_birth || "",
			guardian_name: row.guardian_name,
			relationship: row.relationship || "",
			email: row.email || "",
			phone: row.phone || "",
			session_interest: row.session_interest || "",
			status: row.status,
			notes: row.notes || "",
		};
	} else {
		enquiryForm.value = {
			contact_name: row.contact_name,
			organisation: row.organisation || "",
			email: row.email || "",
			phone: row.phone || "",
			preferred_date: row.preferred_date || "",
			quoted_amount: row.quoted_amount || "",
			status: row.status,
			notes: row.notes || "",
		};
	}
}

async function saveEnquiry() {
	enquiryError.value = "";
	enquiryNote.value = "";
	enquirySaving.value = true;
	try {
		await request({
			url: "/api/method/easington_youth_club.api.update_enquiry",
			method: "POST",
			params: {
				kind: enquiryGroup.value,
				name: enquiry.value.row.name,
				...enquiryForm.value,
			},
		});
		await load();
		enquiryNote.value = "Saved.";
	} catch (e) {
		enquiryError.value = e?.message || "Could not save that enquiry.";
	} finally {
		enquirySaving.value = false;
	}
}

async function convert() {
	if (!window.confirm(`Enrol ${enquiry.value.row.young_person_name} as a member?`)) return;
	enquiryError.value = "";
	enquiryNote.value = "";
	enquirySaving.value = true;
	try {
		const result = await request({
			url: "/api/method/easington_youth_club.api.convert_enquiry",
			method: "POST",
			params: { name: enquiry.value.row.name },
		});
		enquiryNote.value = `${result.full_name} is now a member.`;
		flash.value = `${result.full_name} enrolled from the website enquiry.`;
		await load();
		enquiryForm.value.status = "Enrolled";
	} catch (e) {
		enquiryError.value = e?.message || "Could not enrol that enquiry.";
	} finally {
		enquirySaving.value = false;
	}
}

onMounted(load);
</script>
