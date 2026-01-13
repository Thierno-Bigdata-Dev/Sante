document.addEventListener('DOMContentLoaded', function () {
    // Select all flash messages
    const flashMessages = document.querySelectorAll('.flash-message');

    flashMessages.forEach(function (message) {
        // Auto-dismiss after 5 seconds (5000ms)
        setTimeout(function () {
            dismissMessage(message);
        }, 5000);

        // Add click event for close button
        const closeBtn = message.querySelector('.flash-close-btn');
        if (closeBtn) {
            closeBtn.addEventListener('click', function () {
                dismissMessage(message);
            });
        }
    });

    function dismissMessage(message) {
        message.style.opacity = '0';
        message.style.transform = 'translateY(-20px)';
        message.style.transition = 'opacity 0.5s ease, transform 0.5s ease';

        // Remove from DOM after transition
        setTimeout(function () {
            message.remove();
        }, 500);
    }
});
