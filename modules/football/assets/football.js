// Shared paint definitions let Plotly keep the bar geometry and hover targets.
(() => {
  const ns = 'http://www.w3.org/2000/svg';
  const svg = document.createElementNS(ns, 'svg');
  svg.style.cssText = 'position:absolute;width:0;height:0;pointer-events:none';
  svg.setAttribute('aria-hidden', 'true');
  const defs = svg.appendChild(document.createElementNS(ns, 'defs'));
  function shade(id, colors) {
    const gradient = defs.appendChild(document.createElementNS(ns, 'linearGradient'));
    gradient.id = id;
    gradient.setAttribute('x2', '0%');
    gradient.setAttribute('y2', '100%');
    [0, 9, 45, 89, 100].forEach((offset, index) => {
      const stop = gradient.appendChild(document.createElementNS(ns, 'stop'));
      stop.setAttribute('offset', offset + '%');
      stop.setAttribute('stop-color', colors[index]);
    });
  }
  shade('fb-burgundy', ['#db7c86','#b73a53','#a72a44','#92213b','#61152a']);
  shade('fb-pine', ['#72b499','#327e63','#246e54','#205b46','#163e30']);
  document.body.appendChild(svg);
})();

document.addEventListener('click', event => {
  const wheel = event.target.closest('#football-room .fb-wheel img');
  if (wheel) {
    const box = wheel.getBoundingClientRect();
    const dx = event.clientX - box.left - box.width / 2;
    const dy = event.clientY - box.top - box.height / 2;
    if (Math.hypot(dx, dy) < box.width * .05) return;
    const degrees = (Math.atan2(dx, -dy) * 180 / Math.PI + 360) % 360;
    wheel.parentElement.querySelector('.s' + Math.floor(degrees / 60)).click();
    return;
  }
  const button = event.target.closest('#football-room button');
  if (!button) return;
  if (button.matches('[data-sort]')) {
    window.dash_clientside.set_props('football-sort', {value: button.dataset.sort});
  } else if (button.matches('[data-player]')) {
    const expanded = button.getAttribute('aria-expanded') === 'true';
    window.dash_clientside.set_props('football-open', {
      data: expanded ? null : button.dataset.player
    });
  } else if (button.matches('.fb-more')) {
    const dialog = button.closest('.fb-profile').querySelector('dialog');
    window.dash_clientside.set_props('football-view', {value: 'stats'});
    dialog.showModal();
    dialog.scrollTop = 0;
    window.dispatchEvent(new Event('resize'));
  } else if (button.matches('[data-metric]')) {
    window.dash_clientside.set_props('football-metric', {value: button.dataset.metric});
  } else if (button.matches('.fb-close')) {
    button.closest('dialog').close();
  }
});

// Dash may reuse a row when the cohort or ordering changes.
let previousRole, previousPlayer, previousSort;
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
  const sort = list.querySelector('[data-sort][aria-pressed=true]')?.dataset.sort;
  if (sort !== previousSort) list.scrollTop = 0;
  previousSort = sort;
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

// The radar is redrawn by Plotly on resize and by Dash on cohort changes.
(() => {
  const tip = document.createElement('div');
  tip.id = 'football-tip';
  tip.setAttribute('role', 'tooltip');
  tip.hidden = true;
  let anchor, timer;

  function close() {
    clearTimeout(timer);
    anchor?.removeAttribute('aria-describedby');
    anchor = null;
    tip.hidden = true;
  }

  function show(target, card, full = false) {
    if (anchor === target && !full) return;
    close();
    anchor = target;
    target.setAttribute('aria-describedby', tip.id);
    tip.replaceChildren();
    function line(tag, text) {
      const node = document.createElement(tag);
      node.textContent = text;
      tip.append(node);
    }
    line('strong', card.title);
    line('span', card.formula);
    if (full) {
      line('p', card.description);
      line('span', 'Player ' + card.unit + '     ' + card.player);
      line('span', 'Median ' + card.unit + '     ' + card.median);
      line('span', 'Percentile     ' + card.percentile + ' / 100');
      line('small', card.cohort);
    } else {
      timer = setTimeout(() => show(target, card, true), 5000);
    }
    if (!tip.isConnected) document.body.append(tip);
    tip.hidden = false;
    const rect = target.getBoundingClientRect();
    const left = rect.left + (rect.width - tip.offsetWidth) / 2;
    const above = rect.top - tip.offsetHeight - 10;
    tip.style.left = Math.max(8, Math.min(left, innerWidth - tip.offsetWidth - 8)) + 'px';
    tip.style.top = Math.max(8, above >= 8 ? above :
      Math.min(rect.bottom + 10, innerHeight - tip.offsetHeight - 8)) + 'px';
  }

  function bindRadar(radar) {
    const cards = JSON.parse(radar.dataset.cards);
    for (const selector of ['.angularaxistick text', '.points .point']) {
      radar.querySelectorAll('.polar ' + selector).forEach((target, i) => {
        const card = cards[i % cards.length]; // Plotly repeats the first vertex.
        if (target.matches('text')) {
          target.setAttribute('tabindex', '0');
          target.setAttribute('aria-label', card.title + '. ' + card.formula);
        }
        target.onpointerenter = e => {
          if (e.pointerType !== 'touch') show(target, card);
        };
        target.onpointerleave = e => {
          if (e.pointerType !== 'touch' && anchor === target) close();
        };
        target.onfocus = () => show(target, card);
        target.onblur = () => { if (anchor === target) close(); };
        target.onclick = () => show(target, card, true);
        target.onkeydown = e => {
          if (e.key === 'Enter' || e.key === ' ') {
            e.preventDefault();
            show(target, card, true);
          }
        };
      });
    }
  }
  new MutationObserver(changes => {
    if (anchor && !anchor.isConnected) close();
    const radars = new Set();
    for (const change of changes) {
      const radar = change.target.closest?.('.fb-radar');
      if (!radar) continue;
      if (change.type === 'attributes' && radar.contains(anchor)) close();
      radars.add(radar);
    }
    radars.forEach(bindRadar);
  }).observe(document.documentElement, {subtree: true, childList: true, attributeFilter: ['data-cards']});
  document.addEventListener('pointerdown', e => { if (anchor !== e.target) close(); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') close(); });
  document.addEventListener('scroll', close, true);
  window.addEventListener('resize', close);
  window.addEventListener('blur', close);
})();

// A failed network badge leaves the club code visible.
document.addEventListener('error', event => {
  if (event.target.matches?.('.fb-badge img')) event.target.hidden = true;
}, true);
document.addEventListener('load', event => {
  if (event.target.matches?.('.fb-badge img')) event.target.hidden = false;
}, true);
