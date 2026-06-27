/**
 * AI Health Twin — Core Application Module
 * Handles auth state, API calls, navigation, toasts, and shared utilities.
 */
const API_BASE = 'http://localhost:5000/api';

const App = {
  token: localStorage.getItem('ht_token'),
  user: JSON.parse(localStorage.getItem('ht_user') || 'null'),

  isLoggedIn() { return !!this.token; },

  setAuth(token, user) {
    this.token = token;
    this.user = user;
    localStorage.setItem('ht_token', token);
    localStorage.setItem('ht_user', JSON.stringify(user));
  },

  clearAuth() {
    this.token = null;
    this.user = null;
    localStorage.removeItem('ht_token');
    localStorage.removeItem('ht_user');
  },

  logout() {
    this.clearAuth();
    window.location.href = '/login.html';
  },

  headers(json = true) {
    const h = {};
    if (this.token) h['Authorization'] = `Bearer ${this.token}`;
    if (json) h['Content-Type'] = 'application/json';
    return h;
  },

  async api(endpoint, options = {}) {
    try {
      const res = await fetch(`${API_BASE}${endpoint}`, {
        headers: this.headers(),
        ...options
      });
      const data = await res.json();
      if (res.status === 401) {
        this.clearAuth();
        window.location.href = '/login.html';
        return null;
      }
      if (!res.ok) {
        throw new Error(data.error || `Request failed (${res.status})`);
      }
      return data;
    } catch (err) {
      console.error(`API Error [${endpoint}]:`, err);
      throw err;
    }
  },

  // Toast Notifications
  showToast(message, type = 'info') {
    let container = document.getElementById('toast-container');
    if (!container) {
      container = document.createElement('div');
      container.id = 'toast-container';
      container.className = 'toast-container';
      document.body.appendChild(container);
    }
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    const icons = { success: '✓', error: '✕', info: 'ℹ' };
    toast.innerHTML = `<span>${icons[type] || 'ℹ'}</span> ${message}`;
    container.appendChild(toast);
    setTimeout(() => { toast.style.opacity = '0'; setTimeout(() => toast.remove(), 300); }, 4000);
  },

  // Loading overlay
  showLoading(msg = 'Loading...') {
    let el = document.getElementById('loading-overlay');
    if (!el) {
      el = document.createElement('div');
      el.id = 'loading-overlay';
      el.className = 'loading-overlay';
      el.innerHTML = `<div class="spinner"></div><p>${msg}</p>`;
      document.body.appendChild(el);
    } else {
      el.querySelector('p').textContent = msg;
      el.style.display = 'flex';
    }
  },

  hideLoading() {
    const el = document.getElementById('loading-overlay');
    if (el) el.style.display = 'none';
  },

  // Update nav based on auth state
  updateNav() {
    document.querySelectorAll('.nav-auth').forEach(el => el.style.display = this.isLoggedIn() ? 'flex' : 'none');
    document.querySelectorAll('.nav-guest').forEach(el => el.style.display = this.isLoggedIn() ? 'none' : 'flex');
    const userEl = document.getElementById('nav-user-name');
    if (userEl && this.user) userEl.textContent = this.user.name;

    // Highlight active link
    const path = window.location.pathname;
    document.querySelectorAll('.nav-links a').forEach(a => {
      a.classList.toggle('active', a.getAttribute('href') === path);
    });
  },

  // Guard: redirect to login if not authenticated
  requireAuth() {
    if (!this.isLoggedIn()) {
      window.location.href = '/login.html';
      return false;
    }
    return true;
  },

  // Hamburger toggle
  initMobileNav() {
    const btn = document.querySelector('.hamburger');
    const links = document.querySelector('.nav-links');
    if (btn && links) {
      btn.addEventListener('click', () => links.classList.toggle('open'));
    }
  },

  // Convert markdown-like text to HTML
  renderMarkdown(text) {
    if (!text) return '';
    return text
      .replace(/### (.*)/g, '<h3>$1</h3>')
      .replace(/## (.*)/g, '<h2>$1</h2>')
      .replace(/# (.*)/g, '<h1>$1</h1>')
      .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
      .replace(/\*(.*?)\*/g, '<em>$1</em>')
      .replace(/^- (.*)/gm, '<li>$1</li>')
      .replace(/^(\d+)\. (.*)/gm, '<li>$2</li>')
      .replace(/(<li>.*<\/li>\n?)+/g, '<ul>$&</ul>')
      .replace(/\n{2,}/g, '<br><br>')
      .replace(/\n/g, '<br>')
      .replace(/---/g, '<hr>');
  },

  // Format date
  formatDate(iso) {
    if (!iso) return 'N/A';
    return new Date(iso).toLocaleDateString('en-US', {
      year: 'numeric', month: 'short', day: 'numeric',
      hour: '2-digit', minute: '2-digit'
    });
  },

  // Risk level CSS class
  riskClass(level) {
    return { Low: 'risk-low', Medium: 'risk-medium', High: 'risk-high' }[level] || '';
  },

  // Category color
  categoryColor(cat) {
    return { Excellent: '#22c55e', Good: '#0ea5e9', Average: '#f59e0b', Poor: '#ef4444' }[cat] || '#6b7280';
  },

  init() {
    this.updateNav();
    this.initMobileNav();
  }
};

document.addEventListener('DOMContentLoaded', () => App.init());
