type Theme = "light" | "dark";

export default function getInitialTheme() : Theme
{
	try {
		const savedTheme = localStorage.getItem("jobboard-theme");

		if (savedTheme === "light" || savedTheme === "dark")
			return savedTheme;
	}
	catch {
		// A voir, si navigateur bloque accès au stockage
	}
	return window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light"
}
