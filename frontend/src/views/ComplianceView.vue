<template>
	<div class="space-y-5">
		<!-- Alerts / stats -->
		<div class="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
			<div class="card p-5">
				<p class="text-[11px] font-semibold uppercase tracking-wide text-navy/45">Child-facing volunteers</p>
				<p class="mt-2 text-3xl font-bold text-navy">{{ summary.volunteers_active ?? "—" }}</p>
				<p class="text-xs text-navy/40">active</p>
			</div>
			<div class="card p-5">
				<p class="text-[11px] font-semibold uppercase tracking-wide text-navy/45">DBS expired</p>
				<p class="mt-2 text-3xl font-bold" :class="summary.dbs_expired ? 'text-coral' : 'text-navy'">
					{{ summary.dbs_expired ?? "—" }}
				</p>
				<p class="text-xs text-navy/40">renew now</p>
			</div>
			<div class="card p-5">
				<p class="text-[11px] font-semibold uppercase tracking-wide text-navy/45">DBS due or missing</p>
				<p class="mt-2 text-3xl font-bold" :class="summary.dbs_due || summary.dbs_missing ? 'text-sun' : 'text-navy'">
					{{ (summary.dbs_due || 0) + (summary.dbs_missing || 0) }}
				</p>
				<p class="text-xs text-navy/40">within 60 days, or no check</p>
			</div>
			<div class="card p-5">
				<p class="text-[11px] font-semibold uppercase tracking-wide text-navy/45">Training due</p>
				<p class="mt-2 text-3xl font-bold" :class="summary.training_due ? 'text-sun' : 'text-navy'">
					{{ summary.training_due ?? "—" }}
				</p>
				<p class="text-xs text-navy/40">safeguarding, first aid and the rest</p>
			</div>
		</div>

		<p class="text-sm text-navy/50">
			Who's checked, who's trained, and when it next falls due. Tap a volunteer to add a check or a course.
		</p>

		<div class="card overflow-hidden">
			<ul class="divide-y divide-navy/5">
				<li v-for="v in volunteers" :key="v.name">
					<button class="flex w-full flex-wrap items-center gap-3 px-5 py-4 text-left transition hover:bg-teal/5" @click="open(v.name)">
						<img
							v-if="v.photo"
							:src="v.photo"
							alt=""
							class="h-10 w-10 shrink-0 rounded-full object-cover"
						/>
						<span
							v-else
							class="grid h-10 w-10 shrink-0 place-items-center rounded-full bg-navy/5 text-xs font-bold text-navy"
						>
							{{ initials(v.full_name) }}
						</span>
						<span class="min-w-0 flex-1">
							<span class="block truncate font-semibold text-navy">{{ v.full_name }}</span>
							<span class="block text-xs text-navy/45">{{ v.primary_role }} · {{ v.status }}</span>
						</span>
						<span v-if="v.is_child_facing" class="chip" :class="stateClass(v.dbs_state)">
							{{ dbsShort(v) }}
						</span>
						<span v-if="trainingDue(v)" class="chip bg-sun/25 text-navy">{{ trainingDue(v) }} training due</span>
					</button>
				</li>
				<li v-if="!volunteers.length" class="px-5 py-10 text-center text-sm text-navy/40">No volunteers yet.</li>
			</ul>
		</div>

		<!-- Detail -->
		<Sheet
			:open="!!selected"
			:title="selected?.full_name || 'Volunteer'"
			:subtitle="selected ? `${selected.primary_role} · ${selected.status}` : ''"
			@close="selected = null"
		>
			<template v-if="selected">
				<div class="mb-4 flex items-center gap-4">
					<img
						v-if="selected.photo"
						:src="selected.photo"
						alt=""
						class="h-20 w-20 shrink-0 rounded-full object-cover"
					/>
					<span
						v-else
						class="grid h-20 w-20 shrink-0 place-items-center rounded-full bg-navy/5 text-xl font-bold text-navy"
					>
						{{ initials(selected.full_name) }}
					</span>
					<div v-if="canManage">
						<input ref="photoInput" type="file" accept="image/*" class="hidden" @change="uploadPhoto" />
						<button class="btn-ghost !px-4 !py-2 text-xs" :disabled="photoUploading" @click="pickPhoto">
							{{ photoUploading ? "Uploading…" : selected.photo ? "Change photo" : "Add photo" }}
						</button>
						<p class="mt-1 text-[11px] text-navy/40">Internal identification only — never shown on the website.</p>
						<p v-if="photoError" class="text-xs text-coral">{{ photoError }}</p>
					</div>
				</div>

				<!-- Volunteer details -->
				<section class="space-y-3">
					<fieldset :disabled="!canManage" class="space-y-3">
					<div class="grid grid-cols-2 gap-3">
						<div>
							<label class="field-label">Status</label>
							<select v-model="volunteerForm.status" class="field">
								<option v-for="status in statuses" :key="status" :value="status">{{ status }}</option>
							</select>
						</div>
						<div>
							<label class="field-label">Role</label>
							<select v-model="volunteerForm.primary_role" class="field">
								<option v-for="role in roles" :key="role" :value="role">{{ role }}</option>
							</select>
						</div>
					</div>
					<div class="grid grid-cols-2 gap-3">
						<div>
							<label class="field-label">Mobile</label>
							<input v-model="volunteerForm.mobile" class="field" />
						</div>
						<div>
							<label class="field-label">Email</label>
							<input v-model="volunteerForm.email" type="email" class="field" />
						</div>
					</div>
					<label class="flex items-center gap-2 text-sm text-navy/70">
						<input v-model="volunteerForm.is_child_facing" type="checkbox" class="h-4 w-4" /> Works directly with young people
					</label>
					</fieldset>
					<div class="flex items-center gap-3">
						<button v-if="canManage" class="btn-primary !px-4 !py-2 text-xs" :disabled="volunteerSaving" @click="saveVolunteer">
							{{ volunteerSaving ? "Saving…" : "Save details" }}
						</button>
						<span v-if="volunteerNote" class="text-xs text-teal">{{ volunteerNote }}</span>
					</div>
				</section>

				<!-- DBS -->
				<section class="mt-6">
					<div class="flex items-center justify-between">
						<h3 class="section-title">DBS checks</h3>
						<button v-if="canManage" class="text-xs font-semibold text-teal underline" @click="showDbsForm = !showDbsForm">
							{{ showDbsForm ? "Cancel" : "+ Add check" }}
						</button>
					</div>

					<div class="mt-2 space-y-2">
						<div v-for="(check, index) in selected.dbs_checks" :key="index" class="rounded-2xl border border-navy/10 bg-white p-4">
							<p class="font-medium text-navy">{{ check.outcome }} · {{ check.certificate_number || "no certificate number" }}</p>
							<p class="text-xs text-navy/45">
								Issued {{ prettyDate(check.issue_date) || "—" }}
								<template v-if="check.expiry_date"> · expires {{ prettyDate(check.expiry_date) }}</template>
								<template v-if="check.update_service"> · update service</template>
							</p>
						</div>
						<p v-if="!selected.dbs_checks.length && !showDbsForm" class="text-sm text-navy/40">No DBS checks recorded.</p>
					</div>

					<form v-if="showDbsForm" class="mt-3 space-y-3 rounded-2xl border border-teal/30 bg-white p-4" @submit.prevent="addDbs">
						<div class="grid grid-cols-2 gap-3">
							<div>
								<label class="field-label">Certificate number</label>
								<input v-model="dbsForm.certificate_number" class="field" />
							</div>
							<div>
								<label class="field-label">Outcome</label>
								<select v-model="dbsForm.outcome" class="field">
									<option>Clear</option>
									<option>Pending</option>
									<option>Not clear</option>
								</select>
							</div>
						</div>
						<div class="grid grid-cols-2 gap-3">
							<div>
								<label class="field-label">Issued</label>
								<input v-model="dbsForm.issue_date" type="date" class="field" />
							</div>
							<div>
								<label class="field-label">Expires</label>
								<input v-model="dbsForm.expiry_date" type="date" class="field" />
							</div>
						</div>
						<label class="flex items-center gap-2 text-sm text-navy/70">
							<input v-model="dbsForm.update_service" type="checkbox" class="h-4 w-4" /> On the update service
						</label>
						<p v-if="dbsError" class="text-sm text-coral">{{ dbsError }}</p>
						<button class="btn-primary !px-4 !py-2 text-xs" :disabled="dbsSaving">
							{{ dbsSaving ? "Saving…" : "Add DBS check" }}
						</button>
					</form>
				</section>

				<!-- Training -->
				<section class="mt-6">
					<div class="flex items-center justify-between">
						<h3 class="section-title">Training</h3>
						<button v-if="canManage" class="text-xs font-semibold text-teal underline" @click="showTrainingForm = !showTrainingForm">
							{{ showTrainingForm ? "Cancel" : "+ Add course" }}
						</button>
					</div>

					<div class="mt-2 space-y-2">
						<div v-for="(course, index) in selected.training" :key="index" class="flex items-center gap-3 rounded-2xl border border-navy/10 bg-white p-4">
							<div class="min-w-0 flex-1">
								<p class="font-medium text-navy">{{ course.course }}</p>
								<p class="text-xs text-navy/45">
									Completed {{ prettyDate(course.completed_on) || "—" }}
									<template v-if="course.expires_on"> · expires {{ prettyDate(course.expires_on) }}</template>
								</p>
							</div>
							<span class="chip" :class="stateClass(course.state)">{{ stateLabel(course.state) }}</span>
						</div>
						<p v-if="!selected.training.length && !showTrainingForm" class="text-sm text-navy/40">No training recorded.</p>
					</div>

					<form v-if="showTrainingForm" class="mt-3 space-y-3 rounded-2xl border border-teal/30 bg-white p-4" @submit.prevent="addTraining">
						<div>
							<label class="field-label">Course</label>
							<select v-model="trainingForm.course" class="field">
								<option v-for="course in selected.courses" :key="course" :value="course">{{ course }}</option>
							</select>
						</div>
						<div class="grid grid-cols-2 gap-3">
							<div>
								<label class="field-label">Completed</label>
								<input v-model="trainingForm.completed_on" type="date" class="field" />
							</div>
							<div>
								<label class="field-label">Expires</label>
								<input v-model="trainingForm.expires_on" type="date" class="field" />
							</div>
						</div>
						<p v-if="trainingError" class="text-sm text-coral">{{ trainingError }}</p>
						<button class="btn-primary !px-4 !py-2 text-xs" :disabled="trainingSaving">
							{{ trainingSaving ? "Saving…" : "Add course" }}
						</button>
					</form>
				</section>
			</template>

			<template #footer>
				<a v-if="selected && access.desk" :href="`/app/volunteer/${selected.name}`" class="text-xs font-semibold text-navy/40 underline">
					Open in Desk →
				</a>
			</template>
		</Sheet>
	</div>
