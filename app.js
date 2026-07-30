/**
 * app.js
 * Frontend application logic for India AI Policy Activity Monitor.
 * Handles data fetching, reactive filtering, search, sorting, modal drawer, and view switching.
 */

let allRecords = [];
let activeState = "ALL";
let activeCategory = "ALL";
let searchQuery = "";
let currentSort = "newest";
let currentView = "card";

// Category color CSS class mapping
const CATEGORY_CLASS_MAP = {
  "Policy & Strategy": "cat-policy",
  "Governance & Public Services": "cat-governance",
  "Infrastructure & CoE": "cat-infra",
  "MoUs & Partnerships": "cat-mous",
  "Budget & Investments": "cat-budget",
  "Skills & Talent": "cat-skills",
  "Ethics & Governance": "cat-ethics"
};

document.addEventListener("DOMContentLoaded", () => {
  initApp();
});

async function initApp() {
  setupEventListeners();
  await loadDataset();
}

async function loadDataset() {
  try {
    const res = await fetch("data/ai_policy_indian_states.json");
    if (!res.ok) throw new Error("Failed to load JSON data");
    allRecords = await res.json();
    
    renderMetrics();
    renderFilterPills();
    applyFiltersAndRender();
  } catch (err) {
    console.error("Error loading dataset:", err);
    document.getElementById("cardsView").innerHTML = `
      <div class="glass" style="padding: 40px; text-align: center; grid-column: 1/-1;">
        <i class="fa-solid fa-triangle-exclamation" style="font-size: 3rem; color: var(--accent-amber); margin-bottom: 16px;"></i>
        <h3>Unable to load dataset</h3>
        <p style="color: var(--text-secondary); margin-top: 8px;">Please verify that data/ai_policy_indian_states.json exists.</p>
      </div>
    `;
  }
}

function renderMetrics() {
  // Stat 1: Total Policies
  document.getElementById("statTotalPolicies").textContent = allRecords.length;

  // Stat 2: Active States
  const statesSet = new Set(allRecords.map(r => r.state));
  document.getElementById("statActiveStates").textContent = statesSet.size;

  // Stat 3: Collapsed Sources Count
  const totalReports = allRecords.reduce((acc, r) => acc + (r.collapsed_sources_count || 1), 0);
  const collapsedCount = totalReports - allRecords.length;
  document.getElementById("statCollapsedSources").textContent = collapsedCount > 0 ? `+${collapsedCount}` : "0";

  // Stat 4: Top Category
  const catCounts = {};
  allRecords.forEach(r => {
    catCounts[r.category] = (catCounts[r.category] || 0) + 1;
  });
  const topCat = Object.entries(catCounts).sort((a, b) => b[1] - a[1])[0];
  document.getElementById("statTopCategory").textContent = topCat ? topCat[0] : "-";
}

function renderFilterPills() {
  // State Pills
  const stateCounts = {};
  allRecords.forEach(r => {
    stateCounts[r.state] = (stateCounts[r.state] || 0) + 1;
  });

  const statePillsContainer = document.getElementById("stateFilterPills");
  let stateHtml = `
    <div class="pill ${activeState === 'ALL' ? 'active' : ''}" data-state="ALL">
      All States <span class="count-badge">${allRecords.length}</span>
    </div>
  `;

  Object.keys(stateCounts).sort().forEach(st => {
    stateHtml += `
      <div class="pill ${activeState === st ? 'active' : ''}" data-state="${st}">
        ${st} <span class="count-badge">${stateCounts[st]}</span>
      </div>
    `;
  });
  statePillsContainer.innerHTML = stateHtml;

  // Category Pills
  const catCounts = {};
  allRecords.forEach(r => {
    catCounts[r.category] = (catCounts[r.category] || 0) + 1;
  });

  const catPillsContainer = document.getElementById("categoryFilterPills");
  let catHtml = `
    <div class="pill ${activeCategory === 'ALL' ? 'active' : ''}" data-category="ALL">
      All Categories <span class="count-badge">${allRecords.length}</span>
    </div>
  `;

  Object.keys(catCounts).sort().forEach(cat => {
    catHtml += `
      <div class="pill ${activeCategory === cat ? 'active' : ''}" data-category="${cat}">
        ${cat} <span class="count-badge">${catCounts[cat]}</span>
      </div>
    `;
  });
  catPillsContainer.innerHTML = catHtml;

  // Add click handlers for pills
  statePillsContainer.querySelectorAll(".pill").forEach(p => {
    p.addEventListener("click", () => {
      activeState = p.dataset.state;
      renderFilterPills();
      applyFiltersAndRender();
    });
  });

  catPillsContainer.querySelectorAll(".pill").forEach(p => {
    p.addEventListener("click", () => {
      activeCategory = p.dataset.category;
      renderFilterPills();
      applyFiltersAndRender();
    });
  });
}

