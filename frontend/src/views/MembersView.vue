<template>
	<div class="space-y-4">
		<div class="flex flex-wrap items-center gap-3">
			<input
				v-model="search"
				type="search"
				placeholder="Search members…"
				class="field flex-1"
				@input="debouncedLoad"
			/>
			<button v-if="canManage" class="btn-ghost" @click="openImport">Import</button>
			<button v-if="canManage" class="btn-primary" @click="openNew">+ New member</button>
		</div>

		<div class="flex flex-wrap gap-2">
			<button
				v-for="filter in filters"
				:key="filter.value"
				class="rounded-full px-4 py-1.5 text-xs font-semibold transition"
				:class="statusFilter === filter.value ? 'bg-navy text-white' : 'bg-white text-navy/60 border border-navy/10'"
				@click="setFilter(filter.value)"
			>
				{{ filter.label }}
			</button>
		</div>

		<div class="card overflow-hidden">
			<div v-if="loading" class="px-5 py-10 text-center text-sm text-navy/40">Loading…</div>
			<div v-else-if="!members.length" class="px-5 py-10 text-center text-sm text-navy/40">
				No members match that search.
			</div>
			<ul v-else class="divide-y divide-navy/5">
				<li v-for="member in members" :key="member.name">
					<button class="flex w-full items-center gap-3 px-5 py-4 text-left transition hover:bg-teal/5" @click="open(member.name)">
						<img
							v-if="member.photo"
							:src="member.photo"
							alt=""
							class="h-10 w-10 shrink-0 rounded-full object-cover"
						/>
						<span v-else class="grid h-10 w-10 shrink-0 place-items-center rounded-full bg-navy/5 text-sm font-bold text-navy">
							{{ initials(member.full_name) }}
						</span>
						<span class="min-w-0 flex-1">
							<span class="block truncate font-semibold text-navy">{{ member.full_name }}</span>
							<span class="block text-xs text-navy/45">
								{{ member.age_band || "—" }}<template v-if="member.guardian"> · {{ member.guardian }}</template>
							</span>
						</span>
						<span class="chip" :class="statusClass(member.status)">{{ member.status }}</span>
					</button>
				</li>
			</ul>
		</div>

		<!-- New member -->
		<Sheet :open="showNew" title="New member" subtitle="Just the basics — you can add more later." @close="showNew = false">
			<div class="space-y-3">
				<div class="grid grid-cols-2 gap-3">
					<div>
						<label class="field-label">First name</label>
						<input v-model="newForm.first_name" class="field" />
					</div>
					<div>
						<label class="field-label">Last name</label>
						<input v-model="newForm.last_name" class="field" />
					</div>
				</div>
				<div>
					<label class="field-label">Date of birth</label>
					<input v-model="newForm.date_of_birth" type="date" class="field" />
				</div>
				<div class="grid grid-cols-2 gap-3">
					<div>
						<label class="field-label">Parent or carer</label>
						<input v-model="newForm.guardian_name" class="field" />
					</div>
					<div>
						<label class="field-label">Their mobile</label>
						<input v-model="newForm.guardian_mobile" class="field" />
					</div>
				</div>
				<div>
					<label class="field-label">Email</label>
					<input v-model="newForm.guardian_email" type="email" class="field" />
				</div>
			</div>

			<p v-if="newError" class="mt-3 text-sm text-coral">{{ newError }}</p>

			<template #footer>
				<div class="flex gap-3">
					<button class="btn-primary" :disabled="newSaving" @click="create">
						{{ newSaving ? "Saving…" : "Add member" }}
					</button>
					<button class="btn-ghost" @click="showNew = false">Cancel</button>
				</div>
			</template>
		</Sheet>

		<!-- Member detail -->
		<Sheet
			:open="!!selected"
			:title="selected?.full_name || 'Member'"
			:subtitle="selected ? `${selected.age} · ${selected.age_band} · ${selected.status}` : ''"
			@close="close"
		>
			<template v-if="selected">
				<div class="mb-4 flex flex-wrap gap-1 rounded-full bg-navy/5 p-1">
					<button
						v-for="tab in tabs"
						:key="tab.value"
						class="rounded-full px-3 py-1.5 text-xs font-semibold transition"
						:class="detailTab === tab.value ? 'bg-white text-navy shadow-sm' : 'text-navy/50'"
						@click="detailTab = tab.value"
					>
						{{ tab.label }}
					</button>
				</div>

				<!-- Details -->
				<div v-if="detailTab === 'details'" class="space-y-3">
					<div class="flex items-center gap-4">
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
						<div v-if="canEditMember">
							<input ref="photoInput" type="file" accept="image/*" class="hidden" @change="uploadPhoto" />
							<button class="btn-ghost !px-4 !py-2 text-xs" :disabled="photoUploading" @click="pickPhoto">
								{{ photoUploading ? "Uploading…" : selected.photo ? "Change photo" : "Add photo" }}
							</button>
							<p class="mt-1 text-[11px] text-navy/40">Internal identification only — never shown on the website.</p>
							<p v-if="photoError" class="text-xs text-coral">{{ photoError }}</p>
						</div>
					</div>

					<fieldset :disabled="!canEditMember" class="space-y-3">
					<div class="grid grid-cols-2 gap-3">
						<div>
							<label class="field-label">First name</label>
							<input v-model="detailsForm.first_name" class="field" />
						</div>
						<div>
							<label class="field-label">Last name</label>
							<input v-model="detailsForm.last_name" class="field" />
						</div>
					</div>
					<div class="grid grid-cols-2 gap-3">
						<div>
							<label class="field-label">Date of birth</label>
							<input v-model="detailsForm.date_of_birth" type="date" class="field" />
						</div>
						<div>
							<label class="field-label">Status</label>
							<select v-model="detailsForm.status" class="field">
								<option v-for="status in statuses" :key="status" :value="status">{{ status }}</option>
							</select>
						</div>
					</div>
					<div class="grid grid-cols-2 gap-3">
						<div>
							<label class="field-label">Joined</label>
							<input v-model="detailsForm.join_date" type="date" class="field" />
						</div>
						<div>
							<label class="field-label">School</label>
							<input v-model="detailsForm.school" class="field" />
						</div>
					</div>
					<div>
						<label class="field-label">Address</label>
						<textarea v-model="detailsForm.address" rows="2" class="field"></textarea>
					</div>
					<div class="grid grid-cols-2 gap-3">
						<div>
							<label class="field-label">Postcode</label>
							<input v-model="detailsForm.postcode" class="field" />
						</div>
					</div>
					<div>
						<label class="field-label">Notes</label>
						<textarea v-model="detailsForm.notes" rows="3" class="field"></textarea>
					</div>
					</fieldset>

					<p v-if="!canEditMember" class="text-xs text-navy/40">Read only. Ask the club manager to change these details.</p>
					<p v-if="detailError" class="text-sm text-coral">{{ detailError }}</p>
					<p v-if="detailNote" class="text-sm text-teal">{{ detailNote }}</p>
				</div>

				<!-- Guardians -->
				<div v-else-if="detailTab === 'guardians'" class="space-y-3">
					<div v-for="guardian in selected.guardians" :key="guardian.name" class="rounded-2xl border border-navy/10 bg-white p-4">
						<div class="flex items-start gap-3">
							<div class="min-w-0 flex-1">
								<p class="font-semibold text-navy">{{ guardian.full_name }}</p>
								<p class="text-xs text-navy/45">
									{{ guardian.relationship || "Guardian" }} · {{ guardian.mobile || "no number" }}
								</p>
								<div class="mt-1.5 flex flex-wrap gap-1">
									<span v-if="guardian.is_primary" class="chip bg-teal/10 text-teal">Primary</span>
									<span v-if="guardian.can_collect" class="chip bg-navy/5 text-navy/60">Can collect</span>
								</div>
							</div>
							<button v-if="canEditMember" class="text-xs font-semibold text-teal underline" @click="editGuardian(guardian)">Edit</button>
							<button v-if="canEditMember" class="text-xs font-semibold text-coral underline" @click="removeGuardian(guardian)">Remove</button>
						</div>
					</div>

					<p v-if="!selected.guardians.length && !showGuardianForm" class="text-sm text-navy/40">
						No parents or carers recorded.
					</p>

					<button v-if="!showGuardianForm && canEditMember" class="btn-ghost w-full" @click="addGuardian">+ Add a parent or carer</button>

					<div v-else class="rounded-2xl border border-teal/30 bg-white p-4">
						<p class="mb-2 text-sm font-semibold text-navy">
							{{ guardianForm.mode === "edit" ? "Edit guardian" : "New guardian" }}
						</p>
						<div class="space-y-3">
							<div class="grid grid-cols-2 gap-3">
								<div>
									<label class="field-label">Name</label>
									<input v-model="guardianForm.full_name" class="field" />
								</div>
								<div>
									<label class="field-label">Relationship</label>
									<select v-model="guardianForm.relationship" class="field">
										<option v-for="rel in relationships" :key="rel" :value="rel">{{ rel }}</option>
									</select>
								</div>
							</div>
							<div class="grid grid-cols-2 gap-3">
								<div>
									<label class="field-label">Mobile</label>
									<input v-model="guardianForm.mobile" class="field" />
								</div>
								<div>
									<label class="field-label">Email</label>
									<input v-model="guardianForm.email" type="email" class="field" />
								</div>
							</div>
							<div class="flex flex-wrap gap-4 text-sm text-navy/70">
								<label class="flex items-center gap-2">
									<input v-model="guardianForm.is_primary" type="checkbox" class="h-4 w-4" /> Primary contact
								</label>
								<label class="flex items-center gap-2">
									<input v-model="guardianForm.can_collect" type="checkbox" class="h-4 w-4" /> Can collect
								</label>
							</div>
						</div>
						<p v-if="guardianError" class="mt-2 text-sm text-coral">{{ guardianError }}</p>
						<div class="mt-3 flex gap-2">
							<button class="btn-primary !px-4 !py-2 text-xs" :disabled="guardianSaving" @click="saveGuardian">
								{{ guardianSaving ? "Saving…" : "Save guardian" }}
							</button>
							<button class="btn-ghost !px-4 !py-2 text-xs" @click="showGuardianForm = false">Cancel</button>
						</div>
					</div>
				</div>

				<!-- Consents -->
				<div v-else-if="detailTab === 'consents'" class="space-y-3">
					<div v-for="consent in selected.consents" :key="consent.name" class="rounded-2xl border border-navy/10 bg-white p-4">
						<div class="flex items-start gap-3">
							<div class="min-w-0 flex-1">
								<p class="font-semibold text-navy">{{ consent.consent_type }}</p>
								<p class="text-xs text-navy/45">
									<template v-if="consent.withdrawn_on">Withdrawn {{ prettyDate(consent.withdrawn_on) }}</template>
									<template v-else-if="consent.granted">
										Given {{ prettyDate(consent.granted_on) }}<template v-if="consent.granted_by"> by {{ consent.granted_by }}</template>
									</template>
									<template v-else>Not granted</template>
									<template v-if="consent.expires_on"> · expires {{ prettyDate(consent.expires_on) }}</template>
								</p>
							</div>
							<span class="chip" :class="consent.granted ? 'bg-teal/10 text-teal' : 'bg-coral/10 text-coral'">
								{{ consent.granted ? "Granted" : "Not given" }}
							</span>
							<button
								v-if="consent.granted && canConsent"
								class="text-xs font-semibold text-coral underline"
								@click="withdraw(consent)"
							>
								Withdraw
							</button>
						</div>
					</div>

					<p v-if="!selected.consents.length && !showConsentForm" class="text-sm text-navy/40">
						No consents recorded.
					</p>

					<button v-if="!showConsentForm && canConsent" class="btn-ghost w-full" @click="openConsentForm">+ Record a consent</button>

					<div v-else class="rounded-2xl border border-teal/30 bg-white p-4">
						<p class="mb-2 text-sm font-semibold text-navy">Record consent</p>
						<div class="space-y-3">
							<div>
								<label class="field-label">What does it cover?</label>
								<select v-model="consentForm.consent_type" class="field">
									<option v-for="type in selected.consent_types" :key="type" :value="type">{{ type }}</option>
								</select>
							</div>
							<div class="grid grid-cols-2 gap-3">
								<div>
									<label class="field-label">Given by</label>
									<input v-model="consentForm.granted_by" class="field" />
								</div>
								<div>
									<label class="field-label">Relationship</label>
									<input v-model="consentForm.relationship" class="field" />
								</div>
							</div>
							<div class="grid grid-cols-2 gap-3">
								<div>
									<label class="field-label">Given on</label>
									<input v-model="consentForm.granted_on" type="date" class="field" />
								</div>
								<div>
									<label class="field-label">Expires</label>
									<input v-model="consentForm.expires_on" type="date" class="field" />
								</div>
							</div>
							<label class="flex items-center gap-2 text-sm text-navy/70">
								<input v-model="consentForm.granted" type="checkbox" class="h-4 w-4" /> Consent granted
							</label>
							<div>
								<label class="field-label">Notes</label>
								<textarea v-model="consentForm.notes" rows="2" class="field"></textarea>
							</div>
						</div>
						<p v-if="consentError" class="mt-2 text-sm text-coral">{{ consentError }}</p>
						<div class="mt-3 flex gap-2">
							<button class="btn-primary !px-4 !py-2 text-xs" :disabled="consentSaving" @click="saveConsent">
								{{ consentSaving ? "Saving…" : "Save consent" }}
							</button>
							<button class="btn-ghost !px-4 !py-2 text-xs" @click="showConsentForm = false">Cancel</button>
						</div>
					</div>
				</div>

				<!-- Medical -->
				<div v-else-if="detailTab === 'medical'" class="space-y-3">
					<p class="rounded-2xl bg-sun/10 px-4 py-3 text-xs text-navy/60">
						Only the designated safeguarding leads should see this. It is hidden from other leaders.
					</p>
					<div>
						<label class="field-label">Allergies</label>
						<textarea v-model="medicalForm.allergies" rows="2" class="field"></textarea>
					</div>
					<div>
						<label class="field-label">Medical conditions</label>
						<textarea v-model="medicalForm.medical_conditions" rows="2" class="field"></textarea>
					</div>
					<div class="grid grid-cols-2 gap-3">
						<div>
							<label class="field-label">Medication</label>
							<textarea v-model="medicalForm.medication" rows="2" class="field"></textarea>
						</div>
						<div>
							<label class="field-label">Instructions</label>
							<textarea v-model="medicalForm.medication_instructions" rows="2" class="field"></textarea>
						</div>
					</div>
					<div>
						<label class="field-label">Additional needs</label>
						<textarea v-model="medicalForm.additional_needs" rows="2" class="field"></textarea>
					</div>
					<div class="grid grid-cols-2 gap-3">
						<div>
							<label class="field-label">Doctor</label>
							<input v-model="medicalForm.doctor_name" class="field" />
						</div>
						<div>
							<label class="field-label">Doctor's phone</label>
							<input v-model="medicalForm.doctor_phone" class="field" />
						</div>
					</div>
					<label class="flex items-center gap-2 text-sm text-navy/70">
						<input v-model="medicalForm.consent_to_emergency_treatment" type="checkbox" class="h-4 w-4" />
						Consent to emergency treatment
					</label>

					<p v-if="medicalNote" class="text-sm text-teal">{{ medicalNote }}</p>
				</div>
			</template>

			<template #footer>
				<div class="flex items-center gap-3">
					<button v-if="detailTab === 'details' && canEditMember" class="btn-primary" :disabled="detailSaving" @click="saveDetails">
						{{ detailSaving ? "Saving…" : "Save changes" }}
					</button>
					<button v-if="detailTab === 'medical'" class="btn-primary" :disabled="medicalSaving" @click="saveMedical">
						{{ medicalSaving ? "Saving…" : "Save medical notes" }}
					</button>
					<a
						v-if="selected && access.desk"
						:href="`/app/member/${selected.name}`"
						class="ml-auto text-xs font-semibold text-navy/40 underline"
					>
						Open in Desk →
					</a>
				</div>
			</template>
		</Sheet>

		<!-- Import members -->
		<Sheet
			:open="showImport"
			title="Import members"
			subtitle="Paste a CSV or choose a file. Existing names and dates of birth are skipped."
			@close="showImport = false"
		>
			<div class="space-y-3">
				<p class="text-sm text-navy/55">
					Header row:
					<span class="font-mono text-[11px]">first_name, last_name, date_of_birth, guardian_name, guardian_mobile, consent_photo</span>
					— other columns are optional.
				</p>
				<input type="file" accept=".csv,text/csv" class="field" @change="loadImportFile" />
				<textarea
					v-model="importText"
					rows="10"
					class="field font-mono text-xs"
					placeholder="first_name,last_name,date_of_birth,status,guardian_name,guardian_mobile,consent_photo&#10;Alfie,Wright,2016-03-14,Active,Sarah Wright,07700 900101,yes"
				></textarea>
				<p class="text-xs text-navy/40">
					Dates must be YYYY-MM-DD. Consents accept yes/no. Guardians are matched on name and mobile.
				</p>
			</div>

			<div v-if="importResult" class="mt-4 rounded-2xl bg-teal/5 p-4 text-sm">
				<p>
					<strong>{{ importResult.created }}</strong> created,
					<strong>{{ importResult.skipped }}</strong> skipped.
				</p>
				<ul v-if="importResult.errors.length" class="mt-2 space-y-1 text-xs text-coral">
					<li v-for="error in importResult.errors" :key="error.row">
						Row {{ error.row }} ({{ error.name }}): {{ error.error }}
					</li>
				</ul>
			</div>

			<p v-if="importError" class="mt-3 text-sm text-coral">{{ importError }}</p>

			<template #footer>
				<div class="flex gap-3">
					<button class="btn-primary" :disabled="importSaving" @click="runImport">
						{{ importSaving ? "Importing…" : "Import members" }}
					</button>
					<button class="btn-ghost" @click="showImport = false">Close</button>
				</div>
			</template>
		</Sheet>
	</div>
