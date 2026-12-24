export function showToast(message, type = 'success') {
    let container = document.querySelector('.toast-container');

    if (!container) {
        container = document.createElement('div');
        container.className = 'toast-container';
        container.setAttribute('aria-live', 'polite');
        container.setAttribute('aria-atomic', 'false');
        document.body.appendChild(container);
    }

    const toast = document.createElement('div');
    toast.className = `site-toast site-toast--${type}`;
    toast.setAttribute('role', type === 'error' ? 'alert' : 'status');

    const text = document.createElement('span');
    text.textContent = message;

    const closeButton = document.createElement('button');
    closeButton.className = 'site-toast__close';
    closeButton.type = 'button';
    closeButton.setAttribute('aria-label', 'Dismiss notification');
    closeButton.textContent = '×';

    let timeout;
    const dismiss = () => {
        clearTimeout(timeout);
        toast.classList.add('site-toast--leaving');
        toast.addEventListener('animationend', () => toast.remove(), { once: true });
    };

    closeButton.addEventListener('click', dismiss);
    toast.append(text, closeButton);
    container.appendChild(toast);

    timeout = window.setTimeout(dismiss, 5000);
}
