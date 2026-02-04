// FUNCTION TO SWITCH VIEWS
function schimbaView() {
    const view = document.getElementById("viewSelect").value;
    document.querySelectorAll(".view").forEach(div => div.style.display = "none");
    document.getElementById(view).style.display = "block";
}

// SHOW INITIAL VIEW
schimbaView();

window.addEventListener('DOMContentLoaded', async () => {
    await loadComenzi();
    await incarcaColete();
    await loadCurieri();
    await loadPlati();
    await populateZoneCurieri();
    await populateZoneCurieriMediu();
    await filtreazaDepozite();
    await loadCurieriPesteMedie();
    await loadDepoziteMulteColete();
    await loadClientiRestante();
    await loadDepoziteValoareMax();
    await loadStatistici();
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
    const operatorNameSpan = document.getElementById("operatorName");
    const email = localStorage.getItem("email");
    const rol = localStorage.getItem("rol");

    if (!email || rol !== "OPERATOR") {
        alert("Nu ești logat sau nu ai rolul corect!");
        window.location.href = "index.html";
        return;
    }

    try {
        const response = await fetch("http://localhost:5000/operator/me", {
            method: "GET",
            headers: {
                "Content-Type": "application/json",
                "Email": email
            }
        });

        const data = await response.json();

        if (data.success) {
            operatorNameSpan.textContent = data.nume_utilizator;
        } else {
            console.error(data.error);
            operatorNameSpan.textContent = "Operator";
        }
    } catch (err) {
        console.error("Eroare la obținerea numelui utilizator:", err);
        operatorNameSpan.textContent = "Operator";
    }
});

let comenzi = []; // array global pentru comenzile încărcate

// Funcția care preia comenzile de la backend
async function loadComenzi() {
    try {
        const response = await fetch('http://localhost:5000/operator/comenzi', {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json',
                'Email': localStorage.getItem('email') // trimitem emailul operatorului
            }
        });

        const data = await response.json();

        if (data.success) {
            // Populăm array-ul global
            comenzi = data.comenzi.map(c => ({
                id: c.id_comanda,
                clientNume: c.nume_client,
                clientPrenume: c.prenume_client,
                status: c.status,
                data: c.data_preluare,
                nr: c.nr_colete,
                suma: c.suma_totala,
                curier: c.curier
            }));

            renderComenzi(comenzi); // afișăm tabela inițial
        } else {
            console.error('Eroare la preluarea comenzilor:', data.error);
        }
    } catch (err) {
        console.error('Eroare la fetch-ul comenzilor:', err);
    }
}

// Funcția care afișează comenzile în tabel
function renderComenzi(list) {
    const tbody = document.getElementById('comenziBody');
    tbody.innerHTML = '';

    list.forEach(comanda => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${comanda.clientNume}</td>
            <td>${comanda.clientPrenume}</td>
            <td>${comanda.status}</td>
            <td>${formatDate(comanda.data)}</td>
            <td>${comanda.nr}</td>
            <td>${comanda.suma.toFixed(2)}</td>
            <td>${comanda.curier}</td>
        `;
        tbody.appendChild(row);
    });
}

function formatDate(d) {
    return new Date(d).toISOString().slice(0,10);
}

// Funcția de filtrare după nume/prenume și status
function filtreazaComenzi() {
    const numeClient = document.getElementById('filterClientNume').value.toLowerCase();
    const prenumeClient = document.getElementById('filterClientPrenume').value.toLowerCase();
    const status = document.getElementById('filterStatus').value;

    const filtered = comenzi.filter(c =>
        c.clientNume.toLowerCase().includes(numeClient) &&
        c.clientPrenume.toLowerCase().includes(prenumeClient) &&
        (status === '' || c.status === status)
    );

    renderComenzi(filtered);
}

// Încarcă comenzile la DOMContentLoaded
window.addEventListener('DOMContentLoaded', loadComenzi);

let curieri = []; // array global pentru curieri

// Funcția care populează dropdown-ul de zone
async function populateZoneCurieri() {
    const selectZona = document.getElementById('filterZona');
    selectZona.innerHTML = '<option value="">Toate zonele</option>';

    try {
        const response = await fetch('http://localhost:5000/operator/curieri/zones', {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json',
                'Email': localStorage.getItem('email')  // dacă e nevoie
            }
        });
        const data = await response.json();

        if (data.success) {
            data.zone.forEach(zona => {
                const opt = document.createElement('option');
                opt.value = zona;
                opt.textContent = zona;
                selectZona.appendChild(opt);
            });
        }
    } catch (err) {
        console.error("Eroare la preluarea zonelor:", err);
    }
}

// Funcția care preia curierii de la backend
async function loadCurieri() {
    try {
        const response = await fetch('http://localhost:5000/operator/curieri', {
            headers: {
                "Content-Type": "application/json",
                "Email": localStorage.getItem("email") // sau alt header dacă folosești token
            }
        });
        const data = await response.json();

        if (!data.success) {
            console.error("Eroare la preluarea curierilor:", data.error);
            return;
        }

        curieri = data.curieri; // populăm array-ul global

        populateZoneCurieri(); // populăm dropdown-ul după ce avem datele
        renderCurieri(curieri); // afișăm tabelul inițial
    } catch (err) {
        console.error('Eroare la preluarea curierilor:', err);
    }
}

// Funcția care afișează curierii în tabel
function renderCurieri(list) {
    const tbody = document.getElementById('curieriBody');
    tbody.innerHTML = '';
    list.forEach(curier => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${curier.nume}</td>
            <td>${curier.prenume}</td>
            <td>${curier.telefon}</td>
            <td>${formatDate(curier.data_angajarii)}</td>
            <td>${curier.zona_activitate}</td>
            <td>${curier.adresa}</td>
            <td>${curier.depozit}</td>
        `;
        tbody.appendChild(row);
    });
}

