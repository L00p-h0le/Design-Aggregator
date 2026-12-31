const $ = selector => document.querySelector(selector)
const dialog = $('dialog')
const views = $('#views')
const labels = ['', 'Project baseline', 'Layout exploration', 'Visual exploration']
const items = new Map()
const qualified = id => id === 'current' ? 'Current' : id.includes('-') ? id : 'R1-' + id
const shortlist = () => pins.filter(id => id !== 'current').map(qualified)
let pins = []
let storageKey

function updatePins() {
  for (const {slot, status} of items.values()) {
    const pin = $('#' + slot + ' .pin')
    const selected = pins.includes(slot)
    pin.setAttribute('aria-pressed', selected)
    pin.textContent = selected ? 'Pinned' : 'Pin'
    pin.disabled = status !== 'ready' || (!selected && pins.length >= 3)
  }
  $('#compare').disabled = pins.length < 2
  $('#compare').textContent = pins.length ? 'Compare (' + pins.join(', ') + ')' : 'Compare'
  $('#copy').disabled = !shortlist().length
}

function toggle(slot) {
  pins = pins.includes(slot) ? pins.filter(id => id !== slot) : [...pins, slot]
  $('#shortlist').hidden = true
  $('#feedback').textContent = ''
  updatePins()
  try {
    sessionStorage.setItem(storageKey, JSON.stringify(pins))
  } catch {
    $('#feedback').textContent = 'Browser storage unavailable'
  }
}

$('#copy').onclick = async () => {
  const text = shortlist().join(', ')
  try {
    await navigator.clipboard.writeText(text)
    $('#feedback').textContent = 'Copied'
  } catch {
    const field = $('#shortlist')
    field.value = text
    field.hidden = false
    field.select()
    $('#feedback').textContent = 'Copy selected text'
  }
}

function fitPreviews() {
  const single = $('#switcher').hidden || getComputedStyle($('#switcher')).display === 'flex'
  const count = single ? 1 : views.childElementCount
  const available = (views.clientWidth - (count - 1) * parseFloat(getComputedStyle(views).gap)) / count
  for (const frame of views.children) {
    const widths = items.get(frame.title).widths
    const width = widths?.[views.classList.contains('mobile') ? 1 : 0]
    frame.style.flex = width ? 'none' : ''
    frame.style.width = width ? width + 'px' : ''
    frame.style.zoom = width ? Math.min(1, available / width) : 1
  }
}
const resize = new ResizeObserver(fitPreviews)

function show(ids) {
  $('#mobile').hidden = !ids.every(id => id === 'current' || items.get(id).widths?.length === 2)
  $('#mobile').setAttribute('aria-pressed', 'false')
  views.classList.remove('mobile')
  $('#linked').parentElement.hidden = ids.length === 1
  $('#switcher').hidden = ids.length === 1
  for (const id of ids) {
    const frame = document.createElement('iframe')
    frame.title = id
    frame.sandbox = 'allow-scripts'
    frame.src = items.get(id).preview
    views.append(frame)
    const button = document.createElement('button')
    button.textContent = qualified(id)
    button.onclick = () => {
      for (const other of views.children) {
        other.classList.toggle('active', other === frame)
      }
      for (const tab of $('#switcher').children) {
        tab.setAttribute('aria-pressed', tab === button)
      }
    }
    $('#switcher').append(button)
  }
  $('#switcher button').click()
  dialog.showModal()
  resize.observe(views)
}

$('#compare').onclick = () => show(pins)
$('#close').onclick = () => dialog.close()
dialog.onclose = () => {
  resize.disconnect()
  views.replaceChildren()
  $('#switcher').replaceChildren()
}
$('#mobile').onclick = () => {
  $('#mobile').setAttribute('aria-pressed', views.classList.toggle('mobile'))
  fitPreviews()
}
$('#replay').onclick = () => {
  for (const frame of views.children) frame.contentWindow.postMessage('replay', '*')
}

window.addEventListener('message', ({source, data, origin}) => {
  if (!$('#linked').checked || origin !== 'null') return
  if (!Number.isFinite(data?.scroll) || data.scroll < 0 || data.scroll > 1) return
  const frames = [...views.children]
  if (!frames.some(frame => frame.contentWindow === source)) return
  for (const frame of frames) {
    if (frame.contentWindow !== source) frame.contentWindow.postMessage({scroll: data.scroll}, '*')
  }
})

function render(item) {
  const {slot, status, skill, challenge, thumbnail, reason} = item
  let card = document.getElementById(slot)
  if (!card) {
    card = $('template').content.firstElementChild.cloneNode(true)
    card.id = slot
    card.querySelector('strong').textContent = qualified(slot)
    card.querySelector('h2').textContent = skill
    card.querySelector('.open').onclick = () => show([slot])
    card.querySelector('.pin').setAttribute('aria-label', 'Pin ' + slot)
    card.querySelector('.pin').onclick = () => toggle(slot)
    $('main').append(card)
  }
  card.dataset.status = status
  const challengeLabel = labels[challenge] || challenge || 'Reference'
  card.querySelector('small').textContent = [challengeLabel, status === 'ready' && reason]
    .filter(Boolean).join(' · ')
  const repeat = card.querySelector('.repeat')
  repeat.textContent = [item.duplicates && 'Same thumbnail as ' + item.duplicates.join(', '), item.label]
    .filter(Boolean).join(' · ')
  card.querySelector('.open').disabled = status !== 'ready'
  const surface = card.querySelector('span')
  if (status === 'ready') {
    const image = new Image()
    image.alt = 'Open preview'
    image.src = thumbnail
    surface.replaceChildren(image)
  } else {
    surface.textContent = reason ? status + ' · ' + reason : status
  }
}

async function poll() {
  try {
    const response = await fetch('/manifest.json', {cache: 'no-store'})
    if (!response.ok) throw Error(response.status)
    const entries = await response.json()
    $('#connection').textContent = ''
    let changed = false
    for (const item of entries) {
      if (JSON.stringify(items.get(item.slot)) === JSON.stringify(item)) continue
      items.set(item.slot, item)
      render(item)
      changed = true
    }
    if (!changed) return
    const designs = entries.filter(item => item.slot !== 'current')
    $('#progress').textContent = designs.filter(item => item.status === 'ready').length + ' / ' + designs.length + ' ready'
    if (!storageKey) {
      storageKey = 'pins:' + entries[0].round
      try {
        const saved = JSON.parse(sessionStorage.getItem(storageKey))
        if (Array.isArray(saved)) pins = saved.filter(id => items.get(id)?.status === 'ready').slice(0, 3)
      } catch {
        pins = []
      }
    }
    updatePins()
  } catch {
    $('#connection').textContent = 'Reconnecting…'
  } finally {
    setTimeout(poll, 2000)
  }
}
poll()