function applyFiltersAndRender() {
  let filtered = allRecords.filter(r => {
    // State Filter
    if (activeState !== "ALL" && r.state !== activeState) return false;
    // Category Filter
    if (activeCategory !== "ALL" && r.category !== activeCategory) return false;
    // Search Query Filter
    if (searchQuery.trim() !== "") {
      const q = searchQuery.toLowerCase();
      const text = `${r.headline} ${r.summary} ${r.state} ${r.category} ${r.source_name}`.toLowerCase();
      if (!text.includes(q)) return false;
    }
    return true;
  });

  // Sorting
  filtered.sort((a, b) => {
    if (currentSort === "newest") {
      return new Date(b.date) - new Date(a.date);
    } else if (currentSort === "oldest") {
      return new Date(a.date) - new Date(b.date);
    } else if (currentSort === "state") {
      return a.state.localeCompare(b.state);
    } else if (currentSort === "duplicates") {
      return (b.collapsed_sources_count || 1) - (a.collapsed_sources_count || 1);
    }
    return 0;
  });

  // Update counts
  document.getElementById("visibleCount").textContent = filtered.length;
  document.getElementById("totalCount").textContent = allRecords.length;

  if (currentView === "card") {
    renderCardView(filtered);
  } else {
    renderTableView(filtered);
  }
}

function renderCardView(records) {
  const container = document.getElementById("cardsView");
  if (records.length === 0) {
    container.innerHTML = `
      <div class="glass" style="padding: 40px; text-align: center; grid-column: 1/-1;">
        <i class="fa-solid fa-filter-circle-xmark" style="font-size: 2.5rem; color: var(--text-muted); margin-bottom: 12px;"></i>
        <h3>No matching policy activities found</h3>
        <p style="color: var(--text-secondary); margin-top: 6px;">Try adjusting your search terms or filter pills.</p>
      </div>
    `;
    return;
  }

  container.innerHTML = records.map(r => {
    const catClass = CATEGORY_CLASS_MAP[r.category] || "cat-policy";
    const dupCount = r.collapsed_sources_count || 1;
    const dateFormatted = formatDateDisplay(r.date, r.date_precision);

    return `
      <article class="policy-card glass">
        <div>
          <div class="card-top">
            <span class="state-tag"><i class="fa-solid fa-location-dot mr-1"></i> ${escapeHtml(r.state)}</span>
            <span class="category-tag ${catClass}">${escapeHtml(r.category)}</span>
          </div>

          <h3 class="card-title">
            <a href="${escapeHtml(r.source_url)}" target="_blank" rel="noopener noreferrer">
              ${escapeHtml(r.headline)}
              <i class="fa-solid fa-arrow-up-right-from-square" style="font-size: 0.75rem; margin-left: 4px; color: var(--text-muted);"></i>
            </a>
          </h3>

          <p class="card-summary">${escapeHtml(r.summary)}</p>
        </div>

        <div class="card-bottom">
          <div class="source-badge" title="Primary reporting news outlet">
            <i class="fa-solid fa-newspaper text-cyan"></i>
            <span>${escapeHtml(r.source_name)}</span>
          </div>

          <div class="date-badge" title="Announcement date">
            <i class="fa-regular fa-calendar-check text-muted"></i>
            <span>${dateFormatted}</span>
          </div>

          ${dupCount > 1 ? `
            <button class="collapsed-btn" onclick="openSourcesModal('${r.record_id}')">
              <i class="fa-solid fa-layer-group"></i> ${dupCount} Sources
            </button>
          ` : ''}
        </div>
      </article>
    `;
  }).join("");
}

function renderTableView(records) {
  const tbody = document.getElementById("datasetTableBody");
  if (records.length === 0) {
    tbody.innerHTML = `
      <tr>
        <td colspan="7" style="text-align: center; padding: 40px; color: var(--text-secondary);">
          No matching records found.
        </td>
      </tr>
    `;
    return;
  }

  tbody.innerHTML = records.map(r => {
    const catClass = CATEGORY_CLASS_MAP[r.category] || "cat-policy";
    const dupCount = r.collapsed_sources_count || 1;
    
    return `
      <tr>
        <td><code>${escapeHtml(r.record_id)}</code></td>
        <td><strong>${escapeHtml(r.state)}</strong></td>
        <td><span class="category-tag ${catClass}">${escapeHtml(r.category)}</span></td>
        <td>${escapeHtml(r.date)}</td>
        <td>
          <div style="font-weight: 600; margin-bottom: 4px;">
            <a href="${escapeHtml(r.source_url)}" target="_blank" style="color: var(--accent-cyan); text-decoration: none;">
              ${escapeHtml(r.headline)}
            </a>
          </div>
          <div style="font-size: 0.82rem; color: var(--text-secondary);">${escapeHtml(r.summary)}</div>
        </td>
        <td>${escapeHtml(r.source_name)}</td>
        <td>
          ${dupCount > 1 ? `
            <button class="collapsed-btn" onclick="openSourcesModal('${r.record_id}')">
              <i class="fa-solid fa-layer-group"></i> ${dupCount} Outlets
            </button>
          ` : '<span style="color: var(--text-muted);">1 Outlet</span>'}
        </td>
      </tr>
    `;
  }).join("");
}

