document.addEventListener("DOMContentLoaded", () => {
    const progress = document.querySelector("[data-job-processing]");
    if (!progress || progress.dataset.jobProcessing !== "1") return;

    let submitting = false;
    let timer;
    document.querySelectorAll("form").forEach((form) => {
        form.addEventListener("submit", () => {
            submitting = true;
            window.clearTimeout(timer);
        });
    });

    const refresh = () => {
        if (submitting) return;
        if (document.visibilityState === "visible" &&
            !document.querySelector("details[open]") &&
            !window.getSelection()?.toString()) {
            window.location.reload();
            return;
        }
        timer = window.setTimeout(refresh, 4000);
    };
    timer = window.setTimeout(refresh, 4000);
});