</template>

<script setup>
import { computed, onMounted, ref } from "vue";

import { request } from "../api";
import { access, can } from "../access";
import { prettyDate } from "../format";
import { uploadFile } from "../upload";
import Sheet from "../components/Sheet.vue";

const volunteers = ref([]);
const summary = ref({});

const selected = ref(null);
const volunteerForm = ref({});
const volunteerSaving = ref(false);
const volunteerNote = ref("");

const showDbsForm = ref(false);
const dbsForm = ref({});
const dbsSaving = ref(false);
const dbsError = ref("");

const showTrainingForm = ref(false);
const trainingForm = ref({});
const trainingSaving = ref(false);
const trainingError = ref("");

const canManage = computed(() => can("compliance", "manage"));

const photoInput = ref(null);
const photoUploading = ref(false);
const photoError = ref("");

function initials(name) {
	return (name || "")
		.split(" ")
		.map((part) => part[0])
		.join("")
		.slice(0, 2)
		.toUpperCase();
}

const statuses = ["Applicant", "In Training", "Active", "Inactive", "Left"];
const roles = [
	"Youth Club Leader",
	"Assistant Leader",
	"DofE Leader",
	"Trustee",
	"Management Committee",
	"General Volunteer",
	"Safeguarding Lead",
	"Treasurer",
	"Other",
];

