import {copyDescription, gameCopies, setCopies, getCopies, hasCopyDraft, initializeCopies, setCopyAddonContext} from './copies.js';
import {applyGameDefaults} from './game-defaults.js';
import {apiFetch, responseJson} from './api.js';
import {renderPlayStation} from './playstation.js';
import {prepareJpeg} from './image-upload.js';
import {initializeGameNavigation} from './game-navigation.js';
import {categoryLabel} from './game-genres.js';

const set = (id, value = '') => { document.getElementById(id).value = value; };

export function renderGameCategories({genres, themes} = {}) {
    document.getElementById('gameGenres').textContent = categoryLabel(genres);
    document.getElementById('gameThemes').textContent = categoryLabel(themes);
}

let coverUrl = '';
let storedCoverUrl = '';
let customCover; // undefined keeps the stored cover, null restores the standard cover.
let coverSelection = 0;
let readingCover = false;
let saving = false;
let playtimeRequest;
let storedPlaytime = null;
let navigation;
let originalDraft;

const igdbDurations = [
    ['hastily', 'Hauptgeschichte'], ['normally', 'Mit Nebeninhalten'], ['completely', '100 % Abschluss']
];

function formatIgdbPlaytime(seconds) {
    if (seconds < 60) return '< 1 min';
    const minutes = Math.round(seconds / 60);
    const hours = Math.floor(minutes / 60);
    return [hours && `${hours} h`, minutes % 60 && `${minutes % 60} min`].filter(Boolean).join(' ');
}

export async function refreshIgdbPlaytime(id, savedDurations) {
    playtimeRequest?.abort();
    const panel = document.getElementById('igdbPlaytime');
    const values = document.getElementById('igdbPlaytimeValues');
    const message = document.getElementById('igdbPlaytimeMessage');
    panel.hidden = values.hidden = message.hidden = true;
    values.replaceChildren();
    if (!Number.isSafeInteger(id) || id <= 0) return;

    function showMessage(text) {
        message.textContent = text;
        panel.hidden = message.hidden = false;
    }

    let durations = savedDurations;
    if (durations == null) {
        const controller = new AbortController();
        playtimeRequest = controller;
        showMessage('IGDB-Spielzeiten werden geladen …');
        try {
            const response = await apiFetch(`/api/igdb/playtime/${id}`, {signal: controller.signal});
            durations = await responseJson(response, 'IGDB-Spielzeiten sind derzeit nicht verfügbar.');
        } catch {
            if (!controller.signal.aborted) showMessage('IGDB-Spielzeiten sind derzeit nicht verfügbar.');
            return;
        } finally {
            if (playtimeRequest === controller) playtimeRequest = undefined;
        }
        if (controller.signal.aborted) return;
    }

    for (const [field, label] of igdbDurations) {
        const seconds = durations[field];
        if (!Number.isSafeInteger(seconds) || seconds <= 0) continue;
        const entry = document.createElement('div');
        const term = document.createElement('dt');
        const value = document.createElement('dd');
        term.textContent = label;
        value.textContent = formatIgdbPlaytime(seconds);
        entry.append(term, value);
        values.append(entry);
    }
    if (values.childElementCount) {
        panel.hidden = values.hidden = false;
        message.hidden = true;
    } else {
        showMessage('Für diesen Titel sind bei IGDB keine Spielzeiten hinterlegt.');
    }
}

function updatePlaytimeVisibility() {
    const field = document.getElementById('personalPlaytime');
    field.hidden = field.disabled = document.getElementById('statusSelect').value !== 'Gespielt';
}

function resetPlaytime(minutes = null) {
    storedPlaytime = minutes;
    set('playtimeHours', minutes === null ? '' : Math.floor(minutes / 60));
    set('playtimeMinutes', minutes === null ? '' : minutes % 60);
    updatePlaytimeVisibility();
}

function renderCover() {
    const url = customCover === undefined ? storedCoverUrl || coverUrl : customCover || coverUrl;
    const preview = document.getElementById('coverPreview');
    if (url) preview.src = url;
    else preview.removeAttribute('src');
    preview.classList.toggle('d-none', !url);
    document.getElementById('coverPlaceholder').classList.toggle('d-none', Boolean(url));
    document.getElementById('resetCoverBtn').classList.toggle('d-none',
        !(customCover || (customCover === undefined && storedCoverUrl)));
}

export function setCoverUrl(url) {
    coverUrl = url;
    renderCover();
}

function updateSaveButton() {
    navigation?.update();
    document.getElementById('gameSaveBtn').disabled = readingCover || saving;
}

