const API = "http://127.0.0.1:8002";
const $ = id => document.getElementById(id);
let editingId = null;
let requestSeq = 0;
function notice(text, error=false) {
  $("message").hidden = false; $("message").textContent = text;
  $("message").classList.toggle("error", error);
}
async function api(path, options={}) {
  const response = await fetch(API + path, options);
  let body;
  try { body = await response.json(); } catch { body = {}; }
  if (!response.ok) {
    const detail = Array.isArray(body.detail)
      ? body.detail.map(x => x.loc.slice(1).join(".") + ": " + x.msg).join("; ")
      : body.detail || ("HTTP " + response.status);
    throw new Error(detail);
  }
  return body;
}
const jsonOptions = (method, data) => ({method, headers:{"Content-Type":"application/json"}, body:JSON.stringify(data)});
function localToday() {
  const d = new Date(); return [d.getFullYear(), String(d.getMonth()+1).padStart(2,"0"),String(d.getDate()).padStart(2,"0")].join("-");
}
function resetForm() {
  editingId = null; $("form").reset(); $("date").value = localToday(); $("date").max = localToday();
  $("formTitle").textContent = "New application"; $("save").textContent = "Add application"; $("existingResume").textContent = "";
}
function button(text, cls, handler) {
  const b = document.createElement("button"); b.type="button"; b.className=cls; b.textContent=text; b.addEventListener("click",handler); return b;
}
function resumeLink(j) {
  const a = document.createElement("a"); a.href=API+"/applications/"+j.id+"/resume"; a.target="_blank"; a.rel="noopener noreferrer"; a.className="resume-link"; a.textContent="View PDF"; a.title=j.resume_name; return a;
}
function render(jobs) {
  const tbody=$("rows"); tbody.replaceChildren(); $("empty").hidden=jobs.length !== 0; $("resultCount").textContent=jobs.length+" matching applications";
  for (const job of jobs) {
    const row=tbody.insertRow(), main=row.insertCell();
    const company=document.createElement("div"); company.className="company"; company.textContent=job.company;
    const role=document.createElement("div"); role.className="role"; role.textContent=job.role; main.append(company,role);
    row.insertCell().textContent=job.date_applied;
    const chip=document.createElement("span"); chip.className="chip "+job.status.toLowerCase(); chip.textContent=job.status; row.insertCell().append(chip);
    const res=row.insertCell(); if(job.resume_name)res.append(resumeLink(job));else res.textContent="—";
    const actions=row.insertCell(); const controls=document.createElement("div"); controls.className="row-actions";
    controls.append(button("View","secondary",()=>showDetails(job.id)),button("Edit","secondary",()=>editJob(job.id)),button("Delete","danger",()=>deleteJob(job.id))); actions.append(controls);
  }
}
async function refresh() {
  const seq=++requestSeq;
  try {
    const params=new URLSearchParams();
    if($("search").value.trim())params.set("company",$("search").value.trim());
    if($("filter").value)params.set("status",$("filter").value);
    const [jobs,stats]=await Promise.all([api("/applications?"+params.toString()),api("/dashboard")]);
    if(seq!==requestSeq)return;
    render(jobs); Object.keys(stats).forEach(k=>$(k).textContent=stats[k]);
    $("connection").textContent="Database connected"; $("connection").className="connection good";
    return true;
  } catch(e) {
    if(seq!==requestSeq)return;
    $("connection").textContent="Backend unavailable";$("connection").className="connection bad";
    notice(e.message+" — check FastAPI on port 8002 and PostgreSQL.",true); return false;
  }
}
async function showDetails(id) {
  try {
    const j=await api("/applications/"+id), dl=$("detailList"); dl.replaceChildren();
    for(const [key,v] of Object.entries({ID:j.id,Company:j.company,Role:j.role,"Date applied":j.date_applied,Status:j.status,"Job link":j.job_link,Notes:j.notes,Resume:j.resume_name})){
      const dt=document.createElement("dt"), dd=document.createElement("dd");dt.textContent=key;dd.textContent=v||"—";dl.append(dt,dd);
    }
    if(j.resume_name){const dt=document.createElement("dt"),dd=document.createElement("dd");dt.textContent="Open resume";dd.append(resumeLink(j));dl.append(dt,dd);}
    $("details").hidden=false;$("details").scrollIntoView({behavior:"smooth"});
  }catch(e){notice(e.message,true);}
}
async function editJob(id) {
  try{
    const j=await api("/applications/"+id); editingId=j.id;$("company").value=j.company;$("role").value=j.role;$("date").value=j.date_applied;$("status").value=j.status;
    $("link").value=j.job_link||"";$("notes").value=j.notes||"";$("resume").value="";$("existingResume").textContent=j.resume_name?"Current: "+j.resume_name:"";
    $("formTitle").textContent="Edit application";$("save").textContent="Save changes";$("editor").scrollIntoView({behavior:"smooth"});$("company").focus();
  }catch(e){notice(e.message,true);}
}
async function deleteJob(id){
  if(!confirm("Delete this application and its attached resume?"))return;
  try{await api("/applications/"+id,{method:"DELETE"});if(editingId===id)resetForm();$("details").hidden=true;notice("Application deleted.");await refresh();}catch(e){notice(e.message,true);}
}
$("form").addEventListener("submit",async e=>{
  e.preventDefault();
  const file=$("resume").files[0];
  if(file && (!file.name.toLowerCase().endsWith(".pdf") || file.size>5*1024*1024)){notice("Choose a PDF no larger than 5 MB.",true);return;}
  const data={company:$("company").value.trim(),role:$("role").value.trim(),date_applied:$("date").value,status:$("status").value,job_link:$("link").value.trim()||null,notes:$("notes").value.trim()||null};
  $("save").disabled=true;
  let saved;
  try{
    saved=await api(editingId===null?"/applications":"/applications/"+editingId,jsonOptions(editingId===null?"POST":"PUT",data));
    if(file){const fd=new FormData();fd.append("file",file,""+file.name);await api("/applications/"+saved.id+"/resume",{method:"POST",body:fd});}
    resetForm();notice("Application saved successfully.");await refresh();
  }catch(e){
    if(saved){editingId=saved.id;$("formTitle").textContent="Edit application";$("save").textContent="Save changes";notice("Application saved, but resume upload failed: "+e.message+". Choose a valid file and retry.",true);await refresh();}
    else notice(e.message,true);
  }finally{$("save").disabled=false;}
});
$("newButton").onclick=()=>{resetForm();$("editor").scrollIntoView({behavior:"smooth"});$("company").focus();};
$("cancel").onclick=resetForm;$("refresh").onclick=refresh;$("closeDetails").onclick=()=>$("details").hidden=true;
$("filter").onchange=refresh;let searchTimer;$("search").oninput=()=>{clearTimeout(searchTimer);searchTimer=setTimeout(refresh,250);};
resetForm();refresh();