// Funcția de filtrare
function filtreazaCurieri() {
    const nume = document.getElementById('filterNume').value.toLowerCase();
    const prenume = document.getElementById('filterPrenume').value.toLowerCase();
    const zona = document.getElementById('filterZona').value;

    const filtered = curieri.filter(c =>
        c.nume.toLowerCase().includes(nume) &&
        c.prenume.toLowerCase().includes(prenume) &&
        (zona === '' || c.zona_activitate === zona)
    );

    renderCurieri(filtered);
}

// Apelează încărcarea curierilor când pagina se încarcă
window.addEventListener('DOMContentLoaded', loadCurieri);

async function incarcaColete() {
    const dimensiune = document.getElementById('filterDimensiuneColet').value;

    let url = 'http://localhost:5000/operator/colete';
    if (dimensiune) {
        url += `?dimensiune=${encodeURIComponent(dimensiune)}`;
    }

    const response = await fetch(url, {
        headers: {
            'Email': localStorage.getItem('email')
        }
    });

    const data = await response.json();
    const tbody = document.getElementById('coleteBody');
    tbody.innerHTML = '';

    if (!data.success || data.colete.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="3">Nu există colete pentru criteriile selectate</td>
            </tr>
        `;
        return;
    }

    data.colete.forEach(colet => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${colet.dimensiune}</td>
            <td>${colet.greutate}</td>
            <td>${colet.valoare.toFixed(2)}</td>
            <td>${colet.adresa}</td>
            <td>${colet.curier_nume} ${colet.curier_prenume}</td>
        `;
        tbody.appendChild(row);
    });
}

let plati = [];

// Preia plățile de la backend
async function loadPlati(status = '') {
    try {
        let url = 'http://localhost:5000/operator/plati';
        if (status) {
            url += `?status=${encodeURIComponent(status)}`;
        }

        const response = await fetch(url, {
            headers: {
                "Email": localStorage.getItem("email")
            }
        });

        const data = await response.json();
        if (!data.success) {
            console.error(data.error);
            return;
        }

        plati = data.plati;
        renderPlati(plati);
    } catch (err) {
        console.error("Eroare la încărcarea plăților:", err);
    }
}

function renderPlati(list) {
    const tbody = document.getElementById('platiBody');
    tbody.innerHTML = '';

    list.forEach(p => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${p.client_nume} ${p.client_prenume}</td>
            <td>${p.suma.toFixed(2)}</td>
            <td>${p.metoda}</td>
            <td>${formatDate(p.data_achitarii)}</td>
            <td>${p.status}</td>
        `;
        tbody.appendChild(row);
    });
}

function filtreazaPlati() {
    const status = document.getElementById('filterStatusPlata').value;
    loadPlati(status);
}

async function filtreazaCurieriActivi() {
    const start = document.getElementById('filterDataStart').value;
    const end = document.getElementById('filterDataEnd').value;

    if (!start || !end) {
        alert("Selectează ambele date!");
        return;
    }

    try {
        const url = `http://localhost:5000/operator/curieri/activi?data_start=${start}&data_end=${end}`;

        const response = await fetch(url, {
            headers: {
                "Email": localStorage.getItem("email")
            }
        });

        const data = await response.json();
        if (!data.success) {
            alert(data.error);
            return;
        }

        renderCurieriActivi(data.curieri);
    } catch (err) {
        console.error("Eroare curieri activi:", err);
    }
}

