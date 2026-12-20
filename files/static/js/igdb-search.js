import {wishButton} from './wishlist.js';
import {apiFetch, responseJson} from './api.js';
import {refreshIgdbPlaytime, renderGameCategories, setCoverUrl, updateDekuDealsLink} from './games.js';
import {selectAddonGame} from './copies.js';
import {igdbCategoryNames} from './game-genres.js';

let timeout;
let controller;
let requestSequence = 0;

function hideResults(results) {
    clearTimeout(timeout);
    controller?.abort();
    controller = undefined;
    requestSequence += 1;
    results.replaceChildren();
    results.style.display = 'none';
}

function releaseYear(game) {
    return Number.isFinite(game.first_release_date)
        ? new Date(game.first_release_date * 1000).getUTCFullYear() || ''
        : '';
}

export function selectGame(game, results = document.getElementById('searchResults')) {
    if (!selectAddonGame(game.id)) return;
    hideResults(results);
    const set = (id, value = '') => { document.getElementById(id).value = value; };
    const year = releaseYear(game);
    set('titleInput', game.name);
    setCoverUrl(game.cover?.image_id ? `https://images.igdb.com/igdb/image/upload/t_cover_big/${game.cover.image_id}.jpg` : '');
    set('releaseYearSearch', year);
    set('releaseInput', year);
    set('igdbIdInput', game.id || '');
    refreshIgdbPlaytime(game.id, game.igdb_playtime);
    set('igdbUrlInput', game.url || '');
    set('engineInput', (game.game_engines || []).map(engine => engine.name).join(', '));
    set('platformsInput', (game.platforms || []).map(platform => platform.name).join(', '));
    const companies = game.involved_companies || [];
    set('devInput', companies.filter(item => item.developer && item.company).map(item => item.company.name).join(', '));
    set('pubInput', companies.filter(item => item.publisher && item.company).map(item => item.company.name).join(', '));
    set('ageRatingInput', game.mapped_age_rating || '');
    renderGameCategories({genres: igdbCategoryNames(game.genres), themes: igdbCategoryNames(game.themes)});
    if (!document.getElementById('gameId').value) {
        const slot = document.getElementById('gameWishAction');
        const modal = document.getElementById('gameModal');
        slot.replaceChildren(wishButton(game, () => bootstrap.Modal.getInstance(modal)?.hide()));
        slot.hidden = false;
    }
    updateDekuDealsLink(game.name || '');
}

function renderResults(games, results) {
    results.replaceChildren();
    games.forEach(game => {
        const button = document.createElement('button');
        button.type = 'button';
        button.className = 'list-group-item list-group-item-action d-flex align-items-center gap-3 text-bg-dark border-secondary';
        const image = document.createElement('img');
        image.src = game.cover?.image_id ? `https://images.igdb.com/igdb/image/upload/t_cover_small/${game.cover.image_id}.jpg` : 'https://via.placeholder.com/40x56?text=?';
        image.alt = 'Cover';
        image.style.cssText = 'width:40px;height:56px;object-fit:cover;border-radius:4px';
        const title = document.createElement('span');
        title.className = 'fw-bold text-white';
        const year = releaseYear(game);
        title.textContent = `${game.name || ''}${year ? ` (${year})` : ''}`;
        button.append(image, title);
        button.addEventListener('click', () => selectGame(game, results));
        results.append(button);
    });
    results.style.display = games.length ? 'block' : 'none';
}

export function initializeIgdbSearch() {
    const input = document.getElementById('titleInput');
    const yearInput = document.getElementById('releaseYearSearch');
    const typeInput = document.getElementById('gameTypeSearch');
    const results = document.getElementById('searchResults');
    document.getElementById('gameModal').addEventListener('hide.bs.modal', () => hideResults(results));
    document.getElementById('gameModal').addEventListener('game:change', () => hideResults(results));
    const scheduleSearch = () => {
        hideResults(results);
        const sequence = requestSequence;
        const query = input.value.trim();
        const releaseYear = yearInput.value.trim();
        const gameType = typeInput.value === '' ? null : Number(typeInput.value);
        if (!query || (!/^\d+$/.test(query) && query.length < 3)) {
            return;
        }
        if (releaseYear && (!/^\d{4}$/.test(releaseYear) || Number(releaseYear) < 1900 || Number(releaseYear) > 2100)) {
            return;
        }
        timeout = setTimeout(async () => {
            const activeController = new AbortController();
            controller = activeController;
            try {
                const response = await apiFetch('/api/search', {
                    method: 'POST', headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({query, release_year: releaseYear || null, game_type: gameType}), signal: activeController.signal
                });
                const games = await responseJson(response, 'Die IGDB-Suche ist fehlgeschlagen.');
                if (sequence === requestSequence && !activeController.signal.aborted) renderResults(games, results);
            } catch (error) {
                if (error.name !== 'AbortError' && sequence === requestSequence) alert(error.message);
            } finally {
                if (controller === activeController) controller = undefined;
            }
        }, 500);
    };
    input.addEventListener('input', scheduleSearch);
    yearInput.addEventListener('input', scheduleSearch);
    typeInput.addEventListener('change', scheduleSearch);
    document.addEventListener('click', event => {
        if (!event.target.closest('.editor-fields')) hideResults(results);
    });
}
