import { createApp } from "vue";
import { createRouter, createWebHashHistory } from "vue-router";
import { frappeRequest, setConfig } from "frappe-ui";

import App from "./App.vue";
import HomeView from "./views/HomeView.vue";
import RegisterView from "./views/RegisterView.vue";
import MembersView from "./views/MembersView.vue";
import MoneyView from "./views/MoneyView.vue";
import ComplianceView from "./views/ComplianceView.vue";
import GovernanceView from "./views/GovernanceView.vue";
import WebsiteView from "./views/WebsiteView.vue";
import "./style.css";

setConfig("resourceFetcher", frappeRequest);

const router = createRouter({
	history: createWebHashHistory(),
	routes: [
		{ path: "/", name: "home", component: HomeView },
		{ path: "/register", name: "register", component: RegisterView },
		{ path: "/members", name: "members", component: MembersView },
		{ path: "/money", name: "money", component: MoneyView },
		{ path: "/compliance", name: "compliance", component: ComplianceView },
		{ path: "/governance", name: "governance", component: GovernanceView },
		{ path: "/website", name: "website", component: WebsiteView },
	],
});

createApp(App).use(router).mount("#app");
