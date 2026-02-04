const HEADERS = { "Content-Type": "application/json", "Role": "ADMIN" };

document.addEventListener("DOMContentLoaded", async () => {
    await loadCurieriTable();
    await loadDepoziteTable();
    await loadMasiniTable();
    await loadOrarTable();
    await loadCurieriMasiniOptions();
});

// Funcție logout
function logout() {
    // Șterge datele de autentificare
    localStorage.removeItem("email");
    
    // Redirecționează la pagina de login
    window.location.href = "index.html";
}

// Atașează evenimentul click
document.getElementById('logoutBtn').addEventListener('click', logout);

window.addEventListener("DOMContentLoaded", async () => {
    const adminNameSpan = document.getElementById("adminName");
    const email = localStorage.getItem("email");
    const rol = localStorage.getItem("rol");

    if (!email || rol !== "ADMIN") {
        alert("Nu ești logat sau nu ai rolul corect!");
        window.location.href = "index.html";
        return;
    }

    try {
        const response = await fetch("http://localhost:5000/admin/me", {
            method: "GET",
            headers: {
                "Content-Type": "application/json",
                "Email": email
            }
        });

        const data = await response.json();

        if (data.success) {
            adminNameSpan.textContent = data.nume_utilizator;
        } else {
            console.error(data.error);
            adminNameSpan.textContent = "Admin";
        }
    } catch (err) {
        console.error("Eroare la obținerea numelui utilizator:", err);
        adminNameSpan.textContent = "Admin";
    }
});

function schimbaTabel() {
    document.querySelectorAll(".tabel").forEach(t => t.style.display="none");
    const v = document.getElementById("tabelSelect").value;
    if(v) document.getElementById(v).style.display="block";
}
document.addEventListener("DOMContentLoaded", () => {
    document.getElementById("tabelSelect").value = "curieri";
    schimbaTabel();
});

// ===== CURIERI =====
async function loadCurieriTable() {
    const tbody = document.getElementById("curieriTableBody");
    const statusBox = document.getElementById("curieriTableStatus");

    tbody.innerHTML = "";
    statusBox.textContent = "";

    try {
        const res = await fetch("http://localhost:5000/admin/curieri", {
            headers: HEADERS
        });

        const json = await res.json();

        if (!json.success) {
            statusBox.textContent = "❌ Nu s-au putut încărca curierii";
            statusBox.style.color = "red";
            return;
        }

        const curieri = json.curieri || [];

        if (curieri.length === 0) {
            statusBox.textContent = "ℹ️ Nu există curieri";
            statusBox.style.color = "gray";
            return;
        }

        curieri.forEach(c => {
            const tr = document.createElement("tr");

            // Adresa concatenată într-un singur string
            const adresa = `${c.judet}, ${c.oras}, ${c.strada} ${c.numar}, ${c.cod_postal}`;

            tr.innerHTML = `
                <td>${c.nume}</td>
                <td>${c.prenume}</td>
                <td>${c.cnp}</td>
                <td>${c.telefon}</td>
                <td>${formatDate(c.data_nasterii)}</td>
                <td>${formatDate(c.data_angajarii)}</td>
                <td>${c.zona}</td>
                <td>${adresa}</td>
                <td>${c.depozit}</td>
            `;

            tbody.appendChild(tr);
        });

    } catch (err) {
        statusBox.textContent = "❌ Eroare server: " + err.message;
        statusBox.style.color = "red";
    }
}

function formatDate(d) {
    return new Date(d).toISOString().slice(0,10);
}

async function addCurier() {
    const curierStatus = document.getElementById("curierStatus");

    const data = {
        nume: c_nume.value,
        prenume: c_prenume.value,
        cnp: c_cnp.value,
        telefon: c_tel.value,
        data_nasterii: c_nastere.value,
        data_angajarii: c_angajare.value,
        zona_activitate: c_zona.value,
        nume_depozit: c_depozit.value,
        judet: c_judet.value,
        oras: c_oras.value,
        cod_postal: c_cod.value,
        strada: c_strada.value,
        numar: parseInt(c_numar.value)
    };

    try {
        const res = await fetch("http://localhost:5000/admin/curieri", {
            method: "POST",
            headers: HEADERS,
            body: JSON.stringify(data)
        });

        const json = await res.json();

        if (!json.success) {
            curierAddStatus.textContent = "❌ Eroare: " + (json.error || "Date invalide");
            curierAddStatus.style.color = "red";
        } else {
            curierAddStatus.textContent = "✅ Curier și adresa adăugate cu succes!";
            curierAddStatus.style.color = "green";
            // Golește inputurile
            c_nume.value = "";
            c_prenume.value = "";
            c_cnp.value = "";
            c_tel.value = "";
            c_nastere.value = "";
            c_angajare.value = "";
            c_zona.value = "";
            c_depozit.value = "";
            c_judet.value = "";
            c_oras.value = "";
            c_cod.value = "";
            c_strada.value = "";
            c_numar.value = "";

            loadCurieriTable();
        }

    } catch (err) {
        curierAddStatus.textContent = "❌ Eroare server: " + err.message;
        curierAddStatus.style.color = "red";
    }
}

