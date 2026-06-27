/** Dashboard page logic */
document.addEventListener('DOMContentLoaded', async () => {
  if (!App.requireAuth()) return;

  App.showLoading('Loading your health dashboard...');

  try {
    const data = await App.api('/dashboard');
    App.hideLoading();

    if (!data || !data.has_profile) {
      document.getElementById('dashboard-content').innerHTML = `
        <div class="empty-state">
          <div class="icon">📋</div>
          <h3>No Health Profile Yet</h3>
          <p>Create your health profile to unlock your digital health twin.</p>
          <a href="/profile.html" class="btn btn-primary btn-lg">Create Profile</a>
        </div>`;
      return;
    }

    renderDashboard(data);
  } catch (err) {
    App.hideLoading();
    App.showToast(err.message, 'error');
  }
});

function renderDashboard(d) {
  const p = d.profile;
  const hs = d.health_score;
  const bmi = d.bmi;
  const risks = d.risks;

  // Stats
  document.getElementById('stat-score').textContent = hs.score;
  document.getElementById('stat-score-cat').textContent = hs.category;
  document.getElementById('stat-bmi').textContent = bmi.value;
  document.getElementById('stat-bmi-cat').textContent = bmi.category;
  document.getElementById('stat-sleep').textContent = p.sleep_hours + 'h';
  document.getElementById('stat-exercise').textContent = p.exercise_frequency;

  // Score circle
  const circle = document.getElementById('score-progress');
  const circumference = 2 * Math.PI * 70;
  circle.style.strokeDasharray = circumference;
  circle.style.strokeDashoffset = circumference - (hs.score / 100) * circumference;
  circle.style.stroke = hs.color;
  document.getElementById('score-number').textContent = hs.score;
  document.getElementById('score-label').textContent = hs.category;
  const badge = document.getElementById('score-badge');
  badge.textContent = hs.category;
  badge.style.background = hs.color + '20';
  badge.style.color = hs.color;

  // Risks
  const risksEl = document.getElementById('risk-list');
  risksEl.innerHTML = '';
  for (const [key, val] of Object.entries(risks)) {
    const name = key.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase());
    const cls = App.riskClass(val.risk_level);
    risksEl.innerHTML += `
      <div class="risk-item ${cls}">
        <span class="risk-name">${name}</span>
        <div class="risk-bar-wrap"><div class="risk-bar"><div class="risk-bar-fill" style="width:${val.risk_percentage}%"></div></div></div>
        <span class="risk-pct">${val.risk_percentage}%</span>
        <span class="risk-badge">${val.risk_level}</span>
      </div>`;
  }

  // Score History Chart
  if (d.score_history && d.score_history.length > 1) {
    const ctx = document.getElementById('score-chart');
    if (ctx) {
      new Chart(ctx, {
        type: 'line',
        data: {
          labels: d.score_history.map((s, i) => `#${i + 1}`),
          datasets: [{
            label: 'Health Score',
            data: d.score_history.map(s => s.score),
            borderColor: '#00d4aa',
            backgroundColor: 'rgba(0,212,170,0.1)',
            fill: true, tension: 0.4,
            pointBackgroundColor: '#00d4aa',
            pointRadius: 4
          }]
        },
        options: {
          responsive: true,
          plugins: { legend: { display: false } },
          scales: {
            y: { min: 0, max: 100, grid: { color: 'rgba(255,255,255,0.05)' }, ticks: { color: '#94a3b8' } },
            x: { grid: { display: false }, ticks: { color: '#94a3b8' } }
          }
        }
      });
    }
  }

  // AI Recommendation
  const recEl = document.getElementById('latest-rec');
  if (recEl && d.latest_recommendation) {
    recEl.innerHTML = `<div class="md-content">${App.renderMarkdown(d.latest_recommendation)}</div>`;
  } else if (recEl) {
    recEl.innerHTML = `<p style="color:var(--text-muted)">No AI recommendations yet. <a href="/coach.html">Get your first coaching session →</a></p>`;
  }
}
