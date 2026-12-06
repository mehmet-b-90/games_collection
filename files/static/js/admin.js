import {apiFetch, responseJson} from './api.js';
import {applyTheme, updateTheme} from './account.js';

const byId = id => document.getElementById(id);
const number = new Intl.NumberFormat('de-DE');
const nav = [...document.querySelectorAll('[data-admin-nav]')];
const views = [...document.querySelectorAll('[data-admin-view]')];
const profile = byId('adminProfile');
const theme = byId('adminTheme');
const userDialog = byId('adminUserDialog');
const userForm = byId('adminUserForm');
const deleteForm = byId('adminDeleteForm');
const ownDialog = byId('adminOwnDialog');
const ownForm = byId('adminOwnForm');
let selectedUser;
let usersRequest = 0;
let loadingOverview = false;

function feedback(id, message, error = false) {
    const element = byId(id);
    element.hidden = !message;
    element.textContent = message;
    element.toggleAttribute('data-error', error);
}

async function writeJson(url, method, data, fallback) {
    const response = await apiFetch(url, {
        method, headers: {'Content-Type': 'application/json'}, body: JSON.stringify(data)
    });
    return responseJson(response, fallback);
}

async function loadOverview() {
    if (loadingOverview) return;
    loadingOverview = true;
    byId('adminOverviewRetry').hidden = true;
    feedback('adminOverviewStatus', 'Übersicht wird geladen …');
    try {
        const totals = await responseJson(await apiFetch('/api/admin/overview'), 'Übersicht konnte nicht geladen werden.');
        document.querySelectorAll('[data-admin-metric]').forEach(element => {
            element.textContent = number.format(totals[element.dataset.adminMetric]);
        });
        byId('adminCountNote').textContent = 'Davon ' + number.format(totals.admins)
            + (totals.admins === 1 ? ' Admin' : ' Admins');
        const bar = byId('adminFormatBar');
        bar.hidden = totals.copies === 0;
        bar.children[0].style.flexGrow = totals.digital;
        bar.children[1].style.flexGrow = totals.physical;
        feedback('adminOverviewStatus', '');
    } catch (error) {
        feedback('adminOverviewStatus', error.message, true);
        byId('adminOverviewRetry').hidden = false;
    } finally { loadingOverview = false; }
}

function createUserRow(user) {
    const row = byId('adminUserRow').content.firstElementChild.cloneNode(true);
    row.querySelector('strong').textContent = user.username;
    row.querySelector('.admin-user-letter').textContent = [...user.username][0].toLocaleUpperCase('de-DE');
    row.querySelector('.admin-user-role').textContent = user.is_admin ? 'Administrator' : 'Benutzer';
    row.querySelector('.admin-user-games span').textContent = user.is_admin ? '–' : number.format(user.games);
    const button = row.querySelector('button');
    if (user.is_admin) {
        button.hidden = true;
        const note = row.querySelector('.admin-user-note');
        note.hidden = false;
        note.textContent = String(user.id) === document.body.dataset.accountId ? 'Eigenes Konto' : 'Admin-Konto';
        row.querySelector('.admin-user-games').setAttribute('aria-label', 'Keine Sammlung');
    } else {
        button.setAttribute('aria-label', 'Konto ' + user.username + ' bearbeiten');
        button.addEventListener('click', () => openUserEditor(user));
    }
    return row;
}

async function loadUsers(successMessage = '') {
    const requestId = ++usersRequest;
    byId('adminUsersRetry').hidden = true;
    feedback('adminUsersStatus', 'Benutzer werden geladen …');
    try {
        const users = await responseJson(await apiFetch('/api/users'), 'Benutzer konnten nicht geladen werden.');
        if (requestId !== usersRequest) return;
        byId('adminUserList').replaceChildren(...users.map(createUserRow));
        byId('adminUsersPanel').hidden = false;
        feedback('adminUsersStatus', successMessage);
    } catch (error) {
        if (requestId !== usersRequest) return;
        byId('adminUsersPanel').hidden = true;
        feedback('adminUsersStatus', error.message, true);
        byId('adminUsersRetry').hidden = false;
    }
}

