(function () {
    const THEME_KEY = "intervai-theme";

    function applyTheme(theme) {
        const isDark = theme === "dark";
        document.documentElement.classList.toggle("dark-mode", isDark);

        const icon = document.getElementById("themeIcon");
        const text = document.getElementById("themeText");
        const button = document.getElementById("themeToggle");

        if (icon) icon.textContent = isDark ? "☀️" : "🌙";
        if (text) text.textContent = isDark ? "Light" : "Dark";
        if (button) {
            button.setAttribute(
                "aria-label",
                isDark ? "Switch to light mode" : "Switch to dark mode"
            );
            button.title = isDark ? "Switch to light mode" : "Switch to dark mode";
        }
    }

    // Apply saved theme immediately to avoid a flash on page load.
    const savedTheme = localStorage.getItem(THEME_KEY) || "light";
    applyTheme(savedTheme);

    document.addEventListener("DOMContentLoaded", function () {
        const progressBar = document.querySelector(".progress");

        if (progressBar) {
            const progress = progressBar.getAttribute("data-progress");
            progressBar.style.width = progress + "%";
        }

        const themeToggle = document.getElementById("themeToggle");

        if (themeToggle) {
            themeToggle.addEventListener("click", function () {
                const currentTheme = document.documentElement.classList.contains("dark-mode")
                    ? "dark"
                    : "light";
                const nextTheme = currentTheme === "dark" ? "light" : "dark";

                localStorage.setItem(THEME_KEY, nextTheme);
                applyTheme(nextTheme);
            });
        }
    });
})();
