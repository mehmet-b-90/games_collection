import {apiFetch, responseJson} from './api.js';

export function categoryLabel(names) {
    return names?.length ? names.join(' · ') : '–';
}

export function igdbCategoryNames(entries) {
    const names = new Set((entries || []).map(item => item.name?.trim()).filter(Boolean));
    return [...names].sort((a, b) => a.localeCompare(b, 'de'));
}

export function initializeGenreRefresh() {
    const grid = document.getElementById('gameGrid');
    const work = JSON.parse(grid.dataset.genreWork || '{}');
    if (!work.backfill && !work.pending) return;
    const notice = document.getElementById('genreRefreshNotice');
    let active = false;
    let complete = false;

    async function refresh() {
        if (active || complete) return;
        active = true;
        notice.hidden = false;
        notice.textContent = 'Genres und Themen werden ergänzt …';
        let state;
        let waits = 0;
        try {
            do {
                const result = await responseJson(await apiFetch('/api/games/genres/refresh', {
                    method: 'POST', headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({backfill: work.backfill === true})
                }), 'Genres und Themen konnten nicht geladen werden.');
                state = result.state;
                if (state === 'running') {
                    await new Promise(resolve => setTimeout(resolve, 2000));
                    waits += 1;
                } else {
                    waits = 0;
                    if (state === 'more') await new Promise(resolve => setTimeout(resolve, 300));
                }
            } while (state === 'more' || (state === 'running' && waits < 32));
        } catch {
            state = 'unavailable';
        }

        try {
            // Read the saved snapshot even if a different device did the work,
            // or if a later batch failed after earlier batches succeeded.
            const result = await responseJson(await apiFetch('/api/games'), 'Genres und Themen konnten nicht geladen werden.');
            const stored = new Map(result.games.map(game => [game.id, game]));
            for (const card of grid.querySelectorAll('.game-card')) {
                const game = JSON.parse(card.dataset.game);
                const fresh = stored.get(game.id);
                if (fresh && fresh.igdb_id === game.igdb_id) {
                    card.dataset.game = JSON.stringify({...game, genres: fresh.genres, themes: fresh.themes});
                }
            }
            grid.dispatchEvent(new Event('categories:updated'));
            complete = state === 'complete';
        } catch {
            complete = false;
        } finally {
            active = false;
            notice.hidden = complete;
            notice.textContent = complete ? '' : 'Genres und Themen werden beim nächsten Online-Aufruf weiter ergänzt.';
        }
    }

    window.addEventListener('online', refresh);
    refresh();
}
