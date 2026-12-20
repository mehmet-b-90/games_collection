import {apiFetch, responseJson} from './api.js';
import {openAccountModal} from './account.js';

const ranks = {platinum: 'Platin', gold: 'Gold', silver: 'Silber', bronze: 'Bronze'};

function node(tag, value = '', className = '') {
    const element = document.createElement(tag);
    element.textContent = value;
    if (className) element.className = className;
    return element;
}

function duration(minutes) {
    const hours = Math.floor(minutes / 60);
    const rest = minutes % 60;
    return hours ? `${hours} Std.${rest ? ` ${rest} Min.` : ''}` : `${rest} Min.`;
}

function rowFor(game) {
    const row = node('li');
    const input = node('input');
    input.type = 'checkbox';
    input.value = game.id;
    input.disabled = !game.can_import;
    const title = node('span');
    const platform = game.platforms.join(', ');
    const action = game.add_platforms.length ? (game.existing ? 'Digitales Exemplar ergänzen' : 'Neuer Titel · Digital')
        : game.refresh_trophies ? 'Trophäen und Fortschritt aktualisieren' : 'Vorhandenes Exemplar';
    const hint = [
        platform, action, game.add_cover && 'Cover ergänzen', game.add_metadata && 'IGDB-Daten ergänzen',
        !game.existing && !game.igdb_match && 'Ohne IGDB-Zuordnung',
    ].filter(Boolean).join(' · ');
    title.append(node('strong', game.title), node('small', game.reason || hint));
    const label = node('label', '', 'ps-pick');
    label.append(input, title);
    const timing = node('div', '', 'ps-import-time');
    if (game.previous_minutes !== null) timing.append(node('p', `Gespeichert ${duration(game.previous_minutes)}`));
    timing.append(node('p', game.minutes === null ? 'Keine PlayStation-Spielzeit verfügbar' : `PlayStation ${duration(game.minutes)}`));
    let choice;
    if (game.can_import && game.minutes !== null && game.previous_minutes !== null && game.minutes !== game.previous_minutes) {
        const conflict = node('label', '', 'ps-conflict');
        const select = node('select');
        select.append(new Option('Vorhandene Zeit behalten', 'keep'), new Option('Mit PlayStation-Zeit überschreiben', 'replace'));
        select.setAttribute('aria-label', `Eigene Spielzeit überschreiben? ${game.title}`);
        conflict.append(node('span', 'Eigene Spielzeit überschreiben?'), select);
        timing.append(conflict);
        choice = select;
    }
    row.append(label, timing);
    return {row, input, choice, game};
}