</template>

<script setup>
import { computed, onMounted, ref } from "vue";

import { request } from "../api";
import { access, can } from "../access";
import { parseCsv, prettyDate } from "../format";
import { uploadFile } from "../upload";
import Sheet from "../components/Sheet.vue";

const members = ref([]);
const search = ref("");
const statusFilter = ref("");
const loading = ref(true);

const showNew = ref(false);
const newSaving = ref(false);
const newError = ref("");
const newForm = ref({
	first_name: "",
	last_name: "",
	date_of_birth: "",
	guardian_name: "",
	guardian_mobile: "",
	guardian_email: "",
});

const selected = ref(null);
const detailTab = ref("details");
const detailsForm = ref({});
const detailSaving = ref(false);
const detailError = ref("");
const detailNote = ref("");

const showGuardianForm = ref(false);
const guardianSaving = ref(false);
const guardianError = ref("");
const guardianForm = ref({});

const showConsentForm = ref(false);
const consentSaving = ref(false);
const consentError = ref("");
const consentForm = ref({});

const medicalForm = ref({});
const medicalSaving = ref(false);
const medicalNote = ref("");

const photoInput = ref(null);
const photoUploading = ref(false);
const photoError = ref("");

const showImport = ref(false);
const importText = ref("");
const importSaving = ref(false);
const importError = ref("");
const importResult = ref(null);

