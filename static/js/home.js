(() => {
    "use strict";

    const form = document.querySelector("[data-video-input]");
    if (!form) return;

    const loader = document.getElementById("loading-circle");
    const submitButton = form.querySelector('button[type="submit"]');

    form.addEventListener("submit", () => {
        if (loader) {
            loader.classList.add("is-visible");
            loader.setAttribute("role", "status");
            loader.setAttribute("aria-label", "Validating YouTube link");
        }

        if (submitButton) {
            submitButton.disabled = true;
            submitButton.setAttribute("aria-busy", "true");
        }
    });
})();
