import {apiFetch, responseJson} from './api.js';
import {openAccountModal} from './account.js';

function showSteamSettings() {
    document.getElementById('settings-tab-profile').click();
    openAccountModal();
}

function timeText(minutes) {
    const hours = Math.floor(minutes / 60);
    const remainder = minutes % 60;
    return hours ? `${hours} Std.${remainder ? ` ${remainder} Min.` : ''}` : `${remainder} Min.`;
}

function gameHint(game) {
    if (!game.can_import) return 'Kein Platz für ein weiteres Exemplar';
    if (game.minutes !== null && game.previous_minutes !== null && game.previous_minutes !== game.minutes) {
        return 'Vorhandene Spielzeit wird ersetzt';
    }
    if (!game.existing) return game.igdb_match ? 'Neues Steam-Exemplar' : 'Neuer Titel · ohne IGDB-Zuordnung';
    return game.add_copy ? 'Steam-Exemplar ergänzen' : 'Bereits in deiner Sammlung';
}

function makeRow(game) {
    const row = document.createElement('li');
    const label = document.createElement('label');
    const input = document.createElement('input');
    const details = document.createElement('span');
    const title = document.createElement('strong');
    const hint = document.createElement('small');
    const duration = document.createElement('span');
    input.type = 'checkbox';
    input.value = game.app_id;
    input.disabled = !game.can_import;
    title.textContent = game.title;
    hint.textContent = [gameHint(game), game.can_import && game.new_status && `Status: ${game.new_status}`]
        .filter(Boolean).join(' · ');
    details.append(title, hint);
    duration.className = 'steam-time';
    if (game.minutes === null) {
        duration.textContent = 'Keine Zeit verfügbar';
        duration.classList.add('steam-path');
    } else {
        if (game.previous_minutes !== null && game.previous_minutes !== game.minutes) {
            const previous = document.createElement('del');
            previous.textContent = timeText(game.previous_minutes);
            duration.append(previous, ' → ');
        }
        duration.append(timeText(game.minutes));
    }
    label.append(input, details, duration);
    row.append(label);
    return row;
}

export function initializeSteamImport() {
    const settings = document.getElementById('steamSettings');
    if (!settings) return;
    const pick = (name) => settings.querySelector(`[data-steam-${name}]`);
    const unlink = pick('unlink');
    const start = pick('preview');
    const accountModal = document.getElementById('accountModal');
    if (settings.dataset.open === 'true') {
        const url = new URL(location.href);
        url.searchParams.delete('steam');
        history.replaceState(null, '', url);
        showSteamSettings();
    }
    unlink.addEventListener('click', async () => {
        unlink.disabled = true;
        const status = pick('status');
        status.hidden = false;
        status.classList.remove('is-error');
        status.textContent = 'Verbindung wird getrennt …';
        try {
            await responseJson(await apiFetch('/api/steam', {method: 'DELETE'}), 'Die Verbindung konnte nicht getrennt werden.');
            unlink.hidden = true;
            if (start) {
                start.hidden = true;
                pick('connect').hidden = false;
            }
            pick('account').textContent = 'Steam-Konto verbinden, um die Bibliothek zu importieren.';
            status.textContent = 'Steam-Verbindung getrennt.';
        } catch (error) {
            status.classList.add('is-error');
            status.textContent = error.message;
        } finally {
            unlink.disabled = false;
        }
    });
    if (!start) return;
    initializePreview(start, accountModal);
}