function resetCover(game = {}) {
    coverSelection += 1;
    readingCover = false;
    updateSaveButton();
    customCover = undefined;
    storedCoverUrl = game.custom_cover_url || '';
    setCoverUrl(game.cover_url || '');
}

async function prepareCover(file) {
    if (file.size > 20 * 1024 * 1024) throw new Error('Die Coverdatei darf höchstens 20 MiB groß sein.');
    const jpeg = await prepareJpeg(file, 800);
    if (jpeg.length > 512 * 1024 || !jpeg.startsWith('data:image/jpeg;base64,')) {
        throw new Error('Die Coverdatei konnte nicht ausreichend verkleinert werden.');
    }
    return jpeg;
}

export function updateDekuDealsLink(title = '') {
    const link = document.getElementById('dekuDealsBtn');
    const normalizedTitle = title.trim();
    link.classList.toggle('d-none', !normalizedTitle);
    link.href = normalizedTitle
        ? `https://www.dekudeals.com/search?q=${encodeURIComponent(normalizedTitle)}`
        : '#';
}

function clearWishAction() {
    const slot = document.getElementById('gameWishAction');
    slot.hidden = true;
    slot.replaceChildren();
}

export function resetForm() {
    navigation?.select(null);
    clearWishAction();
    document.getElementById('gameSaveBtn').textContent = 'Zur Sammlung hinzufügen';
    document.getElementById('gameForm').reset();
    applyGameDefaults();
    resetPlaytime();
    refreshIgdbPlaytime();
    renderPlayStation();
    setCopyAddonContext();
    resetCover();
    ['gameId', 'gameVersion', 'igdbIdInput', 'igdbUrlInput', 'releaseInput', 'devInput', 'pubInput', 'engineInput', 'platformsInput', 'ageRatingInput']
        .forEach(id => set(id));
    renderGameCategories();
    document.getElementById('deleteBtn').classList.add('d-none');
    document.getElementById('igdbLinkBtn').classList.add('d-none');
    updateDekuDealsLink();
    document.getElementById('modalTitle').innerText = 'Neues Spiel hinzufügen';
}

function draftSnapshot() {
    const fields = [...document.querySelectorAll('#gameForm input:not([type="file"]), #gameForm select')]
        .filter(field => !field.closest('#copyEditor, #addonsList'))
        .map(field => [field.id, field.value]);
    return JSON.stringify([fields, getCopies(), customCover ?? null]);
}

function canLeaveGame() {
    if (hasCopyDraft()) {
        alert('Bitte übernimm das bearbeitete Exemplar oder brich die Exemplarbearbeitung ab.');
        return false;
    }
    return draftSnapshot() === originalDraft || confirm('Ungespeicherte Änderungen verwerfen und zum anderen Titel wechseln?');
}

function gamePreview(game) {
    const clone = document.querySelector('#gameModal .modal-content').cloneNode(true);
    const field = (id, value) => {
        const node = clone.querySelector('#' + id);
        if ('value' in node) node.value = value ?? '';
        else node.textContent = value || '-';
    };
    for (const [id, value] of Object.entries({
        titleInput: game.title, releaseYearSearch: game.release_date, gameTypeSearch: '',
        statusSelect: game.status, ratingInput: game.rating,
        releaseInput: game.release_date, devInput: game.developer, pubInput: game.publisher,
        engineInput: game.game_engine, platformsInput: game.available_platforms, ageRatingInput: game.age_rating,
        gameGenres: categoryLabel(game.genres), gameThemes: categoryLabel(game.themes),
        playtimeHours: game.playtime_minutes == null ? '' : Math.floor(game.playtime_minutes / 60),
        playtimeMinutes: game.playtime_minutes == null ? '' : game.playtime_minutes % 60
    })) field(id, value);
    const cover = clone.querySelector('#coverPreview');
    const url = game.custom_cover_url || game.cover_url;
    if (url) cover.src = url;
    else cover.removeAttribute('src');
    cover.classList.toggle('d-none', !url);
    clone.querySelector('#coverPlaceholder').classList.toggle('d-none', Boolean(url));
    clone.querySelector('#resetCoverBtn').classList.toggle('d-none', !game.custom_cover_url);
    clone.querySelector('#personalPlaytime').hidden = game.status !== 'Gespielt';
    // Asynchronous panels are loaded for the destination after the card snaps into place.
    for (const selector of ['#gameAddons', '#igdbPlaytime', '#searchResults', '#copyEditor', '#gameWishAction', '#playstationGame']) {
        const node = clone.querySelector(selector);
        if (node) node.hidden = true;
    }
    const copies = gameCopies(game);
    clone.querySelector('#copiesCount').textContent = `${copies.length} ${copies.length === 1 ? 'Exemplar' : 'Exemplare'}`;
    const list = clone.querySelector('#copiesList');
    list.replaceChildren();
    copies.forEach(copy => {
        const row = document.createElement('div');
        row.className = 'copy-row';
        row.append(copyDescription(copy, game.igdb_addons ?? []));
        list.append(row);
    });
    for (const node of [clone, ...clone.querySelectorAll('*')]) {
        node.removeAttribute('id');
        node.removeAttribute('for');
        for (const attribute of [...node.attributes]) {
            if (attribute.name.startsWith('on') || attribute.name.startsWith('aria-labelledby')
                || attribute.name.startsWith('data-bs-')) node.removeAttribute(attribute.name);
        }
    }
    return clone;
}

