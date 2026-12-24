import { showToast } from './toast.js';

const csrftoken = document.cookie.split('; ').find(value => value.startsWith('csrftoken='))?.split('=')[1];

document.addEventListener('DOMContentLoaded', () => {
    const submitForm = document.querySelector('form.submit-review-form');
    if (!submitForm) {
        return;
    }

    const reviewBox = submitForm.closest('.review-box');
    const submitButton = submitForm.querySelector('button[type="submit"]');

    submitForm.addEventListener('submit', async (event) => {
        event.preventDefault();

        const formData = new FormData(submitForm);
        formData.set('book_id', submitForm.dataset.book);
        submitButton.disabled = true;

        try {
            const response = await fetch(submitForm.dataset.url, {
                method: 'POST',
                headers: { 'X-CSRFToken': csrftoken },
                mode: 'same-origin',
                body: formData,
            });
            const data = await response.json();

            if (!response.ok || data.status !== 'ok') {
                showToast(data.message || 'Could not submit your review.', 'error');
                return;
            }

            window.location.reload();
        } catch {
            showToast('Something went wrong. Please try again.', 'error');
        } finally {
            if (submitButton.isConnected) {
                submitButton.disabled = false;
            }
        }
    });
});
