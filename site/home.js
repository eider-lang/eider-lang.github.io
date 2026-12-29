// The examples and the install commands as tabs (without this script all of them are shown), and the Copy buttons.
document.documentElement.classList.add('js')
for (const list of document.querySelectorAll('[role=tablist]')) {
  const tabs = [...list.querySelectorAll('[role=tab]')]
  const show = (tab, focus) => {
    for (const t of tabs) {
      const on = t === tab
      t.setAttribute('aria-selected', on)
      t.tabIndex = on ? 0 : -1
      document.getElementById(t.getAttribute('aria-controls')).hidden = !on
    }
    if (focus) tab.focus()
  }
  tabs.forEach((t, i) => {
    t.addEventListener('click', () => show(t))
    t.addEventListener('keydown', e => {
      const to = { ArrowDown: i + 1, ArrowRight: i + 1, ArrowUp: i - 1, ArrowLeft: i - 1, Home: 0, End: tabs.length - 1 }[e.key]
      if (to === undefined) return
      e.preventDefault()
      show(tabs[(to + tabs.length) % tabs.length], true)
    })
  })
  show(tabs[0])
}
for (const b of document.querySelectorAll('[data-copy]')) b.addEventListener('click', async () => {
  try { await navigator.clipboard.writeText(document.getElementById(b.dataset.copy).textContent); b.textContent = 'Copied' }
  catch { b.textContent = 'Press Ctrl+C'; getSelection().selectAllChildren(document.getElementById(b.dataset.copy)) }
  setTimeout(() => { b.textContent = 'Copy' }, 2000)
})
