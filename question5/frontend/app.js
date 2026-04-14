let currentPage = 1;
const pageSize = 10;

let monthlyTrendChart;
let byStateChart;
let byZipChart;
let distributionChart;

function getFilters() {
  const year = document.getElementById("year")?.value || "";
  const month = document.getElementById("month")?.value || "";
  const state = document.getElementById("state")?.value || "";
  const zip = document.getElementById("zip")?.value || "";
  const facility = document.getElementById("facility")?.value || "";

  const params = new URLSearchParams();
  if (year) params.append("year", year);
  if (month) params.append("month", month);
  if (state) params.append("state", state);
  if (zip) params.append("zip", zip);
  if (facility) params.append("facility", facility);

  return params;
}

async function loadFilters() {
  const res = await fetch("/api/filters");
  const data = await res.json();

  const yearSelect = document.getElementById("year");
  const monthSelect = document.getElementById("month");
  const stateSelect = document.getElementById("state");

  if (yearSelect) {
    data.years.forEach((year) => {
      const option = document.createElement("option");
      option.value = year;
      option.textContent = year;
      yearSelect.appendChild(option);
    });
  }

  if (monthSelect) {
    data.months.forEach((month) => {
      const option = document.createElement("option");
      option.value = month;
      option.textContent = month;
      monthSelect.appendChild(option);
    });
  }

  if (stateSelect) {
    data.states.forEach((state) => {
      const option = document.createElement("option");
      option.value = state;
      option.textContent = state;
      stateSelect.appendChild(option);
    });
  }
}

async function loadSummary() {
  const params = getFilters();
  const res = await fetch(`/api/summary?${params.toString()}`);
  const data = await res.json();

  document.getElementById("totalFacilities").textContent = data.total ?? "-";
  document.getElementById("avgMortality").textContent = data.avgMortality ?? "-";
  document.getElementById("minMortality").textContent = data.minMortality ?? "-";
  document.getElementById("maxMortality").textContent = data.maxMortality ?? "-";

  renderRankingList("topHighest", data.top10Highest, true);
  renderRankingList("topLowest", data.top10Lowest, false);
}

function renderRankingList(elementId, items, desc = true) {
  const ul = document.getElementById(elementId);
  if (!ul) return;

  ul.innerHTML = "";
  if (!items || items.length === 0) {
    ul.innerHTML = "<li>No data</li>";
    return;
  }

  items.forEach((item) => {
    const li = document.createElement("li");
    li.textContent = `${item.facility_name} (${item.state}, ${item.zip_code}) - ${item.mortality_rate}`;
    ul.appendChild(li);
  });
}

async function loadTable() {
  const params = getFilters();
  params.append("page", currentPage);
  params.append("pageSize", pageSize);

  const res = await fetch(`/api/table?${params.toString()}`);
  const data = await res.json();

  const tbody = document.getElementById("tableBody");
  if (!tbody) return;

  tbody.innerHTML = "";

  if (!data.data || data.data.length === 0) {
    tbody.innerHTML = `<tr><td colspan="6">No data</td></tr>`;
  } else {
    data.data.forEach((row) => {
      const tr = document.createElement("tr");
      tr.innerHTML = `
        <td>${row.facility_name}</td>
        <td>${row.state}</td>
        <td>${row.zip_code}</td>
        <td>${row.year}</td>
        <td>${row.month}</td>
        <td>${row.mortality_rate}</td>
      `;
      tbody.appendChild(tr);
    });
  }

  const totalPages = Math.max(1, Math.ceil((data.total || 0) / pageSize));
  document.getElementById("pageInfo").textContent = `Page ${data.page} of ${totalPages}`;
  document.getElementById("prevPage").disabled = data.page <= 1;
  document.getElementById("nextPage").disabled = data.page >= totalPages;
}

async function loadAnalysis() {
  const params = getFilters();
  const res = await fetch(`/api/analysis?${params.toString()}`);
  const data = await res.json();

  renderChart("monthlyTrendChart", data.monthlyTrend, "line", "Monthly Trend", "value");
  renderChart("byStateChart", data.byState, "bar", "Mortality by State", "value");
  renderChart("byZipChart", data.byZip, "bar", "Mortality by ZIP", "value");
  renderChart("distributionChart", data.distribution, "bar", "Distribution", "count");

  renderRankingTable(data.ranking);
}

function renderChart(canvasId, data, type, label, valueKey) {
  const canvas = document.getElementById(canvasId);
  if (!canvas) return;

  const labels = data.map((item) => item.label);
  const values = data.map((item) => item[valueKey]);

  const existingCharts = {
    monthlyTrendChart,
    byStateChart,
    byZipChart,
    distributionChart,
  };

  if (existingCharts[canvasId]) {
    existingCharts[canvasId].destroy();
  }

  const chart = new Chart(canvas, {
    type,
    data: {
      labels,
      datasets: [
        {
          label,
          data: values,
          borderWidth: 2,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
    },
  });

  if (canvasId === "monthlyTrendChart") monthlyTrendChart = chart;
  if (canvasId === "byStateChart") byStateChart = chart;
  if (canvasId === "byZipChart") byZipChart = chart;
  if (canvasId === "distributionChart") distributionChart = chart;
}

function renderRankingTable(rows) {
  const tbody = document.getElementById("rankingBody");
  if (!tbody) return;

  tbody.innerHTML = "";

  if (!rows || rows.length === 0) {
    tbody.innerHTML = `<tr><td colspan="4">No data</td></tr>`;
    return;
  }

  rows.forEach((row) => {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td>${row.facility_name}</td>
      <td>${row.state}</td>
      <td>${row.zip_code}</td>
      <td>${row.mortality_rate}</td>
    `;
    tbody.appendChild(tr);
  });
}

function resetFilters() {
  ["year", "month", "state", "zip", "facility"].forEach((id) => {
    const el = document.getElementById(id);
    if (el) el.value = "";
  });
  currentPage = 1;
  initializePage();
}

function bindEvents() {
  const applyBtn = document.getElementById("applyFilters");
  const resetBtn = document.getElementById("resetFilters");
  const prevBtn = document.getElementById("prevPage");
  const nextBtn = document.getElementById("nextPage");

  if (applyBtn) {
    applyBtn.addEventListener("click", () => {
      currentPage = 1;
      initializePage();
    });
  }

  if (resetBtn) {
    resetBtn.addEventListener("click", resetFilters);
  }

  if (prevBtn) {
    prevBtn.addEventListener("click", async () => {
      if (currentPage > 1) {
        currentPage -= 1;
        await loadTable();
      }
    });
  }

  if (nextBtn) {
    nextBtn.addEventListener("click", async () => {
      currentPage += 1;
      await loadTable();
    });
  }
}

async function initializePage() {
  if (document.getElementById("totalFacilities")) {
    await loadSummary();
    await loadTable();
  }

  if (document.getElementById("monthlyTrendChart")) {
    await loadAnalysis();
  }
}

document.addEventListener("DOMContentLoaded", async () => {
  await loadFilters();
  bindEvents();
  await initializePage();
});