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
			// frappe-ui's preset swaps Tailwind's radius scale for a numbered one
			// (rounded-4, rounded-8...), which silently drops xl/2xl/3xl. Put the
			// named steps back so the app matches the register's soft cards.
			borderRadius: {
				xl: "12px",
				"2xl": "18px",
				"3xl": "24px",
			},
		},
	},
};