function renderCurieriActivi(list) {
    const tbody = document.getElementById('curieriActiviBody');
    tbody.innerHTML = '';

    list.forEach(c => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${c.nume}</td>
            <td>${c.prenume}</td>
            <td>${c.telefon}</td>
            <td>${formatDate(c.data_angajarii)}</td>
            <td>${c.zona}</td>
            <td>${c.adresa}</td>
        `;
        tbody.appendChild(row);
    });
}

async function filtreazaDepozite() {
    const status = document.getElementById('filterStatusDepozit').value;

    try {
        const url = `http://localhost:5000/operator/depozite?status=${encodeURIComponent(status)}`;

        const response = await fetch(url, {
            headers: {
                "Email": localStorage.getItem("email")
            }
        });

        const data = await response.json();
        if (!data.success) {
            alert(data.error);
            return;
        }

        renderDepozite(data.depozite);
    } catch (err) {
        console.error("Eroare la încărcarea depozitelor:", err);
    }
}

function renderDepozite(list) {
    const tbody = document.getElementById('depoziteBody');
    tbody.innerHTML = '';

    list.forEach(d => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${d.nume}</td>
            <td>${d.capacitate}</td>
            <td>${d.adresa}</td>
            <td style="color:${d.status === 'DESCHIS' ? 'green' : 'red'}">
                ${d.status}
            </td>
        `;
        tbody.appendChild(row);
    });
}

let curieri_mediu = []; // array global (opțional, pentru cache)

// 1. Funcția care populează dropdown-ul de zone (se apelează la încărcarea paginii)
// Funcția care preia curierii (apelează Backend-ul cu parametrul ZONA)
async function loadCurieriPesteMedie(zonaSelectata) {
    // MODIFICARE: Verificăm doar dacă este undefined sau null. 
    // Permitem stringul gol "" pentru "Toate zonele".
    if (zonaSelectata === undefined || zonaSelectata === null) {
        return;
    }

    try {
        // Construim URL-ul. Dacă zonaSelectata e "", parametrul va fi gol (?zona_activitate=)
        // Backend-ul Python va interpreta asta corect ca fiind ramura globală.
        const url = `http://localhost:5000/operator/curieri/top-zona?zona_activitate=${encodeURIComponent(zonaSelectata)}`;
        
        const response = await fetch(url, {
            method: 'GET',
            headers: {
                "Content-Type": "application/json",
                "Email": localStorage.getItem("email")
            }
        });

        const data = await response.json();

        if (!data.success) {
            console.error(data.error);
            // Putem afisa un mesaj discret sau sterge tabelul
            document.getElementById('curieriPesteMedieBody').innerHTML = `<tr><td colspan="4">Eroare: ${data.error}</td></tr>`;
            return;
        }

        // Backend-ul returnează cheia "curieri_top_performeri"
        curieri_mediu = data.curieri_top_performeri; 
        
        // Randăm tabelul
        renderCurieriPesteMedie(curieri_mediu); 

    } catch (err) {
        console.error("Eroare la încărcarea curierilor peste medie:", err);
    }
}

// Asigură-te că și în populateZoneCurieriMediu apelezi funcția corect la inițializare
// Putem adăuga apelarea implicită pentru "Toate zonele" imediat după populare:

async function populateZoneCurieriMediu() {
    const selectZona = document.getElementById('filterZona1');
    selectZona.innerHTML = '<option value="">Toate zonele</option>';

    try {
        const response = await fetch('http://localhost:5000/operator/curieri/zones', {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json',
                'Email': localStorage.getItem('email')
            }
        });

        const data = await response.json();

        if (data.success) {
            data.zone.forEach(zona => {
                const opt = document.createElement('option');
                opt.value = zona;
                opt.textContent = zona;
                selectZona.appendChild(opt);
            });
            
            selectZona.addEventListener('change', (e) => {
                loadCurieriPesteMedie(e.target.value);
            });

            // MODIFICARE: Încărcăm automat "Toate zonele" la prima deschidere a paginii
            loadCurieriPesteMedie(""); 
        }
    } catch (err) {
        console.error("Eroare la preluarea zonelor:", err);
    }
}

