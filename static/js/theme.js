// Shared theme toggle — public and admin pages
(function () {
  var isAdmin = document.querySelector('.admin-layout, .login-wrap, .edit-card') !== null;
  var saved = localStorage.getItem('theme');
  var theme = saved || (isAdmin ? 'dark' : 'light');

  applyTheme(theme);

  function halfMoonSVG(isDark) {
    // Left half = dark navy, right half = warm white
    // Proper semicircle: arc from top (16,2) to bottom (16,30) radius 14
    var navy  = '#1e293b';
    var cream = '#f1f5f9';
    var leftFill  = isDark ? navy  : cream;
    var rightFill = isDark ? cream : navy;
    var starFill  = isDark ? cream : navy;
    var sunFill   = isDark ? navy  : cream;
    var sunStroke = isDark ? cream : navy;

    return '<svg viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg">'
      // left semicircle (x < 16)
      + '<path d="M16 2 A14 14 0 0 0 16 30 L16 2 Z" fill="' + leftFill + '"/>'
      // right semicircle (x > 16)
      + '<path d="M16 2 A14 14 0 0 1 16 30 L16 2 Z" fill="' + rightFill + '"/>'
      // outer ring
      + '<circle cx="16" cy="16" r="14" stroke="#64748b" stroke-width="1.5"/>'
      // centre divider
      + '<line x1="16" y1="2" x2="16" y2="30" stroke="#64748b" stroke-width="1"/>'
      // stars on left (dark) side
      + '<circle cx="10" cy="10" r="1.3" fill="' + starFill + '" opacity="0.8"/>'
      + '<circle cx="8"  cy="18" r="0.9" fill="' + starFill + '" opacity="0.6"/>'
      + '<circle cx="12" cy="23" r="0.7" fill="' + starFill + '" opacity="0.5"/>'
      // sun on right (light) side
      + '<circle cx="22" cy="16" r="3.2" fill="' + sunFill + '" stroke="' + sunStroke + '" stroke-width="1.2"/>'
      + '</svg>';
  }

  function applyTheme(t) {
    var isDark = t === 'dark';
    if (isAdmin) {
      document.body.classList.toggle('light', !isDark);
    } else {
      document.body.classList.toggle('dark', isDark);
    }
    var btn = document.getElementById('themeToggle');
    if (btn) {
      btn.innerHTML = halfMoonSVG(isDark);
      btn.title = isDark ? 'Switch to light mode' : 'Switch to dark mode';
    }
  }

  window.toggleTheme = function () {
    var isDark = isAdmin
      ? !document.body.classList.contains('light')
      : document.body.classList.contains('dark');
    var next = isDark ? 'light' : 'dark';
    localStorage.setItem('theme', next);
    applyTheme(next);
  };
})();