export function openGameDetails(game) {
    clearWishAction();
    set('gameTypeSearch', '');
    document.getElementById('gameModal').dispatchEvent(new Event('game:change'));
    document.getElementById('gameSaveBtn').textContent = 'Speichern';
    set('gameId', game.id); set('gameVersion', game.version); set('titleInput', game.title);
    set('releaseYearSearch', game.release_date || '');
    set('statusSelect', game.status || 'Nicht gespielt');
    set('ratingInput', game.rating ?? '');
    resetPlaytime(game.playtime_minutes ?? null);
    renderPlayStation(game);
    refreshIgdbPlaytime(game.igdb_id, game.igdb_playtime);
    resetCover(game);
    set('releaseInput', game.release_date || ''); set('devInput', game.developer || '');
    set('pubInput', game.publisher || ''); set('engineInput', game.game_engine || '');
    set('platformsInput', game.available_platforms || ''); set('igdbIdInput', game.igdb_id || '');
    set('igdbUrlInput', game.igdb_url || ''); set('ageRatingInput', game.age_rating || '');
    renderGameCategories(game);
    setCopies(gameCopies(game));
    setCopyAddonContext(game);
    const link = document.getElementById('igdbLinkBtn');
    link.classList.toggle('d-none', !game.igdb_url);
    if (game.igdb_url) link.href = game.igdb_url;
    updateDekuDealsLink(game.title || '');
    document.getElementById('deleteBtn').classList.remove('d-none');
    document.getElementById('modalTitle').innerText = 'Spiel bearbeiten';
    originalDraft = draftSnapshot();
    navigation?.select(game.id);
    document.querySelector('#gameModal .modal-body').scrollTop = 0;
    bootstrap.Modal.getOrCreateInstance(document.getElementById('gameModal')).show();
}

export async function saveGame() {
    if (readingCover || saving) return;
    const title = document.getElementById('titleInput').value.trim();
    if (!title) return alert('Bitte gib einen Spieletitel ein, bevor du speicherst.');
    const rating = document.getElementById('ratingInput').value.trim();
    if (rating && (!Number.isInteger(Number(rating)) || Number(rating) < 0 || Number(rating) > 10)) return alert('Bitte gib eine ganze Bewertung zwischen 0 und 10 ein.');
    if (hasCopyDraft()) return alert('Bitte übernimm das bearbeitete Exemplar oder brich die Exemplarbearbeitung ab.');
    const id = document.getElementById('gameId').value;
    const data = {
        title, cover_url: coverUrl,
        copies: getCopies(),
        status: document.getElementById('statusSelect').value, rating,
        release_date: document.getElementById('releaseInput').value,
        developer: document.getElementById('devInput').value, publisher: document.getElementById('pubInput').value,
        game_engine: document.getElementById('engineInput').value, available_platforms: document.getElementById('platformsInput').value,
        igdb_id: document.getElementById('igdbIdInput').value, igdb_url: document.getElementById('igdbUrlInput').value,
        age_rating: document.getElementById('ageRatingInput').value
    };
    if (data.status === 'Gespielt') {
        const hours = document.getElementById('playtimeHours');
        const minutes = document.getElementById('playtimeMinutes');
        if (!hours.reportValidity() || !minutes.reportValidity()) return;
        const total = hours.value || minutes.value ? Number(hours.value) * 60 + Number(minutes.value) : null;
        if (total !== storedPlaytime) data.playtime_minutes = total;
    }
    if (customCover !== undefined) data.custom_cover = customCover && customCover.split(',')[1];
    if (id) data.version = document.getElementById('gameVersion').value;
    if (id && !data.copies.length) data.clear_copy_addons = true;
    saving = true;
    updateSaveButton();
    try {
        const response = await apiFetch(id ? `/api/games/${id}` : '/api/games', {
            method: id ? 'PUT' : 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(data)
        });
        await responseJson(response, 'Das Spiel konnte nicht gespeichert werden.');
        location.reload();
    } catch (error) {
        alert(error.message);
    } finally {
        saving = false;
        updateSaveButton();
    }
}

