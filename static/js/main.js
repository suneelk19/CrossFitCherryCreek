document.addEventListener('DOMContentLoaded', () => {
    // Auto-dismiss non-danger flash alerts after 5 seconds
    const alerts = document.querySelectorAll('.message-container .alert');
    alerts.forEach((alert) => {
        if (!alert.classList.contains('alert-danger')) {
            setTimeout(() => {
                if (window.bootstrap && bootstrap.Alert) {
                    const instance = bootstrap.Alert.getOrCreateInstance(alert);
                    instance.close();
                }
            }, 5000);
        }
    });

    // Reusable confirmation prompt for destructive POST forms
    document.querySelectorAll('form[data-confirm]').forEach((form) => {
        form.addEventListener('submit', (event) => {
            const msg = form.getAttribute('data-confirm');
            if (msg && !window.confirm(msg)) {
                event.preventDefault();
            }
        });
    });
});

