document.addEventListener('DOMContentLoaded', async () => {
    const query = new URLSearchParams(location.search).get('q')?.trim().toLowerCase();
    const list = document.querySelector('.books-list');
    const status = document.querySelector('.search-results-label');
    if (!query || !list || !status) return;
    list.replaceChildren();
    let count = 0;
    try {
        for (let page = 1; ; page++) {
            const params = new URLSearchParams({ books_only: '1', page: String(page) });
            const response = await fetch(`?${params}`);
            if (!response.ok) throw new Error('Search failed');
            const html = await response.text();
            if (!html.trim()) break;
            const template = document.createElement('template');
            template.innerHTML = html;
            const books = [...template.content.querySelectorAll('.book[data-title]')];
            if (!books.length) break;
            books.forEach(book => {
                if (`${book.dataset.title} ${book.dataset.author}`.toLowerCase().includes(query)) {
                    const title = document.createElement('p');
                    title.textContent = `${book.dataset.title} · ${book.dataset.author}`;
                    book.append(title);
                    list.append(book);
                    count++;
                }
            });
        }
        status.textContent = `${count} book${count === 1 ? '' : 's'} found.`;
    } catch {
        status.textContent = 'Could not finish searching. Please try again.';
    }
});
