import re

with open('static/js/app.js', 'r') as f:
    content = f.read()

# 1. Update State
state_target = """let state = {
    accessToken: localStorage.getItem('access_token'),
    refreshToken: localStorage.getItem('refresh_token'),
    user: null, // From /users/me/
    kpis: null,
    attendances: [],
    colleagues: [],
    leaves: [],
    currentView: 'dashboard' // dashboard | personal | vacaciones
};"""

state_replacement = """let state = {
    accessToken: localStorage.getItem('access_token'),
    refreshToken: localStorage.getItem('refresh_token'),
    user: null,
    kpis: null,
    attendances: [],
    colleagues: [],
    leaves: [],
    sedes: [],
    currentView: 'dashboard',
    attMonthFilter: new Date().getMonth() + 1,
    attYearFilter: new Date().getFullYear(),
    attSedeFilter: ''
};"""

content = content.replace(state_target, state_replacement)

# 1.1 Add logic to toggle sidebar and change Sede
utils_target = """// --- Utils ---"""
utils_replacement = """// --- Utils ---
window.toggleSidebar = function() {
    const sidebar = document.getElementById('main-sidebar');
    if(sidebar) {
        if(sidebar.classList.contains('-translate-x-full')) {
             sidebar.classList.remove('-translate-x-full');
             sidebar.classList.remove('hidden');
        } else {
             sidebar.classList.add('-translate-x-full');
             setTimeout(()=>sidebar.classList.add('hidden'), 300);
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
"""
content = content.replace(utils_target, utils_replacement)


# 2. Update loadViewData
load_target = """async function loadViewData() {
    try {
        if (state.currentView === 'dashboard') {
            const [resKpi, resAtt] = await Promise.all([
                apiFetch('/rrhh/kpis/'),
                apiFetch('/rrhh/attendance/')
            ]);
            if (resKpi.ok) state.kpis = await resKpi.json();
            if (resAtt.ok) state.attendances = await resAtt.json();
        } else if (state.currentView === 'personal') {"""

load_replacement = """async function loadViewData() {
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
        } else if (state.currentView === 'personal') {"""
content = content.replace(load_target, load_replacement)

# 3. Sidebar Toggle UI
sidebar_target = """<aside class="w-72 bg-slate-900 border-r border-slate-800 flex flex-col justify-between transition-all shadow-2xl z-20 hidden md:flex">"""
sidebar_replacement = """<aside id="main-sidebar" class="w-72 bg-slate-900 border-r border-slate-800 flex flex-col justify-between transition-transform duration-300 shadow-2xl z-20 hidden md:flex">"""
content = content.replace(sidebar_target, sidebar_replacement)

header_btn_target = """<button class="md:hidden text-slate-300 hover:text-white">
                            <i class="fa-solid fa-bars text-xl"></i>
                        </button>"""
header_btn_replacement = """<button onclick="toggleSidebar()" class="text-slate-300 hover:text-white transition-colors">
                            <i class="fa-solid fa-bars text-2xl hover:text-blue-500"></i>
                        </button>"""
content = content.replace(header_btn_target, header_btn_replacement)

# 3.1 Un-hide button for desktop
header_btn_container = """<div class="flex items-center gap-4">
                        <button onclick="toggleSidebar()" class="text-slate-300 hover:text-white transition-colors">"""
content = content.replace("""<div class="flex items-center gap-4">
                        <button class="md:hidden text-slate-300 hover:text-white">""", header_btn_container)

# 4. renderPersonalView string replace logic
find_personal_start = content.find("function renderPersonalView(content) {")
find_personal_end = content.find("function renderVacacionesView(content) {")
personal_original = content[find_personal_start:find_personal_end]

personal_new = '''function renderPersonalView(content) {
    let listItems = state.colleagues.map(emp => {
        let sedeOptions = state.sedes.map(s => `<option value="${s.id}" ${emp.sede === s.id ? 'selected' : ''}>${s.name}</option>`).join('');
        let assignUI = "";
        if (state.user.role === 'Administrador' || state.user.role === 'Visualizador') {
            assignUI = `
                <div class="mt-2 text-right w-full lg:w-auto">
                    <label class="text-xs text-slate-400 mr-2">Asignar Sede:</label>
                    <select onchange="assignSede(${emp.id}, this.value)" class="bg-slate-900 border border-slate-700 text-xs text-slate-200 rounded-lg p-1.5 focus:border-blue-500 focus:ring-1 focus:ring-blue-500 w-full sm:w-auto">
                        <option value="">Seleccione...</option>
                        ${sedeOptions}
                    </select>
                </div>
            `;
        }

        return `
            <div class="bg-slate-800/40 backdrop-blur-sm border border-slate-700/50 p-5 rounded-xl shadow-lg flex flex-col sm:flex-row items-center gap-5 hover:bg-slate-800/60 transition-colors w-full animate-fade-in-up">
                <div class="w-14 h-14 rounded-full ${avatarGradient} text-white flex items-center justify-center text-xl font-bold shadow-lg shrink-0 border border-slate-600">
                    ${emp.first_name.charAt(0)}${emp.last_name.charAt(0)}
                </div>
                <div class="flex-1 text-center sm:text-left">
                    <h3 class="text-lg font-bold text-white">${emp.first_name} ${emp.last_name}</h3>
                    <p class="text-xs text-blue-400 font-medium">${emp.position_title} &bull; ${emp.department_name}</p>
                    <p class="text-xs text-slate-500 font-mono mt-1 w-full truncate"><i class="fa-solid fa-envelope mr-1"></i>${emp.email}</p>
                </div>
                <div class="flex flex-col items-center sm:items-end w-full sm:w-auto mt-3 sm:mt-0">
                    <div class="bg-slate-900 px-3 py-1.5 rounded-full border border-slate-700/50 text-xs text-slate-400 shadow-inner">
                        <i class="fa-solid fa-building mr-1 text-blue-500"></i> ${emp.sede_name || 'Sin Sede'}
                    </div>
                    ${assignUI}
                </div>
            </div>
        `;
    }).join('');

    if (state.colleagues.length === 0) listItems = `<div class="text-center p-8 text-slate-500 col-span-full">No hay personal registrado en esta vista.</div>`;

    content.innerHTML = `
        <div class="max-w-5xl mx-auto">
            <div class="flex flex-col sm:flex-row justify-between items-start sm:items-center mb-8 gap-4 animate-fade-in-up">
                <div>
                    <h2 class="text-2xl font-bold text-white flex items-center gap-2">
                        <i class="fa-solid fa-address-book text-blue-500"></i> Directorio de Personal
                    </h2>
                    <p class="text-slate-400 mt-1 text-sm">${state.user.role === 'Trabajador' ? 'Viendo compañeros de sede: <strong class="text-blue-400">' + state.user.sede + '</strong>' : 'Viendo todas las sedes (Modo Supervisor y Edición de Sedes)'}</p>
                </div>
            </div>
            <div class="flex flex-col gap-4">
                ${listItems}
            </div>
        </div>
    `;
}

'''
content = content.replace(personal_original, personal_new)

