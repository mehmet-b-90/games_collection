import {apiFetch, responseJson} from './api.js';

let gameId;
let request;
let retain = new Set();
let options;
let owned;
let resolveUnassigned = false;
let attempted = false;
let message = '';
let failed = false;
let onOptionsChange;

const element = id => document.getElementById(id);
const linked = () => Number.isSafeInteger(gameId) && gameId > 0;

export function addonName(id, catalog = options) {
    return catalog?.find(addon => addon.id === id)?.title ?? `DLC #${id}`;
}

function render() {
    const list = element('addonsList');
    const focused = list.contains(document.activeElement) ? document.activeElement.value : null;
    const choices = options?.slice() ?? [];
    const known = new Set(choices.map(addon => addon.id));
    for (const id of owned ?? []) {
        if (!known.has(id)) choices.push({id, title: addonName(id)});
    }
    const status = linked() ? message : 'Wähle im Spieleditor einen IGDB-Titel, um DLCs auszuwählen.';
    element('gameAddons').hidden = !owned || (!choices.length && !status);
    element('addonsMessage').textContent = status;
    element('addonsMessage').hidden = !status;
    element('retryAddons').hidden = !failed;
    element('unassignedAddonsHint').hidden = !resolveUnassigned;
    list.replaceChildren(...choices.map(addon => {
        const row = document.createElement('label');
        row.className = 'addon-row';
        const description = document.createElement('span');
        const title = document.createElement('strong');
        title.textContent = addon.title;
        description.append(title);
        if (addon.kind) {
            const metadata = document.createElement('small');
            metadata.textContent = [addon.kind === 'expansion' ? 'Erweiterung' : 'DLC', addon.year]
                .filter(Boolean).join(' · ');
            description.append(metadata);
        }
        const checkbox = document.createElement('input');
        checkbox.type = 'checkbox';
        checkbox.value = addon.id;
        checkbox.checked = owned?.has(addon.id) ?? false;
        checkbox.addEventListener('change', () => {
            if (checkbox.checked) owned.add(addon.id);
            else owned.delete(addon.id);
        });
        row.append(description, checkbox);
        if (String(addon.id) === focused) queueMicrotask(() => checkbox.focus());
        return row;
    }));
}

async function loadOptions() {
    if (!linked()) return;
    attempted = true;
    const controller = new AbortController();
    request?.abort();
    request = controller;
    failed = false;
    message = options ? '' : 'DLCs und Erweiterungen werden geladen …';
    render();
    try {
        const response = await apiFetch(`/api/igdb/addons/${gameId}`, {signal: controller.signal});
        const result = await responseJson(response, 'DLCs und Erweiterungen sind derzeit nicht verfügbar.');
        if (!Array.isArray(result.addons)) throw new Error('Ungültiger DLC-Katalog.');
        if (controller.signal.aborted) return;
        const active = new Set(result.addons.map(addon => addon.id));
        const retained = (options || []).filter(addon => !active.has(addon.id) &&
            (retain.has(addon.id) || owned?.has(addon.id)));
        options = [...result.addons, ...retained];
        message = '';
        render();
        onOptionsChange();
    } catch {
        if (controller.signal.aborted) return;
        message = 'DLCs und Erweiterungen konnten nicht aktualisiert werden.';
        failed = true;
        render();
    } finally {
        if (request === controller) request = undefined;
    }
}

export function setGameAddons(id, cached, retainedIds) {
    request?.abort();
    gameId = id;
    options = cached;
    retain = new Set(retainedIds);
    owned = undefined;
    resolveUnassigned = attempted = failed = false;
    message = '';
    render();
}

export function startCopyAddons(ids, unassigned) {
    owned = new Set(ids);
    resolveUnassigned = unassigned;
    render();
    if (!attempted) loadOptions();
}

export const copyAddonSelection = () => [...owned].sort((a, b) => a - b);

export function initializeAddons(refreshCopyNames) {
    onOptionsChange = refreshCopyNames;
    element('retryAddons').addEventListener('click', loadOptions);
}
