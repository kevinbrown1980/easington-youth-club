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
				</button>
			</div>
		</div>

		<!-- Board -->
		<template v-if="activeTab === 'board'">
			<div class="grid gap-4 sm:grid-cols-3">
				<div class="card p-5">
					<p class="text-[11px] font-semibold uppercase tracking-wide text-navy/45">Next meeting</p>
					<template v-if="nextMeeting">
						<p class="mt-2 text-lg font-bold text-navy">{{ nextMeeting.title }}</p>
						<p class="text-sm text-navy/50">
							{{ prettyDate(nextMeeting.meeting_date, "long") }}
							<template v-if="nextMeeting.location"> · {{ nextMeeting.location }}</template>
						</p>
					</template>
					<p v-else class="mt-2 text-sm text-navy/45">Nothing scheduled.</p>
				</div>
				<div class="card p-5">
					<p class="text-[11px] font-semibold uppercase tracking-wide text-navy/45">Trustees</p>
					<p class="mt-2 text-3xl font-bold text-navy">{{ trustees.length }}</p>
					<p class="text-xs text-navy/40">in office</p>
				</div>
				<div class="card p-5">
					<p class="text-[11px] font-semibold uppercase tracking-wide text-navy/45">Open actions</p>
					<p class="mt-2 text-3xl font-bold" :class="openActions ? 'text-sun' : 'text-navy'">{{ openActions }}</p>
					<p class="text-xs text-navy/40">from board meetings</p>
				</div>
			</div>

			<div class="flex items-center justify-between">
				<h2 class="section-title">Meetings</h2>
				<button v-if="canMeetings" class="btn-primary !px-4 !py-2 text-xs" @click="newMeeting">+ Schedule meeting</button>
			</div>

			<div class="card overflow-hidden">
				<ul class="divide-y divide-navy/5">
					<li v-for="meeting in meetings" :key="meeting.name">
						<button class="flex w-full items-center gap-3 px-5 py-4 text-left transition hover:bg-teal/5" @click="openMeeting(meeting.name)">
							<span class="min-w-0 flex-1">
								<span class="block truncate font-semibold text-navy">{{ meeting.title }}</span>
								<span class="block text-xs text-navy/45">
									{{ prettyDate(meeting.meeting_date) }} · {{ meeting.body }}
									<template v-if="meeting.location"> · {{ meeting.location }}</template>
								</span>
							</span>
							<span v-if="meeting.open_actions" class="chip bg-sun/25 text-navy">{{ meeting.open_actions }} open</span>
							<span v-else class="chip bg-navy/5 text-navy/60">No open actions</span>
						</button>
					</li>
					<li v-if="!meetings.length" class="px-5 py-8 text-center text-sm text-navy/40">No meetings recorded yet.</li>
				</ul>
			</div>

			<section>
				<h2 class="section-title mb-3">The board</h2>
				<div class="card overflow-hidden">
					<ul class="divide-y divide-navy/5">
						<li v-for="t in trustees" :key="t.name" class="flex items-center gap-3 px-5 py-4">
							<span class="min-w-0 flex-1">
								<span class="block truncate font-semibold text-navy">{{ t.full_name }}</span>
								<span class="block text-xs text-navy/45">
									{{ t.trustee_role }}<template v-if="t.term_ends"> · term ends {{ prettyDate(t.term_ends) }}</template>
								</span>
							</span>
							<span v-if="t.is_safeguarding_lead" class="chip bg-teal/10 text-teal">Safeguarding</span>
							<span class="chip" :class="t.status === 'Active' ? 'bg-navy/5 text-navy/60' : 'bg-sun/25 text-navy'">{{ t.status }}</span>
						</li>
						<li v-if="!trustees.length" class="px-5 py-8 text-center text-sm text-navy/40">No trustees recorded yet.</li>
					</ul>
				</div>
			</section>
		</template>

		<!-- Policies -->
		<template v-else>
			<div class="grid gap-4 sm:grid-cols-4">
				<div class="card p-5">
					<p class="text-[11px] font-semibold uppercase tracking-wide text-navy/45">Draft</p>
					<p class="mt-2 text-3xl font-bold text-navy">{{ summary.policies_draft ?? "—" }}</p>
				</div>
				<div class="card p-5">
					<p class="text-[11px] font-semibold uppercase tracking-wide text-navy/45">Awaiting approval</p>
					<p class="mt-2 text-3xl font-bold text-sun">{{ summary.policies_submitted ?? "—" }}</p>
				</div>
				<div class="card p-5">
					<p class="text-[11px] font-semibold uppercase tracking-wide text-navy/45">Approved</p>
					<p class="mt-2 text-3xl font-bold text-teal">{{ summary.policies_approved ?? "—" }}</p>
				</div>
				<div class="card p-5">
					<p class="text-[11px] font-semibold uppercase tracking-wide text-navy/45">Review overdue</p>
					<p class="mt-2 text-3xl font-bold" :class="summary.reviews_overdue ? 'text-coral' : 'text-navy'">
						{{ summary.reviews_overdue ?? "—" }}
					</p>
				</div>
			</div>

			<div class="flex items-center justify-between">
				<h2 class="section-title">Policy library</h2>
				<div class="flex flex-wrap gap-2">
					<button class="btn-ghost !px-4 !py-2 text-xs" @click="downloadBoardPack">Board pack</button>
					<button v-if="canManage" class="btn-primary !px-4 !py-2 text-xs" @click="newPolicy">+ New policy</button>
				</div>
			</div>

			<div class="card overflow-hidden">
				<ul class="divide-y divide-navy/5">
					<li v-for="policy in policies" :key="policy.name">
						<button class="flex w-full items-center gap-3 px-5 py-4 text-left transition hover:bg-teal/5" @click="openPolicy(policy.name)">
							<span class="min-w-0 flex-1">
								<span class="block truncate font-semibold text-navy">{{ policy.title }}</span>
								<span class="block text-xs text-navy/45">
									Version {{ policy.version }}
									<template v-if="policy.approved_on"> · approved {{ prettyDate(policy.approved_on) }}</template>
									<template v-if="policy.next_review_on"> · review {{ prettyDate(policy.next_review_on) }}</template>
								</span>
							</span>
							<span v-if="policy.review_overdue" class="chip bg-coral/10 text-coral">Review overdue</span>
							<span class="chip" :class="policyStatusClass(policy.status)">{{ policy.status }}</span>
						</button>
					</li>
					<li v-if="!policies.length" class="px-5 py-8 text-center text-sm text-navy/40">No policies yet.</li>
				</ul>
			</div>

			<p class="text-xs text-navy/40">
				A policy cannot be approved by the person who wrote it. Submit it, then ask another trustee to approve it.
			</p>
		</template>

		<!-- Policy sheet -->
		<Sheet
			:open="policyOpen"
			:title="policyFormMode ? (policyForm.name ? 'Edit policy' : 'New policy') : policy?.title || 'Policy'"
			:subtitle="policyFormMode ? 'Saved as a draft for trustee approval.' : policy?.summary || ''"
			@close="closePolicy"
		>
			<template v-if="policyFormMode">
				<div class="space-y-3">
					<div>
						<label class="field-label">Title</label>
						<input v-model="policyForm.title" class="field" />
					</div>
					<div>
						<label class="field-label">Summary</label>
						<input v-model="policyForm.summary" class="field" placeholder="One line for the website" />
					</div>
					<div>
						<label class="field-label">Owner</label>
						<select v-model="policyForm.policy_owner" class="field">
							<option value="">Not set</option>
							<option v-for="trustee in trustees" :key="trustee.name" :value="trustee.name">
								{{ trustee.full_name }} — {{ trustee.trustee_role }}
							</option>
						</select>
					</div>
					<div>
						<label class="field-label">Policy text</label>
						<textarea v-model="policyForm.body" rows="14" class="field" placeholder="Write the policy. Leave a blank line between paragraphs."></textarea>
					</div>
					<label class="flex items-center gap-2 text-sm text-navy/70">
						<input v-model="policyForm.is_public" type="checkbox" class="h-4 w-4" /> Show on the club website once approved
					</label>
				</div>
				<p v-if="policyError" class="mt-3 text-sm text-coral">{{ policyError }}</p>
			</template>

			<template v-else-if="policy">
				<div class="flex flex-wrap items-center gap-2">
					<span class="chip" :class="policyStatusClass(policy.status)">{{ policy.status }}</span>
					<span class="chip bg-navy/5 text-navy/60">Version {{ policy.version }}</span>
					<span v-if="policy.approved_on" class="chip bg-teal/10 text-teal">Approved {{ prettyDate(policy.approved_on) }}</span>
					<span v-if="policy.next_review_on" class="chip bg-navy/5 text-navy/60">Review {{ prettyDate(policy.next_review_on) }}</span>
				</div>

				<div v-if="policy.body" class="prose prose-sm mt-4 max-w-none text-navy/80" v-html="policy.body"></div>
				<p v-else class="mt-4 text-sm text-navy/40">No policy text yet.</p>

				<div v-if="policy.actions.length" class="mt-5 space-y-2">
					<p class="section-title">Next step</p>
					<div class="flex flex-wrap gap-2">
						<button
							v-for="action in policy.actions"
							:key="action.action"
							class="text-xs"
							:class="actionClass(action.action)"
							:disabled="actionSaving"
							@click="doAction(action.action)"
						>
							{{ action.action }}
						</button>
					</div>
				</div>
				<p v-else class="mt-5 text-sm text-navy/40">No workflow action is available to you at this stage.</p>

				<button v-if="policy.can_edit" class="btn-ghost mt-4 !px-4 !py-2 text-xs" @click="editPolicy">
					Edit this draft
				</button>

				<p v-if="policyNote" class="mt-3 text-sm text-teal">{{ policyNote }}</p>
				<p v-if="policyError" class="mt-3 text-sm text-coral">{{ policyError }}</p>
			</template>

			<template #footer>
				<div v-if="policyFormMode" class="flex gap-3">
					<button class="btn-primary" :disabled="policySaving" @click="savePolicy">
						{{ policySaving ? "Saving…" : "Save draft" }}
					</button>
					<button class="btn-ghost" @click="closePolicy">Cancel</button>
				</div>
				<a v-else-if="policy && access.desk" :href="`/app/policy/${policy.name}`" class="text-xs font-semibold text-navy/40 underline">
					Open in Desk →
				</a>
			</template>
		</Sheet>

		<!-- Meeting sheet -->
		<Sheet
			:open="meetingOpen"
			:title="meetingForm.name ? meetingForm.title || 'Meeting' : 'Schedule a meeting'"
			:subtitle="meetingForm.name ? prettyDate(meetingForm.meeting_date, 'long') : 'Add it to the club record.'"
			@close="closeMeeting"
		>
			<template v-if="meetingForm.name">
				<div class="space-y-3">
					<div>
						<label class="field-label">Title</label>
						<input v-model="meetingForm.title" class="field" />
					</div>
					<div class="grid grid-cols-2 gap-3">
						<div>
							<label class="field-label">Date</label>
							<input v-model="meetingForm.meeting_date" type="date" class="field" />
						</div>
						<div>
							<label class="field-label">Body</label>
							<select v-model="meetingForm.body" class="field">
								<option>Trustees</option>
								<option>Management Committee</option>
								<option>Annual General Meeting</option>
							</select>
						</div>
					</div>
					<div>
						<label class="field-label">Location</label>
						<input v-model="meetingForm.location" class="field" />
					</div>
					<div class="grid grid-cols-2 gap-3">
						<div>
							<label class="field-label">Present</label>
							<textarea v-model="meetingForm.attendees" rows="2" class="field"></textarea>
						</div>
						<div>
							<label class="field-label">Apologies</label>
							<textarea v-model="meetingForm.apologies" rows="2" class="field"></textarea>
						</div>
					</div>
					<div>
						<label class="field-label">Minutes</label>
						<textarea v-model="meetingForm.minutes" rows="8" class="field" placeholder="What was discussed and agreed. Blank line between paragraphs."></textarea>
					</div>
					<div class="flex items-center gap-3">
						<button class="btn-primary !px-4 !py-2 text-xs" :disabled="meetingSaving" @click="saveMeeting">
							{{ meetingSaving ? "Saving…" : "Save meeting" }}
						</button>
						<span v-if="meetingNote" class="text-xs text-teal">{{ meetingNote }}</span>
					</div>
					<p v-if="meetingError" class="text-sm text-coral">{{ meetingError }}</p>
				</div>

				<section class="mt-6">
					<h3 class="section-title">Actions</h3>
					<div class="mt-2 space-y-2">
						<div v-for="decision in meetingData.decisions" :key="decision.idx" class="rounded-2xl border border-navy/10 bg-white p-4">
							<p class="text-sm font-medium text-navy">{{ decision.decision }}</p>
							<p class="mt-0.5 text-xs text-navy/45">
								{{ userName(decision.owner) || "No owner" }}
								<template v-if="decision.due_on"> · due {{ prettyDate(decision.due_on) }}</template>
							</p>
							<select
								v-model="decision.status"
								class="mt-2 rounded-full border border-navy/10 bg-white px-3 py-1 text-xs font-semibold text-navy outline-none"
								@change="setDecision(decision.idx, decision.status)"
							>
								<option>Open</option>
								<option>Done</option>
								<option>Carried Forward</option>
							</select>
						</div>
						<p v-if="!meetingData.decisions.length" class="text-sm text-navy/40">No actions recorded.</p>
					</div>

					<div class="mt-3 space-y-3 rounded-2xl border border-teal/30 bg-white p-4">
						<p class="text-sm font-semibold text-navy">Add an action</p>
						<input v-model="decisionForm.decision" class="field" placeholder="What needs doing?" />
						<div class="grid grid-cols-2 gap-3">
							<div>
								<label class="field-label">Owner</label>
								<select v-model="decisionForm.owner" class="field">
									<option value="">Not set</option>
									<option v-for="user in users" :key="user.name" :value="user.name">{{ user.full_name || user.name }}</option>
								</select>
							</div>
							<div>
								<label class="field-label">Due</label>
								<input v-model="decisionForm.due_on" type="date" class="field" />
							</div>
						</div>
						<p v-if="decisionError" class="text-sm text-coral">{{ decisionError }}</p>
						<button class="btn-primary !px-4 !py-2 text-xs" :disabled="decisionSaving" @click="addDecision">
							{{ decisionSaving ? "Saving…" : "Add action" }}
						</button>
					</div>
				</section>
			</template>

			<template v-else>
				<div class="space-y-3">
					<div>
						<label class="field-label">Title</label>
						<input v-model="meetingForm.title" class="field" />
					</div>
					<div class="grid grid-cols-2 gap-3">
						<div>
							<label class="field-label">Date</label>
							<input v-model="meetingForm.meeting_date" type="date" class="field" />
						</div>
						<div>
							<label class="field-label">Body</label>
							<select v-model="meetingForm.body" class="field">
								<option>Trustees</option>
								<option>Management Committee</option>
								<option>Annual General Meeting</option>
							</select>
						</div>
					</div>
					<div>
						<label class="field-label">Location</label>
						<input v-model="meetingForm.location" class="field" />
					</div>
				</div>
				<p v-if="meetingError" class="mt-3 text-sm text-coral">{{ meetingError }}</p>
			</template>

			<template #footer>
				<div class="flex gap-3">
					<button class="btn-primary" :disabled="meetingSaving" @click="saveMeeting">
						{{ meetingSaving ? "Saving…" : meetingForm.name ? "Save meeting" : "Schedule meeting" }}
					</button>
					<button class="btn-ghost" @click="closeMeeting">Cancel</button>
					<a
						v-if="meetingForm.name && access.desk"
						:href="`/app/board-meeting/${meetingForm.name}`"
						class="ml-auto self-center text-xs font-semibold text-navy/40 underline"
					>
						Open in Desk →
					</a>
				</div>
			</template>
		</Sheet>
	</div>
