/** AI Health Coach page logic */
document.addEventListener('DOMContentLoaded', () => {
  if (!App.requireAuth()) return;

  document.getElementById('coach-btn').addEventListener('click', async () => {
    const btn = document.getElementById('coach-btn');
    const question = document.getElementById('coach-question').value.trim();
    btn.disabled = true;
    btn.textContent = 'Generating recommendations...';
    document.getElementById('coach-result').innerHTML = '<div class="spinner"></div><p style="text-align:center;color:var(--text-secondary)">AI is analyzing your health profile...</p>';

    try {
      const data = await App.api('/ai-coach', {
        method: 'POST',
        body: JSON.stringify({ question })
      });
      document.getElementById('coach-result').innerHTML = `
        <div style="display:flex;align-items:center;gap:8px;margin-bottom:1rem">
          <span style="font-size:1.5rem">🤖</span>
          <div>
            <strong style="color:var(--primary)">AI Health Coach</strong>
            <div style="font-size:0.75rem;color:var(--text-muted)">${App.formatDate(data.generated_at)}</div>
          </div>
        </div>
        <div class="md-content">${App.renderMarkdown(data.recommendation)}</div>`;
      App.showToast('Recommendations generated!', 'success');
    } catch (err) {
      document.getElementById('coach-result').innerHTML = `<div class="empty-state"><div class="icon">⚠️</div><h3>Error</h3><p>${err.message}</p></div>`;
      App.showToast(err.message, 'error');
    }
    btn.disabled = false;
    btn.textContent = 'Get AI Coaching';
  });

  // Quick tips
  document.querySelectorAll('.quick-tip-btn').forEach(btn => {
    btn.addEventListener('click', async () => {
      const topic = btn.dataset.topic;
      btn.disabled = true;
      try {
        const data = await App.api('/ai-coach/quick', {
          method: 'POST',
          body: JSON.stringify({ topic })
        });
        document.getElementById('coach-result').innerHTML = `
          <div style="margin-bottom:1rem"><strong style="color:var(--primary)">Quick Tip: ${topic}</strong></div>
          <div class="md-content">${App.renderMarkdown(data.tip)}</div>`;
      } catch (err) {
        App.showToast(err.message, 'error');
      }
      btn.disabled = false;
    });
  });
});
