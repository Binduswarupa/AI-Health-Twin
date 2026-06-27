/** What-If Simulation page logic */
document.addEventListener('DOMContentLoaded', async () => {
  if (!App.requireAuth()) return;

  // Load current profile to set slider defaults
  try {
    const data = await App.api('/health-profile');
    if (data && data.profile) {
      const p = data.profile;
      setSlider('sim-sleep', p.sleep_hours || 7);
      setSlider('sim-water', p.water_intake || 6);
      setSlider('sim-stress', p.stress_level || 5);
      document.getElementById('sim-exercise').value = p.exercise_frequency || 'none';
      document.getElementById('sim-diet').value = p.diet_type || 'mixed';
    }
  } catch (e) { /* use defaults */ }

  // Slider live update
  document.querySelectorAll('.slider-group input[type="range"]').forEach(s => {
    s.addEventListener('input', () => {
      document.getElementById(s.id + '-val').textContent = s.value;
    });
  });

  // Run simulation
  document.getElementById('sim-btn').addEventListener('click', async () => {
    const btn = document.getElementById('sim-btn');
    btn.disabled = true;
    btn.textContent = 'Simulating...';

    const changes = {
      sleep_hours: parseFloat(document.getElementById('sim-sleep').value),
      water_intake: parseInt(document.getElementById('sim-water').value),
      stress_level: parseInt(document.getElementById('sim-stress').value),
      exercise_frequency: document.getElementById('sim-exercise').value,
      diet_type: document.getElementById('sim-diet').value
    };

    try {
      const res = await App.api('/simulate', {
        method: 'POST',
        body: JSON.stringify({ changes })
      });
      renderSimResults(res);
      App.showToast('Simulation complete!', 'success');
    } catch (err) {
      App.showToast(err.message, 'error');
    }
    btn.disabled = false;
    btn.textContent = 'Run Simulation';
  });
});

function setSlider(id, val) {
  const el = document.getElementById(id);
  if (el) { el.value = val; document.getElementById(id + '-val').textContent = val; }
}

function renderSimResults(data) {
  const el = document.getElementById('sim-results');
  el.style.display = 'block';

  const cur = data.current;
  const sim = data.simulated;
  const diff = data.score_change;
  const diffClass = diff >= 0 ? 'change-positive' : 'change-negative';
  const diffSign = diff >= 0 ? '+' : '';

  let risksHTML = '';
  for (const [key, curRisk] of Object.entries(cur.risks)) {
    const simRisk = sim.risks[key];
    const name = key.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase());
    const rDiff = (simRisk.risk_percentage - curRisk.risk_percentage).toFixed(1);
    const rClass = rDiff <= 0 ? 'change-positive' : 'change-negative';
    const rSign = rDiff <= 0 ? '' : '+';
    risksHTML += `
      <div class="risk-item">
        <span class="risk-name">${name}</span>
        <span>${curRisk.risk_percentage}%</span>
        <span style="color:var(--primary);margin:0 0.5rem">→</span>
        <span>${simRisk.risk_percentage}%</span>
        <span class="risk-badge ${rClass}" style="background:${rDiff<=0?'rgba(34,197,94,0.12)':'rgba(239,68,68,0.12)'};color:${rDiff<=0?'var(--success)':'var(--danger)'}">${rSign}${rDiff}%</span>
      </div>`;
  }

  el.innerHTML = `
    <div class="card" style="margin-bottom:1.5rem">
      <div class="card-header"><h3>📊 Health Score Comparison</h3></div>
      <div class="comparison">
        <div><div class="value">${cur.score}</div><div class="label">Current (${cur.category})</div></div>
        <div class="arrow">→</div>
        <div><div class="value ${diffClass}">${sim.score}</div><div class="label">Simulated (${sim.category})</div></div>
      </div>
      <div style="text-align:center;font-size:1.25rem;font-weight:700" class="${diffClass}">${diffSign}${diff} points</div>
    </div>
    <div class="card">
      <div class="card-header"><h3>⚕️ Risk Changes</h3></div>
      ${risksHTML}
    </div>`;
}