const canManage = computed(() => can("members", "create"));
const canEditMember = computed(() => can("members", "manage"));
const canConsent = computed(() => can("members", "consent"));

const filters = [
	{ label: "Everyone", value: "" },
	{ label: "Active", value: "Active" },
	{ label: "Waiting list", value: "Waiting List" },
	{ label: "Left", value: "Left" },
	{ label: "Enquiries", value: "Enquiry" },
];

const statuses = ["Enquiry", "Waiting List", "Active", "Left"];
const relationships = ["Parent", "Mother", "Father", "Carer", "Grandparent", "Guardian", "Other"];

const tabs = computed(() => {
	const base = [
		{ label: "Details", value: "details" },
		{ label: "Guardians", value: "guardians" },
		{ label: "Consents", value: "consents" },
	];
	if (selected.value?.can_edit_medical) base.push({ label: "Medical", value: "medical" });
	return base;
});

let timer;

function debouncedLoad() {
	clearTimeout(timer);
	timer = setTimeout(load, 250);
}

function initials(name) {
	return (name || "")
		.split(" ")
		.map((part) => part[0])
		.join("")
		.slice(0, 2)
		.toUpperCase();
}

function statusClass(status) {
	if (status === "Active") return "bg-teal/10 text-teal";
	if (status === "Waiting List") return "bg-sun/25 text-navy";
	if (status === "Left") return "bg-navy/10 text-navy/50";
	return "bg-navy/5 text-navy/60";
}

