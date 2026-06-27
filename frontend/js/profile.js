/** Health Profile page logic */
document.addEventListener('DOMContentLoaded', async () => {
  if (!App.requireAuth()) return;

  // Load existing profile
  try {
    const data = await App.api('/health-profile');
    if (data && data.profile) fillForm(data.profile);
  } catch (e) { /* No profile yet */ }

  const form = document.getElementById('profile-form');
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const btn = form.querySelector('button[type="submit"]');
    btn.disabled = true;
    btn.textContent = 'Saving...';

    const profile = {
      name: document.getElementById('p-name').value.trim(),
      age: parseInt(document.getElementById('p-age').value),
      gender: document.getElementById('p-gender').value,
      height: parseFloat(document.getElementById('p-height').value),
      weight: parseFloat(document.getElementById('p-weight').value),
      sleep_hours: parseFloat(document.getElementById('p-sleep').value),
      water_intake: parseInt(document.getElementById('p-water').value),
      exercise_frequency: document.getElementById('p-exercise').value,
      stress_level: parseInt(document.getElementById('p-stress').value),
      smoking_status: document.getElementById('p-smoking').value,
      alcohol_consumption: document.getElementById('p-alcohol').value,
      diet_type: document.getElementById('p-diet').value
    };

    try {
      const res = await App.api('/health-profile', {
        method: 'POST',
        body: JSON.stringify(profile)
      });
      App.showToast(`Profile saved! Health Score: ${res.health_score}/100 (${res.category})`, 'success');
      btn.textContent = 'Save Profile';
      btn.disabled = false;
      // Show results
      const resultEl = document.getElementById('profile-result');
      if (resultEl) {
        resultEl.style.display = 'block';
        resultEl.innerHTML = `
          <div class="stats-grid" style="margin-top:1.5rem">
            <div class="card stat-card"><div class="stat-icon fi-1">💯</div><div class="stat-info"><div class="stat-value">${res.health_score}</div><div class="stat-label">${res.category}</div></div></div>
            <div class="card stat-card"><div class="stat-icon fi-2">⚖️</div><div class="stat-info"><div class="stat-value">${res.bmi}</div><div class="stat-label">${res.bmi_category}</div></div></div>
          </div>
          <div style="margin-top:1rem;text-align:center"><a href="/dashboard.html" class="btn btn-primary">View Full Dashboard →</a></div>`;
      }
    } catch (err) {
      App.showToast(err.message, 'error');
      btn.textContent = 'Save Profile';
      btn.disabled = false;
    }
  });
});

function fillForm(p) {
  const fields = {
    'p-name': p.name, 'p-age': p.age, 'p-gender': p.gender,
    'p-height': p.height, 'p-weight': p.weight, 'p-sleep': p.sleep_hours,
    'p-water': p.water_intake, 'p-exercise': p.exercise_frequency,
    'p-stress': p.stress_level, 'p-smoking': p.smoking_status,
    'p-alcohol': p.alcohol_consumption, 'p-diet': p.diet_type
  };
  for (const [id, val] of Object.entries(fields)) {
    const el = document.getElementById(id);
    if (el && val !== undefined) el.value = val;
  }
}