</template>

<script setup>
import { computed, onMounted, ref, watch } from "vue";

import { request } from "../api";
import { access, can } from "../access";
import { downloadCsv, htmlToText, prettyDate, textToHtml } from "../format";
import Sheet from "../components/Sheet.vue";

const tabs = computed(() => {
	const out = [];
	if (access.governance.meetings_view) out.push({ label: "Board", value: "board" });
	if (can("governance")) out.push({ label: "Policies", value: "policies" });
	return out;
});

const activeTab = ref("board");
watch(
	() => access.loaded,
	() => {
		if (access.loaded && !tabs.value.some((tab) => tab.value === activeTab.value)) {
			activeTab.value = tabs.value[0]?.value || "policies";
		}
	},
	{ immediate: true }
);
const summary = ref({});
const policies = ref([]);
const trustees = ref([]);
const meetings = ref([]);
const nextMeeting = ref(null);
const users = ref([]);

const openActions = computed(() =>
	meetings.value.reduce((sum, meeting) => sum + Number(meeting.open_actions || 0), 0)
);

const canManage = computed(() => can("governance", "manage"));
const canMeetings = computed(() => can("governance", "meetings"));

const policyOpen = ref(false);
const policy = ref(null);
const policyFormMode = ref(false);
const policyForm = ref({});
const policySaving = ref(false);
const policyError = ref("");
const policyNote = ref("");
const actionSaving = ref(false);

