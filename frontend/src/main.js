import { createApp } from "vue";
import { frappeRequest, setConfig } from "frappe-ui";

import App from "./App.vue";
import "./style.css";

// frappe-ui's resource layer, using the site's own session
setConfig("resourceFetcher", frappeRequest);

createApp(App).mount("#app");