export function initializePlayStationImport() {
    const start = document.getElementById('openPlayStationImport');
    const refresh = document.getElementById('refreshPlayStationTrophies');
    const element = document.getElementById('playstationImportModal');
    if (!start || !element) return;
    const settings = document.getElementById('accountModal');
    const modal = bootstrap.Modal.getOrCreateInstance(element);
    const get = name => element.querySelector(`[data-ps-${name}]`);
    const auth = get('auth');
    const input = get('code');
    const message = get('message');
    const results = get('results');
    const submit = get('apply');
    let rows = [];
    let previewId;
    let busy = false;
    let completed = false;
    let pending;
    let mode = 'import';
    let reload = false;

    function status(text = '', error = false) {
        message.textContent = text;
        message.hidden = !text;
        message.classList.toggle('is-error', error);
    }

    function update() {
        const count = rows.filter(row => row.input.checked).length;
        get('count').textContent = `${count} von ${rows.length} ausgewählt`;
        for (const {input: checkbox, choice, game} of rows) {
            checkbox.disabled = busy || Boolean(pending) || !game.can_import;
            if (choice) choice.disabled = busy || Boolean(pending);
        }
        get('all').disabled = busy || Boolean(pending);
        get('none').disabled = busy || Boolean(pending);
        submit.disabled = busy || !previewId || (!pending && count === 0);
    }

    function open(nextMode) {
        mode = nextMode;
        const updating = mode === 'refresh';
        document.getElementById('playstationImportTitle').textContent = updating ? 'PlayStation-Trophäen' : 'PlayStation-Bibliothek';
        get('auth-action').textContent = updating ? 'Trophäen aktualisieren' : 'Bibliothek laden';
        auth.hidden = updating;
        settings.addEventListener('hidden.bs.modal', () => {
            modal.show();
            if (updating) void updateTrophies();
        }, {once: true});
        bootstrap.Modal.getOrCreateInstance(settings).hide();
    }

    start.addEventListener('click', () => open('import'));
    refresh?.addEventListener('click', () => open('refresh'));
    element.addEventListener('hide.bs.modal', event => { if (busy) event.preventDefault(); });
    element.addEventListener('hidden.bs.modal', () => {
        input.value = '';
        if (reload || pending) {
            location.reload();
            return;
        }
        previewId = undefined;
        rows = [];
        completed = false;
        get('games').replaceChildren();
        auth.hidden = false;
        results.hidden = submit.hidden = true;
        get('refresh-actions').hidden = true;
        get('close').textContent = 'Abbrechen';
        status();
        openAccountModal();
    });

    auth.addEventListener('submit', async event => {
        event.preventDefault();
        if (busy || completed) return;
        if (!window.isSecureContext) {
            status('Für den PlayStation-Import ist HTTPS erforderlich.', true);
            return;
        }
        const npsso = input.value.trim();
        input.value = '';
        if (mode === 'refresh') {
            await updateTrophies(npsso);
            return;
        }
        const body = JSON.stringify({npsso});
        const load = auth.querySelector('button');
        busy = load.disabled = input.disabled = true;
        status('PlayStation-Bibliothek wird geladen …');
        try {
            const response = await apiFetch('/api/playstation/preview', {
                method: 'POST', headers: {'Content-Type': 'application/json'}, body
            });
            const preview = await responseJson(response, 'Die PlayStation-Bibliothek konnte nicht geladen werden.');
            previewId = preview.preview_id;
            rows = preview.games.map(rowFor);
            get('games').replaceChildren(...rows.map(item => item.row));
            get('name').textContent = preview.account_name;
            const notices = preview.warnings.slice();
            if (preview.skipped) notices.push(`${preview.skipped} Titel mit Abozugang oder ungeklärter Lizenz ausgelassen.`);
            get('notices').textContent = notices.join(' ');
            auth.hidden = true;
            results.hidden = submit.hidden = rows.length === 0;
            if (!rows.length) auth.hidden = false;
            status(rows.length ? '' : 'Keine importierbaren PlayStation-Spiele gefunden.');
        } catch (error) {
            status(error.message, true);
        } finally {
            busy = load.disabled = input.disabled = false;
            update();
        }
    });

    async function updateTrophies(npsso) {
        if (busy || completed) return;
        auth.hidden = true;
        get('refresh-actions').hidden = true;
        busy = true;
        status('Trophäen werden aktualisiert …');
        let response;
        try {
            response = await apiFetch('/api/playstation/trophies/refresh', {
                method: 'POST', headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(npsso === undefined ? {} : {npsso})
            });
            const result = await responseJson(response, 'Die PlayStation-Trophäen konnten nicht aktualisiert werden.');
            completed = true;
            reload = result.matched > 0;
            get('close').textContent = 'Fertig';
            const summary = result.checked === 0 ? 'Keine PS4- oder PS5-Exemplare in deiner Sammlung.'
                : result.matched === 0 ? 'Für deine PS4- und PS5-Exemplare wurden keine passenden Trophäen gefunden.'
                    : `Trophäen bei ${result.matched} von ${result.checked} Titeln abgeglichen. ${result.updated} aktualisiert.`;
            status(summary + (result.changed_during_refresh ? ' Zwischenzeitlich bearbeitete Titel wurden übersprungen.' : ''));
        } catch (error) {
            const needsCode = response?.status === 428 || npsso !== undefined;
            auth.hidden = !needsCode;
            get('refresh-actions').hidden = needsCode;
            status(error.message, response?.status !== 428);
        } finally {
            busy = false;
        }
    }

    get('retry-refresh').addEventListener('click', () => updateTrophies());
    get('games').addEventListener('change', update);
    for (const [button, checked] of [['all', true], ['none', false]]) {
        get(button).addEventListener('click', () => {
            for (const row of rows) row.input.checked = checked && row.game.can_import;
            update();
        });
    }
    submit.addEventListener('click', async () => {
        if (busy || !previewId) return;
        const selected = rows.filter(row => row.input.checked);
        if (!pending && !selected.length) return;
        pending ||= {preview_id: previewId, selected: selected.map(row => row.game.id),
            replace: selected.filter(row => row.choice?.value === 'replace').map(row => row.game.id)};
        busy = true;
        update();
        let response;
        try {
            response = await apiFetch('/api/playstation/import', {
                method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(pending)
            });
            const answer = await responseJson(response, 'PlayStation-Spiele konnten nicht importiert werden.');
            pending = undefined;
            completed = true;
            reload = true;
            results.hidden = submit.hidden = true;
            get('close').textContent = 'Fertig';
            status(answer.imported === 1 ? '1 Spiel übernommen.' : `${answer.imported} Spiele übernommen.`);
        } catch (error) {
            if (response && response.status < 500) pending = undefined;
            status(pending ? 'Der Import konnte nicht bestätigt werden. Wiederhole ihn mit derselben Auswahl.' : error.message, true);
            if (response?.status === 409) {
                previewId = undefined;
                auth.hidden = false;
                results.hidden = submit.hidden = true;
            }
        } finally {
            busy = false;
            update();
        }
    });
}

