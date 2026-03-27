const API_URL = ''; // Same origin

const app = document.getElementById('app');

let state = {
    accessToken: localStorage.getItem('access_token'),
    refreshToken: localStorage.getItem('refresh_token'),
    user: null, // From /users/me/
    kpis: null,
    sedes: [],
    attendances: [],
    colleagues: [],
    leaves: [],
    currentView: 'dashboard' // dashboard | personal | vacations
};

// --- Utils ---
window.toggleSidebar = function() {
    const sidebar = document.getElementById('main-sidebar');
    if(sidebar) {
        if(window.innerWidth < 768) {
            sidebar.classList.toggle('-translate-x-full');
        } else {
            sidebar.classList.toggle('-ml-72');
        }
    }
};

window.assignSede = async function(empId, sedeId) {
    if(!sedeId) return;
    try {
        const res = await apiFetch(`/rrhh/employees/${empId}/`, {
            method: 'PATCH',
            body: JSON.stringify({ sede: parseInt(sedeId) })
        });
        if (res.ok) {
            showToast('Sede asignada correctamente', 'success');
            await loadViewData();
            renderDynamicContent();
        } else {
            showToast('Error al asignar sede, verifique permisos', 'error');
        }
    } catch(e) {
        showToast('Error de conexión', 'error');
    }
};

window.updateAttFilter = function(field, val) {
    state[field] = val;
    renderDynamicContent();
};

function showToast(msg, type = 'success') {
    const t = document.createElement('div');
    const color = type === 'success' ? 'bg-emerald-500' : 'bg-rose-500';
    t.className = `fixed bottom-4 right-4 ${color} text-white px-6 py-3 rounded-lg shadow-lg transform transition-all duration-300 z-50 flex items-center gap-3 font-medium`;
    t.innerHTML = `<i class="fa-solid ${type === 'success' ? 'fa-check-circle' : 'fa-circle-exclamation'}"></i> ${msg}`;
    document.body.appendChild(t);
    setTimeout(() => {
        t.style.opacity = '0';
        t.style.transform = 'translateY(20px)';
        setTimeout(() => t.remove(), 300);
    }, 3000);
}

async function apiFetch(endpoint, options = {}) {
    options.headers = options.headers || {};
    options.headers['Content-Type'] = 'application/json';
    if (state.accessToken) {
        options.headers['Authorization'] = `Bearer ${state.accessToken}`;
    }
    const res = await fetch(API_URL + endpoint, options);
    if (res.status === 401) {
        logout();
        throw new Error("No autorizado");
    }
    return res;
}

function logout() {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    state.accessToken = null;
    state.user = null;
    render();
}

// --- Data Fetching ---
async function fetchUserProfile() {
    try {
        const res = await apiFetch('/rrhh/users/me/');
        if (res.ok) {
            state.user = await res.json();
            return true;
        }
    } catch (e) { }
    return false;
}

async function loadViewData() {
    try {
        if (state.sedes.length === 0) {
            const resSedes = await apiFetch('/rrhh/sedes/');
            if(resSedes.ok) state.sedes = await resSedes.json();
        }
        if (state.currentView === 'dashboard') {
            const [resKpi, resAtt, resEmp] = await Promise.all([
                apiFetch('/rrhh/kpis/'),
                apiFetch('/rrhh/attendance/'),
                apiFetch('/rrhh/employees/')
            ]);
            if (resKpi.ok) state.kpis = await resKpi.json();
            if (resAtt.ok) state.attendances = await resAtt.json();
            if (resEmp.ok) state.colleagues = await resEmp.json();
        } else if (state.currentView === 'personal') {
            const res = await apiFetch('/rrhh/employees/');
            if (res.ok) state.colleagues = await res.json();
        } else if (state.currentView === 'vacaciones') {
            const res = await apiFetch('/rrhh/leave-requests/');
            if (res.ok) state.leaves = await res.json();
        }
    } catch (e) {
        console.error("Error loading view data", e);
    }
}

// --- Actions ---
async function handleLogin(e) {
    e.preventDefault();
    const u = document.getElementById('username').value;
    const p = document.getElementById('password').value;
    const btn = document.getElementById('btn-login');
    const originalText = btn.innerHTML;
    btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin mr-2"></i> Verificando...';

    try {
        const res = await fetch(API_URL + '/api/token/', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username: u, password: p })
        });
        const data = await res.json();

        if (res.ok) {
            localStorage.setItem('access_token', data.access);
            localStorage.setItem('refresh_token', data.refresh);
            state.accessToken = data.access;
            showToast('Autorización Exitosa');
            await initApp();
        } else {
            showToast('Credenciales incorrectas', 'error');
        }
    } catch (err) {
        showToast('Error de conexión', 'error');
    } finally {
        btn.innerHTML = originalText;
    }
}

async function markAttendance(type) {
    try {
        const res = await apiFetch('/rrhh/attendance/mark/', {
            method: 'POST',
            body: JSON.stringify({ action: type })
        });
        const data = await res.json();
        if (res.ok) {
            showToast(data.message, 'success');
            await loadViewData();
            renderDynamicContent();
        } else {
            showToast(data.error || 'Error al marcar', 'error');
        }
    } catch (e) {
        showToast('No se pudo comunicar con el sistema central', 'error');
    }
}

