import re
with open('index.html', 'r', encoding='utf-8') as f:
    text = f.read()

new_js = """
// ══════════════════════════════════════════════════════
//  ADMIN PANEL
// ══════════════════════════════════════════════════════
function doAdminLogin(){
  const u = document.getElementById('adm-user').value;
  const p = document.getElementById('adm-pass').value;
  if(u==='admin' && p===ADMIN_PASS){
    adminLoggedIn = true;
    document.getElementById('admin-login-screen').style.display='none';
    document.getElementById('admin-panel-screen').style.display='block';
    document.getElementById('adm-login-err').style.display='none';
    document.getElementById('adm-pass').value='';
    switchAdminTab('appearance', document.getElementById('atab-appearance'));
    renderAdminPanel();
  } else {
    document.getElementById('adm-login-err').style.display='block';
  }
}
function doAdminLogout(){
  adminLoggedIn = false;
  document.getElementById('admin-panel-screen').style.display='none';
  document.getElementById('admin-login-screen').style.display='flex';
}

function switchAdminTab(tab, el) {
  document.querySelectorAll('.admin-full').forEach(s=>s.style.display='none');
  document.querySelectorAll('#sec-admin .tab-btn').forEach(b=>b.classList.remove('active'));
  document.getElementById('asec-'+tab).style.display='block';
  if(el) el.classList.add('active');
  if(tab==='appearance') loadAppearanceForm();
  if(tab==='rooms') renderAdminRooms();
  if(tab==='depts') renderAdminDepts();
  if(tab==='activity') renderActivity();
  if(tab==='bookings') renderAdminBookings();
  if(tab==='settings') renderSettings();
}

function renderAdminPanel() {
  const active = bookings.filter(b=>!b.is_hidden);
  document.getElementById('admin-stat-row').innerHTML = `
    <div class="admin-stat-card"><div class="stat-icon pink">📋</div><div class="stat-info"><div class="stat-val">${active.length}</div><div class="stat-label">การจองใช้งาน</div></div></div>
    <div class="admin-stat-card"><div class="stat-icon blue">🏫</div><div class="stat-info"><div class="stat-val">${ROOMS.length}</div><div class="stat-label">ห้องทั้งหมด</div></div></div>
    <div class="admin-stat-card"><div class="stat-icon purple">👥</div><div class="stat-info"><div class="stat-val">${activityLog.length}</div><div class="stat-label">กิจกรรมล่าสุด</div></div></div>
  `;
}

// APPEARANCE (handled in existing JS)

// ROOMS
function renderAdminRooms() {
  document.getElementById('rooms-count-badge').textContent = ROOMS.length + ' ห้อง';
  document.getElementById('admin-rooms-list').innerHTML = ROOMS.map((r,i)=>`
    <div class="tag-item">
      ${ROOM_IMAGES[r] ? `<img src="${ROOM_IMAGES[r]}" style="width:24px;height:24px;border-radius:4px;object-fit:cover;">` : '<span style="font-size:16px;">🏫</span>'}
      <span>${r}</span>
      <button class="btn-edit" onclick="openEditRoom('${r.replace(/'/g,"\\\\'")}', ${i})" style="margin-left:auto;background:none;border:none;cursor:pointer;" title="แก้ไข">✏️</button>
      <button class="btn-del" onclick="deleteRoom(${i})" style="background:none;border:none;cursor:pointer;margin-left:4px;" title="ลบ">✕</button>
    </div>
  `).join('');
}
function addRoom() {
  const n = document.getElementById('new-room-inp').value.trim();
  if(!n) return;
  if(ROOMS.includes(n)) { showToast('❌ มีชื่อห้องนี้อยู่แล้ว', 'error'); return; }
  ROOMS.push(n);
  if(newRoomImgData) ROOM_IMAGES[n] = newRoomImgData;
  saveRooms(); saveRoomImages();
  document.getElementById('new-room-inp').value = '';
  document.getElementById('new-room-img-file').value = '';
  document.getElementById('new-room-img-preview-wrap').innerHTML = '<div class="uz-icon">📷</div><p style="font-size:12px;">คลิกเพื่อเลือกรูปห้อง</p>';
  newRoomImgData='';
  renderAdminRooms(); showToast('🏫 เพิ่มห้องใหม่แล้ว'); renderCal();
}
function previewNewRoomImg(inp) {
  const f=inp.files[0]; if(!f) return;
  const r=new FileReader(); r.onload=e=>{
    newRoomImgData = e.target.result;
    document.getElementById('new-room-img-preview-wrap').innerHTML = `<img src="${newRoomImgData}" style="width:100%;height:80px;object-fit:cover;border-radius:8px;">`;
  }; r.readAsDataURL(f);
}
function deleteRoom(i) {
  const r = ROOMS[i];
  if(confirm(`ลบห้อง "${r}" แน่ใจหรือไม่?`)) {
    ROOMS.splice(i,1); delete ROOM_IMAGES[r];
    saveRooms(); saveRoomImages(); renderAdminRooms(); renderCal();
  }
}
function openEditRoom(name, idx) {
  document.getElementById('edit-room-idx').value = idx;
  document.getElementById('edit-room-name').value = name;
  document.getElementById('edit-room-img-current').innerHTML = ROOM_IMAGES[name] ? `<img src="${ROOM_IMAGES[name]}" style="width:100px;border-radius:8px;">` : '';
  document.getElementById('edit-room-img-preview').style.display='none';
  document.getElementById('edit-room-img-file').value='';
  document.getElementById('modal-edit-room').classList.add('open');
}
function previewEditRoomImg(inp) {
  const f=inp.files[0]; if(!f) return;
  const r=new FileReader(); r.onload=e=>{
    const p=document.getElementById('edit-room-img-preview');
    p.src = e.target.result; p.style.display='block';
  }; r.readAsDataURL(f);
}
function saveEditRoom() {
  const idx = document.getElementById('edit-room-idx').value;
  const oldName = ROOMS[idx];
  const newName = document.getElementById('edit-room-name').value.trim();
  if(!newName) return;
  
  ROOMS[idx] = newName;
  if(oldName !== newName) {
    if(ROOM_IMAGES[oldName]) { ROOM_IMAGES[newName] = ROOM_IMAGES[oldName]; delete ROOM_IMAGES[oldName]; }
    bookings.forEach(b => { if(b.room === oldName) b.room = newName; });
    saveBookings();
  }
  const pf = document.getElementById('edit-room-img-preview');
  if(pf.src && pf.style.display!=='none') { ROOM_IMAGES[newName] = pf.src; }
  
  saveRooms(); saveRoomImages();
  document.getElementById('modal-edit-room').classList.remove('open');
  renderAdminRooms(); showToast('💾 บันทึกแก้ไขห้องแล้ว'); renderCal(); renderList();
}

// DEPTS
function renderAdminDepts() {
  document.getElementById('depts-count-badge').textContent = DEPTS.length + ' แผนก';
  document.getElementById('admin-depts-list').innerHTML = DEPTS.map((d,i)=>`
    <div class="tag-item"><span>${d}</span><button class="btn-del" onclick="deleteDept(${i})" style="background:none;border:none;cursor:pointer;margin-left:auto;" title="ลบ">✕</button></div>
  `).join('');
}
function addDept() {
  const v = document.getElementById('new-dept-inp').value.trim();
  if(!v) return;
  if(!DEPTS.includes(v)) { DEPTS.push(v); saveDepts(); }
  document.getElementById('new-dept-inp').value = '';
  renderAdminDepts(); showToast('🏢 เพิ่มแผนกใหม่แล้ว');
}
function deleteDept(i) {
  if(confirm(`ลบแผนก "${DEPTS[i]}" แน่ใจหรือไม่?`)) {
    DEPTS.splice(i,1); saveDepts(); renderAdminDepts();
  }
}

// ACTIVITY
function renderActivity() {
  const q = document.getElementById('activity-search').value.toLowerCase();
  const t = document.getElementById('activity-filter-type').value;
  const d = document.getElementById('activity-filter-dept').value;
  
  // Update dept filter dropdown if empty
  const fd = document.getElementById('activity-filter-dept');
  if(fd.options.length<=1) {
    fd.innerHTML='<option value="">ทุกแผนก</option>' + DEPTS.map(x=>`<option value="${x}">${x}</option>`).join('');
    fd.value = d;
  }
  
  let list = activityLog;
  if(q) list=list.filter(x=>x.name.toLowerCase().includes(q) || x.detail.toLowerCase().includes(q));
  if(t) list=list.filter(x=>x.type===t);
  if(d) list=list.filter(x=>x.dept===d);
  
  document.getElementById('activity-count-badge').textContent = list.length + ' รายการ';
  document.getElementById('activity-summary').innerHTML = `
    <div style="font-size:13px;color:var(--gray-600);">ทั้งหมด: <strong>${activityLog.length}</strong> กิจกรรม</div>
    <div style="display:flex;gap:10px;"><div class="online-badge">🟢 จองห้อง ${activityLog.filter(a=>a.type==='book').length}</div><div class="online-badge" style="background:#FEE2E2;color:#991B1B;">🔴 ยกเลิก ${activityLog.filter(a=>a.type==='cancel').length}</div></div>
  `;
  
  if(!list.length) { document.getElementById('activity-tbody').innerHTML=''; document.getElementById('activity-nodata').style.display='block'; return;}
  document.getElementById('activity-nodata').style.display='none';
  document.getElementById('activity-tbody').innerHTML = list.map((a,i)=>{
    const dt = new Date(a.time);
    let ic = '📋', c = 'pink';
    if(a.type==='cancel') {ic='🗑️'; c='red';}
    return `<tr><td>${i+1}</td><td><div class="activity-time">${dt.toLocaleString('th-TH')}</div></td><td><span class="badge ${c}"> ${ic} ${a.type==='book'?'จองห้อง':'ยกเลิกจอง'}</span></td><td><strong>${a.name}</strong></td><td>${a.dept}</td><td><div class="pin-reveal-wrap"><span class="pin-dots">••••</span><span class="actual-pin" style="display:none;font-family:monospace;font-weight:700;letter-spacing:1px;color:var(--pink);">${a.pin}</span><button class="pin-eye-btn" onclick="togglePin(this)">👁️</button></div></td><td style="font-size:12px;color:var(--gray-600);">${a.detail}</td></tr>`;
  }).join('');
}
function togglePin(btn) {
  const wp = btn.parentElement;
  const dots = wp.querySelector('.pin-dots');
  const act = wp.querySelector('.actual-pin');
  if(act.style.display==='none') { act.style.display=''; dots.style.display='none'; btn.textContent='🙈'; }
  else { act.style.display='none'; dots.style.display=''; btn.textContent='��️'; }
}
function clearActivity() {
  if(confirm('🗑️ คุณต้องการอัพเดทประวัติกิจกรรมทั้งหมดทิ้งใช่หรือไม่?')) { activityLog=[]; localStorage.setItem('rb_activity','[]'); renderActivity(); }
}
function exportActivityCSV() {
  let csv="วันที่-เวลา,ประเภท,ชื่อผู้ทำรายการ,แผนก,รหัสพนักงาน/PIN,รายละเอียด\\n";
  activityLog.forEach(a=>csv+=`${new Date(a.time).toLocaleString('th-TH')},${a.type==='book'?'จองห้อง':'ยกเลิกจอง'},"${a.name}","${a.dept}","${a.pin}","${a.detail}"\\n`);
  const blob = new Blob(["\\uFEFF"+csv], {type: 'text/csv;charset=utf-8;'});
  const url = URL.createObjectURL(blob); const a = document.createElement("a"); a.href=url; a.download="ActivityLog.csv"; a.click();
}

// ADMIN BOOKINGS
function renderAdminBookings() {
  const q = document.getElementById('adm-search').value.toLowerCase();
  const s = document.getElementById('adm-filter-status').value;
  const filterRoom = document.getElementById('adm-filter-room');
  const r = filterRoom.value;
  if(filterRoom.options.length<=1) {
    filterRoom.innerHTML = '<option value="">ทุกห้อง</option>'+ROOMS.map(x=>`<option value="${x}">${x}</option>`).join('');
    filterRoom.value = r;
  }
  
  let data=bookings.slice().sort((a,b)=>b.createdAt.localeCompare(a.createdAt));
  if(q) data=data.filter(b=>`${b.fname}${b.lname}${b.room}${b.dept}${b.purpose}`.toLowerCase().includes(q));
  if(s==='active') data=data.filter(b=>!b.is_hidden);
  if(s==='hidden') data=data.filter(b=>b.is_hidden);
  if(r) data=data.filter(b=>b.room===r);
  
  if(!data.length){document.getElementById('adm-tbody').innerHTML=''; document.getElementById('adm-nodata').style.display='block'; return;}
  document.getElementById('adm-nodata').style.display='none';
  document.getElementById('adm-tbody').innerHTML = data.map((b,i)=>`
    <tr style="${b.is_hidden?'opacity:0.6;background:#f9fafb':''}">
      <td>${i+1}</td>
      <td><span class="badge ${b.is_hidden?'gray':'green'}">${b.is_hidden?'ถูกยกเลิก':'จองสำเร็จ'}</span></td>
      <td>${b.date.split('-').reverse().join('/')}</td>
      <td><span class="badge" style="background:#EFF6FF;color:#2563EB;">${b.start}–${b.end}</span></td>
      <td>${b.fname} ${b.lname}</td>
      <td>${b.dept}</td>
      <td style="font-size:12px">${b.room}</td>
      <td>${b.purpose}</td>
      <td>${b.users||'-'}</td>
      <td>
        <div style="display:flex;gap:4px;">
           ${!b.is_hidden?`
             <button class="btn-edit" onclick="openEditModal('${b.id}')" title="แก้ไข" style="padding:4px 6px;background:var(--blue-pale);border:none;border-radius:4px;cursor:pointer;">✏️</button>
             <button class="btn-delete" onclick="adminDeleteBooking('${b.id}')" title="ยกเลิก" style="padding:4px 6px;background:#FEE2E2;border:none;border-radius:4px;cursor:pointer;">🗑️</button>
           `:`
             <button class="btn-edit" onclick="adminRestoreBooking('${b.id}')" title="กู้คืน" style="padding:4px 6px;background:#D1FAE5;border:none;border-radius:4px;cursor:pointer;">⏱️</button>
           `}
        </div>
      </td>
    </tr>
  `).join('');
}

function adminDeleteBooking(id) {
  if(confirm('ยกเลิกการจองนี้ใช่หรือไม่?')) {
    const idx = bookings.findIndex(x=>x.id===id);
    if(idx>-1) {
      bookings[idx].is_hidden = true;
      logActivity('cancel', bookings[idx], `[Admin] ยกเลิกการจอง`);
      saveBookings(); renderAdminBookings(); renderCal(); renderList(); renderDashboard();
      showToast('🗑️ ยกเลิกสำเร็จ','error');
    }
  }
}
function adminRestoreBooking(id) {
  if(confirm('กู้คืนการจองนี้ใช่หรือไม่?')) {
    const idx = bookings.findIndex(x=>x.id===id);
    if(idx>-1) {
      bookings[idx].is_hidden = false;
      logActivity('book', bookings[idx], `[Admin] กู้คืนการจอง`);
      saveBookings(); renderAdminBookings(); renderCal(); renderList(); renderDashboard();
      showToast('⏱️ กู้คืนสำเร็จ');
    }
  }
}

function calcEditEnd() {
  const s = document.getElementById('edit-start').value;
  if(s) {
    const[h,m]=s.split(':').map(Number);
    const total=h*60+m+180;
    document.getElementById('edit-end').value = `${String(Math.floor(total/60)).padStart(2,'0')}:${String(total%60).padStart(2,'0')}`;
  }
}
function openEditModal(id) {
  editingBookingId = id;
  const b = bookings.find(x=>x.id===id);
  if(!b) return;
  document.getElementById('edit-id').value = id;
  document.getElementById('edit-fname').value = b.fname;
  document.getElementById('edit-lname').value = b.lname;
  
  const dSel = document.getElementById('edit-dept'); dSel.innerHTML = DEPTS.map(d=>`<option value="${d}">${d}</option>`).join(''); dSel.value = b.dept;
  const rSel = document.getElementById('edit-room'); rSel.innerHTML = ROOMS.map(r=>`<option value="${r}">${r}</option>`).join(''); rSel.value = b.room;
  
  document.getElementById('edit-date').value = b.date;
  
  const sSel = document.getElementById('edit-start'); sSel.innerHTML = TIMES_START.map(t=>`<option value="${t}">${t}</option>`).join(''); sSel.value = b.start;
  document.getElementById('edit-end').value = b.end;
  
  document.getElementById('edit-users').value = b.users || '';
  document.getElementById('edit-purpose').value = b.purpose;
  
  document.getElementById('edit-error').style.display='none';
  document.getElementById('modal-edit-booking').classList.add('open');
}
function closeEditModal() { document.getElementById('modal-edit-booking').classList.remove('open'); }
function saveEditBooking() {
  const id=document.getElementById('edit-id').value;
  const fname=document.getElementById('edit-fname').value.trim();
  const lname=document.getElementById('edit-lname').value.trim();
  const dept=document.getElementById('edit-dept').value;
  const room=document.getElementById('edit-room').value;
  const date=document.getElementById('edit-date').value;
  const start=document.getElementById('edit-start').value;
  const end=document.getElementById('edit-end').value;
  const users=document.getElementById('edit-users').value;
  const purpose=document.getElementById('edit-purpose').value.trim();
  
  if(!fname||!lname||!date||!purpose) { document.getElementById('edit-error').textContent='⚠️ กรอกข้อมูลให้ครบ'; document.getElementById('edit-error').style.display='block'; return; }
  
  const idx = bookings.findIndex(x=>x.id===id);
  if(idx>-1) {
    bookings[idx] = {...bookings[idx], fname, lname, dept, room, date, start, end, users, purpose};
    saveBookings();
    renderAdminBookings(); renderCal(); renderList(); renderDashboard();
    closeEditModal(); showToast('💾 บันทึกแก้ไขสำเร็จ');
  }
}

// SETTINGS
function renderSettings() {
  document.getElementById('tog-backdate').className = 'setting-toggle ' + (adminSettings.backdate?'on':'');
  document.getElementById('tog-conflict').className = 'setting-toggle ' + (adminSettings.conflict?'on':'');
  document.getElementById('tog-limit').className    = 'setting-toggle ' + (adminSettings.limit?'on':'');
  document.getElementById('tog-autosync').className = 'setting-toggle ' + (adminSettings.autosync?'on':'');
}
function toggleSetting(k) {
  adminSettings[k] = !adminSettings[k];
  localStorage.setItem('rb_settings', JSON.stringify(adminSettings));
  renderSettings();
  showToast(`✅ อัพเดตการตั้งค่าแล้ว`);
}

function clearAllBookings() {
  if(confirm('🗑️ ลบข้อมูลการจองทั้งหมดแน่ใจหรือไม่? (ข้อมูลจะหายถาวร!)')) {
    if(confirm('ย้ำเตือน!! คุณกำลังจะลบข้อมูลทั้งหมดใช่ไหม?')) {
      bookings = []; saveBookings(); renderAdminBookings(); renderCal(); renderList(); renderDashboard();
      showToast('🗑️ ล้างข้อมูลเรียบร้อย', 'error');
    }
  }
}

function exportCSV() {
  let csv="Status,Date,Start,End,First Name,Last Name,Dept,Room,Purpose,Users\\n";
  bookings.forEach(b=>{ csv+=`${b.is_hidden?'Cancelled':'Active'},${b.date},${b.start},${b.end},"${b.fname}","${b.lname}","${b.dept}","${b.room}","${b.purpose}",${b.users||0}\\n`; });
  const blob = new Blob(["\\uFEFF"+csv],{type:"text/csv;charset=utf-8;"});
  const url = URL.createObjectURL(blob); const a = document.createElement('a'); a.href=url; a.download="Bookings.csv"; a.click();
}

function exportJSON() {
  const data = {bookings, ROOMS, ROOM_IMAGES, DEPTS, activityLog, siteConfig};
  const blob = new Blob([JSON.stringify(data)], {type:'application/json'});
  const url = URL.createObjectURL(blob); const a = document.createElement('a'); a.href=url; a.download="SystemBackup.json"; a.click();
}
function importJSON(inp) {
  const file = inp.files[0]; if(!file) return;
  const reader = new FileReader();
  reader.onload = e => {
    try {
      const d = JSON.parse(e.target.result);
      if(d.bookings) { bookings=d.bookings; saveBookings(); }
      if(d.ROOMS) { ROOMS=d.ROOMS; saveRooms(); }
      if(d.ROOM_IMAGES) { ROOM_IMAGES=d.ROOM_IMAGES; saveRoomImages(); }
      if(d.DEPTS) { DEPTS=d.DEPTS; saveDepts(); }
      if(d.activityLog) { activityLog=d.activityLog; localStorage.setItem('rb_activity', JSON.stringify(activityLog)); }
      if(d.siteConfig) { siteConfig=d.siteConfig; localStorage.setItem('rb_site_config', JSON.stringify(siteConfig)); applySiteConfig(); }
      
      inp.value=''; showToast('📦 คืนค่าข้อมูลเสร็จสมบูรณ์'); location.reload();
    } catch(err) { showToast('❌ ไฟล์ไม่ถูกต้อง','error'); }
  };
  reader.readAsText(file);
}

function changeAdminPass() {
  const np = document.getElementById('new-pass-inp').value;
  const cf = document.getElementById('confirm-pass-inp').value;
  if(np.length<4) { showToast('⚠️ รหัสต้องมี 4 ตัวขึ้นไป','error'); return; }
  if(np!==cf) { showToast('❌ รหัสไม่ตรงกัน','error'); return; }
  ADMIN_PASS = np; localStorage.setItem('rb_admin_pass', np);
  document.getElementById('new-pass-inp').value=''; document.getElementById('confirm-pass-inp').value='';
  showToast('🔑 เปลี่ยนรหัสผ่านสำเร็จ');
}
// ══════════════════════════════════════════════════════
"""
text = text.replace('function renderActivity() {} // Omitted full admin view to keep script size manageable, as user just asked to remove GAS', new_js)

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(text)