# 5. renderDashboardView string replace logic
find_dash_start = content.find("function renderDashboardView(content) {")
find_dash_end = content.find("function renderPersonalView(content) {")
dash_original = content[find_dash_start:find_dash_end]

dash_new = '''function renderDashboardView(content) {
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
        <div class="bg-slate-800/60 p-4 rounded-xl border border-slate-700/50 flex flex-col items-center hover:bg-slate-700/40 transition-colors shadow-lg">
            <h4 class="text-sm font-bold text-slate-200 truncate w-full text-center" title="${st.name}">${st.name}</h4>
            <div class="flex gap-4 mt-3 text-xs w-full justify-around">
                <div class="text-center">
                    <span class="block text-2xl font-black text-emerald-400 drop-shadow-[0_0_8px_rgba(52,211,153,0.3)]">${st.days.size}</span>
                    <span class="text-slate-400">Días Tr.</span>
                </div>
                <div class="text-center">
                    <span class="block text-2xl font-black text-blue-400 drop-shadow-[0_0_8px_rgba(96,165,250,0.3)]">${st.totalHours.toFixed(1)}</span>
                    <span class="text-slate-400">Hrs Trabajo</span>
                </div>
            </div>
        </div>
    `).join('');

    let kpiHtml = '';
    if (state.user.role === 'Administrador' || state.user.role === 'Visualizador') {
        kpiHtml = `
            <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
                <div class="bg-slate-800/40 backdrop-blur-sm border border-slate-700/50 p-6 rounded-2xl shadow-lg relative overflow-hidden group">
                    <p class="text-sm text-slate-400 mb-1">Total Plantilla</p>
                    <h3 class="text-3xl font-bold text-white mb-2">${k.total_employees || 0}</h3>
                    <p class="text-xs text-emerald-400"><i class="fa-solid fa-building mr-1"></i>En todas las Sedes</p>
                </div>
                <div class="bg-slate-800/40 backdrop-blur-sm border border-slate-700/50 p-6 rounded-2xl shadow-lg relative overflow-hidden group">
                    <p class="text-sm text-slate-400 mb-1">Entradas (AM)</p>
                    <h3 class="text-3xl font-bold text-white mb-2">${k.daily_attendance_metrics?.staff_present_morning || 0}</h3>
                    <p class="text-xs text-slate-400">Hoy</p>
                </div>
                <div class="bg-slate-800/40 backdrop-blur-sm border border-slate-700/50 p-6 rounded-2xl shadow-lg relative overflow-hidden group">
                    <p class="text-sm text-slate-400 mb-1">Entradas (PM)</p>
                    <h3 class="text-3xl font-bold text-white mb-2">${k.daily_attendance_metrics?.staff_present_afternoon || 0}</h3>
                    <p class="text-xs text-slate-400">Hoy</p>
                </div>
                <div class="bg-slate-800/40 backdrop-blur-sm border border-slate-700/50 p-6 rounded-2xl shadow-lg relative overflow-hidden group text-rose-100">
                    <p class="text-sm text-rose-300 mb-1">Retrasos</p>
                    <h3 class="text-3xl font-bold text-rose-400 mb-2">${k.daily_attendance_metrics?.staff_late || 0}</h3>
                    <p class="text-xs text-rose-500">Alertas de Impuntualidad</p>
                </div>
            </div>
        `;
    }

    let tableRows = filteredAtts.map(a => `
        <tr class="border-b border-slate-700/50 hover:bg-slate-700/20 transition-colors">
            <td class="py-4 px-6 text-sm text-slate-300 font-mono"><i class="fa-regular fa-clock text-slate-500 mr-2"></i>${new Date(a.timestamp).toLocaleString()}</td>
            <td class="py-4 px-6 font-medium text-white">${a.full_name}</td>
            <td class="py-4 px-6">${getBadge(a.action)}</td>
        </tr>
    `).join('');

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
                <div class="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-5 gap-4 mt-6 animate-fade-in-up">
                    ${statsHtml}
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

'''
content = content.replace(dash_original, dash_new)

with open('static/js/app.js', 'w') as f:
    f.write(content)