const meetingOpen = ref(false);
const meetingForm = ref({});
const meetingData = ref({ decisions: [] });
const meetingSaving = ref(false);
const meetingError = ref("");
const meetingNote = ref("");

const decisionForm = ref({ decision: "", owner: "", due_on: "" });
const decisionSaving = ref(false);
const decisionError = ref("");

function policyStatusClass(status) {
	if (status === "Published") return "bg-teal text-white";
	if (status === "Approved") return "bg-teal/10 text-teal";
	if (status === "Submitted for Approval") return "bg-sun/25 text-navy";
	if (status === "Rejected") return "bg-coral/10 text-coral";
	return "bg-navy/5 text-navy/60";
}

function actionClass(action) {
	if (action === "Approve" || action === "Publish") return "btn-primary";
	if (action === "Reject") return "btn-danger";
	return "btn-dark";
}

function userName(email) {
	if (!email) return "";
	return users.value.find((user) => user.name === email)?.full_name || email;
}

function trusteeName(name) {
	if (!name) return "";
	return trustees.value.find((trustee) => trustee.name === name)?.full_name || name;
}

function downloadBoardPack() {
	const rows = [["Policy", "Status", "Version", "Owner", "Approved", "Next review", "Summary"]];
	for (const policy of policies.value) {
		rows.push([
			policy.title,
			policy.status,
			policy.version,
			trusteeName(policy.policy_owner),
			policy.approved_on || "",
			policy.next_review_on || "",
			policy.summary || "",
		]);
	}
	downloadCsv(`eyc-board-pack-${new Date().toISOString().slice(0, 10)}.csv`, rows);
}

