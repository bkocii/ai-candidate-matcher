document.addEventListener("DOMContentLoaded", () => {
    const editor = document.getElementById("correct-profile");
    if (!editor) return;

    const openEditor = () => {
        editor.open = true;
        editor.scrollIntoView({ block: "start" });
        const field = editor.querySelector(
            'textarea, input:not([type="hidden"]), select'
        );
        if (field) field.focus({ preventScroll: true });
    };

    document.querySelectorAll('a[href="#correct-profile"]').forEach((link) => {
        link.addEventListener("click", (event) => {
            event.preventDefault();
            if (window.location.hash !== "#correct-profile") {
                window.history.pushState(null, "", "#correct-profile");
            }
            openEditor();
        });
    });

    const openHashTarget = () => {
        if (window.location.hash === "#correct-profile") openEditor();
    };
    window.addEventListener("hashchange", openHashTarget);
    openHashTarget();
});
