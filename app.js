'use strict';
const KEY='nexora-ai-demo-v2';
let backendEnabled=false;
const seedAssets=[
{id:'NX-DEV-0241',name:'ThinkPad X1 Carbon',type:'Laptop',owner:'Mia Schneider',dept:'Operations',status:'Healthy',seen:'5 min ago'},
{id:'NX-DEV-0242',name:'MacBook Pro 14',type:'Laptop',owner:'Noah Weber',dept:'Engineering',status:'Healthy',seen:'12 min ago'},
{id:'NX-DEV-0243',name:'Dell OptiPlex 7010',type:'Desktop',owner:'Sofia Patel',dept:'Finance',status:'Needs review',seen:'Yesterday'},
{id:'NX-DEV-0244',name:'iPhone 15',type:'Mobile',owner:'Ethan Brown',dept:'Sales',status:'Healthy',seen:'18 min ago'},
{id:'NX-DEV-0245',name:'HP EliteBook 840',type:'Laptop',owner:'Lena Fischer',dept:'Human Resources',status:'Offline',seen:'3 days ago'},
{id:'NX-DEV-0246',name:'ThinkCentre M90q',type:'Desktop',owner:'Oliver Klein',dept:'Support',status:'Healthy',seen:'32 min ago'}];
const seedIncidents=[
{id:'INC-1048',title:'VPN connection unavailable',requester:'Mia Schneider',priority:'High',status:'Open',assignee:'Network Team',updated:'18 min ago'},
{id:'INC-1047',title:'Wireless connectivity issue',requester:'Noah Weber',priority:'High',status:'Waiting',assignee:'Network Team',updated:'2 hours ago'},
{id:'INC-1046',title:'Software installation request',requester:'Sofia Patel',priority:'Low',status:'Resolved',assignee:'IT Support',updated:'Yesterday'},
{id:'INC-1045',title:'Shared printer unavailable',requester:'Ethan Brown',priority:'Medium',status:'In progress',assignee:'IT Support',updated:'Yesterday'}];
let state=load();let toastTimer;
function load(){try{const x=JSON.parse(localStorage.getItem(KEY));if(x&&Array.isArray(x.assets)&&Array.isArray(x.incidents)&&Array.isArray(x.controls))return x}catch(e){}return fresh()}
function fresh(){return{assets:structuredClone(seedAssets),incidents:structuredClone(seedIncidents),controls:[{name:'Multi-factor authentication',detail:'Identity protection',done:true},{name:'Endpoint protection',detail:'Managed device baseline',done:true},{name:'Backup restore test',detail:'Recovery evidence',done:false},{name:'Privileged access review',detail:'Administrative accounts',done:false},{name:'Security awareness',detail:'Staff training',done:true},{name:'Patch management review',detail:'Operating system updates',done:false}]}}
function save(){if(backendEnabled)return true;try{localStorage.setItem(KEY,JSON.stringify(state));return true}catch(e){notify('Could not save: browser storage may be unavailable.');return false}}
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function pill(s){const c=['Healthy','Resolved','In progress'].includes(s)?'green':['High','Offline'].includes(s)?'red':['Medium','Needs review','Waiting','Open'].includes(s)?'amber':'blue';return `<span class="pill ${c}">${esc(s)}</span>`}
function notify(m){const t=$('#toast');t.textContent=m;t.classList.add('show');clearTimeout(toastTimer);toastTimer=setTimeout(()=>t.classList.remove('show'),2800)}
function renderAssets(){const q=($('#assetSearch')?.value||'').trim().toLowerCase(),f=$('#assetFilter')?.value||'all';const rows=state.assets.filter(a=>(f==='all'||a.status===f)&&[a.name,a.id,a.owner,a.dept,a.type].join(' ').toLowerCase().includes(q));$('#assetRows').innerHTML=rows.map(a=>`<tr><td><div class="device"><div class="device-icon">${a.type==='Mobile'?'▯':a.type==='Desktop'?'▣':'▱'}</div><div><b>${esc(a.name)}</b><small>${esc(a.type)}</small></div></div></td><td>${esc(a.id)}</td><td>${esc(a.owner)}</td><td>${esc(a.dept)}</td><td>${pill(a.status)}</td><td>${esc(a.seen)}</td><td><button class="action-link" data-edit-asset="${esc(a.id)}">Edit</button> <button class="action-link" data-delete-asset="${esc(a.id)}">Delete</button></td></tr>`).join('')||'<tr><td colspan="7" class="empty">No matching assets. Try another search or filter.</td></tr>';$('#recentAssets').innerHTML=state.assets.slice(0,4).map(a=>`<tr><td><div class="device"><div class="device-icon">▱</div><div><b>${esc(a.name)}</b><small>${esc(a.id)}</small></div></div></td><td>${esc(a.owner)}</td><td>${pill(a.status)}</td><td>${esc(a.seen)}</td></tr>`).join('')||'<tr><td colspan="4" class="empty">No assets yet.</td></tr>'}
function renderIncidents(){const q=($('#incidentSearch')?.value||'').trim().toLowerCase(),f=$('#incidentFilter')?.value||'all',sf=$('#incidentStatus')?.value||'all';const rows=state.incidents.filter(i=>(f==='all'||i.priority===f)&&(sf==='all'||i.status===sf)&&[i.id,i.title,i.requester,i.assignee].join(' ').toLowerCase().includes(q));$('#incidentRows').innerHTML=rows.map(i=>`<tr><td><b style="color:#e5edf5">${esc(i.id)}</b><div style="color:#8798aa;margin-top:4px">${esc(i.title)}</div></td><td>${esc(i.requester)}</td><td>${pill(i.priority)}</td><td>${pill(i.status)}</td><td>${esc(i.assignee)}</td><td>${esc(i.updated)}</td><td><button class="action-link" data-edit-incident="${esc(i.id)}">Update</button></td></tr>`).join('')||'<tr><td colspan="7" class="empty">No matching incidents.</td></tr>';$('#priorityIncidents').innerHTML=state.incidents.filter(i=>i.priority==='High'&&i.status!=='Resolved').slice(0,3).map(i=>`<div class="incident"><div class="sev high"></div><div><b>${esc(i.title)}</b><p>${esc(i.id)} · ${esc(i.status)}</p></div><time>${esc(i.updated)}</time></div>`).join('')||'<p class="small-note">No high-priority open incidents in this demo.</p>'}
function render(){renderAssets();renderIncidents();const open=state.incidents.filter(i=>i.status!=='Resolved'),resolved=state.incidents.filter(i=>i.status==='Resolved').length,attention=state.assets.filter(a=>a.status!=='Healthy').length;$('#statAssets').textContent=state.assets.length;$('#statIncidents').textContent=open.length;$('#statAttention').textContent=attention;$('#statResolved').textContent=resolved;$('#navOpen').textContent=open.length;$('#reportAssets').textContent=state.assets.length;$('#reportIncidents').textContent=state.incidents.length;$('#reportHigh').textContent=open.filter(i=>i.priority==='High').length;$('#reportResolved').textContent=resolved;renderStatic()}
function renderStatic(){const services=[['Microsoft 365','Productivity suite','Operational'],['Identity & access','Authentication','Operational'],['Office network','Connectivity','Operational'],['Cloud backup','Data protection','Review']];$('#serviceRows').innerHTML=services.map(s=>`<div class="settings-row"><span><b>${s[0]}</b><small>${s[1]}</small></span>${pill(s[2]==='Operational'?'Healthy':'Needs review')}</div>`).join('');$('#securityRows').innerHTML=state.controls.map((c,i)=>`<div class="settings-row"><span><b>${esc(c.name)}</b><small>${esc(c.detail)}</small></span><label style="display:flex;align-items:center;gap:8px"><input class="check" type="checkbox" data-control="${i}" ${c.done?'checked':''} aria-label="Mark ${esc(c.name)} as an example">${pill(c.done?'Example complete':'Review')}</label></div>`).join('')}
function go(page){$$('.page').forEach(p=>p.classList.toggle('active',p.id==='page-'+page));$$('.nav button').forEach(b=>b.classList.toggle('active',b.dataset.page===page));const names={overview:'Overview',assets:'IT Assets',incidents:'Incidents',monitor:'Infrastructure',security:'Security',reports:'Reports',assistant:'AI Assistant',automation:'Automation',settings:'Settings'};$('#top-title').textContent=names[page]||'Overview';$('#sidebar').classList.remove('open');if(page==='assets')renderAssets();if(page==='incidents')renderIncidents();window.scrollTo({top:0,behavior:'smooth'})}
$$('.nav button').forEach(b=>b.addEventListener('click',()=>go(b.dataset.page)));$$('[data-go]').forEach(b=>b.addEventListener('click',()=>go(b.dataset.go)));$('#menu').onclick=()=>$('#sidebar').classList.toggle('open');$('#today').textContent=new Intl.DateTimeFormat(undefined,{weekday:'long',month:'long',day:'numeric',year:'numeric'}).format(new Date());
$('#assetSearch').oninput=renderAssets;$('#assetFilter').onchange=renderAssets;$('#incidentSearch').oninput=renderIncidents;$('#incidentFilter').onchange=renderIncidents;$('#incidentStatus').onchange=renderIncidents;
function openModal(type,record=null){$('#modal').classList.add('show');$('#modalTitle').textContent=type==='asset'?(record?'Edit IT asset':'Add an IT asset'):(record?'Update incident':'Create an incident');$('#modalDesc').textContent='Changes are saved in this browser demo only.';$('#modalForm').dataset.type=type;$('#modalForm').dataset.editId=record?.id||'';const val=k=>esc(record?.[k]||'');$('#modalFields').innerHTML=type==='asset'?`<div class="field"><label for="f-name">Device name</label><input id="f-name" name="name" required maxlength="80" value="${val('name')}" placeholder="e.g. Lenovo ThinkPad X1"></div><div class="field"><label for="f-owner">Assigned to</label><input id="f-owner" name="owner" required maxlength="80" value="${val('owner')}" placeholder="Employee name"></div><div class="field"><label for="f-dept">Department</label><input id="f-dept" name="dept" required maxlength="60" value="${val('dept')}" placeholder="e.g. Operations"></div><div class="field"><label for="f-type">Device type</label><select id="f-type" name="type">${['Laptop','Desktop','Mobile','Server','Other'].map(t=>`<option ${record?.type===t?'selected':''}>${t}</option>`).join('')}</select></div><div class="field"><label for="f-status">Status</label><select id="f-status" name="status">${['Healthy','Needs review','Offline'].map(t=>`<option ${record?.status===t?'selected':''}>${t}</option>`).join('')}</select></div>`:`<div class="field"><label for="f-title">Incident title</label><input id="f-title" name="title" required maxlength="120" value="${val('title')}" placeholder="Describe the issue"></div><div class="field"><label for="f-requester">Requester</label><input id="f-requester" name="requester" required maxlength="80" value="${val('requester')}" placeholder="Employee name"></div><div class="field"><label for="f-priority">Priority</label><select id="f-priority" name="priority">${['Low','Medium','High'].map(t=>`<option ${record?.priority===t?'selected':''}>${t}</option>`).join('')}</select></div><div class="field"><label for="f-status">Status</label><select id="f-status" name="status">${['Open','In progress','Waiting','Resolved'].map(t=>`<option ${record?.status===t?'selected':''}>${t}</option>`).join('')}</select></div><div class="field"><label for="f-assignee">Assignee</label><input id="f-assignee" name="assignee" maxlength="80" value="${val('assignee')}" placeholder="Team or person"></div>`;$('#modalFields').querySelector('input')?.focus()}
function closeModal(){$('#modal').classList.remove('show')}
$('#addAsset').onclick=()=>openModal('asset');$('#addIncident').onclick=()=>openModal('incident');$('#cancelModal').onclick=closeModal;$('#modal').onclick=e=>{if(e.target.id==='modal')closeModal()};document.addEventListener('keydown',e=>{if(e.key==='Escape')closeModal()});
$('#modalForm').onsubmit=async e=>{
 e.preventDefault();
 const d=Object.fromEntries(new FormData(e.target)),type=e.target.dataset.type,id=e.target.dataset.editId;
 try{
  if(backendEnabled){
   const resource=type==='asset'?'assets':'incidents';
   const url=id?`/api/${resource}/${encodeURIComponent(id)}`:`/api/${resource}`;
   const response=await fetch(url,{method:id?'PUT':'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(type==='asset'?{...d,seen:id?'Just updated':'Just now'}:{...d,updated:id?'Just now':'Just now'})});
   if(!response.ok)throw new Error(await response.text());
   const record=await response.json();
   const collection=type==='asset'?'assets':'incidents';
   if(id){const index=state[collection].findIndex(x=>x.id===id);if(index>=0)state[collection][index]=record}else state[collection].unshift(record);
  }else{
   if(type==='asset'){if(id){const a=state.assets.find(x=>x.id===id);Object.assign(a,d,{seen:'Just updated'})}else state.assets.unshift({...d,id:'NX-DEV-'+String(Date.now()).slice(-6),seen:'Just now'})}
   else{if(id){const a=state.incidents.find(x=>x.id===id);Object.assign(a,d,{updated:'Just now'})}else state.incidents.unshift({...d,id:'INC-'+String(Date.now()).slice(-5),updated:'Just now'})}
  }
  notify(id?(type==='asset'?'Asset updated.':'Incident updated.'):(type==='asset'?'Asset added.':'Incident created.'));
  save();render();closeModal();e.target.reset();
 }catch(error){notify('Could not save record.');console.error(error)}
};
document.addEventListener('click',async e=>{
 const ae=e.target.closest('[data-edit-asset]'),ad=e.target.closest('[data-delete-asset]'),ie=e.target.closest('[data-edit-incident]');
 if(ae){const a=state.assets.find(x=>x.id===ae.dataset.editAsset);if(a)openModal('asset',a)}
 if(ad){const id=ad.dataset.deleteAsset;if(confirm('Delete this demo asset record?')){
  try{if(backendEnabled){const response=await fetch(`/api/assets/${encodeURIComponent(id)}`,{method:'DELETE'});if(!response.ok)throw new Error(await response.text())}state.assets=state.assets.filter(a=>a.id!==id);save();render();notify('Asset deleted.')}catch(error){notify('Could not delete asset.');console.error(error)}
 }}
 if(ie){const i=state.incidents.find(x=>x.id===ie.dataset.editIncident);if(i)openModal('incident',i)}
});
$('#securityRows').addEventListener('change',async e=>{
 const i=Number(e.target.dataset.control);
 if(Number.isInteger(i)&&state.controls[i]){
  state.controls[i].done=e.target.checked;
  try{if(backendEnabled){const response=await fetch('/api/controls',{method:'PUT',headers:{'Content-Type':'application/json'},body:JSON.stringify({controls:state.controls})});if(!response.ok)throw new Error(await response.text())}save();renderStatic();notify('Checklist updated.')}catch(error){notify('Could not update checklist.');console.error(error)}
 }
});
function assistantAnswer(q){const s=q.toLowerCase(),open=state.incidents.filter(i=>i.status!=='Resolved'),high=open.filter(i=>i.priority==='High'),attention=state.assets.filter(a=>a.status!=='Healthy'),unverified=state.controls.filter(c=>!c.done);if(/asset|device|offline|inventory/.test(s))return `<b>Asset review</b><p>${state.assets.length} asset records are present in this demo. ${attention.length} are marked offline or need review.</p><b>Suggested next steps</b><ol><li>Confirm the last known user and location for devices marked offline.</li><li>Verify the status with the responsible person or IT provider.</li><li>Record evidence before changing any asset status.</li></ol>`;if(/incident|priorit|attention|ticket/.test(s))return `<b>Incident priorities</b><p>${open.length} incidents are not marked resolved; ${high.length} are high priority.</p><b>Suggested next steps</b><ol><li>Review high-priority incidents against actual business impact.</li><li>Confirm an accountable assignee and next update time.</li><li>Record troubleshooting evidence and communicate with requesters.</li></ol>`;if(/security|risk|control|compliance/.test(s))return `<b>Security follow-up</b><p>${unverified.length} of ${state.controls.length} sample checklist controls are not marked verified.</p><b>Suggested next steps</b><ol><li>Assign an owner to each outstanding control.</li><li>Collect current evidence from the real system.</li><li>Do not treat this sample checklist as a compliance certification.</li></ol>`;return `<b>Workspace briefing</b><p>The demo contains ${state.assets.length} assets, ${open.length} open incidents and ${unverified.length} security checklist items awaiting verification.</p><b>Recommended focus</b><ol><li>Review high-priority incidents and confirm business impact.</li><li>Check assets marked offline or needing review.</li><li>Assign owners and evidence deadlines for security follow-ups.</li></ol><p class="small-note">These suggestions are generated from local demo records, not a connected AI service or live infrastructure.</p>`}
$('#askAI').onclick=()=>{const q=$('#aiPrompt').value.trim();if(!q){notify('Enter a question first.');return}$('#aiAnswer').innerHTML=assistantAnswer(q)};$('#aiPrompt').addEventListener('keydown',e=>{if(e.key==='Enter')$('#askAI').click()});$$('[data-prompt]').forEach(b=>b.onclick=()=>{$('#aiPrompt').value=b.dataset.prompt;$('#askAI').click()});
function downloadFile(name,content,type){const blob=new Blob([content],{type}),url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download=name;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000)}
function toCsv(rows,cols){return [cols.join(','),...rows.map(row=>cols.map(k=>'"'+String(row[k]??'').replaceAll('"','""')+'"').join(','))].join('\r\n')}
function exportAssets(){downloadFile('nexora-assets-demo.csv','\ufeff'+toCsv(state.assets,['name','id','type','owner','dept','status','seen']),'text/csv;charset=utf-8');notify('Demo asset CSV exported.')}
function exportIncidents(){downloadFile('nexora-incidents-demo.csv','\ufeff'+toCsv(state.incidents,['id','title','requester','priority','status','assignee','updated']),'text/csv;charset=utf-8');notify('Demo incident CSV exported.')}
function exportBackup(){const payload={product:'NEXORA AI',formatVersion:1,exportedAt:new Date().toISOString(),data:state};downloadFile('nexora-demo-backup.json',JSON.stringify(payload,null,2),'application/json');notify('Demo backup downloaded.')}
function validBackup(x){const d=x?.data;return x?.product==='NEXORA AI'&&x?.formatVersion===1&&d&&Array.isArray(d.assets)&&Array.isArray(d.incidents)&&Array.isArray(d.controls)&&d.assets.every(a=>a&&typeof a.id==='string'&&typeof a.name==='string')&&d.incidents.every(i=>i&&typeof i.id==='string'&&typeof i.title==='string')&&d.controls.every(c=>c&&typeof c.name==='string'&&typeof c.done==='boolean')}
$('#backupData').onclick=exportBackup;$('#importDataBtn').onclick=()=>$('#importDataFile').click();$('#importDataFile').onchange=async e=>{const file=e.target.files?.[0];if(!file)return;try{if(file.size>2_000_000)throw new Error('Backup is too large (maximum 2 MB).');const parsed=JSON.parse(await file.text());if(!validBackup(parsed))throw new Error('This file is not a valid NEXORA AI demo backup.');if(!confirm('Import this backup and replace the current local demo records?'))return;state=parsed.data;save();render();notify('Backup imported successfully.')}catch(err){notify(err.message||'Could not import this backup.')}finally{e.target.value=''}}
$('#exportCsv').onclick=exportAssets;$('#reportExport').onclick=exportAssets;$('#incidentExport').onclick=exportIncidents;$('#resetData').onclick=async ()=>{
 if(confirm('Reset all demo records and checklist changes?')){
  try{
   if(backendEnabled){const response=await fetch('/api/reset',{method:'POST'});if(!response.ok)throw new Error(await response.text());const bootstrap=await fetch('/api/bootstrap');state=await bootstrap.json()}
   else state=fresh();
   save();render();notify('Demo data restored.');
  }catch(error){notify('Could not reset demo data.');console.error(error)}
 }
};
$('#helpBtn').onclick=()=>alert('NEXORA AI concept prototype\n\nThis is a local front-end demo with sample data. It has no production backend, connected AI provider, live monitoring or external integrations. Browser local storage is not encrypted. Do not enter confidential, personal or production infrastructure data.');
$('#globalSearch').addEventListener('keydown',e=>{if(e.key==='Enter'){const q=e.target.value.trim();if(!q)return;go('assets');$('#assetSearch').value=q;renderAssets();if($('#assetRows').textContent.includes('No matching assets')){go('incidents');$('#incidentSearch').value=q;renderIncidents()}}});
async function connectBackend(){
 try{
  const response=await fetch('/api/bootstrap');
  if(response.status===401){location.href='/login';return}
  if(!response.ok)throw new Error('Backend is unavailable');
  const data=await response.json();
  state={assets:data.assets,incidents:data.incidents,controls:data.controls};
  backendEnabled=true;
  render();
 }catch(error){console.warn('Using local prototype state:',error);render()}
}
render();
connectBackend();
