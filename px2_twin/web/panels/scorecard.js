export function renderScorecard(result) {
  const body = document.getElementById("scorecard-body");
  const rows = result.checks
    .map((c) => {
      const lim = c.limit === null || c.limit === undefined ? "—" : String(c.limit);
      const val = typeof c.value === "number" ? c.value : String(c.value);
      const fix = c.fix_id ? `<code>${c.fix_id}</code>` : "";
      return `<tr>
        <td><span class="pill ${c.status}">${c.status}</span></td>
        <td class="mono">${c.sim}</td>
        <td>${c.name} ${fix}<div class="muted">${c.note || ""}</div></td>
        <td class="mono">${val} ${c.unit}</td>
        <td class="mono">${lim} ${c.unit}</td>
        <td class="mono">${c.validation_level}</td>
      </tr>`;
    })
    .join("");

  body.innerHTML = `<table class="score">
    <thead><tr><th>Status</th><th>Sim</th><th>Check</th><th>Value</th><th>Limit</th><th>Prov.</th></tr></thead>
    <tbody>${rows}</tbody>
  </table>`;

  const s = result.summary;
  document.getElementById("score-info").textContent =
    `${s.pass_count} PASS · ${s.warn_count} WARN · ${s.fail_count} FAIL`;
}
