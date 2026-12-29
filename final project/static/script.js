document.addEventListener("DOMContentLoaded", () => {
    // --- Watch Tracker instant toggle (no page reload) ---
    const trackerForms = document.querySelectorAll('form[action^="/tracker/toggle/"]');

    trackerForms.forEach((form) => {
        form.addEventListener("submit", async (e) => {
            e.preventDefault();

            const btn = form.querySelector("button");
            const row = form.closest("tr");
            const formData = new FormData(form);

            const response = await fetch(form.action, {
                method: "POST",
                body: formData,
                headers: {
                    "X-Requested-With": "fetch",
                },
            });

            if (!response.ok) {
                form.submit();
                return;
            }

            const data = await response.json();

            if (data.completed) {
                row.classList.add("table-success");
                btn.className = "btn btn-sm btn-success fw-bold";
                btn.innerHTML = "&check; Completed";
            } else {
                row.classList.remove("table-success");
                btn.className = "btn btn-sm btn-outline-dark";
                btn.textContent = "Mark Complete";
            }

            const progressText = document.querySelector(
                ".progress-summary");
            const progressBar = document.querySelector(".progress-bar");
            if (progressText) {
                progressText.textContent =
                    `${data.completed_count} / ${data.total_arcs} arcs (${data.progress_pct}%)`;
            }
            if (progressBar) {
                progressBar.style.width = `${data.progress_pct}%`;
                progressBar.textContent = data.progress_pct > 5 ?
                    `${data.progress_pct}%` : "";
            }
        });
    });

    // --- Character Bookmarks instant toggle (no page reload) ---
    const bookmarkForms = document.querySelectorAll(".bookmark-form");

    bookmarkForms.forEach((form) => {
        form.addEventListener("submit", async (e) => {
            e.preventDefault();

            const btn = form.querySelector("button");

            const response = await fetch(form.action, {
                method: "POST",
                headers: {
                    "X-Requested-With": "fetch",
                },
            });

            if (!response.ok) {
                form.submit();
                return;
            }

            const data = await response.json();

            if (data.bookmarked) {
                btn.className = "btn btn-sm btn-warning fw-bold";
                btn.innerHTML = "&starf; Saved";
            } else {
                btn.className = "btn btn-sm btn-outline-secondary";
                btn.innerHTML = "&star; Save";
            }
        });
    });
});