async function requestLeave(e) {
    e.preventDefault();
    const start = document.getElementById('leave-start').value;
    const end = document.getElementById('leave-end').value;
    const reason = document.getElementById('leave-reason').value;

    try {
        const res = await apiFetch('/rrhh/leave-requests/', {
            method: 'POST',
            body: JSON.stringify({ start_date: start, end_date: end, reason: reason })
        });
        if (res.ok) {
            showToast('Permiso solicitado correctamente');
            const modal = document.getElementById('leave-modal');
            modal.classList.add('hidden');
            await loadViewData();
            renderDynamicContent();
        } else {
            const data = await res.json();
            showToast(JSON.stringify(data), 'error');
        }
    } catch (e) {
        showToast('Error al procesar solicitud', 'error');
    }
}

async function updateLeaveStatus(id, action) {
    try {
        const res = await apiFetch(`/rrhh/leave-requests/${id}/${action}/`, { method: 'POST' });
        if (res.ok) {
            showToast('Estado actualizado');
            await loadViewData();
            renderDynamicContent();
        }
    } catch (e) {
        showToast('Error', 'error');
    }
}

// --- Navigation ---
async function navTo(view) {
    state.currentView = view;
    // Update sidebar UI classes
    document.querySelectorAll('.nav-btn').forEach(btn => {
        if (btn.dataset.view === view) {
            btn.className = "nav-btn flex items-center gap-3 px-4 py-3 bg-blue-500/10 text-blue-400 rounded-xl font-medium transition-colors border border-blue-500/20";
        } else {
            btn.className = "nav-btn flex items-center gap-3 px-4 py-3 text-slate-400 hover:text-white hover:bg-slate-800 rounded-xl font-medium transition-colors cursor-pointer";
        }
    });

    document.getElementById('dashboard-content').innerHTML = `
        <div class="flex items-center justify-center h-full">
            <i class="fa-solid fa-spinner fa-spin text-4xl text-blue-500"></i>
        </div>
    `;

    await loadViewData();
    renderDynamicContent();
}

// --- Renderers ---
const avatarGradient = "bg-gradient-to-tr from-blue-600 to-indigo-500";

async function initApp() {
    if (state.accessToken) {
        const success = await fetchUserProfile();
        if (success) {
            render();
            await loadViewData();
            renderDynamicContent();
        } else {
            renderLogin();
        }
    } else {
        renderLogin();
    }
}

function render() {
    if (!state.accessToken || !state.user) {
        renderLogin();
    } else {
        renderLayout();
    }
}

function renderLogin() {
    app.innerHTML = `
        <div class="min-h-screen flex items-center justify-center bg-[radial-gradient(ellipse_at_top,_var(--tw-gradient-stops))] from-slate-800 via-slate-900 to-black p-4">
            <div class="w-full max-w-md transform transition-all">
                <div class="text-center mb-10">
                    <div class="inline-flex items-center justify-center w-16 h-16 rounded-full bg-blue-500/10 text-blue-400 mb-4 ring-1 ring-blue-500/30 shadow-[0_0_30px_rgba(59,130,246,0.2)]">
                        <i class="fa-solid fa-fingerprint text-3xl"></i>
                    </div>
                    <h1 class="text-2xl font-bold text-white tracking-tight">Bienvenido</h1>
                    <p class="text-slate-400 text-sm mt-2">Inicia sesion para continuar</p>
                </div>
                
                <form id="login-form" class="space-y-6">
                    <div>
                        <label class="block text-sm font-medium text-slate-300 mb-2">Usuario</label>
                        <div class="relative">
                            <div class="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-slate-500">
                                <i class="fa-solid fa-user"></i>
                            </div>
                            <input id="username" type="text" required class="w-full bg-slate-900/50 border border-slate-700 text-slate-100 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 block pl-10 p-3 transition-colors" placeholder="Tu usuario corporativo">
                        </div>
                    </div>
                    <div>
                        <label class="block text-sm font-medium text-slate-300 mb-2">Contraseña</label>
                        <div class="relative">
                            <div class="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-slate-500">
                                <i class="fa-solid fa-lock"></i>
                            </div>
                            <input id="password" type="password" required class="w-full bg-slate-900/50 border border-slate-700 text-slate-100 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 block pl-10 p-3 transition-colors" placeholder="••••••••">
                        </div>
                    </div>
                    <button id="btn-login" type="submit" class="w-full bg-blue-600 hover:bg-blue-500 text-white font-medium py-3 px-4 rounded-lg shadow-[0_0_20px_rgba(37,99,235,0.3)] transition-all hover:shadow-[0_0_25px_rgba(59,130,246,0.5)] transform hover:-translate-y-0.5">
                        Acceder
                    </button>
                </form>
            </div>
        </div>
    `;
    document.getElementById('login-form').addEventListener('submit', handleLogin);
}