async function findCurier() {
    const curierStatus = document.getElementById("curierStatus");

    const nume = mc_nume.value;
    const prenume = mc_prenume.value;

    if (!nume || !prenume) {
        curierFindStatus.textContent = "❌ Introdu nume și prenume!";
        curierFindStatus.style.color = "red";
        return;
    }

    try {
        const res = await fetch(
            `http://localhost:5000/admin/curieri/find?nume=${encodeURIComponent(nume)}&prenume=${encodeURIComponent(prenume)}`,
            {
                method: "GET",
                headers: HEADERS 
            }
            );

        const json = await res.json();

        if (!json.success) {
            curierFindStatus.textContent = "❌ " + (json.error || "Curier inexistent");
            curierFindStatus.style.color = "red";
        } else {
            curierFindStatus.textContent = "✅ Curier găsit!";
            curierFindStatus.style.color = "green";
            // Populează toate câmpurile
            mc_nume_edit.value = json.curier.nume;
            mc_prenume_edit.value = json.curier.prenume;
            mc_cnp.value = json.curier.cnp;
            mc_tel.value = json.curier.telefon;
            mc_nastere.value = new Date(json.curier.data_nasterii).toISOString().slice(0,10);
            mc_angajare.value = new Date(json.curier.data_angajarii).toISOString().slice(0,10);
            mc_zona.value = json.curier.zona_activitate;

            mc_judet.value = json.curier.adresa.judet;
            mc_oras.value = json.curier.adresa.oras;
            mc_cod.value = json.curier.adresa.cod_postal;
            mc_strada.value = json.curier.adresa.strada;
            mc_numar.value = json.curier.adresa.numar;

            mc_depozit.value = json.curier.depozit;

            window.curierIdToUpdate = json.curier.id_curier;
        }
    } catch (err) {
        curierFindStatus.textContent = "❌ Eroare server: " + err.message;
        curierFindStatus.style.color = "red";
    }
}

async function updateCurier() {
    const curierStatus = document.getElementById("curierStatus");

    if (!window.curierIdToUpdate) {
        curierUpdateStatus.textContent = "❌ Mai întâi caută curierul!";
        curierUpdateStatus.style.color = "red";
        return;
    }

    const data = {
        nume: mc_nume_edit.value,
        prenume: mc_prenume_edit.value,
        cnp: mc_cnp.value,
        telefon: mc_tel.value,
        data_nasterii: mc_nastere.value,
        data_angajarii: mc_angajare.value,
        zona_activitate: mc_zona.value,
        judet: mc_judet.value,
        oras: mc_oras.value,
        cod_postal: mc_cod.value,
        strada: mc_strada.value,
        numar: parseInt(mc_numar.value),
        nume_depozit: mc_depozit.value
    };

    try {
        const res = await fetch(`http://localhost:5000/admin/curieri/${window.curierIdToUpdate}`, {
            method: "PUT",
            headers: HEADERS,
            body: JSON.stringify(data)
        });

        const json = await res.json();

        if(json.success){
            curierUpdateStatus.textContent = "✅ Curier modificat cu succes!";
            curierUpdateStatus.style.color = "green";

            // Golește câmpurile
            mc_nume.value = mc_nume_edit.value = "";
            mc_prenume.value = mc_prenume_edit.value = "";
            mc_cnp.value = "";
            mc_tel.value = "";
            mc_nastere.value = "";
            mc_angajare.value = "";
            mc_zona.value = "";
            mc_judet.value = "";
            mc_oras.value = "";
            mc_cod.value = "";
            mc_strada.value = "";
            mc_numar.value = "";
            mc_depozit.value = "";

            window.curierIdToUpdate = null;
            loadCurieriTable();
        } else {
            curierUpdateStatus.textContent = "❌ Eroare: " + (json.error || "Date invalide");
            curierUpdateStatus.style.color = "red";
        }
    } catch (err) {
        curierUpdateStatus.textContent = "❌ Eroare server: " + err.message;
        curierUpdateStatus.style.color = "red";
    }
}