function stateClass(state) {
	if (state === "ok") return "bg-teal/10 text-teal";
	if (state === "due") return "bg-sun/25 text-navy";
	if (state === "expired") return "bg-coral/10 text-coral";
	return "bg-navy/5 text-navy/60";
}

function stateLabel(state) {
	if (state === "ok") return "In date";
	if (state === "due") return "Due soon";
	if (state === "expired") return "Expired";
	if (state === "pending") return "Pending";
	return "Missing";
}

function dbsShort(volunteer) {
	if (volunteer.dbs_state === "ok") return `DBS ${prettyDate(volunteer.dbs_expiry)}`;
	if (volunteer.dbs_state === "due") return `DBS due ${prettyDate(volunteer.dbs_expiry)}`;
	if (volunteer.dbs_state === "expired") return "DBS expired";
	if (volunteer.dbs_state === "pending") return "DBS pending";
	return "No DBS";
}

function trainingDue(volunteer) {
	return (volunteer.training || []).filter((row) => row.state === "due" || row.state === "expired").length;
}

async function load() {
	const [rows, stats] = await Promise.all([
		request({ url: "/api/method/easington_youth_club.api.get_volunteers" }),
		request({ url: "/api/method/easington_youth_club.api.get_compliance_summary" }),
	]);
	volunteers.value = Array.isArray(rows) ? rows : [];
	summary.value = stats || {};
}

