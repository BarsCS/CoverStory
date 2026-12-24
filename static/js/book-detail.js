document.addEventListener('DOMContentLoaded', () => {
    const page = document.querySelector('.book-detail-page');
    if (!page) return;

    page.querySelectorAll('.ratings [data-rating]').forEach(star => {
        star.addEventListener('keydown', event => {
            if (event.key === 'Enter' || event.key === ' ') {
                event.preventDefault();
                star.click();
            }
        });
    });
    const rates = [...page.querySelectorAll('.rating-values [data-rate]')].map(el => Number(el.dataset.rate));
    page.querySelectorAll('.rating-count').forEach(el => {
        el.textContent = `${rates.length.toLocaleString()} ${rates.length === 1 ? 'rating' : 'ratings'}`;
    });
    page.querySelectorAll('.rating-bars [data-star]').forEach(row => {
        const count = rates.filter(rate => rate === Number(row.dataset.star)).length;
        const percent = rates.length ? Math.round(count / rates.length * 100) : 0;
        row.querySelector('b').style.width = `${percent}%`;
        row.querySelector('em').textContent = `${percent}%`;
    });
    const stars = page.querySelector('.score-stars');
    if (stars) {
        const average = Number(page.querySelector('.rating-summary').dataset.average.replace(',', '.')) || 0;
        stars.style.setProperty('--score-fill', `${Math.min(100, average / 5 * 100)}%`);
    }

    const list = page.querySelector('.reviews-list');
    const more = page.querySelector('.see-all-button');
    const sort = page.querySelector('.sort-button');
    let expanded = false;
    function updateReviews() {
        const reviews = [...list.querySelectorAll('.review')];
        const mode = sort.value;
        reviews.sort((a, b) => mode === 'recent'
            ? Number(b.dataset.date) - Number(a.dataset.date)
            : (mode === 'high' ? 1 : -1) * (Number(b.dataset.rate) - Number(a.dataset.rate))
                || Number(b.dataset.date) - Number(a.dataset.date));
        reviews.forEach((review, index) => {
            review.hidden = !expanded && index >= 2;
            list.append(review);
        });
        if (more) more.firstChild.textContent = expanded ? 'Show fewer reviews ' : 'See all reviews ';
    }
    sort.addEventListener('change', updateReviews);
    more?.addEventListener('click', () => {
        expanded = !expanded;
        updateReviews();
    });
    updateReviews();

    page.querySelector('.write-review-button')?.addEventListener('click', () => {
        const box = page.querySelector('.review-box');
        if (!box) return;
        box.hidden = false;
        box.scrollIntoView({ behavior: 'smooth', block: 'center' });
        box.querySelector('textarea').focus();
    });
    page.querySelector('.share-button')?.addEventListener('click', async event => {
        try {
            if (navigator.share) await navigator.share({ title: document.title, url: location.href });
            else {
                await navigator.clipboard.writeText(location.href);
                const button = event.currentTarget;
                button.textContent = 'Link copied';
                setTimeout(() => { button.textContent = 'Share'; }, 1800);
            }
        } catch (error) {
            if (error.name !== 'AbortError') window.prompt('Copy this link:', location.href);
        }
    });

    // Progress and notes have no server endpoints in this project. Keep edits on this device.
    const progressButton = page.querySelector('.update-progress-button');
    const noteButton = page.querySelector('.add-note-button');
    if (!progressButton && !noteButton) return;
    const key = `coverstory-detail:${page.dataset.user}:${page.dataset.book}`;
    let saved = {};
    try { saved = JSON.parse(localStorage.getItem(key) || '{}'); } catch {}
    function persist() {
        try { localStorage.setItem(key, JSON.stringify(saved)); } catch {}
    }
    function renderProgress() {
        if (!progressButton) return;
        const pages = saved.pages ?? Number(progressButton.dataset.pages);
        const total = saved.total;
        const label = page.querySelector('.progress-label');
        label.replaceChildren();
        const text = document.createElement('span');
        text.textContent = total ? `${pages} of ${total} pages` : `${pages} pages read`;
        label.append(text);
        const track = page.querySelector('.progress-track');
        if (total) {
            const percent = Math.min(100, Math.round(pages / total * 100));
            const value = document.createElement('strong');
            value.textContent = `${percent}%`;
            label.append(value);
            track.querySelector('b').style.width = `${percent}%`;
        }
    }
    function renderNote() {
        if (!saved.note) return;
        const card = page.querySelector('.notes-card');
        let note = card.querySelector('.personal-note');
        if (!note) {
            note = document.createElement('div');
            note.className = 'personal-note';
            card.insertBefore(note, noteButton);
        }
        note.replaceChildren();
        const label = document.createElement('span');
        label.textContent = `P. ${saved.pages ?? progressButton?.dataset.pages ?? 0} · ON THIS DEVICE`;
        const content = document.createElement('p');
        content.textContent = saved.note;
        note.append(label, content);
    }
    function openEditor(title, fields, onSave) {
        const dialog = document.createElement('dialog');
        dialog.className = 'detail-dialog';
        const form = document.createElement('form');
        const heading = document.createElement('h2');
        heading.textContent = title;
        const hint = document.createElement('p');
        hint.textContent = 'Changes are saved on this device.';
        form.append(heading, hint);
        const inputs = {};
        fields.forEach(field => {
            const label = document.createElement('label');
            label.textContent = field.label;
            const input = document.createElement(field.type === 'textarea' ? 'textarea' : 'input');
            if (field.type !== 'textarea') input.type = field.type;
            if (field.type === 'number') { input.min = field.min; input.step = '1'; }
            input.value = field.value;
            input.required = true;
            inputs[field.name] = input;
            label.append(input);
            form.append(label);
        });
        const actions = document.createElement('div');
        const cancel = document.createElement('button');
        cancel.type = 'button';
        cancel.className = 'detail-button';
        cancel.textContent = 'Cancel';
        cancel.onclick = () => dialog.close();
        const submit = document.createElement('button');
        submit.className = 'detail-button primary';
        submit.textContent = 'Save';
        actions.append(cancel, submit);
        form.append(actions);
        form.onsubmit = event => {
            event.preventDefault();
            if (onSave(inputs) !== false) dialog.close();
        };
        dialog.append(form);
        dialog.addEventListener('close', () => dialog.remove());
        page.append(dialog);
        dialog.showModal();
    }
    progressButton?.addEventListener('click', () => {
        openEditor('Update progress', [
            { name: 'pages', label: 'Pages read', type: 'number', min: 0, value: saved.pages ?? progressButton.dataset.pages },
            { name: 'total', label: 'Total pages', type: 'number', min: 1, value: saved.total ?? '' }
        ], inputs => {
            const pages = Number(inputs.pages.value);
            const total = Number(inputs.total.value);
            if (pages > total) {
                inputs.pages.setCustomValidity('Pages read cannot exceed total pages.');
                inputs.pages.reportValidity();
                inputs.pages.oninput = () => inputs.pages.setCustomValidity('');
                inputs.total.oninput = () => inputs.pages.setCustomValidity('');
                return false;
            }
            Object.assign(saved, { pages, total });
            persist();
            renderProgress();
        });
    });
    noteButton?.addEventListener('click', () => {
        openEditor('Personal note', [{
            name: 'note', label: 'Your note', type: 'textarea',
            value: saved.note ?? page.querySelector('.personal-note p')?.textContent ?? ''
        }], inputs => {
            saved.note = inputs.note.value.trim();
            persist();
            renderNote();
        });
    });
    renderProgress();
    renderNote();
});