function renderLayout() {
    app.className = "";
    app.innerHTML = `
        <div class="flex h-screen bg-slate-900 text-slate-200 overflow-hidden font-sans">
            <!-- Sidebar -->
            <aside id="main-sidebar" class="w-72 shrink-0 bg-slate-900 border-r border-slate-800 flex flex-col justify-between transition-all duration-300 shadow-2xl z-50 absolute inset-y-0 left-0 -translate-x-full md:relative md:translate-x-0">
                <div class="flex-1 overflow-y-auto overflow-x-hidden">
                    <!-- Logo Area -->
                    <div class="h-20 flex items-center px-6 border-b border-slate-800 bg-slate-900/50">
                        <i class="fa-solid fa-layer-group text-blue-500 text-2xl mr-3"></i>
                        <span class="text-xl font-bold text-white tracking-wide whitespace-nowrap">Diolay TRRHH<span class="text-blue-500">.</span></span>
                    </div>
                    
                    <!-- Navigation -->
                    <nav class="p-4 space-y-2 mt-4" id="sidebar-nav">
                        <a onclick="navTo('dashboard')" data-view="dashboard" class="nav-btn flex items-center gap-3 px-4 py-3 bg-blue-500/10 text-blue-400 rounded-xl font-medium transition-colors border border-blue-500/20 cursor-pointer">
                            <i class="fa-solid fa-chart-pie w-5"></i>
                            <span class="whitespace-nowrap">Tablero Principal</span>
                        </a>
                        <a onclick="navTo('personal')" data-view="personal" class="nav-btn flex items-center gap-3 px-4 py-3 text-slate-400 hover:text-white hover:bg-slate-800 rounded-xl font-medium transition-colors cursor-pointer">
                            <i class="fa-solid fa-users w-5"></i>
                            <span class="whitespace-nowrap">Directorio Sede</span>
                        </a>
                        <a onclick="navTo('vacaciones')" data-view="vacaciones" class="nav-btn flex items-center gap-3 px-4 py-3 text-slate-400 hover:text-white hover:bg-slate-800 rounded-xl font-medium transition-colors cursor-pointer">
                            <i class="fa-solid fa-calendar-check w-5"></i>
                            <span class="whitespace-nowrap">Permisos & Vacaciones</span>
                        </a>
                    </nav>
                </div>

                <!-- User Profile Widget (Bottom) -->
                <div class="p-4 border-t border-slate-800 bg-slate-800/30 overflow-hidden shrink-0">
                    <div class="flex flex-col gap-2 bg-slate-800 p-3 rounded-xl border border-slate-700">
                        <div class="flex items-center gap-3">
                            <div class="w-10 h-10 rounded-full flex items-center justify-center text-white font-bold ${avatarGradient} shadow-inner shrink-0">
                                ${state.user.full_name.charAt(0)}
                            </div>
                            <div class="flex-1 min-w-0">
                                <p class="text-sm font-medium text-white truncate whitespace-nowrap">${state.user.full_name}</p>
                                <p class="text-xs text-blue-400 truncate whitespace-nowrap"><i class="fa-solid fa-shield-halved mr-1"></i>${state.user.role}</p>
                            </div>
                            <button onclick="logout()" class="text-slate-400 hover:text-rose-400 transition-colors shrink-0" title="Cerrar Sesión">
                                <i class="fa-solid fa-right-from-bracket"></i>
                            </button>
                        </div>
                        <div class="bg-slate-900/50 rounded-lg px-2 py-1 flex items-center">
                             <i class="fa-solid fa-location-dot text-emerald-500 text-xs mr-2 shrink-0"></i>
                             <span class="text-xs text-slate-300 font-medium truncate whitespace-nowrap">${state.user.sede}</span>
                        </div>
                    </div>
                </div>
            </aside>

            <!-- Main Workspace -->
            <main class="flex-1 flex flex-col h-screen overflow-hidden bg-[radial-gradient(ellipse_at_top_right,_var(--tw-gradient-stops))] from-slate-800/30 via-slate-900 to-slate-900 relative">
                <!-- Headerbar -->
                <header class="h-20 flex justify-between items-center px-8 border-b border-slate-800/60 bg-slate-900/60 backdrop-blur-md sticky top-0 z-10">
                    <div>
                        <h2 id="header-subtitle" class="text-sm font-medium text-slate-400">Visión General</h2>
                        <h1 id="header-title" class="text-2xl font-semibold text-white">¡Hola, ${state.user.first_name || state.user.username}! 👋</h1>
                    </div>
                    <div class="flex items-center gap-4">
                        <button onclick="toggleSidebar()" class="text-slate-300 hover:text-white transition-colors">
                            <i class="fa-solid fa-bars text-2xl hover:text-blue-500"></i>
                        </button>
                    </div>
                </header>

                <!-- Scrollable Content -->
                <div id="dashboard-content" class="flex-1 overflow-y-auto p-8">
                    <div class="flex items-center justify-center h-full">
                        <i class="fa-solid fa-spinner fa-spin text-4xl text-blue-500"></i>
                    </div>
                </div>
            </main>
        </div>
    `;
}

function renderDynamicContent() {
    const content = document.getElementById('dashboard-content');
    if (!content) return;

    if (state.currentView === 'dashboard') {
        document.getElementById('header-subtitle').innerText = "Visión General";
        renderDashboardView(content);
    } else if (state.currentView === 'personal') {
        document.getElementById('header-subtitle').innerText = "Personal Corporativo";
        renderPersonalView(content);
    } else if (state.currentView === 'vacaciones') {
        document.getElementById('header-subtitle').innerText = "Gestión Laboral";
        renderVacacionesView(content);
    }
}

// === VIEW ENGINES ===

function getBadge(action) {
    if (action === 'ENTRADA') return `<span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-emerald-500/10 text-emerald-400 border border-emerald-500/20"><i class="fa-solid fa-arrow-right-to-bracket mr-1.5"></i>ENTRADA</span>`;
    if (action === 'SALIDA') return `<span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-indigo-500/10 text-indigo-400 border border-indigo-500/20"><i class="fa-solid fa-arrow-right-from-bracket mr-1.5"></i>SALIDA</span>`;
    if (action === 'RETRASO') return `<span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-rose-500/10 text-rose-400 border border-rose-500/20"><i class="fa-solid fa-clock mr-1.5"></i>RETRASO</span>`;
    return action;
}

