import {apiFetch, responseJson, updateCsrfToken} from './api.js';

const security = document.getElementById('totpSettings');
const feedback = security.querySelector('[data-totp-feedback]');
const views = [...security.querySelectorAll('[data-totp-view]')];
const verify = security.querySelector('[data-totp-view="verify"]');
const setup = security.querySelector('[data-totp-view="setup"]');
const qr = setup.querySelector('[data-totp-qr]');
const key = setup.querySelector('[data-totp-key]');
const codes = security.querySelector('[data-totp-codes]');
let enabled = security.dataset.enabled === 'true';
let setupId = null;
let action = null;
let busy = false;

function message(text, isError = false, output = feedback) {
    output.textContent = text;
    output.hidden = !text;
    output.classList.toggle('security-error', isError);
}

function show(view) {
    views.forEach(node => { node.hidden = node.dataset.totpView !== view; });
    message('');
}

function status() {
    verify.reset();
    setup.reset();
    setup.querySelector('details').open = false;
    qr.removeAttribute('src');
    key.textContent = '';
    codes.textContent = '';
    setupId = null;
    security.querySelector('[data-totp-status]').textContent = enabled ? 'Aktiv' : 'Aus';
    security.querySelector('[data-totp-description]').textContent = enabled
        ? 'Bei neuen Anmeldungen im Web und in Android wird ein zweiter Faktor abgefragt.'
        : 'Bei der Anmeldung zusätzlich einen Code aus deiner Authenticator-App eingeben.';
    security.querySelectorAll('[data-totp-open]').forEach(button => {
        button.hidden = enabled === (button.dataset.totpOpen === 'start');
    });
    show('status');
}

async function submit(body) {
    const response = await apiFetch('/api/account/security/totp', {
        method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(body)
    });
    const result = await responseJson(response, 'Die Sicherheitsanfrage konnte nicht gespeichert werden.');
    updateCsrfToken(result.csrf_token);
    return result;
}

async function run(button, work) {
    if (busy) return;
    busy = true;
    button.disabled = true;
    message('');
    try {
        await work();
    } catch (error) {
        message(error.message, true);
    } finally {
        button.disabled = false;
        busy = false;
    }
}

security.querySelectorAll('[data-totp-open]').forEach(button => {
    button.addEventListener('click', () => {
        if (busy) return;
        action = button.dataset.totpOpen;
        const starting = action === 'start';
        const recentlyRecovered = action === 'disable' && security.dataset.recentRecovery === 'true';
        verify.reset();
        verify.querySelector('[data-totp-verify-code]').hidden = starting;
        verify.elements.code.required = !starting && !recentlyRecovered;
        verify.querySelector('[data-totp-instructions]').textContent = starting
            ? 'Bestätige dein aktuelles Passwort, um die Einrichtung zu starten.'
            : action === 'disable'
                ? (recentlyRecovered ? 'Dein Wiederherstellungscode wurde bei der Anmeldung bestätigt. Gib zum Deaktivieren dein Passwort ein.'
                    : 'Bestätige die Deaktivierung mit deinem Passwort und einem gültigen Code.')
                : 'Bestätige die Änderung. Die bisherigen Wiederherstellungscodes werden ersetzt.';
        verify.querySelector('[data-totp-verify-label]').textContent = starting ? 'Passwort bestätigen'
            : action === 'disable' ? 'Deaktivierung bestätigen' : 'Codes erneuern';
        show('verify');
        verify.elements.password.focus();
    });
});

verify.addEventListener('submit', event => {
    event.preventDefault();
    run(event.submitter, async () => {
        const body = {action, password: verify.elements.password.value};
        if (action !== 'start') body.code = verify.elements.code.value;
        const result = await submit(body);
        verify.reset();
        if (action === 'start') {
            setupId = result.setup_id;
            qr.src = 'data:image/png;base64,' + result.qr_png;
            key.textContent = result.secret;
            show('setup');
            setup.elements.code.focus();
        } else if (action === 'recover') {
            codes.textContent = result.recovery_codes.join('\n');
            show('codes');
        } else {
            enabled = false;
            security.dataset.recentRecovery = 'false';
            status();
            message('Zwei-Faktor-Anmeldung deaktiviert.');
        }
    });
});

setup.addEventListener('submit', event => {
    event.preventDefault();
    run(event.submitter, async () => {
        const result = await submit({action: 'confirm', setup_id: setupId, code: setup.elements.code.value});
        enabled = true;
        status();
        codes.textContent = result.recovery_codes.join('\n');
        show('codes');
    });
});

security.querySelectorAll('[data-totp-back]').forEach(button => button.addEventListener('click', () => {
    if (setupId) run(button, async () => { await submit({action: 'cancel', setup_id: setupId}); status(); });
    else if (!busy) status();
}));
security.querySelector('[data-totp-copy]').addEventListener('click', async () => {
    try {
        await navigator.clipboard.writeText(codes.textContent);
        message('Codes kopiert.');
    } catch {
        message('Markiere die Codes und kopiere sie manuell.', true);
    }
});
const modal = security.closest('.modal');
modal?.addEventListener('hide.bs.modal', event => { if (busy) event.preventDefault(); });
modal?.addEventListener('hidden.bs.modal', () => { status(); passwordForm?.reset(); });

const passwordForm = document.getElementById('passwordChangeForm');
passwordForm?.addEventListener('submit', async event => {
    event.preventDefault();
    const statusLine = passwordForm.querySelector('[role="status"]');
    const body = Object.fromEntries(new FormData(passwordForm));
    if (body.new_password !== body.new_password_confirm) {
        message('Die neuen Passwörter stimmen nicht überein.', true, statusLine);
        return;
    }
    event.submitter.disabled = true;
    try {
        await responseJson(await apiFetch('/api/account', {
            method: 'PUT', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(body)
        }), 'Das Passwort konnte nicht geändert werden.');
        passwordForm.reset();
        message('Passwort wurde geändert.', false, statusLine);
    } catch (error) {
        message(error.message, true, statusLine);
    } finally {
        event.submitter.disabled = false;
    }
});
status();