function setFilter(value) {
	statusFilter.value = value;
	load();
}

async function load() {
	loading.value = true;
	try {
		const data = await request({
			url: "/api/method/easington_youth_club.api.get_members",
			params: { search: search.value, status: statusFilter.value },
		});
		members.value = Array.isArray(data) ? data : [];
	} finally {
		loading.value = false;
	}
}

async function refreshSelected() {
	if (!selected.value) return;
	selected.value = await request({
		url: "/api/method/easington_youth_club.api.get_member",
		params: { name: selected.value.name },
	});
	initForms(selected.value);
}

function initForms(member) {
	detailsForm.value = {
		first_name: member.first_name,
		last_name: member.last_name,
		date_of_birth: member.date_of_birth,
		status: member.status,
		join_date: member.join_date,
		school: member.school || "",
		address: member.address || "",
		postcode: member.postcode || "",
		notes: member.notes || "",
	};
	medicalForm.value = {
		allergies: member.medical?.allergies || "",
		medical_conditions: member.medical?.medical_conditions || "",
		medication: member.medical?.medication || "",
		medication_instructions: member.medical?.medication_instructions || "",
		additional_needs: member.medical?.additional_needs || "",
		doctor_name: member.medical?.doctor_name || "",
		doctor_phone: member.medical?.doctor_phone || "",
		consent_to_emergency_treatment: !!member.medical?.consent_to_emergency_treatment,
	};
}

