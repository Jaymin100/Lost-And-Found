// Owner: Jacob and Mason
// #/ — guest summary page

export function renderGuest(container) {

    container.innerHTML = `
        <div class="top-banner">

            <div class="top-of-top-banner">
                <p>myHuskyNet</p>
                <p>Directory</p>
                <p>Campus Map</p>
                <p>Events & Calendars</p>
                <p>Library</p>
                <p>Technology</p>
                <p>Support St. Cloud State</p>
                <p>News</p>
                <p>Campus Safety</p>
                <p class="other">Information for</p>
            </div>

            <div class="banner-content">
                <img src="/logo.svg" alt="St. Cloud State Logo">
                <h2>About Us</h2>
                <h2>Admissions</h2>
                <h2>Academics</h2>
                <h2>Campus Life</h2>
                <h2>Athletics & Recreation</h2>
            </div>

        </div>

        <div class="reader-layout">

            <aside class="sidebar">

                <label for="search">Search</label>
                <input type="text" id="search" placeholder="Search...">

                <h3>Status</h3>

                <select id="status">
                    <option value="">All Statuses</option>
                    <option value="lost">Lost</option>
                    <option value="found">Found</option>
                    <option value="claimed">Claimed</option>
                </select>

                <h3>Type</h3>

                <select id="type">
                    <option value="">All Types</option>
                </select>

            </aside>

            <main class="items-container">

                <h1>Lost and Found Items</h1>

                <div id="items-grid" class="items-grid">
                    Loading items...
                </div>

            </main>

        </div>
    `;

    async function loadItemTypes() {

        try {

            const response =
                await fetch("/api/item-types");

            if (!response.ok) {
                throw new Error(
                    "Failed to load item types"
                );
            }

            const types =
                await response.json();

            const dropdown =
                container.querySelector("#type");

            types.forEach(type => {

                const option =
                    document.createElement("option");

                option.value = type;
                option.textContent = type;

                dropdown.appendChild(option);
            });

        } catch (error) {

            console.error(
                "Error loading item types:",
                error
            );
        }
    }

    async function loadItems() {

        try {

            const response =
                await fetch("/api/public/items");

            if (!response.ok) {
                throw new Error(
                    "Unable to load items."
                );
            }

            const items =
                await response.json();

            const grid =
                container.querySelector("#items-grid");

            if (items.length === 0) {

                grid.innerHTML =
                    "<p>No items currently available.</p>";

                return;
            }

            grid.innerHTML =
                items.map(item => `
                    <div class="item-card">
                        <h3>${item.label}</h3>
                    </div>
                `).join("");

        } catch (error) {

            console.error(error);

            container.querySelector("#items-grid")
                .innerHTML =
                "<p>Unable to load items.</p>";
        }
    }

    // Start loading data

    loadItemTypes();
    loadItems();
}