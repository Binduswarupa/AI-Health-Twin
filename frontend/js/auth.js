/** Auth page logic — Login & Register */
document.addEventListener('DOMContentLoaded', () => {
  // If already logged in, redirect
  if (App.isLoggedIn()) {
    window.location.href = '/dashboard.html';
    return;
  }

  const loginForm = document.getElementById('login-form');
  const registerForm = document.getElementById('register-form');

  if (loginForm) {
    loginForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const btn = loginForm.querySelector('button[type="submit"]');
      btn.disabled = true;
      btn.textContent = 'Signing in...';

      try {
        const data = await App.api('/login', {
          method: 'POST',
          body: JSON.stringify({
            email: document.getElementById('email').value.trim(),
            password: document.getElementById('password').value
          })
        });
        App.setAuth(data.token, data.user);
        App.showToast('Login successful!', 'success');
        setTimeout(() => window.location.href = '/dashboard.html', 500);
      } catch (err) {
        App.showToast(err.message, 'error');
        btn.disabled = false;
        btn.textContent = 'Sign In';
      }
    });
  }

  if (registerForm) {
    registerForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const btn = registerForm.querySelector('button[type="submit"]');
      const pw = document.getElementById('password').value;
      const pw2 = document.getElementById('confirm-password').value;

      if (pw !== pw2) { App.showToast('Passwords do not match', 'error'); return; }
      if (pw.length < 6) { App.showToast('Password must be at least 6 characters', 'error'); return; }

      btn.disabled = true;
      btn.textContent = 'Creating account...';

      try {
        const data = await App.api('/register', {
          method: 'POST',
          body: JSON.stringify({
            name: document.getElementById('name').value.trim(),
            email: document.getElementById('email').value.trim(),
            password: pw
          })
        });
        App.setAuth(data.token, data.user);
        App.showToast('Account created! Set up your health profile.', 'success');
        setTimeout(() => window.location.href = '/profile.html', 500);
      } catch (err) {
        App.showToast(err.message, 'error');
        btn.disabled = false;
        btn.textContent = 'Create Account';
      }
    });
  }
});