async function open(name) {
	detailTab.value = "details";
	detailError.value = "";
	detailNote.value = "";
	showGuardianForm.value = false;
	showConsentForm.value = false;
	medicalNote.value = "";
	selected.value = await request({
		url: "/api/method/easington_youth_club.api.get_member",
		params: { name },
	});
	initForms(selected.value);
}

function close() {
	selected.value = null;
}

function openNew() {
	newError.value = "";
	newForm.value = {
		first_name: "",
		last_name: "",
		date_of_birth: "",
		guardian_name: "",
		guardian_mobile: "",
		guardian_email: "",
	};
	showNew.value = true;
}

async function create() {
	newError.value = "";
	newSaving.value = true;
	try {
		const result = await request({
			url: "/api/method/easington_youth_club.api.create_member",
			method: "POST",
			params: newForm.value,
		});
		showNew.value = false;
		await load();
		await open(result.name);
	} catch (e) {
		newError.value = e?.message || "Could not add that member.";
	} finally {
		newSaving.value = false;
	}
}

async function saveDetails() {
	detailError.value = "";
	detailNote.value = "";
	detailSaving.value = true;
	try {
		await request({
			url: "/api/method/easington_youth_club.api.update_member",
			method: "POST",
			params: { name: selected.value.name, ...detailsForm.value },
		});
		await refreshSelected();
		await load();
		detailNote.value = "Saved.";
	} catch (e) {
		detailError.value = e?.message || "Could not save those details.";
	} finally {
		detailSaving.value = false;
	}
}