async function load() {
	const canSeeBoard = access.governance.meetings_view;
	const [stats, policyRows, trusteeRows, meetingRows, next, options] = await Promise.all([
		can("governance")
			? request({ url: "/api/method/easington_youth_club.api.get_governance_summary" }).catch(() => null)
			: Promise.resolve(null),
		can("governance")
			? request({ url: "/api/method/easington_youth_club.api.get_policies" }).catch(() => [])
			: Promise.resolve([]),
		canSeeBoard
			? request({ url: "/api/method/easington_youth_club.api.get_trustees" }).catch(() => [])
			: Promise.resolve([]),
		canSeeBoard
			? request({ url: "/api/method/easington_youth_club.api.get_board_meetings" }).catch(() => [])
			: Promise.resolve([]),
		canSeeBoard
			? request({ url: "/api/method/easington_youth_club.api.get_next_meeting" }).catch(() => null)
			: Promise.resolve(null),
		canSeeBoard
			? request({ url: "/api/method/easington_youth_club.api.get_governance_options" }).catch(() => ({ users: [] }))
			: Promise.resolve({ users: [] }),
	]);

	summary.value = stats || {};
	policies.value = Array.isArray(policyRows) ? policyRows : [];
	trustees.value = Array.isArray(trusteeRows) ? trusteeRows : [];
	meetings.value = Array.isArray(meetingRows) ? meetingRows : [];
	nextMeeting.value = next && next.name ? next : null;
	users.value = options?.users || [];
}

