/* static/js/main.js */
document.addEventListener('DOMContentLoaded', () => {


  // 2. Mobile Navbar Toggle
  const navToggle = document.getElementById('nav-toggle');
  const navCenter = document.getElementById('nav-center');

  if (navToggle) {
    navToggle.addEventListener('click', () => {
      navCenter.classList.toggle('open');
    });
  }

  // 3. Dropdown Logic
  const dropdownToggle = document.getElementById('user-dropdown');
  const dropdownMenu = document.getElementById('user-menu');

  if (dropdownToggle) {
    dropdownToggle.addEventListener('click', (e) => {
      e.stopPropagation();
      dropdownMenu.classList.toggle('show');
    });
  }

  // Click outside to close nav or dropdown
  window.addEventListener('click', (e) => {
    if (navCenter && navCenter.classList.contains('open') && !navCenter.contains(e.target) && !navToggle.contains(e.target)) {
      navCenter.classList.remove('open');
    }
    if (dropdownMenu && dropdownMenu.classList.contains('show') && !dropdownToggle.contains(e.target) && !dropdownMenu.contains(e.target)) {
      dropdownMenu.classList.remove('show');
    }
  });

  // 4. Alert Auto-Dismiss
  const alerts = document.querySelectorAll('.alert');
  alerts.forEach(alert => {
    setTimeout(() => {
      alert.style.opacity = '0';
      alert.style.transition = '0.5s';
      setTimeout(() => alert.remove(), 500);
    }, 5000);
  });

  // 5. Tab Switching
  const tabBtns = document.querySelectorAll('.tab-btn');
  tabBtns.forEach(btn => {
    btn.addEventListener('click', () => {
      const targetId = btn.getAttribute('data-tab-target');
      const parent = btn.closest('.tabs-container') || document;
      
      // Deactivate all
      const groupName = btn.getAttribute('data-tab-group');
      const selectorPrefix = groupName ? `[data-tab-group="${groupName}"]` : '';
      
      parent.querySelectorAll(`.tab-btn${selectorPrefix}`).forEach(b => b.classList.remove('active'));
      parent.querySelectorAll(`.tab-content${selectorPrefix}`).forEach(c => c.classList.remove('active'));
      
      // Activate target
      btn.classList.add('active');
      document.getElementById(targetId).classList.add('active');
    });
  });

  // 6. Modal Logic
  const modalTriggers = document.querySelectorAll('[data-modal-target]');
  modalTriggers.forEach(trigger => {
    trigger.addEventListener('click', () => {
      const targetId = trigger.getAttribute('data-modal-target');
      document.getElementById(targetId).classList.add('open');
    });
  });

  const modalCloses = document.querySelectorAll('.modal-close, .modal-overlay');
  modalCloses.forEach(close => {
    close.addEventListener('click', (e) => {
      if (e.target === close || close.classList.contains('modal-close')) {
        close.closest('.modal-overlay').classList.remove('open');
      }
    });
  });

  // 7. Smooth Scroll
  document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
      if (this.getAttribute('href') === '#') return;
      e.preventDefault();
      const target = document.querySelector(this.getAttribute('href'));
      if (target) {
        target.scrollIntoView({ behavior: 'smooth' });
      }
    });
  });

  // 8. Active Nav Class (Server-side done, Client-side fallback if needed)
  if (!document.querySelector('.nav-link.active')) {
    const currentPath = window.location.pathname;
    document.querySelectorAll('.nav-link').forEach(link => {
      if (link.getAttribute('href') === currentPath) {
        link.classList.add('active');
      }
    });
  }
});