function formatDateDisplay(isoDate, precision) {
  if (!isoDate) return "2024";
  try {
    const d = new Date(isoDate);
    const months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
    if (precision === "year") return `${d.getFullYear()}`;
    if (precision === "month") return `${months[d.getMonth()]} ${d.getFullYear()}`;
    return `${months[d.getMonth()]} ${d.getDate()}, ${d.getFullYear()}`;
  } catch (e) {
    return isoDate;
  }
}

function openSourcesModal(recordId) {
  const record = allRecords.find(r => r.record_id === recordId);
  if (!record) return;

  document.getElementById("modalStateHeadline").textContent = `${record.state}: Media Coverage Cluster`;
  
  document.getElementById("modalRecordSummary").innerHTML = `
    <div style="font-size: 0.85rem; color: var(--accent-cyan); font-weight: 700; text-transform: uppercase; margin-bottom: 4px;">
      ${escapeHtml(record.state)} &bull; ${escapeHtml(record.category)}
    </div>
    <div style="font-size: 1.05rem; font-weight: 600; margin-bottom: 6px;">
      ${escapeHtml(record.headline)}
    </div>
    <div style="font-size: 0.88rem; color: var(--text-secondary);">
      ${escapeHtml(record.summary)}
    </div>
  `;

  const otherSources = record.other_sources || [];
  document.getElementById("modalSourceCount").textContent = otherSources.length;

  const sourcesListContainer = document.getElementById("modalSourcesList");
  sourcesListContainer.innerHTML = otherSources.map(s => `
    <div class="source-item">
      <div class="source-item-info">
        <h5>${escapeHtml(s.source_name)}</h5>
        <p>${escapeHtml(s.headline || record.headline)}</p>
      </div>
      <a href="${escapeHtml(s.source_url)}" target="_blank" rel="noopener noreferrer" class="btn btn-primary" style="font-size: 0.78rem; padding: 6px 12px;">
        Visit Article <i class="fa-solid fa-arrow-up-right-from-square"></i>
      </a>
    </div>
  `).join("");

  document.getElementById("sourcesModal").classList.remove("hidden");
}

function setupEventListeners() {
  // Search input
  const searchInput = document.getElementById("searchInput");
  const clearSearchBtn = document.getElementById("clearSearchBtn");

  searchInput.addEventListener("input", (e) => {
    searchQuery = e.target.value;
    if (searchQuery.length > 0) {
      clearSearchBtn.classList.remove("hidden");
    } else {
      clearSearchBtn.classList.add("hidden");
    }
    applyFiltersAndRender();
  });

  clearSearchBtn.addEventListener("click", () => {
    searchInput.value = "";
    searchQuery = "";
    clearSearchBtn.classList.add("hidden");
    applyFiltersAndRender();
  });

  // Sort dropdown
  document.getElementById("sortSelect").addEventListener("change", (e) => {
    currentSort = e.target.value;
    applyFiltersAndRender();
  });

  // View Switcher
  const btnCardView = document.getElementById("btnCardView");
  const btnTableView = document.getElementById("btnTableView");
  const cardsView = document.getElementById("cardsView");
  const tableView = document.getElementById("tableView");

  btnCardView.addEventListener("click", () => {
    currentView = "card";
    btnCardView.classList.add("active");
    btnTableView.classList.remove("active");
    cardsView.classList.remove("hidden");
    tableView.classList.add("hidden");
    applyFiltersAndRender();
  });

  btnTableView.addEventListener("click", () => {
    currentView = "table";
    btnTableView.classList.add("active");
    btnCardView.classList.remove("active");
    tableView.classList.remove("hidden");
    cardsView.classList.add("hidden");
    applyFiltersAndRender();
  });

  // Modal close
  document.getElementById("closeModalBtn").addEventListener("click", () => {
    document.getElementById("sourcesModal").classList.add("hidden");
  });

  document.getElementById("sourcesModal").addEventListener("click", (e) => {
    if (e.target.id === "sourcesModal") {
      document.getElementById("sourcesModal").classList.add("hidden");
    }
  });

  // Export dropdown toggle
  const exportBtn = document.getElementById("exportBtn");
  const exportMenu = document.getElementById("exportMenu");

  exportBtn.addEventListener("click", (e) => {
    e.stopPropagation();
    exportMenu.classList.toggle("show");
  });

  document.addEventListener("click", () => {
    exportMenu.classList.remove("show");
  });
}

function escapeHtml(str) {
  if (!str) return "";
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#039;");
}
