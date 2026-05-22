const paths = {
  summary: "analysis/outputs/summary.json",
  opportunities: "analysis/outputs/opportunity_queue.csv",
  scorecard: "analysis/outputs/channel_scorecard.csv",
  scenarios: "analysis/outputs/elasticity_scenarios.csv",
  execution: "data/pricefx_execution_queue.csv",
  quality: "data/data_quality_checks.csv"
};

const money = new Intl.NumberFormat("en-US", {
  style: "currency",
  currency: "USD",
  maximumFractionDigits: 0
});

const compact = new Intl.NumberFormat("en-US", {
  notation: "compact",
  maximumFractionDigits: 1
});

function parseCsv(text) {
  const parseLine = (line) => {
    const values = [];
    let current = "";
    let quoted = false;
    for (let index = 0; index < line.length; index += 1) {
      const char = line[index];
      const next = line[index + 1];
      if (char === "\"" && quoted && next === "\"") {
        current += "\"";
        index += 1;
      } else if (char === "\"") {
        quoted = !quoted;
      } else if (char === "," && !quoted) {
        values.push(current);
        current = "";
      } else {
        current += char;
      }
    }
    values.push(current);
    return values;
  };
  const [headerLine, ...lines] = text.trim().split(/\r?\n/);
  const headers = parseLine(headerLine);
  return lines.map((line) => {
    const values = parseLine(line);
    return Object.fromEntries(headers.map((header, index) => [header, values[index] ?? ""]));
  });
}

async function getCsv(path) {
  const response = await fetch(path);
  return parseCsv(await response.text());
}

async function getJson(path) {
  const response = await fetch(path);
  return response.json();
}

function toMoney(value) {
  return money.format(Number(value));
}

function toPct(value) {
  return `${(Number(value) * 100).toFixed(1)}%`;
}

function setText(id, value) {
  document.getElementById(id).textContent = value;
}

function renderKpis(summary) {
  const kpis = [
    ["Product-channel records", summary.product_channel_records, "Retail, dealer, marketplace"],
    ["Weekly metric rows", compact.format(summary.weekly_rows), "Demand and margin history"],
    ["Top queue margin lift", toMoney(summary.top_queue_margin_lift), "Ranked opportunity upside"],
    ["Ready actions", summary.ready_pricefx_actions, "Clean pricing updates"]
  ];
  document.getElementById("kpi-grid").innerHTML = kpis
    .map(([label, value, note]) => `
      <article class="kpi-card">
        <span>${label}</span>
        <strong>${value}</strong>
        <em>${note}</em>
      </article>
    `)
    .join("");
}

function badgeClass(signal) {
  if (signal === "Win") return "good";
  if (signal === "Loss") return "bad";
  return "watch";
}

function renderOpportunities(rows) {
  document.getElementById("opportunity-rows").innerHTML = rows.slice(0, 8)
    .map((row) => `
      <tr>
        <td>
          <strong>${row.product_name}</strong>
          <small>${row.category}</small>
        </td>
        <td>${row.channel}</td>
        <td><span class="status ${badgeClass(row.win_loss)}">${row.win_loss}</span><small>${row.opportunity_type}</small></td>
        <td>${row.priority_score}</td>
        <td>${toMoney(row.forecast_margin_lift)}</td>
      </tr>
    `)
    .join("");

  document.getElementById("action-cards").innerHTML = rows.slice(0, 3)
    .map((row, index) => `
      <article class="action-card">
        <span>0${index + 1}</span>
        <h3>${row.primary_action}</h3>
        <p>${row.product_name} in ${row.channel}: ${toMoney(row.forecast_margin_lift)} forecast margin lift with ${toPct(row.conversion_rate)} conversion.</p>
      </article>
    `)
    .join("");
}

function renderChannelBars(rows) {
  const byChannel = rows.reduce((acc, row) => {
    acc[row.channel] ??= { revenue: 0, margin: 0 };
    acc[row.channel].revenue += Number(row.revenue);
    acc[row.channel].margin += Number(row.gross_margin);
    return acc;
  }, {});
  const maxRevenue = Math.max(...Object.values(byChannel).map((row) => row.revenue));
  document.getElementById("channel-bars").innerHTML = Object.entries(byChannel)
    .map(([channel, row]) => {
      const width = Math.max(12, (row.revenue / maxRevenue) * 100);
      return `
        <div class="bar-item">
          <div class="bar-label">
            <strong>${channel}</strong>
            <span>${toMoney(row.margin)} margin</span>
          </div>
          <div class="bar-track"><span style="width:${width}%"></span></div>
          <small>${toMoney(row.revenue)} revenue</small>
        </div>
      `;
    })
    .join("");
}

