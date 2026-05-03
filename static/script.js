async function load() {
    const res = await fetch("/events");
    const data = await res.json();

    const div = document.getElementById("events");
    if (!div) return;

    div.innerHTML = "";

    // detect if admin page
    const isAdmin = window.location.pathname.includes("admin");

    data.forEach(e => {
        div.innerHTML += `
            <div class="card">
                <h3>${e.title}</h3>
                <p>${e.description}</p>
                <small>${e.date}</small>

                ${
                    isAdmin
                    ? `
                    <form method="post" action="/delete-event">
                        <input type="hidden" name="event_id" value="${e.id}">
                        <button type="submit">Delete</button>
                    </form>
                    `
                    : `
                    <button onclick="goToRegister(${e.id})">Register</button>
                    `
                }
            </div>
        `;
    });
}

function goToRegister(id) {
    window.location.href = "/register-event/" + id;
}

window.onload = load;

async function registerEvent(id) {
    const res = await fetch("/register-event", {
        method: "POST",
        headers: {
            "Content-Type": "application/x-www-form-urlencoded"
        },
        body: "event_id=" + id
    });

    const data = await res.json();
    alert(data.message);
}

async function loadStats() {
    const res = await fetch("/admin-stats");
    const data = await res.json();

    const div = document.getElementById("stats");
    if (!div) return;

    div.innerHTML = "";

    data.forEach(e => {
        div.innerHTML += `
            <div class="card">
                <h3>${e.title}</h3>
                <p>Registrations: ${e.count}</p>
            </div>
        `;
    });
}

window.onload = () => {
    load();
    loadStats();
};