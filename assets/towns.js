/* Optional enhancement: every town and link remains available without JS. */
(() => {
  const filters = document.querySelector('[data-town-filters]');
  if (!filters) return;
  const cards = [...document.querySelectorAll('[data-town-card]')];
  const input = document.querySelector('#town-search');
  const buttons = [...filters.querySelectorAll('[data-town-filter]')];
  const normalize = value => value.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[-’']/g, ' ');
  let department = 'all';
  function update() {
    const query = normalize(input.value.trim());
    let count = 0;
    cards.forEach(card => {
      card.hidden = !((department === 'all' || card.dataset.department === department) && normalize(card.dataset.search).includes(query));
      if (!card.hidden) count++;
    });
    filters.querySelector('[data-town-status]').textContent = count + (count === 1 ? ' commune' : ' communes');
    document.querySelector('[data-town-empty]').hidden = count !== 0;
    buttons.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.townFilter === department)));
  }
  input.addEventListener('input', update);
  buttons.forEach(button => button.addEventListener('click', () => { department = button.dataset.townFilter; update(); }));
  filters.hidden = false;
  update();
})();
