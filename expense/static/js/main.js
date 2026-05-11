document.addEventListener('DOMContentLoaded', () => {
    // Theme Switcher
    const themeSwitch = document.getElementById('theme-switch');
    const currentTheme = localStorage.getItem('theme') || 'light';
    
    document.documentElement.setAttribute('data-theme', currentTheme);
    updateThemeIcon(currentTheme);
    
    if(themeSwitch) {
        themeSwitch.addEventListener('click', () => {
            let theme = document.documentElement.getAttribute('data-theme');
            let newTheme = theme === 'dark' ? 'light' : 'dark';
            
            document.documentElement.setAttribute('data-theme', newTheme);
            localStorage.setItem('theme', newTheme);
            updateThemeIcon(newTheme);
            
            // Update charts if they exist
            if(typeof updateChartsTheme === 'function') {
                updateChartsTheme(newTheme);
            }
        });
    }

    function updateThemeIcon(theme) {
        if(!themeSwitch) return;
        if(theme === 'dark') {
            themeSwitch.innerHTML = '<i class="fas fa-sun"></i>';
        } else {
            themeSwitch.innerHTML = '<i class="fas fa-moon"></i>';
        }
    }

    // PDF Export
    const exportBtn = document.getElementById('export-pdf');
    if(exportBtn) {
        exportBtn.addEventListener('click', () => {
            const element = document.getElementById('report-content');
            const opt = {
                margin:       1,
                filename:     'expense-report.pdf',
                image:        { type: 'jpeg', quality: 0.98 },
                html2canvas:  { scale: 2 },
                jsPDF:        { unit: 'in', format: 'letter', orientation: 'portrait' }
            };
            html2pdf().set(opt).from(element).save();
        });
    }

    // Auto dismiss alerts
    setTimeout(() => {
        const alerts = document.querySelectorAll('.alert');
        alerts.forEach(alert => {
            alert.style.opacity = '0';
            setTimeout(() => alert.remove(), 300);
        });
    }, 4000);
});
