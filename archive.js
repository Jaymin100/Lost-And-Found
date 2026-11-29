// Owner: Jacob and Mason
// #/admin/archive — archived items table

export async function renderArchive(container) {

    container.innerHTML = "<h1>Loading archive...</h1>";

    try {

        const authResponse = await fetch("/api/auth/me");
        const authData = await authResponse.json();

        if (!authData.logged_in) {
            location.hash = "#/login";
            return;
        }

        const archiveResponse =
            await fetch("/api/items/archive");

        if (!archiveResponse.ok) {
            throw new Error(
                "Could not load archived items."
            );
        }

        const items =
            await archiveResponse.json();

        container.innerHTML = `
            <div class="admin-dashboard">
                <h1>Archived Items</h1>

                <div id="archive-list"></div>
            </div>
        `;

        const archiveList =
            container.querySelector("#archive-list");

        if (items.length === 0) {

            archiveList.innerHTML =
                "<p>No archived items found.</p>";

            return;
        }

        archiveList.innerHTML =
            items.map(item => `
                <div class="item-card">
                    <h3>${escapeHTML(item.label)}</h3>
                    <p>${escapeHTML(item.description || "")}</p>
                    <p>Type: ${escapeHTML(item.type)}</p>
                    <p>Created: ${escapeHTML(item.created_at || "")}</p>
                    <p>Archived: ${escapeHTML(item.archived_at || "")}</p>
                </div>
            `).join("");

    } catch (error) {

        console.error(error);

        container.innerHTML = `
            <h1>Archive Error</h1>
            <p>${escapeHTML(error.message)}</p>
        `;
    }
}

function escapeHTML(value) {
    return String(value).replace(/[&<>"']/g, character => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[character]);
}