function renderDashboardView(content) {
    const k = state.kpis || {};
    let atts = state.attendances || [];

    // Filter by Month, Year, Sede
    let filteredAtts = atts.filter(a => {
        const d = new Date(a.timestamp);
        if (state.attMonthFilter && (d.getMonth() + 1) !== parseInt(state.attMonthFilter)) return false;
        if (state.attYearFilter && d.getFullYear() !== parseInt(state.attYearFilter)) return false;
        
        if (state.attSedeFilter && state.colleagues.length > 0) {
            const emp = state.colleagues.find(e => e.user === a.user);
            if (!emp || emp.sede !== parseInt(state.attSedeFilter)) return false;
        }
        return true;
    });

    // Compute stats using filtered data
    let userStats = {};
    filteredAtts.forEach(a => {
        if(!userStats[a.username]) {
            userStats[a.username] = { name: a.full_name, days: new Set(), totalHours: 0, lastEntrada: null };
        }
        const st = userStats[a.username];
        const d = new Date(a.timestamp);
        const dateKey = d.toISOString().split('T')[0];
        st.days.add(dateKey);
        
        if (a.action === 'ENTRADA') {
             st.lastEntrada = d;
        } else if (a.action === 'SALIDA' && st.lastEntrada) {
             const diffHr = (d - st.lastEntrada) / (1000 * 60 * 60);
             if(diffHr > 0 && diffHr < 24) { st.totalHours += diffHr; }
             st.lastEntrada = null;
        }
    });

    let statsHtml = Object.values(userStats).map(st => `
        <tr class="border-b border-slate-700/30 hover:bg-slate-700/20 text-sm transition-colors group">
            <td class="py-3 px-4 font-bold text-slate-200 truncate w-full group-hover:text-white flex items-center gap-2">
                <i class="fa-solid fa-user-circle text-blue-500 text-lg"></i> ${st.name}
            </td>
            <td class="py-3 px-4 text-center border-l border-slate-700/30">
                <span class="inline-block px-2.5 py-1 bg-emerald-500/10 text-emerald-400 font-bold rounded min-w-[3rem] text-center">${st.days.size}</span>
            </td>
            <td class="py-3 px-4 text-center border-l border-slate-700/30">
                <span class="inline-block px-2.5 py-1 bg-blue-500/10 text-blue-400 font-bold rounded min-w-[4rem] text-center">${st.totalHours.toFixed(1)} <span class="text-[10px] text-slate-500">h</span></span>
            </td>
        </tr>
    `).join('');

    let kpiHtml = '';
    if (state.user.role === 'Administrador' || state.user.role === 'Visualizador') {
        kpiHtml = `
            <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
                <div class="bg-slate-800/40 backdrop-blur-sm border border-slate-700/50 p-6 rounded-2xl shadow-lg relative overflow-hidden group hover:border-blue-500/50 transition-colors">
                    <p class="text-sm text-slate-400 mb-1">Total Plantilla</p>
                    <h3 class="text-3xl font-bold text-white mb-2">${k.total_employees || 0}</h3>
                    <p class="text-xs text-emerald-400"><i class="fa-solid fa-building mr-1"></i>En todas las Sedes</p>
                </div>
                <div class="bg-slate-800/40 backdrop-blur-sm border border-slate-700/50 p-6 rounded-2xl shadow-lg relative overflow-hidden group hover:border-emerald-500/50 transition-colors">
                    <p class="text-sm text-slate-400 mb-1">Entradas (AM)</p>
                    <h3 class="text-3xl font-bold text-white mb-2">${k.daily_attendance_metrics?.staff_present_morning || 0}</h3>
                    <p class="text-xs text-slate-400">Hoy</p>
                </div>
                <div class="bg-slate-800/40 backdrop-blur-sm border border-slate-700/50 p-6 rounded-2xl shadow-lg relative overflow-hidden group hover:border-emerald-500/50 transition-colors">
                    <p class="text-sm text-slate-400 mb-1">Entradas (PM)</p>
                    <h3 class="text-3xl font-bold text-white mb-2">${k.daily_attendance_metrics?.staff_present_afternoon || 0}</h3>
                    <p class="text-xs text-slate-400">Hoy</p>
                </div>
                <div class="bg-slate-800/40 backdrop-blur-sm border border-slate-700/50 p-6 rounded-2xl shadow-lg relative overflow-hidden group text-rose-100 hover:border-rose-500/50 transition-colors">
                    <p class="text-sm text-rose-300 mb-1">Retrasos</p>
                    <h3 class="text-3xl font-bold text-rose-400 mb-2">${k.daily_attendance_metrics?.staff_late || 0}</h3>
                    <p class="text-xs text-rose-500">Alertas de Impuntualidad</p>
                </div>
            </div>
        `;
    }

    let tableRows = filteredAtts.map(a => {
        let userSedeName = "Desconocida";
        if (state.colleagues && state.colleagues.length > 0) {
            const emp = state.colleagues.find(e => e.user === a.user);
            if (emp && emp.sede_name) userSedeName = emp.sede_name;
        }

        return `
        <tr class="border-b border-slate-700/50 hover:bg-slate-700/20 transition-colors">
            <td class="py-4 px-6 text-sm text-slate-300 font-mono w-1/4"><i class="fa-regular fa-clock text-slate-500 mr-2"></i>${new Date(a.timestamp).toLocaleString()}</td>
            <td class="py-4 px-6 font-medium text-white w-2/4">
                <div class="flex items-center gap-2">
                    ${a.full_name}
                    ${(state.user.role === 'Administrador' || state.user.role === 'Visualizador') ? `<span class="px-2 py-0.5 rounded text-[10px] bg-slate-800 border border-slate-600 text-slate-300 ml-2 shadow-inner"><i class="fa-solid fa-location-dot mr-1 text-blue-500"></i>${userSedeName}</span>` : ''}
                </div>
            </td>
            <td class="py-4 px-6 w-1/4">${getBadge(a.action)}</td>
        </tr>
    `;
    }).join('');

    if (filteredAtts.length === 0) {
         let emptyMsg = "No hay registros de asistencia para los filtros seleccionados.";
         if(atts.length === 0) emptyMsg = "No hay registros de transacciones.";
         tableRows = `<tr><td colspan="3" class="py-8 text-center text-slate-500 text-sm"><i class="fa-solid fa-folder-open text-3xl mb-3 block text-slate-600"></i>${emptyMsg}</td></tr>`;
    }

    let sedeFilterUI = '';
    if (state.user.role === 'Administrador') {
        let sedeOptions = state.sedes.map(s => `<option value="${s.id}" ${state.attSedeFilter == s.id ? 'selected' : ''}>${s.name}</option>`).join('');
        sedeFilterUI = `
            <select onchange="updateAttFilter('attSedeFilter', this.value)" class="bg-slate-900 border border-slate-700 text-xs text-slate-200 rounded-lg p-2 focus:border-blue-500 focus:ring-1">
                <option value="">Todas las Sedes</option>
                ${sedeOptions}
            </select>
        `;
    }

    content.innerHTML = `
        <div class="max-w-7xl mx-auto space-y-8 animate-fade-in-up">
            ${kpiHtml}

            <!-- Filters & Stats Area -->
            <div class="bg-slate-800/40 backdrop-blur-md border border-slate-700/70 rounded-2xl shadow-xl p-6 relative overflow-hidden">
                <div class="absolute -right-20 -top-20 w-48 h-48 bg-blue-600 rounded-full blur-[100px] opacity-20"></div>
                <div class="flex flex-col sm:flex-row justify-between items-start sm:items-center mb-6 gap-4 relative z-10">
                    <div>
                        <h3 class="text-xl font-bold text-white"><i class="fa-solid fa-chart-line text-emerald-500 mr-2"></i> Estadísticas Analíticas</h3>
                        <p class="text-xs text-slate-400 mt-1">Horas estimadas y días trabajados por personal.</p>
                    </div>
                    <div class="flex flex-wrap gap-3 items-center">
                        <span class="text-xs text-slate-500 font-medium"><i class="fa-solid fa-filter"></i> Filtros:</span>
                        ${sedeFilterUI}
                        <select onchange="updateAttFilter('attMonthFilter', this.value)" class="bg-slate-900 border border-slate-700 text-xs text-slate-200 rounded-lg p-2 focus:border-blue-500 focus:ring-1">
                            <option value="">Todo el Año</option>
                            ${[...Array(12).keys()].map(i => `<option value="${i+1}" ${state.attMonthFilter == i+1 ? 'selected' : ''}>Mes ${i+1}</option>`).join('')}
                        </select>
                        <select onchange="updateAttFilter('attYearFilter', this.value)" class="bg-slate-900 border border-slate-700 text-xs text-slate-200 rounded-lg p-2 focus:border-blue-500 focus:ring-1">
                            <option value="">Cualquier Año</option>
                            ${[2024,2025,2026,2027].map(y => `<option value="${y}" ${state.attYearFilter == y ? 'selected' : ''}>${y}</option>`).join('')}
                        </select>
                    </div>
                </div>
                ${Object.keys(userStats).length > 0 ? `
                <div class="mt-6 animate-fade-in-up">
                    <div class="overflow-x-auto max-h-[300px] border border-slate-700/50 rounded-xl bg-slate-900/40 custom-scrollbar">
                        <table class="w-full text-left border-collapse">
                            <thead class="sticky top-0 bg-slate-800 border-b border-slate-700/60 z-10 shadow-sm">
                                <tr class="text-xs uppercase tracking-wider text-slate-400 font-semibold">
                                    <th class="py-3 px-4 w-full">Nombre del Trabajador</th>
                                    <th class="py-3 px-4 text-center border-l border-slate-700/30 w-32 whitespace-nowrap"><i class="fa-solid fa-calendar-check mr-1 text-emerald-500"></i>Días Total</th>
                                    <th class="py-3 px-4 text-center border-l border-slate-700/30 w-36 whitespace-nowrap"><i class="fa-solid fa-business-time mr-1 text-blue-500"></i>Hrs Trabajo</th>
                                </tr>
                            </thead>
                            <tbody>${statsHtml}</tbody>
                        </table>
                    </div>
                </div>` : '<p class="text-sm text-slate-500 mt-4"><i class="fa-solid fa-circle-info mr-2"></i>Ajuste los filtros para ver estadísticas o asigne más de un registro de ENTRADA/SALIDA.</p>'}
            </div>

            <div class="grid grid-cols-1 lg:grid-cols-3 gap-8">
                <!-- Data Table -->
                <div class="lg:col-span-2 space-y-6">
                    <div class="bg-slate-800/50 backdrop-blur-md border border-slate-700/70 rounded-2xl shadow-xl overflow-hidden">
                        <div class="px-6 py-5 border-b border-slate-700/50 flex justify-between items-center bg-slate-800/80">
                            <div>
                                <h3 class="text-lg font-semibold text-white">Auditoría de Marcaciones</h3>
                                <p class="text-xs text-slate-400 mt-1">Registros transaccionales inmutables filtrados en vista.</p>
                            </div>
                        </div>
                        <div class="overflow-x-auto h-[450px]">
                            <table class="w-full text-left border-collapse">
                                <thead class="sticky top-0 bg-slate-900 border-b border-slate-700 z-10 shadow-sm">
                                    <tr class="text-xs uppercase tracking-wider text-slate-400 font-semibold">
                                        <th class="py-4 px-6">Fecha y Hora</th>
                                        <th class="py-4 px-6">Usuario</th>
                                        <th class="py-4 px-6">Acción</th>
                                    </tr>
                                </thead>
                                <tbody>${tableRows}</tbody>
                            </table>
                        </div>
                    </div>
                </div>
                
                <!-- Action Cube -->
                <div class="space-y-6">
                    <div class="bg-gradient-to-br from-slate-800 to-slate-800/50 border border-slate-700/50 rounded-2xl shadow-xl p-8 text-center relative overflow-hidden group hover:border-blue-500/30 transition-colors">
                        <div class="absolute -top-10 -right-10 w-32 h-32 bg-blue-500 rounded-full blur-[80px] opacity-20 group-hover:opacity-40 transition-opacity"></div>
                        <div class="relative z-10">
                            <i class="fa-solid fa-fingerprint text-5xl text-blue-400 mb-6 drop-shadow-[0_0_15px_rgba(96,165,250,0.5)]"></i>
                            <p class="text-sm text-slate-400 mb-6 max-w-xs mx-auto">Selecciona el tipo de Asistencia que desea registrar ahora:</p>
                            
                            <div class="space-y-3">
                                <button onclick="markAttendance('ENTRADA')" class="w-full relative group/btn flex items-center justify-center gap-3 px-6 py-3 bg-slate-700/50 hover:bg-emerald-600/20 text-emerald-400 border border-emerald-500/30 font-bold rounded-xl transition-all hover:shadow-[0_0_15px_rgba(16,185,129,0.3)]">
                                    <i class="fa-solid fa-arrow-right-to-bracket text-lg"></i> Marcar Entrada
                                    <div class="absolute inset-0 h-full w-full rounded-xl group-hover/btn:bg-emerald-400/10 transition-colors"></div>
                                </button>
                                <button onclick="markAttendance('SALIDA')" class="w-full relative group/btn flex items-center justify-center gap-3 px-6 py-3 bg-slate-700/50 hover:bg-indigo-600/20 text-indigo-400 border border-indigo-500/30 font-bold rounded-xl transition-all hover:shadow-[0_0_15px_rgba(99,102,241,0.3)]">
                                    <i class="fa-solid fa-arrow-right-from-bracket text-lg"></i> Marcar Salida
                                </button>
                                <button onclick="markAttendance('RETRASO')" class="w-full relative group/btn flex items-center justify-center gap-3 px-6 py-3 bg-slate-700/50 hover:bg-rose-600/20 text-rose-400 border border-rose-500/30 w-full transition-all mt-2">
                                    <i class="fa-solid fa-clock text-sm"></i> Notificar Retraso
                                </button>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    `;
}