function renderScenarios(rows) {
  document.getElementById("scenario-cards").innerHTML = rows.slice(0, 5)
    .map((row) => `
      <article class="scenario-card">
        <div>
          <span>${row.channel}</span>
          <h3>${row.product_name}</h3>
          <p>${row.recommended_test}</p>
        </div>
        <dl>
          <div><dt>Price</dt><dd>${toMoney(row.current_price)} to ${toMoney(row.proposed_price)}</dd></div>
          <div><dt>Elasticity</dt><dd>${row.elasticity_estimate}</dd></div>
          <div><dt>Margin Delta</dt><dd>${toMoney(row.projected_margin_delta)}</dd></div>
        </dl>
      </article>
    `)
    .join("");
}

function renderWatchlist(scorecard) {
  const rows = [...scorecard]
    .sort((a, b) => Math.abs(Number(b.competitor_price_index) - 1) - Math.abs(Number(a.competitor_price_index) - 1))
    .slice(0, 8);
  document.getElementById("watchlist").innerHTML = rows
    .map((row) => `
      <article>
        <div>
          <strong>${row.category}</strong>
          <span>${row.channel}</span>
        </div>
        <b>${toPct(row.competitor_price_index)}</b>
        <small>${toPct(row.margin_rate)} margin rate</small>
      </article>
    `)
    .join("");
}

function renderExecution(rows) {
  document.getElementById("execution-rows").innerHTML = rows.slice(0, 10)
    .map((row) => `
      <tr>
        <td>
          <strong>${row.action_id}</strong>
          <small>${row.product_name}</small>
        </td>
        <td>${row.pricefx_rule}</td>
        <td>${row.channel}</td>
        <td>${toMoney(row.proposed_price)}</td>
        <td>${row.qa_flags}</td>
        <td><span class="status ${row.status === "Ready for approval" ? "good" : "watch"}">${row.status}</span></td>
      </tr>
    `)
    .join("");
}

function renderQuality(rows) {
  const counts = rows.reduce((acc, row) => {
    acc[row.result] = (acc[row.result] || 0) + 1;
    return acc;
  }, {});
  document.getElementById("quality-list").innerHTML = Object.entries(counts)
    .map(([result, count]) => `
      <article>
        <span class="status ${result === "Pass" ? "good" : "watch"}">${result}</span>
        <strong>${count}</strong>
        <p>${result === "Pass" ? "Ready for pricing rule QA" : "Needs analyst review"}</p>
      </article>
    `)
    .join("");
}

function wireTabs() {
  document.querySelectorAll(".surface-tabs button").forEach((button) => {
    button.addEventListener("click", () => {
      document.querySelectorAll(".surface-tabs button").forEach((item) => item.classList.remove("active"));
      document.querySelectorAll(".surface").forEach((item) => item.classList.remove("active"));
      button.classList.add("active");
      document.getElementById(button.dataset.view).classList.add("active");
    });
  });
}

async function main() {
  const [summary, opportunities, scorecard, scenarios, execution, quality] = await Promise.all([
    getJson(paths.summary),
    getCsv(paths.opportunities),
    getCsv(paths.scorecard),
    getCsv(paths.scenarios),
    getCsv(paths.execution),
    getCsv(paths.quality)
  ]);
  setText("hero-action", summary.top_opportunity.primary_action);
  setText(
    "hero-context",
    `${summary.top_opportunity.product_name} in ${summary.top_opportunity.channel} leads the queue with ${toMoney(summary.top_opportunity.forecast_margin_lift)} estimated margin lift.`
  );
  renderKpis(summary);
  renderOpportunities(opportunities);
  renderChannelBars(scorecard);
  renderScenarios(scenarios);
  renderWatchlist(scorecard);
  renderExecution(execution);
  renderQuality(quality);
  wireTabs();
}

main();
