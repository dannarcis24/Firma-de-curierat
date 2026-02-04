const loginTab = document.getElementById("loginTab");
const registerTab = document.getElementById("registerTab");

const loginForm = document.getElementById("loginForm");
const registerForm = document.getElementById("registerForm");

// TAB SWITCH
loginTab.onclick = () => {
    loginTab.classList.add("active");
    registerTab.classList.remove("active");
    loginForm.classList.add("active");
    registerForm.classList.remove("active");
};

registerTab.onclick = () => {
    registerTab.classList.add("active");
    loginTab.classList.remove("active");
    registerForm.classList.add("active");
    loginForm.classList.remove("active");
};

// LOGIN REQUEST (backend Python)
loginForm.addEventListener("submit", async (e) => {
    e.preventDefault();

    let email = document.getElementById("loginEmail").value.trim();
    let password = document.getElementById("loginPassword").value;

    let error = "";

    // Verificare email
    if (!/^[^@]+@[^@]+\.com$/.test(email)) {
        error = "Email invalid! Trebuie să fie de tip *@*.com";
    }
    // Verificare parola minim 8 caractere (optional)
    else if (password.length < 8) {
        error = "Parola trebuie să aibă minim 8 caractere!";
    }

    if (error) {
        document.getElementById("loginMessage").textContent = error;
        return; // nu trimite formularul
    }

    // Trimite la server
    let response = await fetch("http://localhost:5000/login", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ email, password })
    });

    let result = await response.json();
    document.getElementById("loginMessage").textContent = result.message;

    // Redirecționare dacă autentificare reușită
    if (result.success) {
        // Salvăm datele imediat
        localStorage.setItem("nume_utilizator", result.nume_utilizator);
        localStorage.setItem("email", email); 
        localStorage.setItem("rol", result.rol);

        // Forțăm o mică întârziere sau verificăm scrierea înainte de redirect
        console.log("Date salvate pentru:", localStorage.getItem("email"));
        
        if (result.rol === "ADMIN") {
            window.location.href = "admin_dashboard.html";
        } else {
            window.location.href = "operator_dashboard.html";
        }
    }
});


// REGISTER REQUEST (backend Python)
registerForm.addEventListener("submit", async (e) => {
    e.preventDefault();

    let username = document.getElementById("regUsername").value.trim();
    let email = document.getElementById("regEmail").value.trim();
    let password = document.getElementById("regPassword").value;

    // Mesaj de eroare
    let error = "";

    // Nume utilizator - cel puțin o literă
    if (!/[A-Za-z]/.test(username)) {
        error = "Numele utilizator trebuie să conțină cel puțin o literă!";
    }
    // Email - format *@*.com
    else if (!/^[^@]+@[^@]+\.com$/.test(email)) {
        error = "Email invalid! Trebuie să fie de tip *@*.com";
    }
    // Parola
    else if (password.length < 8 
             || !/[A-Z]/.test(password)
             || !/[a-z]/.test(password)
             || !/[0-9]/.test(password)) {
        error = "Parola trebuie să aibă minim 8 caractere, o literă mare, o literă mică și o cifră!";
    }

    if (error) {
        document.getElementById("registerMessage").textContent = error;
        return; // nu trimite formularul
    }

    // Dacă toate sunt corecte, trimite la server
    let response = await fetch("http://localhost:5000/register", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ username, email, password })
    });

    let result = await response.json();
    document.getElementById("registerMessage").textContent = result.message;

    // Dacă contul a fost creat cu succes, facem login automat (redirecționare)
    if (result.success) {
        localStorage.setItem("nume_utilizator", username);
        localStorage.setItem("email", email);
        localStorage.setItem("rol", "OPERATOR"); // Rolul implicit conform backend-ului 

        if (result.rol === "ADMIN") {
            window.location.href = "admin_dashboard.html";
        } else {
            window.location.href = "operator_dashboard.html";
        }
    }
});