let detailsRequest;

function trophyList(gameId, platform, trophyId) {
    const disclosure = node('details', '', 'ps-trophies');
    const summary = node('summary', 'Einzelne Trophäen');
    const content = node('div');
    let loaded = false;
    let loading = false;
    disclosure.append(summary, content);
    const signal = detailsRequest.signal;
    disclosure.addEventListener('toggle', async () => {
        if (!disclosure.open || loaded || loading || signal.aborted) return;
        loading = true;
        content.replaceChildren(node('p', 'Trophäen werden geladen …'));
        try {
            const response = await apiFetch(`/api/playstation/games/${gameId}/trophies/${platform}/${trophyId}`, {signal});
            const result = await responseJson(response, 'Trophäen konnten nicht geladen werden.');
            const list = node('ul', '', 'ps-trophy-list');
            for (const trophy of result.trophies) {
                const row = node('li');
                row.append(node('strong', trophy.name),
                    node('small', ` · ${ranks[trophy.rank]} · ${trophy.earned ? 'Freigeschaltet' : 'Offen'}`));
                if (trophy.description) row.append(node('p', trophy.description));
                list.append(row);
            }
            content.replaceChildren(result.trophies.length ? list : node('p', 'Keine einzelnen Trophäen verfügbar.'));
            loaded = true;
        } catch (error) {
            if (!signal.aborted) content.replaceChildren(node('p', error.message));
        } finally {
            loading = false;
        }
    });
    return disclosure;
}

export function renderPlayStation(game) {
    detailsRequest?.abort();
    detailsRequest = new AbortController();
    const panel = document.getElementById('playstationGame');
    const container = document.getElementById('playstationGameData');
    const platforms = game?.playstation ?? [];
    panel.hidden = !platforms.length;
    container.replaceChildren();
    for (const platform of platforms) {
        const section = node('section', '', 'ps-platform');
        section.append(node('strong', platform.platform));
        section.append(node('p', platform.minutes === null ? 'Keine PlayStation-Spielzeit verfügbar' : `PlayStation-Spielzeit ${duration(platform.minutes)}`));
        for (const trophy of platform.trophies) {
            const count = Object.values(trophy.earned).reduce((sum, value) => sum + value, 0);
            const progress = node('progress', '', 'ps-progress');
            progress.max = 100;
            progress.value = trophy.progress;
            progress.setAttribute('aria-label', `${platform.platform} Trophäenfortschritt`);
            const breakdown = node('div', '', 'ps-ranks');
            for (const [key, label] of Object.entries(ranks)) breakdown.append(node('span', `${label} ${trophy.earned[key]}`));
            section.append(node('p', `Trophäenfortschritt ${trophy.progress} % · ${count} von ${trophy.total}`),
                progress, breakdown, trophyList(game.id, platform.platform === 'PlayStation 4' ? 'PS4' : 'PS5', trophy.id));
        }
        container.append(section);
    }
}
