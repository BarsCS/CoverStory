document.addEventListener('DOMContentLoaded', () => {
    const page = document.querySelector('.catalog-page');
    if (!page) return;
    const grid = page.querySelector('.catalog-grid');
    const results = page.querySelector('.catalog-results');
    const searchForm = page.querySelector('.catalog-search');
    const search = searchForm.querySelector('input');
    const sort = page.querySelector('.catalog-sort select');
    const heading = page.querySelector('#catalog-heading');
    const count = page.querySelector('.catalog-count');
    const empty = page.querySelector('.catalog-empty');
    const error = page.querySelector('.catalog-error');
    const genreInputs = [...page.querySelectorAll('input[name="genre"]')];
    const ratingInputs = [...page.querySelectorAll('input[name="rating"]')];
    let books = [...grid.querySelectorAll('.catalog-book')];
    let loading = true;
    const genresOf = book => [...book.querySelectorAll('[data-genre]')].map(item => item.dataset.genre);
    const readUrl = () => {
        const params = new URLSearchParams(location.search);
        search.value = params.get('q') || '';
        const genre = params.get('genre') || '';
        genreInputs.forEach(input => { input.checked = input.value === genre; });
        if (!genreInputs.some(input => input.checked)) genreInputs[0].checked = true;
        const rating = params.get('rating') || '0';
        ratingInputs.forEach(input => { input.checked = input.value === rating; });
        if (!ratingInputs.some(input => input.checked)) ratingInputs[0].checked = true;
        sort.value = ['title', 'rating', 'author'].includes(params.get('sort')) ? params.get('sort') : 'title';
    };
    const writeUrl = (replace = false) => {
        const url = new URL(location.href);
        const values = {
            q: search.value.trim(),
            genre: genreInputs.find(input => input.checked)?.value || '',
            rating: ratingInputs.find(input => input.checked)?.value || '0',
            sort: sort.value
        };
        Object.entries(values).forEach(([key, value]) => {
            if (!value || (key === 'rating' && value === '0') || (key === 'sort' && value === 'title')) url.searchParams.delete(key);
            else url.searchParams.set(key, value);
        });
        url.searchParams.delete('page');
        history[replace ? 'replaceState' : 'pushState']({}, '', url);
    };
    const compareTitle = (a, b) => a.dataset.title.localeCompare(b.dataset.title, undefined, { sensitivity: 'base' });
    function render() {
        const genre = genreInputs.find(input => input.checked)?.value || '';
        const rating = Number(ratingInputs.find(input => input.checked)?.value || 0);
        const query = search.value.trim().toLocaleLowerCase();
        const matching = books.filter(book => {
            const text = `${book.dataset.title} ${book.dataset.author}`.toLocaleLowerCase();
            return (!genre || genresOf(book).includes(genre)) && Number(book.dataset.rating) >= rating && (!query || text.includes(query));
        });
        matching.sort((a, b) => {
            if (sort.value === 'rating') return Number(b.dataset.rating) - Number(a.dataset.rating) || compareTitle(a, b);
            if (sort.value === 'author') return a.dataset.author.localeCompare(b.dataset.author) || compareTitle(a, b);
            return compareTitle(a, b);
        });
        const visible = new Set(matching);
        books.forEach(book => { book.hidden = !visible.has(book); });
        matching.forEach(book => grid.append(book));
        heading.textContent = genre
            ? genreInputs.find(input => input.value === genre)?.nextElementSibling.textContent || 'Books'
            : query || rating ? 'Matching books' : 'All books';
        count.textContent = `${matching.length} book${matching.length === 1 ? '' : 's'}${loading ? '…' : ''}`;
        empty.hidden = loading || matching.length > 0;
        const totals = new Map();
        books.forEach(book => genresOf(book).forEach(slug => totals.set(slug, (totals.get(slug) || 0) + 1)));
        page.querySelectorAll('[data-count]').forEach(el => {
            const n = el.dataset.count === 'all' ? books.length : totals.get(el.dataset.count) || 0;
            el.textContent = n;
            const option = el.closest('[data-genre-option]');
            if (option) option.hidden = !loading && n === 0 && option.dataset.genreOption !== genre;
        });
    }
    readUrl();
    render();
    genreInputs.concat(ratingInputs).forEach(input => input.addEventListener('change', () => {
        writeUrl();
        render();
    }));
    sort.addEventListener('change', () => { writeUrl(); render(); });
    search.addEventListener('input', () => { writeUrl(true); render(); });
    searchForm.addEventListener('submit', event => { event.preventDefault(); writeUrl(); render(); });
    window.addEventListener('popstate', () => { readUrl(); render(); });

    async function loadRemaining() {
        // The list endpoint returns 24 books per page. Fetch unfiltered pages so
        // browser-side sorting and filters cover the entire catalog.
        const initiallyFiltered = new URLSearchParams(location.search).has('genre');
        let next = initiallyFiltered ? 1 : 2;
        const hasNext = page.dataset.hasNext === 'true';
        if (!initiallyFiltered && !hasNext) {
            loading = false;
            render();
            return;
        }
        try {
            while (true) {
                const url = new URL(page.dataset.listUrl, location.origin);
                url.search = new URLSearchParams({ books_only: '1', page: String(next) });
                const response = await fetch(url);
                if (!response.ok) throw new Error('Catalog unavailable');
                const html = await response.text();
                const fragment = document.createElement('template');
                fragment.innerHTML = html;
                const additions = [...fragment.content.querySelectorAll('.catalog-book')];
                if (!additions.length) break;
                if (next === 1) {
                    grid.replaceChildren();
                    books = [];
                }
                books.push(...additions);
                grid.append(...additions);
                render();
                if (additions.length < 24) break;
                next++;
            }
        } catch {
            error.hidden = false;
        } finally {
            loading = false;
            results.removeAttribute('aria-busy');
            render();
        }
    }
    results.setAttribute('aria-busy', 'true');
    loadRemaining().finally(() => results.removeAttribute('aria-busy'));
});
