document.addEventListener("DOMContentLoaded", () => {
    let section = document.querySelector("[data-vacancy-assessment]");
    if (!section || section.dataset.vacancyAssessment !== "1") return;
    let leaving = false;
    document.addEventListener("submit", () => { leaving = true; });

    const refresh = async () => {
        if (leaving || section.dataset.vacancyAssessment !== "1") return;
        // Replace only the shortlist, preserving vacancy edits and page position.
        if (document.visibilityState === "visible" &&
            !section.querySelector("details[open]") &&
            !section.contains(document.activeElement) &&
            !window.getSelection()?.toString()) {
            try {
                const response = await fetch(window.location.href, {
                    credentials: "same-origin",
                    cache: "no-store",
                });
                if (response.ok && !response.redirected && !leaving) {
                    const page = new DOMParser().parseFromString(await response.text(), "text/html");
                    const updated = page.querySelector("[data-vacancy-assessment]");
                    if (!leaving && updated && !section.querySelector("details[open]") &&
                        !section.contains(document.activeElement) &&
                        !window.getSelection()?.toString()) {
                        section.replaceWith(updated);
                        section = updated;
                    }
                }
            } catch {
                // A temporary network failure leaves the last visible result intact.
            }
        }
        if (!leaving && section.dataset.vacancyAssessment === "1") {
            window.setTimeout(refresh, 4000);
        }
    };
    window.setTimeout(refresh, 4000);
});