function addGuardian() {
	guardianError.value = "";
	guardianForm.value = {
		mode: "add",
		name: "",
		full_name: "",
		relationship: "Parent",
		mobile: "",
		email: "",
		is_primary: false,
		can_collect: true,
	};
	showGuardianForm.value = true;
}

function editGuardian(guardian) {
	guardianError.value = "";
	guardianForm.value = {
		mode: "edit",
		name: guardian.name,
		full_name: guardian.full_name,
		relationship: guardian.relationship || "Parent",
		mobile: guardian.mobile || "",
		email: guardian.email || "",
		is_primary: !!guardian.is_primary,
		can_collect: !!guardian.can_collect,
	};
	showGuardianForm.value = true;
}

async function saveGuardian() {
	guardianError.value = "";
	guardianSaving.value = true;
	const form = guardianForm.value;
	try {
		if (form.mode === "edit") {
			await request({
				url: "/api/method/easington_youth_club.api.update_guardian",
				method: "POST",
				params: {
					name: form.name,
					full_name: form.full_name,
					relationship: form.relationship,
					mobile: form.mobile,
					email: form.email,
				},
			});
			await request({
				url: "/api/method/easington_youth_club.api.set_member_guardian_flags",
				method: "POST",
				params: {
					member: selected.value.name,
					guardian: form.name,
					is_primary: form.is_primary ? 1 : 0,
					can_collect: form.can_collect ? 1 : 0,
				},
			});
		} else {
			await request({
				url: "/api/method/easington_youth_club.api.add_member_guardian",
				method: "POST",
				params: {
					member: selected.value.name,
					full_name: form.full_name,
					relationship: form.relationship,
					mobile: form.mobile,
					email: form.email,
					is_primary: form.is_primary ? 1 : 0,
					can_collect: form.can_collect ? 1 : 0,
				},
			});
		}
		showGuardianForm.value = false;
		await refreshSelected();
		await load();
	} catch (e) {
		guardianError.value = e?.message || "Could not save the guardian.";
	} finally {
		guardianSaving.value = false;
	}
}

