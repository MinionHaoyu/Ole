document.addEventListener('click', event => {
  const button = event.target.closest('#football-room button');
  if (!button) return;
  if (button.matches('[data-player]')) {
    const expanded = button.getAttribute('aria-expanded') === 'true';
    window.dash_clientside.set_props('football-open', {
      data: expanded ? null : Number(button.dataset.player)
    });
  } else if (button.matches('.fb-more')) {
    const dialog = button.closest('.fb-profile').querySelector('dialog');
    dialog.showModal();
    window.dispatchEvent(new Event('resize'));
  } else if (button.matches('.fb-close')) {
    button.closest('dialog').close();
  }
});

// Dash may reuse a row when the cohort or ordering changes.
let previousRole, previousPlayer;
new MutationObserver(changes => {
  const changed = changes.some(({target}) => {
    const element = target.nodeType === Node.TEXT_NODE ? target.parentElement : target;
    return element?.closest('#football-results, #football-title');
  });
  if (!changed) return;
  const list = document.querySelector('.fb-scroll');
  if (!list) return;
  const role = document.querySelector('#football-title h2')?.firstChild?.textContent;
  const active = list.querySelector('[aria-expanded=true][data-player]');
  const player = active?.dataset.player;
  if (active && (player !== previousPlayer || role !== previousRole)) {
    if (getComputedStyle(list).overflowY === 'auto') {
      const heading = list.querySelector('.fb-th').offsetHeight;
      list.scrollTop += active.getBoundingClientRect().top - list.getBoundingClientRect().top - heading;
    } else {
      active.scrollIntoView({block: 'nearest'});
    }
  } else if (role !== previousRole) {
    list.scrollTop = 0;
  }
  previousRole = role;
  previousPlayer = player;
}).observe(document.documentElement, {childList: true, subtree: true, characterData: true});