async function openPolicy(name) {
	policyError.value = "";
	policyNote.value = "";
	policyFormMode.value = false;
	policy.value = await request({
		url: "/api/method/easington_youth_club.api.get_policy",
		params: { name },
	});
	policyOpen.value = true;
}

function newPolicy() {
	policyError.value = "";
	policyNote.value = "";
	policy.value = null;
	policyFormMode.value = true;
	policyForm.value = {
		name: "",
		title: "",
		summary: "",
		body: "",
		policy_owner: trustees.value[0]?.name || "",
		is_public: true,
	};
	policyOpen.value = true;
}

function editPolicy() {
	policyFormMode.value = true;
	policyForm.value = {
		name: policy.value.name,
		title: policy.value.title,
		summary: policy.value.summary || "",
		body: htmlToText(policy.value.body),
		policy_owner: policy.value.policy_owner || "",
		is_public: policy.value.is_public,
	};
}

function closePolicy() {
	policyOpen.value = false;
	policy.value = null;
	policyFormMode.value = false;
}

async function savePolicy() {
	policyError.value = "";
	policySaving.value = true;
	try {
		const payload = { ...policyForm.value };
		payload.body = textToHtml(payload.body);
		payload.is_public = payload.is_public ? 1 : 0;
		const result = await request({
			url: "/api/method/easington_youth_club.api.save_policy",
			method: "POST",
			params: payload,
		});
		await load();
		await openPolicy(result.name);
		policyNote.value = "Draft saved.";
	} catch (e) {
		policyError.value = e?.message || "Could not save that policy.";
	} finally {
		policySaving.value = false;
	}
}