function activeSection() {
    const hash = window.location.hash.slice(1);
    return nav.some(link => link.dataset.adminNav === hash) ? hash : 'uebersicht';
}

function showSection() {
    const section = activeSection();
    const shortcutFocused = document.activeElement?.classList.contains('admin-shortcut');
    views.forEach(view => { view.hidden = view.dataset.adminView !== section; });
    nav.forEach(link => {
        if (link.dataset.adminNav === section) {
            link.setAttribute('aria-current', 'page');
            if (shortcutFocused) link.focus();
        } else link.removeAttribute('aria-current');
    });
    if (section === 'uebersicht') loadOverview();
    if (section === 'benutzer') loadUsers();
}

function showDeleteForm(deleting) {
    userForm.hidden = deleting;
    deleteForm.hidden = !deleting;
    userDialog.setAttribute('aria-labelledby', deleting ? 'adminDeleteHeading' : 'adminEditHeading');
    if (userDialog.open) byId(deleting ? 'adminBackToEdit' : 'adminEditName').focus();
}

function openUserEditor(user) {
    selectedUser = user;
    userForm.reset();
    byId('adminEditName').value = user.username;
    feedback('adminEditStatus', '');
    feedback('adminDeleteStatus', '');
    showDeleteForm(false);
    userDialog.showModal();
}

async function saveDialog(form, statusId, action) {
    const dialog = form.closest('dialog');
    const controls = [...form.querySelectorAll('button, input')];
    dialog.dataset.saving = '';
    controls.forEach(control => { control.disabled = true; });
    feedback(statusId, 'Änderung wird gespeichert …');
    try { await action(); }
    catch (error) { feedback(statusId, error.message, true); }
    finally {
        delete dialog.dataset.saving;
        controls.forEach(control => { control.disabled = false; });
    }
}

userForm.addEventListener('submit', event => {
    event.preventDefault();
    const username = byId('adminEditName').value.trim();
    const password = byId('adminEditPassword').value;
    saveDialog(userForm, 'adminEditStatus', async () => {
        await writeJson('/api/users/' + selectedUser.id, 'PUT', {username, password},
            'Benutzer konnte nicht aktualisiert werden.');
        userDialog.close();
        loadUsers('Das Konto wurde aktualisiert.');
    });
});

byId('adminAskDelete').addEventListener('click', () => {
    const games = number.format(selectedUser.games) + (selectedUser.games === 1 ? ' Spiel' : ' Spielen');
    byId('adminDeleteDescription').textContent = 'Das Konto „' + selectedUser.username
        + '“ und seine Sammlung mit ' + games + ' werden dauerhaft gelöscht.';
    feedback('adminDeleteStatus', '');
    showDeleteForm(true);
});

deleteForm.addEventListener('submit', event => {
    event.preventDefault();
    saveDialog(deleteForm, 'adminDeleteStatus', async () => {
        const response = await apiFetch('/api/users/' + selectedUser.id, {method: 'DELETE'});
        await responseJson(response, 'Benutzer konnte nicht gelöscht werden.');
        userDialog.close();
        nav.find(link => link.dataset.adminNav === 'benutzer').focus();
        loadUsers('Das Konto und seine Sammlung wurden gelöscht.');
    });
});

byId('adminOwnAccountBtn').addEventListener('click', () => {
    profile.open = false;
    ownForm.reset();
    byId('adminOwnName').value = byId('adminProfileName').textContent;
    feedback('adminOwnStatus', '');
    ownDialog.showModal();
});

ownForm.addEventListener('submit', event => {
    event.preventDefault();
    const payload = {
        username: byId('adminOwnName').value.trim(),
        current_password: byId('adminOwnCurrentPassword').value,
        new_password: byId('adminOwnNewPassword').value,
        new_password_confirm: byId('adminOwnConfirmPassword').value,
    };
    saveDialog(ownForm, 'adminOwnStatus', async () => {
        const result = await writeJson('/api/account', 'PUT', payload, 'Kontodaten konnten nicht gespeichert werden.');
        byId('adminProfileName').textContent = result.username;
        byId('adminInitial').textContent = [...result.username][0].toLocaleUpperCase('de-DE');
        ownForm.reset();
        byId('adminOwnName').value = result.username;
        feedback('adminOwnStatus', 'Kontodaten wurden gespeichert.');
        if (activeSection() === 'benutzer') loadUsers();
    });
});