async function deleteCurierRedirect() {
    const curierStatus = document.getElementById("curierStatus");

    const data = {
        nume_de_sters: redir_del_nume.value,
        prenume_de_sters: redir_del_prenume.value,
        nume_redir: redir_to_nume.value,
        prenume_redir: redir_to_prenume.value
    };

    try {
        const res = await fetch("http://localhost:5000/admin/curieri/redirect_delete", {
            method: "POST",
            headers: HEADERS,
            body: JSON.stringify(data)
        });
        const json = await res.json();

        if(json.success){
            curierDelStatus.textContent = "✅ Curier șters și comenzile redirecționate!";
            curierDelStatus.style.color = "green";

            // Golește input-urile aici, după ce ștergerea e confirmată
            redir_del_nume.value = "";
            redir_del_prenume.value = "";
            redir_to_nume.value = "";
            redir_to_prenume.value = "";

            loadCurieriTable();
        } else {
            curierDelStatus.textContent = "❌ Eroare: " + (json.error || "Date invalide");
            curierDelStatus.style.color = "red";
        }
    } catch (err) {
        curierDelStatus.textContent = "❌ Eroare server: " + err.message;
        curierDelStatus.style.color = "red";
    }
}

// ===== DEPOZITE =====
async function loadDepoziteTable() {
    const tbody = document.getElementById("depoziteTableBody");
    const statusBox = document.getElementById("depozitTableStatus");

    tbody.innerHTML = "";
    statusBox.textContent = "";

    try {
        const res = await fetch("http://localhost:5000/admin/depozite", {
            headers: HEADERS
        });

        const json = await res.json();

        if (!json.success) {
            statusBox.textContent = "❌ Nu s-au putut încărca depozitele";
            statusBox.style.color = "red";
            return;
        }

        const depozite = json.depozite || []; 

        if (depozite.length === 0) {
            statusBox.textContent = "ℹ️ Nu există depozite";
            statusBox.style.color = "gray";
            return;
        }

        depozite.forEach(d => {
            const tr = document.createElement("tr");

            tr.innerHTML = `
                <td>${d.nume}</td>
                <td>${d.capacitate}</td>
                <td>${d.status}</td>
                <td>${d.judet}, ${d.oras}, ${d.strada} ${d.numar}, ${d.cod_postal}</td>
            `;

            tbody.appendChild(tr);
        });

    } catch (err) {
        statusBox.textContent = "❌ Eroare server: " + err.message;
        statusBox.style.color = "red";
    }
}

async function addDepozit() {
    const statusBox = document.getElementById("depozitAddStatus");

    const data = {
        nume: d_nume.value,
        capacitate: parseInt(d_cap.value),
        status: d_status.value,
        judet: d_judet.value,
        oras: d_oras.value,
        cod_postal: d_cod.value,
        strada: d_strada.value,
        numar: parseInt(d_numar.value)
    };

    try {
        const res = await fetch("http://localhost:5000/admin/depozite", {
            method: "POST",
            headers: HEADERS,
            body: JSON.stringify(data)
        });

        const json = await res.json();

        if (!json.success) {
            depozitAddStatus.textContent = "❌ Eroare: " + json.error;
            depozitAddStatus.style.color = "red";
        } else {
            depozitAddStatus.textContent = "✅ Depozit adăugat cu succes!";
            depozitAddStatus.style.color = "green";
            // reset inputs
            d_nume.value = "";
            d_cap.value = "";
            d_status.value = "DESCHIS";
            d_judet.value = "";
            d_oras.value = "";
            d_cod.value = "";
            d_strada.value = "";
            d_numar.value = "";

            loadDepoziteTable();
        }
    } catch (err) {
        depozitAddStatus.textContent = "❌ Eroare server: " + err.message;
        depozitAddStatus.style.color = "red";
    }
}