async function doAction(action) {
	policyError.value = "";
	policyNote.value = "";
	actionSaving.value = true;
	try {
		const result = await request({
			url: "/api/method/easington_youth_club.api.policy_action",
			method: "POST",
			params: { name: policy.value.name, action },
		});
		await load();
		await openPolicy(result.name);
		policyNote.value = `${result.status}.`;
	} catch (e) {
		policyError.value = e?.message || "That action could not be completed.";
	} finally {
		actionSaving.value = false;
	}
}

function newMeeting() {
	meetingError.value = "";
	meetingNote.value = "";
	meetingForm.value = {
		name: "",
		title: "Trustees' meeting",
		meeting_date: new Date().toISOString().slice(0, 10),
		body: "Trustees",
		location: "Easington Youth Club",
	};
	meetingData.value = { decisions: [] };
	meetingOpen.value = true;
}

async function openMeeting(name) {
	meetingError.value = "";
	meetingNote.value = "";
	const data = await request({
		url: "/api/method/easington_youth_club.api.get_meeting",
		params: { name },
	});
	meetingData.value = data;
	meetingForm.value = {
		name: data.name,
		title: data.title,
		meeting_date: data.meeting_date,
		body: data.body,
		location: data.location || "",
		attendees: data.attendees || "",
		apologies: data.apologies || "",
		minutes: htmlToText(data.minutes),
	};
	decisionForm.value = { decision: "", owner: "", due_on: "" };
	meetingOpen.value = true;
}

function closeMeeting() {
	meetingOpen.value = false;
	meetingForm.value = {};
}

async function saveMeeting() {
	meetingError.value = "";
	meetingNote.value = "";
	meetingSaving.value = true;
	try {
		const payload = { ...meetingForm.value };
		payload.minutes = textToHtml(payload.minutes);
		const result = await request({
			url: "/api/method/easington_youth_club.api.save_meeting",
			method: "POST",
			params: payload,
		});
		await load();
		await openMeeting(result.name);
		meetingNote.value = "Saved.";
	} catch (e) {
		meetingError.value = e?.message || "Could not save that meeting.";
	} finally {
		meetingSaving.value = false;
	}
}

async function addDecision() {
	decisionError.value = "";
	if (!decisionForm.value.decision) {
		decisionError.value = "Write the action first.";
		return;
	}
	decisionSaving.value = true;
	try {
		await request({
			url: "/api/method/easington_youth_club.api.add_decision",
			method: "POST",
			params: {
				meeting: meetingForm.value.name,
				decision: decisionForm.value.decision,
				owner: decisionForm.value.owner,
				due_on: decisionForm.value.due_on,
			},
		});
		decisionForm.value = { decision: "", owner: "", due_on: "" };
		await openMeeting(meetingForm.value.name);
	} catch (e) {
		decisionError.value = e?.message || "Could not add that action.";
	} finally {
		decisionSaving.value = false;
	}
}

async function setDecision(idx, status) {
	try {
		await request({
			url: "/api/method/easington_youth_club.api.set_decision_status",
			method: "POST",
			params: { meeting: meetingForm.value.name, idx, status },
		});
		await load();
	} catch (e) {
		decisionError.value = e?.message || "Could not update that action.";
	}
}

onMounted(load);
</script>