function renderPersonalView(content) {
    let tbody = state.colleagues.map(emp => {
        let sedeOptions = state.sedes.map(s => `<option value="${s.id}" ${emp.sede === s.id ? 'selected' : ''}>${s.name}</option>`).join('');
        let assignUI = "";
        if (state.user.role === 'Administrador' || state.user.role === 'Visualizador') {
            assignUI = `
                <div class="relative w-full max-w-[140px]">
                    <select onchange="assignSede(${emp.id}, this.value)" class="bg-slate-900/80 border border-slate-700 text-xs text-slate-200 rounded-lg p-2 focus:border-blue-500 focus:ring-1 focus:ring-blue-500 w-full appearance-none pr-8 cursor-pointer shadow-sm hover:border-blue-500/50 transition-colors">
                        <option value="">Ninguna...</option>
                        ${sedeOptions}
                    </select>
                    <div class="pointer-events-none absolute inset-y-0 right-0 flex items-center px-2 text-slate-400">
                        <i class="fa-solid fa-chevron-down text-[10px]"></i>
                    </div>
                </div>
            `;
        }

        return `
            <tr class="border-b border-slate-700/40 hover:bg-slate-700/20 transition-colors group">
                <td class="py-4 px-5">
                    <div class="flex items-center gap-4">
                        <div class="w-11 h-11 rounded-full ${avatarGradient} text-white flex items-center justify-center font-bold shadow-md shrink-0 border border-slate-600/50 text-sm ring-2 ring-transparent group-hover:ring-blue-500/30 transition-all">
                            ${emp.first_name.charAt(0)}${emp.last_name.charAt(0)}
                        </div>
                        <div>
                            <div class="font-bold text-white text-sm group-hover:text-blue-400 transition-colors">${emp.first_name} ${emp.last_name}</div>
                            <div class="text-xs text-slate-400 mt-0.5">${emp.position_title} &bull; <span class="text-slate-500">${emp.department_name}</span></div>
                        </div>
                    </div>
                </td>
                <td class="py-4 px-5 align-middle">
                    <div class="flex items-center text-xs text-slate-400 font-mono bg-slate-900/40 p-1.5 rounded-lg border border-slate-800 w-fit truncate" title="${emp.email}">
                        <i class="fa-solid fa-envelope mr-2 text-slate-500"></i>${emp.email}
                    </div>
                </td>
                <td class="py-4 px-5 align-middle">
                    <div class="inline-flex bg-slate-800/60 px-3 py-1.5 rounded-full border border-slate-700/50 text-xs text-slate-300 shadow-inner min-w-[100px] justify-center">
                        <i class="fa-solid fa-location-dot mr-1.5 ${emp.sede_name ? 'text-emerald-500' : 'text-slate-500'}"></i> ${emp.sede_name || 'Sin Asignar'}
                    </div>
                </td>
                ${(state.user.role === 'Administrador' || state.user.role === 'Visualizador') ? `<td class="py-4 px-5 align-middle border-l border-slate-700/30">${assignUI}</td>` : ''}
            </tr>
        `;
    }).join('');

    if (state.colleagues.length === 0) {
        tbody = `<tr><td colspan="4" class="py-12 text-center text-slate-500"><i class="fa-solid fa-users-slash text-4xl mb-3 block opacity-30"></i>No hay personal registrado en esta vista.</td></tr>`;
    }

    content.innerHTML = `
        <div class="max-w-6xl mx-auto animate-fade-in-up pb-10">
            <div class="flex flex-col sm:flex-row justify-between items-start sm:items-center mb-8 gap-4">
                <div>
                    <h2 class="text-2xl font-bold text-white flex items-center gap-3">
                        <div class="w-10 h-10 bg-blue-500/10 rounded-lg flex items-center justify-center border border-blue-500/20">
                            <i class="fa-solid fa-address-book text-blue-500"></i>
                        </div>
                        Directorio de Personal
                    </h2>
                    <p class="text-slate-400 mt-1.5 text-sm">${state.user.role === 'Trabajador' ? 'Viendo compañeros de sede: <strong class="text-blue-400">' + state.user.sede + '</strong>' : 'Planilla Global Interactiva de toda la Corporación'}</p>
                </div>
            </div>
            
            <div class="bg-slate-800/40 backdrop-blur-md border border-slate-700/60 rounded-2xl shadow-2xl overflow-hidden relative">
                <!-- Glossy highlight effect -->
                <div class="absolute inset-x-0 top-0 h-px bg-gradient-to-r from-transparent via-white/10 to-transparent"></div>
                
                <div class="overflow-x-auto">
                    <table class="w-full text-left border-collapse whitespace-nowrap min-w-[700px]">
                        <thead class="bg-gradient-to-r from-slate-900/60 to-slate-800/60 text-xs uppercase tracking-widest text-slate-400 font-bold border-b border-slate-700/80">
                            <tr>
                                <th class="py-4 px-5 w-2/5 rounded-tl-xl"><i class="fa-solid fa-user-tag mr-2 opacity-50"></i>Empleado & Función</th>
                                <th class="py-4 px-5"><i class="fa-solid fa-address-card mr-2 opacity-50"></i>Contacto Privado</th>
                                <th class="py-4 px-5"><i class="fa-solid fa-building mr-2 opacity-50"></i>Sede Actual</th>
                                ${(state.user.role === 'Administrador' || state.user.role === 'Visualizador') ? `<th class="py-4 px-5 w-[160px] text-center"><i class="fa-solid fa-pen-to-square mr-2 opacity-50"></i>Asignar Ubicación</th>` : ''}
                            </tr>
                        </thead>
                        <tbody>${tbody}</tbody>
                    </table>
                </div>
            </div>
        </div>
    `;
}

