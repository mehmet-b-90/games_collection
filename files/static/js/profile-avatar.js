import {apiFetch, responseJson} from './api.js';
import {prepareJpeg} from './image-upload.js';

function removeFailedAvatar(event) {
    event.currentTarget.remove();
}

export function renderAvatar(element, username, url) {
    const image = element.querySelector('img');
    const initial = Array.from(username)[0]?.toLocaleUpperCase('de') ?? '';
    if (image && image.getAttribute('src') === url && element.textContent === initial) {
        if (image.complete && !image.naturalWidth) image.remove();
        else image.addEventListener('error', removeFailedAvatar, {once: true});
        return;
    }
    element.textContent = initial;
    if (!url) return;
    const next = new Image();
    next.alt = '';
    next.addEventListener('error', removeFailedAvatar, {once: true});
    next.src = url;
    element.append(next);
}

export function initializeProfileAvatar() {
    const modal = document.getElementById('accountModal');
    const preview = document.getElementById('profileAvatarPreview');
    const options = document.getElementById('profileAvatarOptions');
    const choices = [...options.querySelectorAll('input')];
    const file = document.getElementById('profileAvatarFile');
    const upload = document.getElementById('profileAvatarUpload');
    const reset = document.getElementById('profileAvatarReset');
    const save = document.getElementById('profileAvatarSave');
    const status = document.getElementById('profileAvatarStatus');
    const ownAvatars = document.querySelectorAll('[data-own-avatar]');
    const username = document.getElementById('accountUsername').defaultValue;
    let persisted = JSON.parse(document.getElementById('initialProfileAvatar').textContent);
    let draft = null;
    let reading = false;
    let saving = false;
    let selection = 0;

    function showStatus(message = '', error = false) {
        status.textContent = message;
        status.hidden = !message;
        status.classList.toggle('is-error', error);
    }

    function render() {
        const current = draft ?? persisted;
        renderAvatar(preview, username, current.avatar_url);
        choices.forEach(input => { input.checked = input.value === current.avatar_preset; });
        options.disabled = upload.disabled = reading || saving;
        reset.disabled = reading || saving || !current.avatar_url;
        save.disabled = reading || saving || draft === null;
    }

    function select(preset, url) {
        draft = persisted.avatar_preset === preset && persisted.avatar_url === url ? null
            : {avatar_preset: preset, avatar_url: url, payload: {preset}};
        showStatus();
        render();
    }

    options.addEventListener('change', event => {
        select(event.target.value, event.target.dataset.url);
    });
    reset.addEventListener('click', () => select(null, null));
    upload.addEventListener('click', () => file.click());
    file.addEventListener('change', async () => {
        const chosen = file.files[0];
        file.value = '';
        if (!chosen || saving || reading) return;
        if (chosen.size > 20 * 1024 * 1024) {
            showStatus('Die Bilddatei darf höchstens 20 MiB groß sein.', true);
            return;
        }
        const generation = ++selection;
        reading = true;
        showStatus('Bild wird vorbereitet …');
        render();
        try {
            const url = await prepareJpeg(chosen, 256, true);
            const photo = url.split(',')[1];
            if (!url.startsWith('data:image/jpeg;base64,') || !photo || photo.length > 128 * 1024) {
                throw new Error('Die Bilddatei konnte nicht ausreichend verkleinert werden.');
            }
            if (generation !== selection) return;
            draft = {avatar_preset: null, avatar_url: url, payload: {photo}};
            showStatus();
        } catch (error) {
            if (generation === selection) showStatus(error instanceof DOMException
                ? 'Dieses Bild konnte nicht gelesen werden. Wähle ein JPEG-, PNG- oder WebP-Bild.' : error.message, true);
        } finally {
            if (generation === selection) {
                reading = false;
                render();
            }
        }
    });
    save.addEventListener('click', async () => {
        if (!draft || reading || saving) return;
        saving = true;
        showStatus('Profilbild wird gespeichert …');
        render();
        const fallback = 'Das Profilbild konnte nicht gespeichert werden. Bitte versuche es erneut.';
        try {
            const response = await apiFetch('/api/account/avatar', {
                method: 'PUT', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(draft.payload)
            });
            persisted = await responseJson(response, fallback);
            draft = null;
            ownAvatars.forEach(element => renderAvatar(element, username, persisted.avatar_url));
            showStatus('Profilbild gespeichert.');
        } catch (error) {
            showStatus(error instanceof TypeError ? fallback : error.message, true);
        } finally {
            saving = false;
            render();
        }
    });
    modal.addEventListener('hide.bs.modal', event => { if (saving) event.preventDefault(); });
    modal.addEventListener('hidden.bs.modal', () => {
        selection++;
        reading = false;
        draft = null;
        showStatus();
        render();
    });
    ownAvatars.forEach(element => renderAvatar(element, username, persisted.avatar_url));
    render();
}
