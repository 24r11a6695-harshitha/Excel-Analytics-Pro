let currentChart = null;

async function uploadAndAnalyze() {
    const fileInput = document.getElementById("upload-file");
    if (!fileInput || !fileInput.files[0]) {
        alert("Please select a file to upload first.");
        return;
    }

    const formData = new FormData();
    formData.append("file", fileInput.files[0]);

    const sortCol = document.getElementById("sort-column") ? document.getElementById("sort-column").value : "";
    const sortOrd = document.getElementById("sort-order") ? document.getElementById("sort-order").value : "desc";
    
    if (sortCol) {
        formData.append("sort_by", sortCol);
        formData.append("sort_order", sortOrd);
    }

    document.getElementById("upload-status").innerText = "Analyzing dataset...";

    try {
        const res = await fetch("/api/upload", { 
            method: "POST", 
            body: formData 
        });

        const data = await res.json().catch(() => null);

        if (res.ok && data && data.status === "success") {
            document.getElementById("upload-status").innerText = "Dataset analyzed successfully!";
            renderDashboard(data.analysis);
            
            // --- ADDED: Auto refresh history table on successful upload ---
            loadHistory(); 
        } else {
            const errorMsg = data && data.message ? data.message : `HTTP Error ${res.status}`;
            alert("Upload Failed: " + errorMsg);
            document.getElementById("upload-status").innerText = "Upload failed.";
        }
    } catch (err) {
        console.error("Upload Error:", err);
        alert("Network Error: " + err.message);
        document.getElementById("upload-status").innerText = "Upload failed.";
    }
}

function renderDashboard(analysis) {
    document.getElementById("dashboard-results").classList.remove("hidden");

    document.getElementById("stat-rows").innerText = analysis.row_count.toLocaleString();
    document.getElementById("stat-cols").innerText = analysis.col_count.toLocaleString();

    const sortSelect = document.getElementById("sort-column");
    if (sortSelect && sortSelect.options.length <= 1) {
        sortSelect.innerHTML = `<option value="">Default Order</option>`;
        analysis.columns.forEach(col => {
            sortSelect.innerHTML += `<option value="${col}">${col}</option>`;
        });
    }

    const statsContainer = document.getElementById("stats-list");
    statsContainer.innerHTML = "";
    if (Object.keys(analysis.stats).length > 0) {
        for (const [col, val] of Object.entries(analysis.stats)) {
            statsContainer.innerHTML += `
                <div class="bg-slate-950 p-3 rounded-lg border border-slate-800 text-xs flex justify-between items-center">
                    <span class="font-bold text-white">${col}</span>
                    <div class="text-right space-x-2 text-[11px] text-slate-400">
                        <span>Sum: <strong class="text-blue-400">${val.sum}</strong></span>
                        <span>Avg: <strong class="text-white">${val.mean}</strong></span>
                    </div>
                </div>
            `;
        }
    } else {
        statsContainer.innerHTML = `<p class="text-xs text-slate-500">No numerical data detected for summary.</p>`;
    }

    const thead = document.getElementById("table-head");
    const tbody = document.getElementById("table-body");
    thead.innerHTML = `<tr>${analysis.columns.map(c => `<th class="p-2.5">${c}</th>`).join('')}</tr>`;
    tbody.innerHTML = analysis.preview_data.map(row => `
        <tr class="hover:bg-slate-800/40 transition">${analysis.columns.map(c => `<td class="p-2.5 font-mono text-[11px] text-slate-300">${row[c]}</td>`).join('')}</tr>
    `).join('');

    if (analysis.chart_data && analysis.chart_data.labels) {
        renderChart(analysis.chart_data);
    }
}

function renderChart(chartData) {
    const ctx = document.getElementById('analyticsChart').getContext('2d');
    
    if (currentChart) {
        currentChart.destroy();
    }

    currentChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: chartData.labels,
            datasets: [{
                label: chartData.label,
                data: chartData.values,
                backgroundColor: 'rgba(59, 130, 246, 0.6)',
                borderColor: 'rgba(59, 130, 246, 1)',
                borderWidth: 1,
                borderRadius: 4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: { beginAtZero: true, grid: { color: '#1e293b' }, ticks: { color: '#94a3b8' } },
                x: { grid: { color: '#1e293b' }, ticks: { color: '#94a3b8' } }
            },
            plugins: {
                legend: { labels: { color: '#f8fafc' } }
            }
        }
    });
}

// --- ADDED: Function to fetch history from SQLite and display it ---
async function loadHistory() {
    try {
        const res = await fetch("/api/history");
        const data = await res.json();

        if (res.ok && data.status === "success") {
            const tbody = document.getElementById("history-table-body");
            if (!tbody) return;

            if (!data.history || data.history.length === 0) {
                tbody.innerHTML = `<tr><td colspan="5" class="p-3 text-center text-slate-500">No upload history found.</td></tr>`;
                return;
            }

            tbody.innerHTML = data.history.map(item => `
                <tr class="hover:bg-slate-800/40 transition">
                    <td class="p-2.5 font-semibold text-white">${item.filename}</td>
                    <td class="p-2.5 font-mono">${item.row_count}</td>
                    <td class="p-2.5 font-mono">${item.col_count}</td>
                    <td class="p-2.5 text-slate-400">${item.timestamp}</td>
                    <td class="p-2.5"><span class="px-2 py-0.5 text-[10px] bg-blue-900/50 text-blue-300 border border-blue-700/50 rounded-full">${item.action_type}</span></td>
                </tr>
            `).join('');
        }
    } catch (err) {
        console.error("Failed to load history:", err);
    }
}

// --- ADDED: Auto load history on page load ---
document.addEventListener("DOMContentLoaded", () => {
    loadHistory();
});