function initializePreview(start, accountModal) {
    const element = document.getElementById('steamImportModal');
    const modal = bootstrap.Modal.getOrCreateInstance(element);
    const pick = (name) => element.querySelector(`[data-preview-${name}]`);
    const list = element.querySelector('.steam-list');
    const results = pick('results');
    const message = pick('message');
    const reload = pick('reload');
    const submit = pick('import');
    const count = pick('count');
    const all = pick('all');
    const none = pick('none');
    let rows = [];
    let previewId = null;
    let eligible = [];
    let selected = new Set();
    let loading = false;
    let submitting = false;
    let completed = false;
    let uncertain = false;

    function updateActions(updateInputs = true) {
        const total = selected.size;
        count.textContent = rows.length ? `${total} von ${rows.length} ausgewählt` : '';
        all.disabled = submitting || uncertain || !previewId || total === eligible.length;
        none.disabled = submitting || uncertain || !previewId || total === 0;
        submit.disabled = submitting || !previewId || total === 0;
        submit.textContent = submitting ? 'Wird importiert …' : total ? `${total} importieren` : 'Importieren';
        if (updateInputs) {
            for (const input of eligible) input.disabled = submitting || uncertain || !previewId;
        }
    }

    function notify(text, error = false) {
        message.textContent = text;
        message.hidden = !text;
        message.classList.toggle('is-error', error);
    }

    async function load() {
        if (loading) return;
        loading = true;
        previewId = null;
        selected = new Set();
        rows = [];
        eligible = [];
        list.replaceChildren();
        results.hidden = true;
        reload.hidden = true;
        updateActions();
        notify('Steam-Bibliothek wird geladen …');
        try {
            const response = await apiFetch('/api/steam/preview', {
                method: 'POST', headers: {'Content-Type': 'application/json'}, body: '{}'
            });
            const data = await responseJson(response, 'Die Steam-Bibliothek konnte nicht geladen werden.');
            previewId = data.preview_id;
            element.querySelector('[data-steam-name]').textContent = data.account_name;
            rows = data.games.map(makeRow);
            eligible = rows.map(row => row.querySelector('input')).filter(input => !input.disabled);
            list.replaceChildren(...rows);
            pick('total').textContent = rows.length === 1 ? '1 Spiel gefunden' : `${rows.length} Spiele gefunden`;
            results.hidden = !rows.length;
            notify(rows.length ? '' : 'Steam hat keine sichtbaren Spiele geliefert.');
            updateActions();
        } catch (error) {
            notify(error.message, true);
            reload.hidden = false;
        } finally {
            loading = false;
        }
    }

    function selectAll(checked) {
        selected = new Set();
        for (const input of eligible) {
            input.checked = checked;
            if (checked) selected.add(Number(input.value));
        }
        updateActions();
    }

    start.addEventListener('click', () => {
        start.disabled = true;
        const account = bootstrap.Modal.getOrCreateInstance(accountModal);
        const hideAccount = () => account.hide();
        accountModal.addEventListener('shown.bs.modal', hideAccount, {once: true});
        accountModal.addEventListener('hidden.bs.modal', () => {
            accountModal.removeEventListener('shown.bs.modal', hideAccount);
            start.disabled = false;
            modal.show();
            void load();
        }, {once: true});
        hideAccount();
    });
    element.addEventListener('hide.bs.modal', event => { if (submitting) event.preventDefault(); });
    element.addEventListener('hidden.bs.modal', () => {
        if (completed || uncertain) location.reload();
        else showSteamSettings();
    });
    reload.addEventListener('click', load);
    all.addEventListener('click', () => selectAll(true));
    none.addEventListener('click', () => selectAll(false));
    list.addEventListener('change', event => {
        const input = event.target;
        if (input.checked) selected.add(Number(input.value));
        else selected.delete(Number(input.value));
        updateActions(false);
    });
    submit.addEventListener('click', async () => {
        if (completed) {
            location.reload();
            return;
        }
        if (submitting || !previewId || !selected.size) return;
        submitting = true;
        updateActions();
        let response;
        try {
            response = await apiFetch('/api/steam/import', {
                method: 'POST', headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({preview_id: previewId, app_ids: [...selected]})
            });
            const answer = await responseJson(response, 'Steam-Spiele konnten nicht importiert werden.');
            completed = true;
            results.hidden = true;
            count.textContent = '';
            notify(answer.imported === 1 ? '1 Spiel importiert.' : `${answer.imported} Spiele importiert.`);
            pick('cancel').hidden = true;
        } catch (error) {
            uncertain = !response || response.status >= 500;
            notify(uncertain ? 'Der Import konnte nicht bestätigt werden. Wiederhole ihn mit derselben Auswahl.' : error.message, true);
            if (response?.status === 409) {
                previewId = null;
                reload.hidden = false;
            }
        } finally {
            submitting = false;
            updateActions();
            if (completed) {
                count.textContent = '';
                submit.textContent = 'Zur Sammlung';
                submit.disabled = false;
                submit.focus();
            }
        }
    });
}
