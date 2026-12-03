document.addEventListener("DOMContentLoaded", () => {
    const selectAll = document.querySelector("[data-select-email-candidates]");
    selectAll?.addEventListener("change", () => {
        document.querySelectorAll('input[name="decisions"]').forEach((input) => {
            input.checked = selectAll.checked;
        });
    });
    const progress = document.querySelector('[data-email-processing="1"]');
    if (!progress) return;
    let edited = false;
    document.addEventListener("input", () => { edited = true; });
    document.addEventListener("change", () => { edited = true; });
    document.addEventListener("submit", () => { edited = true; });
    const refresh = () => {
        if (edited) return;
        if (document.visibilityState === "visible" && !document.querySelector("details[open]") && !window.getSelection()?.toString()) {
            window.location.reload();
            return;
        }
        window.setTimeout(refresh, 4000);
    };
    window.setTimeout(refresh, 4000);
});
