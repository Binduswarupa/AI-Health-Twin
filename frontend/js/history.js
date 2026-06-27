/** Health History page logic */
document.addEventListener('DOMContentLoaded', async () => {
  if (!App.requireAuth()) return;
  App.showLoading('Loading history...');

  try {
    const data = await App.api('/history');
    App.hideLoading();
    renderHistory(data);
  } catch (err) {
    App.hideLoading();
    App.showToast(err.message, 'error');
  }

  // Tabs
  document.querySelectorAll('.tab-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
      document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
      btn.classList.add('active');
      document.getElementById(btn.dataset.tab).classList.add('active');
    });
  });
});

function renderHistory(data) {
  // Scores timeline
  const scoresEl = document.getElementById('history-scores');
  if (data.scores.length === 0) {
    scoresEl.innerHTML = '<div class="empty-state"><div class="icon">📊</div><h3>No score history</h3></div>';
  } else {
    scoresEl.innerHTML = '<div class="timeline">' + data.scores.map(s => `
      <div class="timeline-item">
        <div class="timeline-date">${App.formatDate(s.created_at)}</div>
        <div class="card" style="padding:1rem">
          <strong>Score: ${s.score}/100</strong> (${s.category || ''}) — BMI: ${s.bmi} (${s.bmi_category || ''})
        </div>
      </div>`).join('') + '</div>';

    // Chart
    if (data.scores.length > 1) {
      const reversed = [...data.scores].reverse();
      const ctx = document.getElementById('history-chart');
      if (ctx) {
        new Chart(ctx, {
          type: 'line',
          data: {
            labels: reversed.map((_, i) => `#${i + 1}`),
            datasets: [{
              label: 'Score', data: reversed.map(s => s.score),
              borderColor: '#00d4aa', backgroundColor: 'rgba(0,212,170,0.1)',
              fill: true, tension: 0.4
            }, {
              label: 'BMI', data: reversed.map(s => s.bmi),
              borderColor: '#6366f1', backgroundColor: 'rgba(99,102,241,0.1)',
              fill: true, tension: 0.4
            }]
          },
          options: {
            responsive: true,
            plugins: { legend: { labels: { color: '#94a3b8' } } },
            scales: {
              y: { grid: { color: 'rgba(255,255,255,0.05)' }, ticks: { color: '#94a3b8' } },
              x: { grid: { display: false }, ticks: { color: '#94a3b8' } }
            }
          }
        });
      }
    }
  }

  // Simulations
  const simEl = document.getElementById('history-sims');
  if (data.simulations.length === 0) {
    simEl.innerHTML = '<div class="empty-state"><div class="icon">🔬</div><h3>No simulations yet</h3></div>';
  } else {
    simEl.innerHTML = '<div class="timeline">' + data.simulations.map(s => {
      const c = s.comparison || {};
      return `<div class="timeline-item">
        <div class="timeline-date">${App.formatDate(s.created_at)}</div>
        <div class="card" style="padding:1rem">
          Score: ${c.current?.score || '?'} → ${c.simulated?.score || '?'} (${c.score_change >= 0 ? '+' : ''}${c.score_change || 0})
        </div>
      </div>`;
    }).join('') + '</div>';
  }

  // Recommendations
  const recEl = document.getElementById('history-recs');
  if (data.recommendations.length === 0) {
    recEl.innerHTML = '<div class="empty-state"><div class="icon">🤖</div><h3>No recommendations yet</h3></div>';
  } else {
    recEl.innerHTML = data.recommendations.map(r => `
      <div class="card" style="margin-bottom:1rem">
        <div style="font-size:0.75rem;color:var(--text-muted);margin-bottom:0.5rem">${App.formatDate(r.created_at)}</div>
        <div class="md-content" style="max-height:200px;overflow:hidden">${App.renderMarkdown(r.recommendation)}</div>
      </div>`).join('');
  }
}