async function findDepozit() {
    const nume = md_nume.value;
    if (!nume) {
        depozitFindStatus.textContent = "❌ Introdu nume depozit!";
        depozitFindStatus.style.color = "red";
        return;
    }

    try {
        const res = await fetch(
            `http://localhost:5000/admin/depozite/find?nume=${encodeURIComponent(nume)}`,
            { headers: HEADERS }
        );
        const json = await res.json();

        if (!json.success) {
            depozitFindStatus.textContent = "❌ " + (json.error || "Depozit inexistent");
            depozitFindStatus.style.color = "red";
        } else {
            depozitFindStatus.textContent = "✅ Depozit găsit!";
            depozitFindStatus.style.color = "green";

            const d = json.depozit;

            md_nume_edit.value = d.nume;
            md_cap.value = d.capacitate;
            md_status.value = d.status;

            md_judet.value = d.adresa.judet;
            md_oras.value = d.adresa.oras;
            md_cod.value = d.adresa.cod_postal;
            md_strada.value = d.adresa.strada;
            md_numar.value = d.adresa.numar;

            window.depozitIdToUpdate = d.id_depozit;
        }
    } catch (err) {
        depozitFindStatus.textContent = "❌ Eroare server: " + err.message;
        depozitFindStatus.style.color = "red";
    }
}

async function updateDepozit() {
    if (!window.depozitIdToUpdate) {
        depozitUpdateStatus.textContent = "❌ Mai întâi caută depozitul!";
        depozitUpdateStatus.style.color = "red";
        return;
    }

    const data = {
        nume: md_nume_edit.value,
        capacitate: parseInt(md_cap.value),
        status: md_status.value,
        judet: md_judet.value,
        oras: md_oras.value,
        cod_postal: md_cod.value,
        strada: md_strada.value,
        numar: parseInt(md_numar.value)
    };

    try {
        const res = await fetch(`http://localhost:5000/admin/depozite/${window.depozitIdToUpdate}`, {
            method: "PUT",
            headers: HEADERS,
            body: JSON.stringify(data)
        });

        const json = await res.json();

        if (json.success) {
            depozitUpdateStatus.textContent = "✅ Depozit modificat cu succes!";
            depozitUpdateStatus.style.color = "green";

            // curățare câmpuri
            md_nume.value = md_nume_edit.value = "";
            md_cap.value = "";
            md_status.value = "DESCHIS";
            md_judet.value = "";
            md_oras.value = "";
            md_cod.value = "";
            md_strada.value = "";
            md_numar.value = "";

            window.depozitIdToUpdate = null;

            loadDepoziteTable(); // refresh tabel
        } else {
            depozitUpdateStatus.textContent = "❌ Eroare: " + (json.error || "Date invalide");
            depozitUpdateStatus.style.color = "red";
        }
    } catch (err) {
        depozitUpdateStatus.textContent = "❌ Eroare server: " + err.message;
        depozitUpdateStatus.style.color = "red";
    }
}

async function deleteDepozitRedirect() {
    const data = {
        nume_de_sters: redir_del_dep.value,
        nume_redir: redir_to_dep.value
    };

    try {
        const res = await fetch("http://localhost:5000/admin/depozite/redirect_delete", {
            method: "POST",
            headers: HEADERS,
            body: JSON.stringify(data)
        });
        const json = await res.json();

        if(json.success){
            depozitDelStatus.textContent = "✅ Depozit șters, curieri redirecționați și tranzit curățat!";
            depozitDelStatus.style.color = "green";

            // golește input-urile
            redir_del_dep.value = "";
            redir_to_dep.value = "";

            loadDepoziteTable();
            loadCurieriTable();
        } else {
            depozitDelStatus.textContent = "❌ Eroare: " + (json.error || "Date invalide");
            depozitDelStatus.style.color = "red";
        }
    } catch (err) {
        depozitDelStatus.textContent = "❌ Eroare server: " + err.message;
        depozitDelStatus.style.color = "red";
    }
}

async function loadMasiniTable() {
    const tbody = document.getElementById("masiniTableBody");
    const statusBox = document.getElementById("masinaTableStatus");

    tbody.innerHTML = "";
    statusBox.textContent = "";

    try {
        const res = await fetch("http://localhost:5000/admin/masini", {
            headers: HEADERS
        });

        const json = await res.json();

        if (!json.success) {
            statusBox.textContent = "❌ Nu s-au putut încărca mașinile";
            statusBox.style.color = "red";
            return;
        }

        const masini = json.masini || []; 

        if (masini.length === 0) {
            statusBox.textContent = "ℹ️ Nu există mașini";
            statusBox.style.color = "gray";
            return;
        }

        masini.forEach(m => {
            const tr = document.createElement("tr");

            tr.innerHTML = `
                <td>${m.marca}</td>
                <td>${m.capacitate}</td>
                <td>${m.an_fabricatie}</td>
                <td>${m.numar_inmatriculare}</td>
            `;

            tbody.appendChild(tr);
        });

    } catch (err) {
        statusBox.textContent = "❌ Eroare server: " + err.message;
        statusBox.style.color = "red";
    }
}

