// Owner: Jacob
// #/admin/active — active items table


export async function renderActive(container) {

    container.innerHTML = "<h1>Loading admin dashboard...</h1>";

    try {

        // First, check whether the administrator is logged in
        const authResponse = await fetch("/api/auth/me");

        const authData = await authResponse.json();

        if (!authData.logged_in) {
            location.hash = "#/login";
            return;
        }

        // Administrator is logged in!
        container.innerHTML = `
            <div class="admin-dashboard">

                <h1>Lost and Found Admin Dashboard</h1>

                <p>Welcome, ${authData.username}!</p>

                <button id="logout-button">Logout</button>

                <hr>

                <h2>Active Items</h2>

                <div id="items-list">
                    Loading items...
                </div>

            </div>
        `;

        // Load active items from backend
        const itemsResponse = await fetch("/api/items/active");

        if (itemsResponse.status === 401) {
            location.hash = "#/login";
            return;
        }

        if (!itemsResponse.ok) {
            throw new Error("Could not load active items.");
        }

        const items = await itemsResponse.json();

        const itemsList = container.querySelector("#items-list");

        if (items.length === 0) {

            itemsList.innerHTML = "<p>No active items found.</p>";

        } else {

            itemsList.innerHTML = items.map(item => `
                <div class="item-card">

                    <h3>${escapeHTML(item.label)}</h3>

                    <p>${escapeHTML(item.description || "")}</p>

                    <p>Type: ${escapeHTML(item.type)}</p>

                    <p>Created: ${escapeHTML(item.created_at || "")}</p>

                    ${item.has_photo ? `
                        <img
                            src="/api/items/active/${item.id}/photo"
                            alt="${escapeHTML(item.label)}"
                            class="item-image"
                        >
                    ` : ""}

                    <button
                        class="archive-button"
                        data-id="${item.id}"
                    >
                        Archive
                    </button>

                </div>
            `).join("");

        }

        // Handle archive buttons
        itemsList.querySelectorAll(".archive-button").forEach(button => {

            button.addEventListener("click", async () => {

                const itemId = button.dataset.id;

                if (!confirm("Are you sure you want to archive this item?")) {
                    return;
                }

                const response = await fetch(
                    `/api/items/${itemId}/archive`,
                    { method: "POST" }
                );

                if (!response.ok) {
                    alert("Could not archive item.");
                    return;
                }

                // Refresh the dashboard
                renderActive(container);

            });

        });

        // Handle logout
        container.querySelector("#logout-button")
            .addEventListener("click", async () => {

                await fetch("/api/auth/logout", {
                    method: "POST"
                });

                location.hash = "#/login";

            });

    } catch (error) {

        console.error(error);

        container.innerHTML = `
            <h1>Dashboard Error</h1>
            <p>${escapeHTML(error.message)}</p>
        `;

    }

}


// Prevent database content from being interpreted as HTML
function escapeHTML(value) {
    return String(value).replace(/[&<>"']/g, character => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[character]);
}
