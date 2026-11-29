const API_URL = "http://localhost:5000/api";

async function loadItemTypes() {
    try {
        const response = await fetch(`${API_URL}/item-types`);
        if (!response.ok) {
            throw new Error("Could not load item types");
        }

        const types = await response.json();

        const dropdown = document.getElementById("type");
        types.forEach(type => {
            const option = document.createElement("option");

            option.value = type;
            option.textContent = type;

            dropdown.appendChild(option);
        });
    } catch (error) {
        console.error(error);
    }
}

async function loadItems() {
    const container = document.getElementById("items-container");
    try {
        const response = await fetch(`${API_URL}/items/active`, {
            credentials: "include"
        });

        if (!response.ok) {
            throw new Error(
                response.status === 401
                    ? "Please log in to view items."
                    : "Could not load items."
            );
        }
        const items = await response.json();

        displayItems(items);

    } catch (error) {
        container.textContent = error.message;
        console.error(error);
    }
}

function displayItems(items) {
    const container = document.getElementById("items-container");
    container.innerHTML = "";

    if (items.length === 0) {
        container.textContent = "No items found.";
        return;
    }
    items.forEach(item => {
        const card = document.createElement("div");
        card.classList.add("item-card");

        const title = document.createElement("h3");
         title.textContent = item.label;

        const description = document.createElement("p");
        description.textContent = item.description;

        const type = document.createElement("p");
        type.textContent = "Type: " + item.type;

        card.append(title, description, type);

        container.appendChild(card);
    });
}

loadItemTypes();
loadItems();