async function removeGuardian(guardian) {
	if (!window.confirm(`Remove ${guardian.full_name} from this member?`)) return;
	try {
		await request({
			url: "/api/method/easington_youth_club.api.remove_member_guardian",
			method: "POST",
			params: { member: selected.value.name, guardian: guardian.name },
		});
		await refreshSelected();
		await load();
	} catch (e) {
		guardianError.value = e?.message || "Could not remove the guardian.";
	}
}

function openConsentForm() {
	consentError.value = "";
	consentForm.value = {
		consent_type: selected.value.consent_types[0] || "",
		granted: true,
		granted_by: selected.value.guardians[0]?.full_name || "",
		relationship: selected.value.guardians[0]?.relationship || "Parent",
		granted_on: new Date().toISOString().slice(0, 10),
		expires_on: "",
		notes: "",
	};
	showConsentForm.value = true;
}

async function saveConsent() {
	consentError.value = "";
	consentSaving.value = true;
	try {
		await request({
			url: "/api/method/easington_youth_club.api.add_consent",
			method: "POST",
			params: {
				member: selected.value.name,
				...consentForm.value,
				granted: consentForm.value.granted ? 1 : 0,
			},
		});
		showConsentForm.value = false;
		await refreshSelected();
	} catch (e) {
		consentError.value = e?.message || "Could not record that consent.";
	} finally {
		consentSaving.value = false;
	}
}

async function withdraw(consent) {
	if (!window.confirm(`Withdraw consent for ${consent.consent_type}?`)) return;
	try {
		await request({
			url: "/api/method/easington_youth_club.api.withdraw_consent",
			method: "POST",
			params: { name: consent.name },
		});
		await refreshSelected();
	} catch (e) {
		consentError.value = e?.message || "Could not withdraw that consent.";
	}
}

async function saveMedical() {
	medicalNote.value = "";
	medicalSaving.value = true;
	try {
		await request({
			url: "/api/method/easington_youth_club.api.save_medical",
			method: "POST",
			params: {
				member: selected.value.name,
				...medicalForm.value,
				consent_to_emergency_treatment: medicalForm.value.consent_to_emergency_treatment ? 1 : 0,
			},
		});
		await refreshSelected();
		medicalNote.value = "Saved.";
	} catch (e) {
		medicalNote.value = e?.message || "Could not save the medical notes.";
	} finally {
		medicalSaving.value = false;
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
		const url = await uploadFile(file, "Member");
		await request({
			url: "/api/method/easington_youth_club.api.update_member",
			method: "POST",
			params: { name: selected.value.name, photo: url },
		});
		await refreshSelected();
		await load();
	} catch (e) {
		photoError.value = e?.message || "Could not upload that photo.";
	} finally {
		photoUploading.value = false;
		event.target.value = "";
	}
}

function openImport() {
	importError.value = "";
	importResult.value = null;
	importText.value = "";
	showImport.value = true;
}

function loadImportFile(event) {
	const file = event.target.files?.[0];
	if (!file) return;
	const reader = new FileReader();
	reader.onload = () => {
		importText.value = String(reader.result || "");
	};
	reader.readAsText(file);
}

async function runImport() {
	importError.value = "";
	importResult.value = null;

	const rows = parseCsv(importText.value);
	if (!rows.length) {
		importError.value = "Nothing to import. Paste rows under a header line, or choose a CSV file.";
		return;
	}

	importSaving.value = true;
	try {
		importResult.value = await request({
			url: "/api/method/easington_youth_club.api.import_members",
			method: "POST",
			params: { rows: JSON.stringify(rows) },
		});
		await load();
	} catch (e) {
		importError.value = e?.message || "The import could not run.";
	} finally {
		importSaving.value = false;
	}
}

onMounted(load);
</script>
