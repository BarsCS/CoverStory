document.addEventListener('DOMContentLoaded', () => {
    const search = document.querySelector('.detail-search input');
    document.addEventListener('keydown', event => {
        if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === 'k' && search?.offsetParent) {
            event.preventDefault();
            search.focus();
        }
    });
    const information = {
        about: ['About CoverStory', 'A place to discover books, track your reading and share your reviews.'],
        guidelines: ['Community guidelines', 'Discuss books with respect for other readers. Mark major spoilers in your review.'],
        privacy: ['Your privacy', 'Published reviews appear on book pages. Progress and note edits on book detail pages are saved on this device.']
    };
    document.querySelectorAll('.detail-footer [data-info]').forEach(button => {
        button.addEventListener('click', () => {
            const [title, copy] = information[button.dataset.info];
            const dialog = document.createElement('dialog');
            dialog.className = 'site-info-dialog';
            const heading = document.createElement('h2');
            heading.textContent = title;
            const paragraph = document.createElement('p');
            paragraph.textContent = copy;
            const close = document.createElement('button');
            close.textContent = 'Close';
            close.onclick = () => dialog.close();
            dialog.append(heading, paragraph, close);
            document.querySelector('.page-container').append(dialog);
            dialog.addEventListener('close', () => dialog.remove());
            dialog.showModal();
        });
    });
});
