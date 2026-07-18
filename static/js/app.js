document.addEventListener("DOMContentLoaded", () => {
    const sidebar = document.querySelector("#sidebar");
    const menuButton = document.querySelector("#menuButton");
    const scrim = document.querySelector("#sidebarScrim");

    const closeMenu = () => {
        sidebar?.classList.remove("open");
        scrim?.classList.remove("show");
        menuButton?.setAttribute("aria-expanded", "false");
    };

    menuButton?.addEventListener("click", () => {
        const open = sidebar?.classList.toggle("open");
        scrim?.classList.toggle("show", Boolean(open));
        menuButton.setAttribute("aria-expanded", String(Boolean(open)));
    });
    scrim?.addEventListener("click", closeMenu);
    window.addEventListener("keydown", (event) => {
        if (event.key === "Escape") closeMenu();
    });

    document.querySelectorAll(".message-close").forEach((button) => {
        button.addEventListener("click", () => button.closest(".message")?.remove());
    });
    window.setTimeout(() => {
        document.querySelectorAll(".message").forEach((message) => message.remove());
    }, 5500);

    document.querySelectorAll(".filters select").forEach((select) => {
        select.addEventListener("change", () => select.form?.requestSubmit());
    });
});
