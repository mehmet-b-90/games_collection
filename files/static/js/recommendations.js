import {gameCopies} from './copies.js';
import {openGameDetails} from './games.js';

export function initializeRecommendations() {
    const modal = document.getElementById('recommendationModal');
    const genre = document.getElementById('recommendationGenre');
    const theme = document.getElementById('recommendationTheme');
    const platform = document.getElementById('recommendationPlatform');
    const status = document.getElementById('recommendationStatus');
    const grid = document.getElementById('gameGrid');
    const empty = document.getElementById('recommendationEmpty');
    const result = document.getElementById('recommendationResult');
    const resultGenres = document.getElementById('recommendationGameGenres');
    const resultThemes = document.getElementById('recommendationGameThemes');
    const cover = document.getElementById('recommendationCover');
    const draw = document.getElementById('recommendationDraw');
    const details = document.getElementById('recommendationDetails');
    let games = [];
    let matches = [];
    let suggestion;

    function setOptions(select, values) {
        const selected = select.value;
        const options = [...new Set(values)].sort((a, b) => a.localeCompare(b, 'de'));
        select.replaceChildren(select.options[0], ...options.map(value => new Option(value, value)));
        select.value = options.includes(selected) ? selected : '';
        select.disabled = !options.length;
    }

    function updateMatches() {
        matches = games.filter(game => (!genre.value || game.genres?.includes(genre.value))
            && (!theme.value || game.themes?.includes(theme.value))
            && (!platform.value || game.platforms.includes(platform.value))
            && (!status.value || game.status === status.value));
        suggestion = matches.find(game => game.id === suggestion?.id);
        empty.textContent = games.length ? 'Für diese Filter gibt es keine passenden Spiele.' : 'Deine Sammlung ist leer.';
        empty.hidden = matches.length > 0;
        result.hidden = details.hidden = !suggestion;
        resultGenres.textContent = suggestion?.genres?.join(' · ') || '';
        resultThemes.textContent = suggestion?.themes?.join(' · ') || '';
        draw.textContent = suggestion ? 'Anderes Spiel' : 'Spiel vorschlagen';
        draw.disabled = matches.length <= (suggestion ? 1 : 0);
    }

    function readCollection() {
        games = [...grid.querySelectorAll('.game-card')].map(card => {
            const game = JSON.parse(card.dataset.game);
            return {...game, platforms: [...new Set(gameCopies(game).map(copy => copy.platform))]};
        });
        setOptions(genre, games.flatMap(game => game.genres || []));
        setOptions(theme, games.flatMap(game => game.themes || []));
        setOptions(platform, games.flatMap(game => game.platforms));
        updateMatches();
    }

    function showCover(game) {
        const placeholder = document.createElement('span');
        placeholder.className = 'game-cover game-cover-empty';
        placeholder.textContent = 'Kein Cover';
        cover.replaceChildren(placeholder);
        const url = game.custom_cover_url || game.cover_url;
        if (!url) return;
        const image = new Image();
        image.className = 'game-cover';
        image.alt = '';
        image.addEventListener('error', () => image.replaceWith(placeholder), {once: true});
        cover.replaceChildren(image);
        image.src = url;
    }

    modal.addEventListener('show.bs.modal', () => {
        suggestion = undefined;
        genre.value = theme.value = platform.value = status.value = '';
        readCollection();
    });
    grid.addEventListener('categories:updated', readCollection);
    for (const select of [genre, theme, platform, status]) {
        select.addEventListener('change', () => {
            suggestion = undefined;
            updateMatches();
        });
    }

    draw.addEventListener('click', () => {
        const candidates = matches.filter(game => game.id !== suggestion?.id);
        if (!candidates.length) return;
        suggestion = candidates[Math.floor(Math.random() * candidates.length)];
        showCover(suggestion);
        document.getElementById('recommendationGameTitle').textContent = suggestion.title;
        document.getElementById('recommendationGamePlatforms').textContent = suggestion.platforms.join(' · ');
        document.getElementById('recommendationGameStatus').textContent = suggestion.status;
        updateMatches();
        if (draw.disabled) details.focus();
    });

    modal.addEventListener('hide.bs.modal', () => {
        if (modal.contains(document.activeElement)) document.activeElement.blur();
    });
    details.addEventListener('click', () => {
        const game = suggestion;
        if (!game) return;
        modal.addEventListener('hidden.bs.modal', () => openGameDetails(game), {once: true});
        bootstrap.Modal.getOrCreateInstance(modal).hide();
    });
}
