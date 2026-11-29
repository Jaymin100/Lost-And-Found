// Owner: Jacob
// #/login — username + password form


export function renderLogin(container) {

    container.innerHTML = `

        <div class="login-container">

            <h1>Lost and Found Admin</h1>

            <h2>Administrator Login</h2>

            <form id="login-form">

                <label for="username">Username</label>

                <input
                    type="text"
                    id="username"
                    placeholder="Enter username"
                    required
                >

                <label for="password">Password</label>

                <input
                    type="password"
                    id="password"
                    placeholder="Enter password"
                    required
                >

                <button type="submit" id="login-button">
                    Login
                </button>

                <p id="login-error"></p>

            </form>

        </div>

    `;


    // Get form elements

    const form = container.querySelector("#login-form");
    const errorMessage = container.querySelector("#login-error");
    const loginButton = container.querySelector("#login-button");


    // Handle login submission

    form.addEventListener("submit", async (event) => {

        event.preventDefault();

        errorMessage.textContent = "";
        loginButton.disabled = true;
        loginButton.textContent = "Logging in...";

        const username = container.querySelector("#username").value;
        const password = container.querySelector("#password").value;

        try {

            const response = await fetch("/api/auth/login", {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    username: username,
                    password: password
                })

            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || "Login failed.");
            }

            // Login successful!
            location.hash = "#/admin/active";

        } catch (error) {

            errorMessage.textContent = error.message;

        } finally {

            loginButton.disabled = false;
            loginButton.textContent = "Login";

        }

    });

}
