/* Optional enhancement: every town and link remains available without JS. */
(() => {
  const filters = document.querySelector('[data-town-filters]');
  if (!filters) return;
  const cards = [...document.querySelectorAll('[data-town-card]')];
  const input = document.querySelector('#town-search');
  const buttons = [...filters.querySelectorAll('[data-town-filter]')];
  const normalize = value => value.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/œ/g,'oe').replace(/æ/g,'ae').replace(/[-’']/g, ' ').replace(/\s+/g,' ');
  const more = document.querySelector('[data-town-more]');
  let visibleLimit = 18;
  let department = 'all';
  function update() {
    const query = normalize(input.value.trim());
    let count = 0;
    let visible = 0;
    cards.forEach(card => {
      const match = (department === 'all' || card.dataset.department === department) && normalize(card.dataset.search).includes(query);
      if (match) count++;
      card.hidden = !match || visible >= visibleLimit;
      if (!card.hidden) visible++;
    });
    filters.querySelector('[data-town-status]').textContent = count + (count === 1 ? ' commune trouvée' : ' communes trouvées') + (count > visible ? ' · ' + visible + ' affichées' : '');
    if (more) {
      more.hidden = count <= visible;
      more.textContent = 'Voir les ' + Math.min(18,count-visible) + ' communes suivantes';
    }
    document.querySelector('[data-town-empty]').hidden = count !== 0;
    buttons.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.townFilter === department)));
  }
  input.addEventListener('input', () => { visibleLimit=18; update(); });
  buttons.forEach(button => button.addEventListener('click', () => { department = button.dataset.townFilter; visibleLimit=18; update(); }));
  if (more) more.addEventListener('click', () => {
    const firstHidden=cards.find(card=>card.hidden && (department==='all'||card.dataset.department===department) && normalize(card.dataset.search).includes(normalize(input.value.trim())));
    visibleLimit+=18; update();
    firstHidden?.querySelector('a').focus({preventScroll:true});
  });
  filters.hidden = false;
  update();
})();