async function open(name) {
	volunteerNote.value = "";
	showDbsForm.value = false;
	showTrainingForm.value = false;
	dbsError.value = "";
	trainingError.value = "";
	photoError.value = "";
	selected.value = await request({
		url: "/api/method/easington_youth_club.api.get_volunteer",
		params: { name },
	});
	volunteerForm.value = {
		status: selected.value.status,
		primary_role: selected.value.primary_role,
		mobile: selected.value.mobile || "",
		email: selected.value.email || "",
		is_child_facing: selected.value.is_child_facing,
	};
	dbsForm.value = {
		certificate_number: "",
		outcome: "Clear",
		issue_date: new Date().toISOString().slice(0, 10),
		expiry_date: "",
		update_service: false,
	};
	trainingForm.value = {
		course: selected.value.courses[0] || "Safeguarding",
		completed_on: new Date().toISOString().slice(0, 10),
		expires_on: "",
	};
}

async function refreshSelected() {
	const name = selected.value.name;
	selected.value = await request({
		url: "/api/method/easington_youth_club.api.get_volunteer",
		params: { name },
	});
	await load();
}

async function saveVolunteer() {
	volunteerNote.value = "";
	volunteerSaving.value = true;
	try {
		await request({
			url: "/api/method/easington_youth_club.api.update_volunteer",
			method: "POST",
			params: {
				name: selected.value.name,
				...volunteerForm.value,
				is_child_facing: volunteerForm.value.is_child_facing ? 1 : 0,
			},
		});
		await refreshSelected();
		volunteerNote.value = "Saved.";
	} catch (e) {
		volunteerNote.value = e?.message || "Could not save those details.";
	} finally {
		volunteerSaving.value = false;
	}
}

async function addDbs() {
	dbsError.value = "";
	dbsSaving.value = true;
	try {
		await request({
			url: "/api/method/easington_youth_club.api.add_dbs_check",
			method: "POST",
			params: {
				volunteer: selected.value.name,
				...dbsForm.value,
				update_service: dbsForm.value.update_service ? 1 : 0,
			},
		});
		showDbsForm.value = false;
		await refreshSelected();
	} catch (e) {
		dbsError.value = e?.message || "Could not add that check.";
	} finally {
		dbsSaving.value = false;
	}
}

async function addTraining() {
	trainingError.value = "";
	trainingSaving.value = true;
	try {
		await request({
			url: "/api/method/easington_youth_club.api.add_training",
			method: "POST",
			params: { volunteer: selected.value.name, ...trainingForm.value },
		});
		showTrainingForm.value = false;
		await refreshSelected();
	} catch (e) {
		trainingError.value = e?.message || "Could not add that course.";
	} finally {
		trainingSaving.value = false;
	}
}

function pickPhoto() {
	photoInput.value?.click();
}

async function uploadPhoto(event) {
	const file = event.target.files?.[0];
	if (!file) return;

	photoError.value = "";
	photoUploading.value = true;
	try {
		const url = await uploadFile(file, "Volunteer");
		await request({
			url: "/api/method/easington_youth_club.api.update_volunteer",
			method: "POST",
			params: { name: selected.value.name, photo: url },
		});
		await refreshSelected();
	} catch (e) {
		photoError.value = e?.message || "Could not upload that photo.";
	} finally {
		photoUploading.value = false;
		event.target.value = "";
	}
}

onMounted(load);
</script>