// 3. Funcția care afișează curierii în tabel
function renderCurieriPesteMedie(list) {
    const tbody = document.getElementById('curieriPesteMedieBody');
    tbody.innerHTML = '';

    if (!list || list.length === 0) {
        const row = document.createElement('tr');
        // ATENTIE: colspan trebuie sa fie 5 acum, pentru ca avem 5 coloane
        row.innerHTML = `<td colspan="5" class="text-center">Nu există curieri peste media acestei zone.</td>`;
        tbody.appendChild(row);
        return;
    }

    list.forEach(c => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${c.nume}</td>
            <td>${c.prenume}</td>
            <td>${c.total_incasat.toFixed(2)} RON</td> 
            <td>${c.telefon}</td>
            <td>${c.zona_activitate}</td>
        `;
        tbody.appendChild(row);
    });
}

// 4. Inițializare la încărcarea paginii
document.addEventListener('DOMContentLoaded', () => {
    populateZoneCurieriMediu();
});

// Funcția care apelează endpoint-ul Flask
async function loadDepoziteMulteColete() {
    try {
        const response = await fetch(
            'http://localhost:5000/operator/depozite/tranzit',
            {
                headers: {
                    "Email": localStorage.getItem("email")
                }
            }
        );

        const data = await response.json();
        if (!data.success) {
            console.error(data.error);
            return;
        }

        renderDepoziteMulteColete(data.depozite);
    } catch (err) {
        console.error("Eroare la încărcarea depozitelor:", err);
    }
}

// Funcția care afișează datele în tabel
function renderDepoziteMulteColete(list) {
    const tbody = document.getElementById('depoziteMulteColeteBody');
    tbody.innerHTML = '';

    if (list.length === 0) {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td colspan="2">Nu există depozite cu colete în tranzit.</td>
        `;
        tbody.appendChild(row);
        return;
    }

    list.forEach(d => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${d.nume}</td>
            <td>${d.numar_colete}</td>
        `;
        tbody.appendChild(row);
    });
}

// Funcția care apelează endpoint-ul Flask
async function loadClientiRestante() {
    try {
        const response = await fetch(
            'http://localhost:5000/operator/clienti/restante',
            {
                headers: {
                    "Email": localStorage.getItem("email")
                }
            }
        );

        const data = await response.json();
        if (!data.success) {
            console.error(data.error);
            return;
        }

        renderClientiRestante(data.clienti);
    } catch (err) {
        console.error("Eroare la încărcarea clienților cu restanțe:", err);
    }
}

// Funcția care afișează datele în tabel
function renderClientiRestante(list) {
    const tbody = document.getElementById('clientiRestanteBody');
    tbody.innerHTML = '';

    if (list.length === 0) {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td colspan="3">Nu există clienți cu restanțe.</td>
        `;
        tbody.appendChild(row);
        return;
    }

    list.forEach(c => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${c.nume}</td>
            <td>${c.prenume}</td>
            <td>${c.email}</td>
            <td>${c.telefon}</td>
        `;
        tbody.appendChild(row);
    });
}
async function loadDepoziteValoareMax() {
    try {
        const response = await fetch(
            'http://localhost:5000/operator/depozite/valoare-max',
            {
                headers: {
                    "Email": localStorage.getItem("email")
                }
            }
        );

        const data = await response.json();
        if (!data.success) {
            console.error(data.error);
            return;
        }

        renderDepoziteValoareMax(data.depozite);
    } catch (err) {
        console.error("Eroare la încărcarea depozitelor:", err);
    }
}

function renderDepoziteValoareMax(list) {
    const tbody = document.getElementById('depoziteValoareMaxBody');
    tbody.innerHTML = '';

    if (list.length === 0) {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td colspan="3">Nu există depozite cu colete în tranzit.</td>
        `;
        tbody.appendChild(row);
        return;
    }

    list.forEach(d => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${d.nume}</td>
            <td>${d.numar_colete}</td>
            <td>${d.valoare_totala.toFixed(2)}</td>
        `;
        tbody.appendChild(row);
    });
}

async function loadStatistici() {
    try {
        const response = await fetch('http://localhost:5000/operator/statistici', {
            headers: {
                "Email": localStorage.getItem("email")
            }
        });

        const data = await response.json();
        if (!data.success) {
            console.error(data.error);
            return;
        }

        // Populează elementele span cu valorile din API
        document.getElementById('stat_total').textContent = data.total_comenzi;
        document.getElementById('stat_livrate').textContent = data.comenzi_livrate;
        document.getElementById('stat_curs').textContent = data.comenzi_curs;
        document.getElementById('stat_curieri').textContent = data.curieri_activi;
        document.getElementById('stat_masini').textContent = data.total_masini;

    } catch (err) {
        console.error("Eroare la încărcarea statisticilor:", err);
    }
}
