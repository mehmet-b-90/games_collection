function fillInviteCode() {
    const code = window.location.hash.slice(1);
    if (/^[A-Za-z0-9_-]{43}$/.test(code)) {
        document.getElementById('inviteCode').value = code;
        window.history.replaceState(null, '', window.location.pathname + window.location.search);
    }
}

fillInviteCode();
window.addEventListener('hashchange', fillInviteCode);
