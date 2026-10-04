(function () {
    const THEME_KEY = "intervai-theme";

    /* =========================================
       THEME SYSTEM
    ========================================= */

    function applyTheme(theme) {
        const isDark = theme === "dark";

        document.documentElement.classList.toggle("dark-mode", isDark);

        const icon = document.getElementById("themeIcon");
        const text = document.getElementById("themeText");
        const button = document.getElementById("themeToggle");

        if (icon) {
            icon.textContent = isDark ? "☀️" : "🌙";
        }

        if (text) {
            text.textContent = isDark ? "Light" : "Dark";
        }

        if (button) {
            button.setAttribute(
                "aria-label",
                isDark ? "Switch to light mode" : "Switch to dark mode"
            );

            button.title = isDark
                ? "Switch to light mode"
                : "Switch to dark mode";
        }
    }

    const savedTheme = localStorage.getItem(THEME_KEY) || "light";
    applyTheme(savedTheme);


    /* =========================================
       PREMIUM AI CURSOR
    ========================================= */

    function initAICursor() {

        // Don't use custom cursor on touch devices.
        if (
            window.matchMedia("(hover: none)").matches ||
            window.matchMedia("(pointer: coarse)").matches
        ) {
            return;
        }

        let cursor = document.getElementById("ai-cursor");
        let ring = document.getElementById("ai-cursor-ring");

        // Create cursor elements if they don't already exist.
        if (!cursor) {
            cursor = document.createElement("div");
            cursor.id = "ai-cursor";
            document.body.appendChild(cursor);
        }

        if (!ring) {
            ring = document.createElement("div");
            ring.id = "ai-cursor-ring";
            document.body.appendChild(ring);
        }

        let mouseX = window.innerWidth / 2;
        let mouseY = window.innerHeight / 2;

        let ringX = mouseX;
        let ringY = mouseY;

        let cursorVisible = false;

        document.addEventListener("mousemove", function (event) {
            mouseX = event.clientX;
            mouseY = event.clientY;

            cursor.style.left = mouseX + "px";
            cursor.style.top = mouseY + "px";

            if (!cursorVisible) {
                cursorVisible = true;
                cursor.classList.add("cursor-visible");
                ring.classList.add("cursor-visible");
            }
        });

        function animateCursor() {
            ringX += (mouseX - ringX) * 0.14;
            ringY += (mouseY - ringY) * 0.14;

            ring.style.left = ringX + "px";
            ring.style.top = ringY + "px";

            requestAnimationFrame(animateCursor);
        }

        animateCursor();


        /* -----------------------------------------
           Interactive Hover Detection
        ----------------------------------------- */

        const interactiveSelector = [
            "a",
            "button",
            "input",
            "textarea",
            "select",
            "label",
            "[role='button']",
            ".feature-card",
            ".step-card",
            ".future-item",
            ".nav-button",
            ".theme-toggle",
            ".option-card",
            ".question-card",
            ".history-card",
            ".result-card",
            ".report-card"
        ].join(",");

        document.addEventListener("mouseover", function (event) {
            const target = event.target.closest(interactiveSelector);

            if (target) {
                document.body.classList.add("cursor-hover");
            }
        });

        document.addEventListener("mouseout", function (event) {
            const target = event.target.closest(interactiveSelector);

            if (target && !target.contains(event.relatedTarget)) {
                document.body.classList.remove("cursor-hover");
            }
        });


        /* -----------------------------------------
           Cursor disappears outside browser window
        ----------------------------------------- */

        document.addEventListener("mouseleave", function () {
            cursor.classList.remove("cursor-visible");
            ring.classList.remove("cursor-visible");
        });

        document.addEventListener("mouseenter", function () {
            cursor.classList.add("cursor-visible");
            ring.classList.add("cursor-visible");
        });
    }


    /* =========================================
       PAGE INITIALIZATION
    ========================================= */

    document.addEventListener("DOMContentLoaded", function () {

        /* Progress bar */
        const progressBar = document.querySelector(".progress");

        if (progressBar) {
            const progress = progressBar.getAttribute("data-progress");

            if (progress !== null) {
                progressBar.style.width = progress + "%";
            }
        }


        /* Theme toggle */
        const themeToggle = document.getElementById("themeToggle");

        if (themeToggle) {
            themeToggle.addEventListener("click", function () {

                const currentTheme =
                    document.documentElement.classList.contains("dark-mode")
                        ? "dark"
                        : "light";

                const nextTheme =
                    currentTheme === "dark"
                        ? "light"
                        : "dark";

                localStorage.setItem(THEME_KEY, nextTheme);

                applyTheme(nextTheme);
            });
        }


        /* Premium cursor */
        initAICursor();
    });

})();