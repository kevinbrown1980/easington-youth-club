import preset from "frappe-ui/tailwind";

/** @type {import('tailwindcss').Config} */
export default {
	presets: [preset],
	content: [
		"./index.html",
		"./src/**/*.{vue,js}",
		"../node_modules/frappe-ui/src/**/*.{vue,js,ts}",
	],
	theme: {
		extend: {
			colors: {
				navy: "#17213a",
				teal: { DEFAULT: "#00a6a6", dark: "#008f8f" },
				coral: "#ff715b",
				sun: "#ffc857",
				cream: "#fbf8f3",
			},
			fontFamily: {
				sans: ["Montserrat", "ui-sans-serif", "system-ui", "sans-serif"],
			},
		},
	},
};
