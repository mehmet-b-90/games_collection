// Browse the visible collection through the editor's existing loading and draft checks.
export function initializeGameNavigation({open, canLeave, canBrowse, preview}) {
    const modal = document.getElementById('gameModal');
    const dialog = modal.querySelector('.modal-dialog');
    const content = dialog.querySelector('.modal-content');
    const mobile = matchMedia('(max-width: 991.98px)');
    let currentId;
    let gesture;
    let neighbor;
    let moving = false;
    const buttons = [-1, 1].map(step => {
        const button = document.createElement('button');
        button.type = 'button';
        button.className = 'game-browse-arrow game-browse-' + (step < 0 ? 'previous' : 'next');
        button.textContent = step < 0 ? '‹' : '›';
        button.setAttribute('aria-label', step < 0 ? 'Vorheriger Titel' : 'Nächster Titel');
        button.addEventListener('click', () => go(step));
        modal.append(button);
        return button;
    });
    function target(step) {
        const games = [...document.querySelectorAll('#gameGrid .game-card:not([hidden])')]
            .map(card => JSON.parse(card.dataset.game));
        const index = games.findIndex(game => String(game.id) === String(currentId));
        return index < 0 ? undefined : games[index + step];
    }
    function update() {
        buttons.forEach((button, index) => {
            button.hidden = !currentId;
            button.disabled = moving || !canBrowse() || !target(index === 0 ? -1 : 1);
        });
    }
    function clean() {
        neighbor?.remove();
        neighbor = undefined;
        content.style.transform = '';
        modal.classList.remove('game-browsing');
    }
    async function settle(step, distance = 0) {
        const game = target(step);
        moving = true;
        update();
        if (step && (!game || !canBrowse() || !canLeave())) step = 0;
        const width = dialog.getBoundingClientRect().width + 12;
        const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
        const options = {duration: reduced ? 0 : 240, easing: 'cubic-bezier(.2,.72,.24,1)', fill: 'forwards'};
        const end = step ? -step * width : 0;
        content.inert = true;
        const animations = [content.animate([
            {transform: 'translateX(' + distance + 'px)'}, {transform: 'translateX(' + end + 'px)'}
        ], options)];
        if (neighbor) {
            const side = distance < 0 ? 1 : -1;
            animations.push(neighbor.animate([
                {transform: 'translateX(' + (distance + side * width) + 'px)'},
                {transform: 'translateX(' + (end + side * width) + 'px)'}
            ], options));
        }
        await Promise.all(animations.map(animation => animation.finished.catch(() => {})));
        if (step) open(game);
        clean();
        animations.forEach(animation => animation.cancel());
        content.inert = false;
        moving = false;
        update();
    }
    function go(step) {
        if (moving || !target(step) || !canBrowse()) return;
        // Desktop opens directly, keeping the side arrows in place.
        if (!mobile.matches) {
            if (canLeave()) open(target(step));
            update();
        } else settle(step);
    }
    modal.addEventListener('pointerdown', event => {
        if (!mobile.matches || !currentId || moving || !canBrowse() || !event.isPrimary
            || event.button !== 0 || !content.contains(event.target)
            || event.target.closest('input, select, textarea, button, a, label, [contenteditable]')) return;
        gesture = {id: event.pointerId, x: event.clientX, y: event.clientY, dx: 0, dragging: false};
    });
    modal.addEventListener('pointermove', event => {
        if (gesture?.id !== event.pointerId) return;
        const dx = event.clientX - gesture.x;
        const dy = event.clientY - gesture.y;
        if (!gesture.dragging) {
            if (Math.abs(dy) > 10 && Math.abs(dy) >= Math.abs(dx)) { gesture = undefined; return; }
            if (Math.abs(dx) < 10) return;
            gesture.dragging = true;
            modal.setPointerCapture(event.pointerId);
            modal.classList.add('game-browsing');
        }
        const step = dx < 0 ? 1 : -1;
        const game = target(step);
        const width = dialog.getBoundingClientRect().width + 12;
        gesture.dx = game ? Math.max(-width, Math.min(width, dx)) : dx * .16;
        if (neighbor?.dataset.previewGame !== String(game?.id)) {
            neighbor?.remove();
            neighbor = game ? preview(game) : undefined;
            if (neighbor) {
                neighbor.dataset.previewGame = game.id;
                neighbor.classList.add('game-browse-preview');
                neighbor.inert = true;
                neighbor.setAttribute('aria-hidden', 'true');
                dialog.append(neighbor);
            }
        }
        content.style.transform = 'translateX(' + gesture.dx + 'px)';
        if (neighbor) neighbor.style.transform = 'translateX(' + (gesture.dx + step * width) + 'px)';
    });
    function finish(event, cancel = false) {
        if (gesture?.id !== event.pointerId) return;
        const {dx, dragging} = gesture;
        gesture = undefined;
        if (modal.hasPointerCapture(event.pointerId)) modal.releasePointerCapture(event.pointerId);
        if (dragging) settle(!cancel && Math.abs(dx) > dialog.clientWidth * .2 ? (dx < 0 ? 1 : -1) : 0, dx);
    }
    modal.addEventListener('pointerup', event => finish(event));
    modal.addEventListener('pointercancel', event => finish(event, true));
    modal.addEventListener('lostpointercapture', event => {
        // Touch starts with implicit capture on the pressed child. Moving capture to
        // the modal must not cancel the gesture when that child releases it.
        if (event.target === modal) finish(event, true);
    });
    modal.addEventListener('hide.bs.modal', event => {
        if (moving || gesture?.dragging) event.preventDefault();
    });
    modal.addEventListener('hidden.bs.modal', () => {
        currentId = undefined;
        gesture = undefined;
        clean();
        update();
    });
    mobile.addEventListener('change', () => {
        if (gesture?.dragging) { gesture = undefined; clean(); }
    });
    update();
    return {select(id) { currentId = id; update(); }, update};
}
