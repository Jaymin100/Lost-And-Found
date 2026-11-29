// Owner: Jacob and Mason
// #/admin/add — photo picker, label, description, type dropdown, Save

//export function renderAddItem(container) {
  // TODO: check GET /api/auth/me, redirect to #/login if not logged in
  // TODO: render form, shrink photo via canvas, POST /api/items
//}

export async function renderAddItem(container) {

    try {

        const authResponse = await fetch("/api/auth/me");
        const authData = await authResponse.json();

        if (!authData.logged_in) {
            location.hash = "#/login";
            return;
        }

        container.innerHTML = `
            <div class="admin-dashboard">

                <h1>Add Found Item</h1>

                <form id="add-item-form">

                    <label for="label">Label</label>
                    <input
                        type="text"
                        id="label"
                        maxlength="100"
                        required
                    >

                    <label for="description">Description</label>
                    <textarea
                        id="description"
                        rows="4"
                    ></textarea>

                    <label for="type">Type</label>
                    <select id="type"></select>

                    <label for="photo">Photo</label>
                    <input
                        type="file"
                        id="photo"
                        accept="image/jpeg,image/png,image/webp"
                    >

                    <button type="submit">
                        Save Item
                    </button>

                    <p id="message"></p>

                </form>

            </div>
        `;

        const form = container.querySelector("#add-item-form");
        const typeDropdown = container.querySelector("#type");
        const message = container.querySelector("#message");

        // Load allowed item types
        try {

            const typeResponse =
                await fetch("/api/item-types");

            if (!typeResponse.ok) {
                throw new Error(
                    "Unable to load item types."
                );
            }

            const types =
                await typeResponse.json();

            types.forEach(type => {

                const option =
                    document.createElement("option");

                option.value = type;
                option.textContent = type;

                typeDropdown.appendChild(option);
            });

        } catch (error) {

            console.error(error);

            message.textContent =
                "Unable to load item types.";
        }

        form.addEventListener(
            "submit",
            async event => {

                event.preventDefault();

                message.textContent = "";

                const label =
                    container.querySelector("#label")
                        .value.trim();

                const description =
                    container.querySelector("#description")
                        .value.trim();

                const type =
                    container.querySelector("#type")
                        .value;

                const photoFile =
                    container.querySelector("#photo")
                        .files[0];

                let photo = null;

                if (photoFile) {
                    photo =
                        await resizePhoto(photoFile);
                }

                try {

                    const response =
                        await fetch("/api/items", {

                            method: "POST",

                            headers: {
                                "Content-Type":
                                    "application/json"
                            },

                            body: JSON.stringify({
                                label,
                                description,
                                type,
                                photo
                            })
                        });

                    const data =
                        await response.json();

                    if (!response.ok) {
                        throw new Error(
                            data.error ||
                            "Failed to create item."
                        );
                    }

                    message.textContent =
                        "Item created successfully.";

                    form.reset();

                } catch (error) {

                    console.error(error);

                    message.textContent =
                        error.message;
                }
            }
        );
    } catch (error) {

        console.error(error);

        location.hash = "#/login";
    }
}

function resizePhoto(file) {

    return new Promise(resolve => {

        const reader =
            new FileReader();

        reader.onload = event => {

            const image =
                new Image();

            image.onload = () => {

                const canvas =
                    document.createElement("canvas");

                const maxWidth = 800;

                const ratio =
                    Math.min(
                        1,
                        maxWidth / image.width
                    );

                canvas.width =
                    image.width * ratio;

                canvas.height =
                    image.height * ratio;

                const context =
                    canvas.getContext("2d");

                context.drawImage(
                    image,
                    0,
                    0,
                    canvas.width,
                    canvas.height
                );

                resolve(
                    canvas.toDataURL(
                        "image/jpeg",
                        0.8
                    )
                );
            };

            image.src =
                event.target.result;
        };

        reader.readAsDataURL(file);
    });
}