for (const dialog of [userDialog, ownDialog]) {
    dialog.addEventListener('cancel', event => {
        if ('saving' in dialog.dataset) event.preventDefault();
    });
}
userDialog.addEventListener('close', () => userForm.reset());
ownDialog.addEventListener('close', () => {
    ownForm.reset();
    profile.querySelector('summary').focus();
});
document.querySelectorAll('[data-close-dialog]').forEach(button => {
    button.addEventListener('click', () => button.closest('dialog').close());
});

theme.addEventListener('change', async () => {
    theme.disabled = true;
    feedback('adminThemeStatus', 'Darstellung wird gespeichert …');
    try {
        await updateTheme(theme.value);
        applyTheme(theme.value);
        feedback('adminThemeStatus', 'Darstellung gespeichert.');
    } catch (error) {
        theme.value = document.documentElement.dataset.uiTheme;
        feedback('adminThemeStatus', error.message, true);
    } finally { theme.disabled = false; }
});
profile.addEventListener('keydown', event => {
    if (event.key === 'Escape' && profile.open) {
        profile.open = false;
        profile.querySelector('summary').focus();
    }
});
document.addEventListener('click', event => {
    if (profile.open && !profile.contains(event.target)) profile.open = false;
});

async function importPlaytime(event) {
    const button = event.currentTarget;
    button.disabled = true;
    feedback('adminPlaytimeStatus', 'IGDB-Spielzeiten werden abgerufen …');
    let processed = 0;
    try {
        while (true) {
            const response = await apiFetch('/api/admin/igdb-playtime/import', {method: 'POST'});
            const batch = await responseJson(response, 'IGDB-Spielzeiten konnten nicht abgerufen werden.');
            processed += batch.processed;
            if (batch.done) {
                button.hidden = true;
                feedback('adminPlaytimeStatus', 'Import abgeschlossen. Die Spielzeiten sind in den Spieldetails verfügbar.');
                return;
            }
            feedback('adminPlaytimeStatus', number.format(processed) + ' IGDB-Titel geprüft. Der Import läuft weiter …');
            await new Promise(resolve => setTimeout(resolve, 500));
        }
    } catch (error) {
        feedback('adminPlaytimeStatus', error.message, true);
        button.disabled = false;
    }
}

async function exportDatabase(event) {
    const button = event.currentTarget;
    button.disabled = true;
    feedback('adminBackupStatus', 'Backup wird erstellt …');
    try {
        const response = await apiFetch('/api/admin/backup', {method: 'POST'});
        if (!response.ok) await responseJson(response, 'Das Backup konnte nicht erstellt werden.');
        const blob = await response.blob();
        const url = URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = response.headers.get('Content-Disposition')?.match(/filename="?([^";]+)"?/)?.[1]
            || 'Games-Collection-Backup.db';
        document.body.appendChild(link);
        link.click();
        link.remove();
        setTimeout(() => URL.revokeObjectURL(url), 60000);
        feedback('adminBackupStatus', 'Download gestartet. Prüfe, ob die Backup-Datei gespeichert wurde.');
    } catch (error) { feedback('adminBackupStatus', error.message, true); }
    finally { button.disabled = false; }
}

byId('adminOverviewRetry').addEventListener('click', loadOverview);
byId('adminUsersRetry').addEventListener('click', () => loadUsers());
byId('adminBackToEdit').addEventListener('click', () => showDeleteForm(false));
byId('adminBackupBtn').addEventListener('click', exportDatabase);
byId('adminPlaytimeBtn')?.addEventListener('click', importPlaytime);
window.addEventListener('hashchange', showSection);
showSection();
