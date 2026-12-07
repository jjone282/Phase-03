async function postJSON(url, body = {}) {
    const response = await fetch(url, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
    });
    const data = await response.json();
    return { ok: response.ok, data };
}

function showResults(result, labelId) {
    const label = document.getElementById(labelId);
    if (result.ok) {
        label.textContent = result.data.results;
        label.style.color = "black";

    } else {
        label.textContent = result.data.error;
        label.style.color = "#b00020";
    }
}

async function searchAir(mode) {
    const result = await postJSON("/search/air", {
        mode: mode,
        state: document.getElementById("aq_state").value,
        year: document.getElementById("aq_year").value,
    });
    showResults(result, "aq_result");

}

document.getElementById("aq_button_state").addEventListener("click", () => searchAir("state"));
document.getElementById("aq_button_year").addEventListener("click", () => searchAir("year"));
document.getElementById("aq_button_all").addEventListener("click", () => searchAir("both"));

async function searchChronic(mode) {
    const result = await postJSON("/search/chronic", {
        mode: mode,
        state: document.getElementById("cd_state").value,
        start_year: document.getElementById("cd_startyear").value,
        end_year: document.getElementById("cd_endyear").value,
        topic: document.getElementById("cd_topic").value,
    });
    showResults(result, "cd_result");
}

document.getElementById("cd_button_state").addEventListener("click", () => searchChronic("state"));
document.getElementById("cd_button_year").addEventListener("click", () => searchChronic("year"));
document.getElementById("cd_button_topic").addEventListener("click", () => searchChronic("topic"));
document.getElementById("cd_button_all").addEventListener("click", () => searchChronic("all"));