export async function deleteGame() {
    if (saving || readingCover || !confirm('Wirklich löschen?')) return;
    saving = true;
    updateSaveButton();
    try {
        const response = await apiFetch(`/api/games/${document.getElementById('gameId').value}`, {method: 'DELETE'});
        await responseJson(response, 'Das Spiel konnte nicht gelöscht werden.');
        location.reload();
    } catch (error) { alert(error.message); }
    finally { saving = false; updateSaveButton(); }
}

export function initializeGameModal() {
    const mobileLayout = window.matchMedia('(max-width: 991.98px)');
    const editorGrid = document.querySelector('#gameForm .editor-grid');
    const primaryFields = editorGrid.querySelector('.editor-primary-fields');
    const copiesSection = editorGrid.querySelector('.copies-section');
    function updateSectionOrder() {
        const nextSection = mobileLayout.matches ? null : copiesSection;
        if (primaryFields.nextElementSibling === nextSection) return;

        const focusedField = document.activeElement;
        editorGrid.insertBefore(primaryFields, nextSection);
        if (primaryFields.contains(focusedField)) focusedField.focus({preventScroll: true});
    }
    updateSectionOrder();
    mobileLayout.addEventListener('change', updateSectionOrder);
    initializeCopies();
    navigation = initializeGameNavigation({
        open: openGameDetails, canLeave: canLeaveGame, canBrowse: () => !saving && !readingCover,
        preview: gamePreview
    });
    for (const button of document.querySelectorAll('button[data-bs-target="#gameModal"]')) {
        button.addEventListener('click', resetForm);
        button.disabled = false;
    }
    const grid = document.getElementById('gameGrid');
    grid.addEventListener('categories:updated', () => {
        const id = document.getElementById('gameId').value;
        const igdbId = document.getElementById('igdbIdInput').value;
        const card = [...grid.querySelectorAll('.game-card')].find(item => item.dataset.id === id && item.dataset.igdbId === igdbId);
        if (card) renderGameCategories(JSON.parse(card.dataset.game));
    });
    grid.addEventListener('click', event => {
        const card = event.target.closest('.game-card');
        if (card) openGameDetails(JSON.parse(card.dataset.game));
    });
    grid.addEventListener('keydown', event => {
        const card = event.target;
        if (!card.matches('.game-card') || !['Enter', ' '].includes(event.key)) return;
        event.preventDefault();
        openGameDetails(JSON.parse(card.dataset.game));
    });
    document.getElementById('statusSelect').addEventListener('change', updatePlaytimeVisibility);
    const input = document.getElementById('coverFileInput');
    document.getElementById('chooseCoverBtn').addEventListener('click', () => {
        if (!saving) input.click();
    });
    document.getElementById('resetCoverBtn').addEventListener('click', () => {
        if (saving) return;
        coverSelection += 1;
        readingCover = false;
        customCover = storedCoverUrl ? null : undefined;
        updateSaveButton();
        renderCover();
    });
    input.addEventListener('change', async () => {
        const file = input.files[0];
        input.value = '';
        if (!file || saving) return;
        const selection = ++coverSelection;
        readingCover = true;
        updateSaveButton();
        try {
            const preview = await prepareCover(file);
            if (selection === coverSelection) {
                customCover = preview;
                renderCover();
            }
        } catch (error) {
            if (selection === coverSelection) {
                alert(error instanceof DOMException ? 'Dieses Bild konnte nicht gelesen werden. Wähle ein JPEG-, PNG- oder WebP-Bild.' : error.message);
            }
        } finally {
            if (selection === coverSelection) {
                readingCover = false;
                updateSaveButton();
            }
        }
    });
    document.getElementById('gameModal').addEventListener('hidden.bs.modal', () => {
        resetCover();
        refreshIgdbPlaytime();
        setCopies([]);
        setCopyAddonContext();
    });
    document.getElementById('titleInput').addEventListener('input', event => {
        clearWishAction();
        updateDekuDealsLink(event.target.value);
    });
    document.getElementById('gameModal').addEventListener('shown.bs.modal', () => {
        if (!document.getElementById('gameId').value) document.getElementById('titleInput').focus();
    });
}
