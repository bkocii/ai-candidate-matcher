document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll("[data-auto-review-filter]").forEach((form) => {
        form.querySelector('select[name="vacancy"]')?.addEventListener("change", () => {
            form.requestSubmit();
        });
    });

    const heading = document.querySelector("[data-review-candidate-heading]");
    const showCandidateName = () => {
        if (!heading) return;
        heading.focus({ preventScroll: true });
        heading.scrollIntoView({ block: "start" });
    };
    showCandidateName();
    const candidate = document.querySelector("[data-eligibility-focus]");
    if (candidate) {
        candidate.focus({ preventScroll: true });
        candidate.scrollIntoView({ block: "start" });
    }
    const reminder = document.querySelector("[data-email-followup]");
    if (!reminder || typeof reminder.showModal !== "function") return;
    const key = `email-followup-dismissed-${reminder.dataset.emailFollowup}`;
    try {
        if (window.sessionStorage.getItem(key) === "1") return;
    } catch { /* The dialog works without browser storage. */ }
    const remember = () => {
        try { window.sessionStorage.setItem(key, "1"); } catch { /* Optional. */ }
    };
    reminder.querySelector("[data-dismiss-email-followup]")?.addEventListener("click", () => {
        remember();
        reminder.close();
    });
    reminder.querySelector("[data-continue-review]")?.addEventListener("click", remember);
    reminder.addEventListener("cancel", remember);
    reminder.addEventListener("close", showCandidateName);
    reminder.querySelector("[data-prepare-followup-email]")?.addEventListener("click", remember);
    reminder.showModal();
});
