const apiBase = '/todos'

const state = {
  loading: false,
  filterStatus: '',
  filterPriority: '',
  page: 1,
  per_page: 10,
  sort_by: 'id',
  order: 'asc'
}

function setMessage(msg, timeout=2500){
  const el = document.getElementById('message')
  el.textContent = msg
  el.classList.add('show')
  setTimeout(()=>el.classList.remove('show'), timeout)
}

function setLoading(v){
  state.loading = v
  document.querySelectorAll('button').forEach(b=>b.disabled = v)
}

async function fetchTodos(){
  const params = new URLSearchParams()
  if(state.filterStatus) params.set('status', state.filterStatus)
  if(state.filterPriority) params.set('priority', state.filterPriority)
  if(state.page) params.set('page', state.page)
  if(state.per_page) params.set('per_page', state.per_page)
  if(state.sort_by) params.set('sort_by', state.sort_by)
  if(state.order) params.set('order', state.order)
  const url = params.toString() ? `${apiBase}?${params.toString()}` : apiBase
  const resp = await fetch(url)
  if(!resp.ok) throw new Error('Failed to fetch')
  const items = await resp.json()
  const total = resp.headers.get('X-Total-Count') || items.length
  return {items, total: Number(total)}
}

function renderTodos(todos){
  const ul = document.getElementById('todos')
  ul.innerHTML = ''
  const counts = {total: todos.length, open: 0, complete: 0}
  todos.forEach(t=>{
    counts[t.status] = (counts[t.status] || 0) + 1
    const li = document.createElement('li')
    li.className = t.status === 'complete' ? 'complete' : ''
    const content = document.createElement('span')
    content.innerHTML = `${escapeHtml(t.title)} <small>(${t.priority})</small>`
    li.appendChild(content)

    const actions = document.createElement('div')
    actions.className = 'actions'
    const edit = document.createElement('button')
    edit.textContent = 'Edit'
    edit.onclick = async ()=>{
      const newTitle = prompt('Edit title', t.title)
      if(newTitle===null) return
      const newPriority = prompt('Priority (low|medium|high)', t.priority) || t.priority
      try{ setLoading(true); const resp = await fetch(`${apiBase}/${t.id}`, {method:'PATCH', headers:{'Content-Type':'application/json'}, body: JSON.stringify({title:newTitle, priority:newPriority})}); if(!resp.ok) throw new Error('Update failed'); setMessage('Updated') }catch(e){ setMessage('Error') }finally{ setLoading(false); load() }
    }
    actions.appendChild(edit)
    if(t.status !== 'complete'){
      const btn = document.createElement('button')
      btn.textContent = 'Complete'
      btn.onclick = async ()=>{
        try{ setLoading(true); await fetch(`${apiBase}/${t.id}/complete`, {method:'PATCH'}); setMessage('Marked complete') }catch(e){ setMessage('Error') }finally{ setLoading(false); load() }
      }
      actions.appendChild(btn)
    }
    const del = document.createElement('button')
    del.textContent = 'Delete'
    del.onclick = async ()=>{
      try{ setLoading(true); await fetch(`${apiBase}/${t.id}`, {method:'DELETE'}); setMessage('Deleted') }catch(e){ setMessage('Error') }finally{ setLoading(false); load() }
    }
    actions.appendChild(del)
    li.appendChild(actions)
    ul.appendChild(li)
  })
  const countsEl = document.getElementById('counts')
  countsEl.textContent = `Total: ${counts.total} — Open: ${counts.open || 0} — Complete: ${counts.complete || 0}`
  // pagination UI
  const pager = document.getElementById('pager')
  if(pager){
    pager.textContent = `Page ${state.page} — Showing ${todos.length} of ${window.__total || counts.total}`
  }
}

async function load(){
  try{
    setLoading(true)
    const data = await fetchTodos()
    window.__total = data.total
    renderTodos(data.items)
  }catch(e){
    setMessage('Failed to load todos')
  }finally{ setLoading(false) }
}

document.getElementById('todo-form').onsubmit = async (e)=>{
  e.preventDefault()
  const title = document.getElementById('title').value.trim()
  if(!title){ setMessage('Title required'); return }
  const priority = document.getElementById('priority').value
  try{ setLoading(true); const resp = await fetch(apiBase, {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({title, priority})}); if(!resp.ok) throw new Error('Create failed'); setMessage('Created'); document.getElementById('title').value = '' }catch(e){ setMessage('Failed to create') }finally{ setLoading(false); load() }
}

document.getElementById('filter-status').onchange = (e)=>{ state.filterStatus = e.target.value; state.page = 1; load() }
document.getElementById('filter-priority').onchange = (e)=>{ state.filterPriority = e.target.value; state.page = 1; load() }
document.getElementById('sort-by').onchange = (e)=>{ state.sort_by = e.target.value; load() }
document.getElementById('sort-order').onchange = (e)=>{ state.order = e.target.value; load() }
document.getElementById('refresh').onclick = (e)=>{ e.preventDefault(); load() }

// pagination controls
const pagerWrap = document.createElement('div')
pagerWrap.style.marginTop = '12px'
const prev = document.createElement('button')
prev.textContent = 'Prev'
prev.onclick = (e)=>{ e.preventDefault(); if(state.page>1){ state.page--; load() } }
const next = document.createElement('button')
next.textContent = 'Next'
next.onclick = (e)=>{ e.preventDefault(); state.page++; load() }
const pager = document.createElement('span')
pager.id = 'pager'
pager.style.marginLeft = '8px'
pagerWrap.appendChild(prev)
pagerWrap.appendChild(next)
pagerWrap.appendChild(pager)
document.querySelector('main').appendChild(pagerWrap)

function escapeHtml(s){ return s.replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])) }

load()
