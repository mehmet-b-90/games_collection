import {apiFetch, responseJson} from './api.js';

let gameId;
let request;
let original = new Set();
let owned = new Set();
let options;
let renderedOptions;
let replaceLinkedSelection = false;

const element = id => document.getElementById(id);

function updateCount() {
    const count = element('addonsCount');
    count.textContent = `${owned.size} von ${options.length} im Besitz`;
    count.hidden = !options.length;
}

function render(message = '', retry = false) {
    element('gameAddons').hidden = !options?.length && !message;
    element('addonsMessage').textContent = message;
    element('addonsMessage').hidden = !message;
    element('retryAddons').hidden = !retry;

    const list = element('addonsList');
    const key = JSON.stringify(options);
    if (renderedOptions !== key) {
        renderedOptions = key;
        const activeId = list.contains(document.activeElement) ? document.activeElement.value : null;
        const rows = (options || []).map(addon => {
            const row = document.createElement('label');
            row.className = 'addon-row';
            const description = document.createElement('span');
            const title = document.createElement('strong');
            title.textContent = addon.title;
            const metadata = document.createElement('small');
            metadata.textContent = [addon.kind === 'expansion' ? 'Erweiterung' : 'DLC', addon.year]
                .filter(Boolean).join(' · ');
            description.append(title, metadata);
            const checkbox = document.createElement('input');
            checkbox.type = 'checkbox';
            checkbox.value = addon.id;
            checkbox.addEventListener('change', () => {
                if (checkbox.checked) owned.add(addon.id);
                else owned.delete(addon.id);
                updateCount();
            });
            row.append(description, checkbox);
            return row;
        });
        list.replaceChildren(...rows);
        if (activeId !== null) [...list.querySelectorAll('input')].find(input => input.value === activeId)?.focus();
    }
    for (const input of list.querySelectorAll('input')) input.checked = owned.has(Number(input.value));
    if (options) updateCount();
    else element('addonsCount').hidden = true;
}

async function loadOptions() {
    const id = gameId;
    if (!Number.isSafeInteger(id) || id <= 0) return;
    const controller = new AbortController();
    request?.abort();
    request = controller;
    render(options ? '' : 'DLCs und Erweiterungen werden geladen …');
    try {
        const response = await apiFetch(`/api/igdb/addons/${id}`, {signal: controller.signal});
        const result = await responseJson(response, 'DLCs und Erweiterungen sind derzeit nicht verfügbar.');
        if (!Array.isArray(result.addons)) throw new Error('Ungültiger DLC-Katalog.');
        if (controller.signal.aborted) return;
        const active = new Set(result.addons.map(addon => addon.id));
        const retained = (options || []).filter(addon =>
            !active.has(addon.id) && (original.has(addon.id) || owned.has(addon.id)));
        options = [...result.addons, ...retained];
        render();
    } catch {
        if (!controller.signal.aborted) render('DLCs und Erweiterungen konnten nicht aktualisiert werden.', true);
    } finally {
        if (request === controller) request = undefined;
    }
}

export function setGameAddons(id, cached, ownedIds = []) {
    request?.abort();
    gameId = id;
    options = cached;
    original = new Set(ownedIds);
    owned = new Set(ownedIds);
    replaceLinkedSelection = false;
    render();
    loadOptions();
}

export function selectAddonGame(id) {
    if (id === gameId) return true;
    if ((original.size || owned.size) &&
        !confirm('Beim Speichern für einen anderen IGDB-Titel wird die bisherige DLC-Auswahl entfernt. Titel wechseln?')) return false;
    const replace = replaceLinkedSelection || original.size > 0;
    setGameAddons(id);
    replaceLinkedSelection = replace;
    return true;
}

export function addonChanges() {
    if (replaceLinkedSelection || owned.size !== original.size || [...owned].some(id => !original.has(id))) {
        return [...owned].sort((a, b) => a - b);
    }
}

export function initializeAddons() {
    element('retryAddons').addEventListener('click', loadOptions);
}
