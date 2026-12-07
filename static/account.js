
async function postJSON(url, body = {}) {
    const response = await fetch(url, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
    });

    const data = await response.json();

    return { ok: response.ok, data };
}

function showMessage(labelId, text, isError) {
    const label = document.getElementById(labelId);
    label.textContent = text;
    label.style.color = isError ? "#b00020" : "#2e7d32";
}


function handleResult(result, labelId) {
    if (result.ok) {
        showMessage(labelId, result.data.message, false);
        if (result.data.redirect) window.location.href = result.data.redirect;
    } else {
        showMessage(labelId, result.data.error, true);
    }
}


const signinButton = document.getElementById("signin_button");
if (signinButton) {
    signinButton.addEventListener("click", async () => {
        const result = await postJSON("/login", {
            email: document.getElementById("si_email").value,
            password: document.getElementById("si_password").value,
        });
        handleResult(result, "si_message");
    });
}

const signupButton = document.getElementById("sup_button");
if (signupButton) {
    signupButton.addEventListener("click", async () => {
        const result = await postJSON("/signup", {
            username: document.getElementById("su_username").value,
            password: document.getElementById("su_password").value,
            email: document.getElementById("su_email").value,
            state: document.getElementById("su_state").value,
        });

        handleResult(result, "su_message");

    });
}

const updateButton = document.getElementById("update_button");
if (updateButton) {

    updateButton.addEventListener("click", async () => {
        const result = await postJSON("/account/update", {
            state: document.getElementById("acct_state").value,
        });
        handleResult(result, "update_message");

        if (result.ok) {
            document.getElementById("acct_current_state").textContent =
                "Home state: "+ result.data.state_name;
        }
    });
}

const logoutButton = document.getElementById("logout_button");
if (logoutButton) {
    logoutButton.addEventListener("click", async () => {
        const result = await postJSON("/logout");
        handleResult(result,"delete_message");
    });
}

const deleteButton = document.getElementById("delete_button");
if (deleteButton) {
    deleteButton.addEventListener("click", async () => {
        if (!confirm("Are you sure you want to delete your account?")) return;
        const result = await postJSON("/account/delete");
        handleResult(result,"delete_message");
    });
}