async function addMasina() {
    const statusBox = document.getElementById("masinaAddStatus");

    const data = {
        marca: m_marca.value,
        capacitate: parseInt(m_cap.value),
        an_fabricatie: parseInt(m_an.value),
        numar_inmatriculare: m_numar.value
    };

    try {
        const res = await fetch("http://localhost:5000/admin/masini", {
            method: "POST",
            headers: HEADERS,
            body: JSON.stringify(data)
        });

        const json = await res.json();

        if (!json.success) {
            statusBox.textContent = "❌ Eroare: " + json.error;
            statusBox.style.color = "red";
        } else {
            statusBox.textContent = "✅ Mașina adăugată cu succes!";
            statusBox.style.color = "green";

            // reset inputs
            m_marca.value = "";
            m_cap.value = "";
            m_an.value = "";
            m_nr.value = "";

            loadMasiniTable();
        }
    } catch (err) {
        statusBox.textContent = "❌ Eroare server: " + err.message;
        statusBox.style.color = "red";
    }
}

async function findMasina() {
    const nr = mm_nr.value;
    if (!nr) {
        masinaFindStatus.textContent = "❌ Introdu nr. înmatriculare!";
        masinaFindStatus.style.color = "red";
        return;
    }

    try {
        const res = await fetch(
            `http://localhost:5000/admin/masini/find?nr=${encodeURIComponent(nr)}`,
            { headers: HEADERS }
        );
        const json = await res.json();

        if (!json.success) {
            masinaFindStatus.textContent = "❌ " + (json.error || "Mașina inexistentă");
            masinaFindStatus.style.color = "red";
        } else {
            masinaFindStatus.textContent = "✅ Mașina găsită!";
            masinaFindStatus.style.color = "green";

            const m = json.masina;

            mm_marca.value = m.marca;
            mm_cap.value = m.capacitate;
            mm_an.value = m.an_fabricatie;
            mm_nr_edit.value = m.numar_inmatriculare;

            window.masinaIdToUpdate = m.id_masina;
        }
    } catch (err) {
        masinaFindStatus.textContent = "❌ Eroare server: " + err.message;
        masinaFindStatus.style.color = "red";
    }
}

async function updateMasina() {
    if (!window.masinaIdToUpdate) {
        masinaUpdateStatus.textContent = "❌ Mai întâi caută mașina!";
        masinaUpdateStatus.style.color = "red";
        return;
    }

    const data = {
        marca: mm_marca.value,
        capacitate: parseInt(mm_cap.value),
        an_fabricatie: parseInt(mm_an.value),
        numar_inmatriculare: mm_nr_edit.value
    };

    try {
        const res = await fetch(`http://localhost:5000/admin/masini/${window.masinaIdToUpdate}`, {
            method: "PUT",
            headers: HEADERS,
            body: JSON.stringify(data)
        });

        const json = await res.json();

        if (json.success) {
            masinaUpdateStatus.textContent = "✅ Mașina modificată cu succes!";
            masinaUpdateStatus.style.color = "green";

            // reset câmpuri
            mm_nr.value = mm_marca.value = mm_cap.value = mm_an.value = mm_nr_edit.value = "";
            window.masinaIdToUpdate = null;

            loadMasiniTable(); 
        } else {
            masinaUpdateStatus.textContent = "❌ Eroare: " + (json.error || "Date invalide");
            masinaUpdateStatus.style.color = "red";
        }
    } catch (err) {
        masinaUpdateStatus.textContent = "❌ Eroare server: " + err.message;
        masinaUpdateStatus.style.color = "red";
    }
}

async function deleteMasinaRedirect() {
    const data = {
        nr_de_sters: redir_del_masina.value,
        nr_redir: redir_to_masina.value
    };

    try {
        const res = await fetch("http://localhost:5000/admin/masini/redirect_delete", {
            method: "POST",
            headers: HEADERS,
            body: JSON.stringify(data)
        });
        const json = await res.json();

        if(json.success){
            masinaDelStatus.textContent = "✅ Mașina ștersă, Orar actualizat dacă a fost cazul!";
            masinaDelStatus.style.color = "green";

            // golește input-urile
            redir_del_masina.value = "";
            redir_to_masina.value = "";

            loadMasiniTable();
        } else {
            masinaDelStatus.textContent = "❌ Eroare: " + (json.error || "Date invalide");
            masinaDelStatus.style.color = "red";
        }
    } catch (err) {
        masinaDelStatus.textContent = "❌ Eroare server: " + err.message;
        masinaDelStatus.style.color = "red";
    }
}