function renderVacacionesView(content) {
    let tbody = state.leaves.map(l => {
        let statusBadge = `<span class="px-2 py-1 rounded text-xs bg-slate-500/20 text-slate-400 border border-slate-500/30">PENDING</span>`;
        if (l.status === 'APPROVED') statusBadge = `<span class="px-2 py-1 rounded text-xs bg-emerald-500/20 text-emerald-400 border border-emerald-500/30"><i class="fa-solid fa-check mr-1"></i>APROBADO</span>`;
        if (l.status === 'REJECTED') statusBadge = `<span class="px-2 py-1 rounded text-xs bg-rose-500/20 text-rose-400 border border-rose-500/30"><i class="fa-solid fa-xmark mr-1"></i>RECHAZADO</span>`;

        // Botones Admin
        let actionBtns = '-';
        if (state.user.role === 'Administrador' && l.status === 'PENDING') {
            actionBtns = `
                <button onclick="updateLeaveStatus(${l.id}, 'approve')" class="text-emerald-400 hover:text-emerald-300 mr-3" title="Aprobar"><i class="fa-solid fa-circle-check text-lg"></i></button>
                <button onclick="updateLeaveStatus(${l.id}, 'reject')" class="text-rose-400 hover:text-rose-300" title="Rechazar"><i class="fa-solid fa-circle-xmark text-lg"></i></button>
            `;
        }

        return `
            <tr class="border-b border-slate-700/50 hover:bg-slate-700/20 transition-colors">
                <td class="py-4 px-6 text-sm font-medium text-white">${l.employee_name} ${state.user.role !== 'Trabajador' ? '' : '(Tú)'}</td>
                <td class="py-4 px-6 text-sm text-slate-300">${l.start_date} al ${l.end_date}</td>
                <td class="py-4 px-6 text-sm text-slate-400 max-w-xs truncate" title="${l.reason}">${l.reason}</td>
                <td class="py-4 px-6">${statusBadge}</td>
                ${state.user.role === 'Administrador' ? `<td class="py-4 px-6">${actionBtns}</td>` : ''}
            </tr>
        `;
    }).join('');

    if (state.leaves.length === 0) tbody = `<tr><td colspan="5" class="py-8 text-center text-slate-500">No hay permisos cursados.</td></tr>`;

    content.innerHTML = `
        <div class="max-w-7xl mx-auto animate-fade-in-up">
            <div class="flex flex-col md:flex-row justify-between items-start md:items-center mb-8 gap-4">
                <div>
                    <h2 class="text-2xl font-bold text-white flex items-center gap-2">
                        <i class="fa-solid fa-plane-departure text-blue-500"></i> Gestión de Permisos
                    </h2>
                    <p class="text-slate-400 mt-1 text-sm">Registro documental de inasistencias justificadas o vacaciones.</p>
                </div>
                ${state.user.role === 'Trabajador' || state.user.role === 'Administrador' ? `
                <button onclick="document.getElementById('leave-modal').classList.remove('hidden')" class="bg-blue-600 hover:bg-blue-500 text-white px-5 py-2 rounded-lg font-medium shadow-lg hover:shadow-blue-500/50 transition-all flex items-center gap-2">
                    <i class="fa-solid fa-plus"></i> Solicitar Permiso
                </button>
                ` : ''}
            </div>

            <!-- Modal UI para Nuevo Permiso -->
            <div id="leave-modal" class="hidden fixed inset-0 bg-slate-900/80 backdrop-blur-sm z-50 flex items-center justify-center p-4">
                <div class="bg-slate-800 border border-slate-700/60 rounded-2xl w-full max-w-md shadow-2xl p-6">
                    <div class="flex justify-between items-center mb-5">
                        <h3 class="text-lg font-bold text-white">Nuevo Permiso</h3>
                        <button onclick="document.getElementById('leave-modal').classList.add('hidden')" class="text-slate-400 hover:text-white"><i class="fa-solid fa-xmark text-xl"></i></button>
                    </div>
                    <form onsubmit="requestLeave(event)" class="space-y-4">
                        <div class="grid grid-cols-2 gap-4">
                            <div>
                                <label class="block text-xs font-medium text-slate-400 mb-1">Desde</label>
                                <input type="date" id="leave-start" required class="w-full bg-slate-900 border border-slate-700 text-sm text-slate-100 rounded-lg p-2 focus:border-blue-500 focus:ring-1 focus:ring-blue-500" style="color-scheme: dark;">
                            </div>
                            <div>
                                <label class="block text-xs font-medium text-slate-400 mb-1">Hasta</label>
                                <input type="date" id="leave-end" required class="w-full bg-slate-900 border border-slate-700 text-sm text-slate-100 rounded-lg p-2 focus:border-blue-500 focus:ring-1 focus:ring-blue-500" style="color-scheme: dark;">
                            </div>
                        </div>
                        <div>
                            <label class="block text-xs font-medium text-slate-400 mb-1">Motivo detallado</label>
                            <textarea id="leave-reason" required rows="3" class="w-full bg-slate-900 border border-slate-700 text-sm text-slate-100 rounded-lg p-3 focus:border-blue-500 focus:ring-1 focus:ring-blue-500 placeholder-slate-600" placeholder="Ej: Viaje por asuntos familiares..."></textarea>
                        </div>
                        <div class="pt-2">
                            <button type="submit" class="w-full bg-blue-600 hover:bg-blue-500 text-white font-medium py-2 rounded-lg transition-colors">Enviar Solicitud</button>
                        </div>
                    </form>
                </div>
            </div>

            <div class="bg-slate-800/50 backdrop-blur-md border border-slate-700/70 rounded-2xl shadow-xl overflow-hidden mt-6">
                <div class="overflow-x-auto">
                    <table class="w-full text-left border-collapse">
                        <thead class="bg-slate-900/40 text-xs uppercase tracking-wider text-slate-400 font-semibold border-b border-slate-700">
                            <tr>
                                <th class="py-4 px-6">Empleado</th>
                                <th class="py-4 px-6">Fechas</th>
                                <th class="py-4 px-6">Motivo</th>
                                <th class="py-4 px-6">Estado</th>
                                ${state.user.role === 'Administrador' ? `<th class="py-4 px-6">Acciones</th>` : ''}
                            </tr>
                        </thead>
                        <tbody>${tbody}</tbody>
                    </table>
                </div>
            </div>
        </div>
    `;
}

// Add simplistic Tailwind animation & custom scrollbar to head
const style = document.createElement('style');
style.textContent = `
    @keyframes fadeInUp {
        from { opacity: 0; transform: translateY(15px); }
        to { opacity: 1; transform: translateY(0); }
    }
    .animate-fade-in-up {
        animation: fadeInUp 0.4s ease-out forwards;
    }
    .custom-scrollbar::-webkit-scrollbar {
        width: 6px;
        height: 6px;
    }
    .custom-scrollbar::-webkit-scrollbar-track {
        background: rgba(30, 41, 59, 0.5); 
        border-radius: 4px;
    }
    .custom-scrollbar::-webkit-scrollbar-thumb {
        background: rgba(71, 85, 105, 0.8); 
        border-radius: 4px;
    }
    .custom-scrollbar::-webkit-scrollbar-thumb:hover {
        background: rgba(100, 116, 139, 1); 
    }
`;
document.head.appendChild(style);

// Bootstrap Engine
initApp();
