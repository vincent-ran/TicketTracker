document.addEventListener('DOMContentLoaded', () => {
    const btn = document.getElementById('darkModeBtn');
    const icon = document.getElementById('themeIcon');
    const root = document.documentElement;

    if (!btn || !icon) return; // if button/icon did not load, escape

    // update the button based on the current theme
    function updateButton(theme) {
        const isDark = theme === 'dark';
        icon.classList.toggle('bi-sun', isDark);
        icon.classList.toggle('bi-moon-fill', !isDark);
    }

    // init button based on current theme
    updateButton(root.getAttribute('data-bs-theme') || 'light');

    // onclick, switch to the other theme and update button
    btn.addEventListener('click', () => {
        const nextTheme
            = root.getAttribute('data-bs-theme') === 'dark' ? 'light' : 'dark';
        root.setAttribute('data-bs-theme', nextTheme);
        localStorage.setItem('bs-theme', nextTheme);

        updateButton(nextTheme);
    });
});