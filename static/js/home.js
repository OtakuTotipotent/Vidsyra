(() => {
    "use strict";

    const form = document.querySelector("[data-video-input]");
    if (!form) return;

    const loader = document.getElementById("loading-circle");
    const submitButton = form.querySelector('button[type="submit"]');
    const input = form.querySelector('input[name="link"]');

    form.addEventListener("submit", (event) => {
        // Let native type="url" and required validation run before showing progress.
        if (!form.reportValidity()) {
            event.preventDefault();
            return;
        }

        if (loader) {
            loader.classList.add("is-visible");
            loader.setAttribute("aria-live", "polite");
        }

        if (submitButton) {
            submitButton.disabled = true;
            submitButton.setAttribute("aria-busy", "true");
            submitButton.querySelector("span")?.replaceChildren("Checking link...");
        }

        if (input) input.readOnly = true;
    });
})();
