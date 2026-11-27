import { reactive } from "vue";

import { request } from "./api";

const blank = {
	loaded: false,
	user: "",
	roles: [],
	desk: true,
	sessions: { view: false, manage: false, create: false },
	members: { view: false, manage: false, create: false, medical: false },
	money: { view: false, manage: false, bank: false, month_end: false },
	compliance: { view: false, manage: false },
	governance: { view: false, manage: false, trustee: false },
	website: { view: false, news: false, events: false, enquiries: false },
};

export const access = reactive({ ...blank });

export function can(section, action = "view") {
	if (!access.loaded) return true;
	return !!access[section]?.[action];
}

export async function loadAccess() {
	try {
		const data = await request({ url: "/api/method/easington_youth_club.api.get_my_access" });
		Object.assign(access, data, { loaded: true });
	} catch (e) {
		access.loaded = true;
	}
	return access;
}
