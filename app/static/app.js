const $ = (id) => document.getElementById(id);
let currentSegments = [];
let currentRawPath = "";
let pollTimer = null;

function fmtTime(sec) {
  if (sec === null || sec === undefined || Number.isNaN(Number(sec))) return "";
  const s = Math.max(0, Number(sec));
  const h = String(Math.floor(s / 3600)).padStart(2, "0");
  const m = String(Math.floor((s % 3600) / 60)).padStart(2, "0");
  const ss = (s % 60).toFixed(1).padStart(4, "0");
  return `${h}:${m}:${ss}`;
}

async function api(url, opts = {}) {
  const res = await fetch(url, opts);
  const text = await res.text();
  let data;
  try { data = JSON.parse(text); } catch { data = { raw: text }; }
  if (!res.ok) throw new Error(data.detail || data.error || text || `HTTP ${res.status}`);
  return data;
}

function pickDefaultModel(models) {
  const preferred = ["qwen2.5:7b-instruct", "qwen2.5:3b-instruct-q4_K_M", "qwen3:8b"];
  return preferred.find((m) => models.includes(m)) || models.find((m) => /instruct/i.test(m)) || models[0] || "";
}

function populateModelSelect(models) {
  const sel = $("ollamaModel");
  const current = sel.value;
  sel.innerHTML = "";
  const placeholder = document.createElement("option");
  placeholder.value = "";
  placeholder.textContent = models.length ? "— Chọn model —" : "— Chưa thấy model Ollama —";
  sel.appendChild(placeholder);
  models.forEach((name) => {
    const opt = document.createElement("option");
    opt.value = name;
    opt.textContent = name;
    sel.appendChild(opt);
  });
  sel.disabled = models.length === 0;
  sel.value = current && models.includes(current) ? current : pickDefaultModel(models);
}

async function loadHealth() {
  const h = await api("/api/health");
  const models = h.ollama_models || [];
  populateModelSelect(models);
  const parts = [
    `Hệ điều hành: ${h.platform}`,
    `ffmpeg: ${h.ffmpeg ? "OK" : "CHƯA CÓ"}`,
    `Ollama: ${h.ollama ? "OK" : "CHƯA CHẠY/CHƯA CÀI"}`,
    `Model Ollama: ${models.join(", ") || "(không thấy)"}`,
    h.ollama ? "Chế độ: AI điền nháp khả dụng (bản nháp phải rà soát)" : "Chế độ: KHÔNG AI (vẫn dùng được nhập tay + xuất Word)"
  ];
  $("health").textContent = parts.join("\n");
  $("health").className = "status " + (h.ffmpeg ? "ok" : "warn");
  const btn = $("btnSummarize");
  btn.disabled = !h.ollama || models.length === 0;
  $("aiMode").textContent = h.ollama
    ? (models.length ? "Chọn model trong danh sách rồi bấm “AI điền nháp biểu mẫu”. AI chỉ điền nháp, bạn phải rà soát trước khi xuất Word." : "Ollama chưa có model nào — hãy chạy lệnh: ollama pull qwen2.5:7b-instruct")
    : "Không có Ollama: nút AI điền nháp bị tắt, hãy điền form thủ công.";
}

function renderSegments() {
  const box = $("segments");
  box.innerHTML = "";
  currentSegments.forEach((seg, i) => {
    const row = document.createElement("div");
    row.className = "seg";
    row.innerHTML = `
      <div class="time">${fmtTime(seg.start)}<br/>${fmtTime(seg.end)}</div>
      <div><input data-i="${i}" data-k="speaker" placeholder="Người nói (nếu chắc)" value="${escapeHtml(seg.speaker || "")}"></div>
      <div><textarea data-i="${i}" data-k="text" rows="2">${escapeHtml(seg.text || "")}</textarea></div>
    `;
    box.appendChild(row);
  });
  box.querySelectorAll("input,textarea").forEach((el) => {
    el.addEventListener("input", (e) => {
      const i = Number(e.target.dataset.i);
      const k = e.target.dataset.k;
      currentSegments[i][k] = e.target.value;
    });
  });
}

function escapeHtml(s) {
  return String(s).replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;").replaceAll('"',"&quot;");
}

async function startTranscribe() {
  const f = $("audioFile").files[0];
  if (!f) { alert("Chọn file ghi âm trước."); return; }
  const fd = new FormData();
  fd.append("file", f);
  fd.append("model", $("sttModel").value || "large-v3");
  $("jobStatus").textContent = "Đang gửi file...";
  const data = await api("/api/transcribe", { method: "POST", body: fd });
  $("jobStatus").textContent = `Đang chạy job ${data.job_id}`;
  if (pollTimer) clearInterval(pollTimer);
  pollTimer = setInterval(() => pollJob(data.job_id), 3000);
  pollJob(data.job_id);
}

async function pollJob(jobId) {
  try {
    const s = await api(`/api/jobs/${jobId}`);
    $("jobStatus").textContent = `Trạng thái: ${s.status}${s.error ? " - " + s.error : ""}`;
    $("jobLog").value = s.log_tail || "";
    if (s.raw_json) {
      $("rawPath").value = s.raw_json.replaceAll("\\\\", "/");
    }
    if (s.status !== "running") {
      clearInterval(pollTimer); pollTimer = null;
      if (s.status === "done" && s.raw_json) {
        $("rawPath").value = s.raw_json.replaceAll("\\\\", "/");
        await loadTranscript();
      }
    }
  } catch (e) {
    $("jobStatus").textContent = "Lỗi kiểm tra job: " + e.message;
  }
}

async function loadTranscript() {
  const p = $("rawPath").value.trim();
  if (!p) { alert("Nhập đường dẫn transcript."); return; }
  // backend expects path relative/under transcripts; allow full path by taking basename-ish when possible
  let q = p;
  q = q.replaceAll("\\\\", "/");
  if (q.includes("transcripts/")) q = q.split("transcripts/").pop();
  currentRawPath = q;
  const data = await api(`/api/transcript?path=${encodeURIComponent(q)}`);
  currentSegments = data.segments || [];
  renderSegments();
  $("jobStatus").textContent = `Đã tải ${currentSegments.length} đoạn từ ${q}`;
}

async function saveReviewed() {
  if (!currentRawPath) { alert("Chưa có transcript gốc."); return; }
  const data = await api("/api/transcript/reviewed", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({ source_raw: currentRawPath, segments: currentSegments })
  });
  $("jobStatus").textContent = "Đã lưu bản rà soát: " + data.saved;
}

function transcriptTextForAi() {
  return currentSegments.map(s => {
    const sp = s.speaker ? s.speaker : "Không xác định";
    return `[${fmtTime(s.start)}-${fmtTime(s.end)}] ${sp}: ${s.text || ""}`;
  }).join("\n");
}

function appendReviewNote(note) {
  const box = $("needs_review");
  const cur = box.value.trim();
  if (!cur.includes(note)) box.value = cur ? `${cur}\n${note}` : note;
}

async function summarize() {
  const model = $("ollamaModel").value.trim();
  if (!model) { alert("Chọn một model Ollama trong danh sách trước."); return; }
  const text = transcriptTextForAi();
  if (!text.trim()) { alert("Chưa có transcript để điền. Hãy tải transcript ở mục 2 trước, hoặc tự điền form bên dưới."); return; }
  const btn = $("btnSummarize");
  btn.disabled = true;
  $("aiMode").textContent = `Đang gọi Ollama local (${model})... Có thể mất 10–60 giây.`;
  try {
    const data = await api("/api/summarize", {
      method: "POST", headers: {"Content-Type":"application/json"},
      body: JSON.stringify({ model, transcript_text: text })
    });
    const d = data.draft || {};
    if (d.parse_error) {
      $("aiMode").textContent = `${d.parse_error} Có thể thử lại hoặc chọn model khác.`;
      const raw = (d.raw_text || "").trim();
      if (raw) $("discussion").value = raw.slice(0, 20000);
      appendReviewNote("AI không trả về JSON hợp lệ — nội dung thô đã được đưa vào Diễn biến thảo luận; cần tự rà soát/điền tay.");
      return;
    }
    $("meeting_title").value = d.meeting_title || $("meeting_title").value;
    $("meeting_date").value = d.meeting_date || $("meeting_date").value;
    $("location").value = d.location || $("location").value;
    $("start_time").value = d.start_time || $("start_time").value;
    $("end_time").value = d.end_time || $("end_time").value;
    if (Array.isArray(d.participants)) {
      $("participants").value = d.participants.map(p => [p.name||"", p.title||"", p.role||""].join(" | ")).join("\n");
    }
    if (Array.isArray(d.agenda)) $("agenda").value = d.agenda.join("\n");
    if (typeof d.discussion === "string") $("discussion").value = d.discussion;
    if (Array.isArray(d.conclusions)) $("conclusions").value = d.conclusions.map(x => [x.content||"", x.owner||"", x.deadline||""].join(" | ")).join("\n");
    if (Array.isArray(d.assignments)) $("assignments").value = d.assignments.map(x => [x.task||"", x.owner||"", x.deadline||""].join(" | ")).join("\n");
    if (Array.isArray(d.needs_review)) $("needs_review").value = d.needs_review.join("\n");
    appendReviewNote(`Bản nháp do AI (${model}) điền — bắt buộc rà soát, đối chiếu lại transcript; thông tin không có trong transcript phải sửa hoặc để [CẦN XÁC MINH].`);
    $("aiMode").textContent = `Đã điền nháp bằng model ${model}. Đây là bản nháp AI — hãy kiểm tra từng ô trước khi xuất Word.`;
  } finally {
    btn.disabled = $("ollamaModel").disabled || !$("ollamaModel").value;
  }
}

function parseLines(text) {
  return text.split(/\r?\n/).map(s => s.trim()).filter(Boolean);
}

function parsePipeLines(text, keys) {
  return parseLines(text).map(line => {
    const parts = line.split("|").map(s => s.trim());
    const obj = {};
    keys.forEach((k, i) => obj[k] = parts[i] || "");
    return obj;
  });
}

function parseNames(text) {
  return (text || "").split(";").map(s => s.trim()).filter(Boolean);
}

function buildDocumentPayload() {
  const participants = parsePipeLines($("participants").value, ["name","title","role","attendance_mode"]);
  const attendees = participants.filter(p => p.name).map(p => ({ name: p.name, title: p.title || "", role_note: p.role || "", attendance_mode: p.attendance_mode || "" }));
  const chair = attendees.find(a => /chủ trì|chu tri/i.test(a.role_note)) || attendees[0] || null;
  const secretary = attendees.find(a => /thư ký|thu ky/i.test(a.role_note)) || attendees[1] || null;
  const conclusions = parsePipeLines($("conclusions").value, ["content","owner","deadline"]).filter(x => x.content).map(x => ({
    content: x.content + (x.owner ? ` (Phụ trách: ${x.owner}` + (x.deadline ? `, hạn: ${x.deadline}` : "") + ")" : (x.deadline ? ` (Hạn: ${x.deadline})` : "")),
    timestamp: ""
  }));
  const tasks = parsePipeLines($("assignments").value, ["task","owner","deadline"]).filter(x => x.task).map(x => ({
    task: x.task, assignee: x.owner || null, deadline: x.deadline || null, basis: "", timestamp: ""
  }));
  const absent_members = parsePipeLines($("absent_members").value, ["name","title","reason","authorized_to","authorization_note"]).filter(x => x.name).map(x => ({
    name: x.name, title: x.title || "", reason: x.reason || "", authorized_to: x.authorized_to || "", authorization_note: x.authorization_note || ""
  }));
  const votes = parsePipeLines($("votes").value, ["title","for","against","abstain","approval_ratio","evidence","passed"]).filter(x => x.title).map(x => {
    const passedRaw = (x.passed || "").toLowerCase();
    const passed = passedRaw.includes("thông qua") && !passedRaw.includes("không") ? true : (passedRaw.includes("không") ? false : null);
    return {
      title: x.title,
      members_for: parseNames(x.for),
      members_against: parseNames(x.against),
      members_abstain: parseNames(x.abstain),
      passed,
      approval_ratio: x.approval_ratio || "",
      evidence: parseNames(x.evidence),
      note: ""
    };
  });
  const agenda = parseLines($("agenda").value);
  const needs = parseLines($("needs_review").value);
  const title = $("meeting_title").value.trim();
  const sections = [];
  if (agenda.length) sections.push({ heading: "Chương trình / Nội dung", paragraphs: agenda });
  sections.push({ heading: title ? `Diễn biến thảo luận (${title})` : "Diễn biến thảo luận", paragraphs: parseLines($("discussion").value).length ? parseLines($("discussion").value) : ["[CẦN XÁC MINH: nội dung thảo luận]"] });
  const totalMembersRaw = $("total_members").value.trim();
  const totalMembers = totalMembersRaw && !Number.isNaN(Number(totalMembersRaw)) ? Number(totalMembersRaw) : null;

  return {
    company_name: $("company_name").value.trim(),
    unit_name: "HỘI ĐỒNG QUẢN TRỊ",
    doc_number: $("doc_number").value.trim(),
    location: $("location").value.trim(),
    meeting_date: $("meeting_date").value.trim(),
    start_time: $("start_time").value.trim(),
    end_time: $("end_time").value.trim(),
    chair: chair ? { name: chair.name, title: chair.title || "", role_note: chair.role_note || "", attendance_mode: chair.attendance_mode || "" } : null,
    secretary: secretary ? { name: secretary.name, title: secretary.title || "", role_note: secretary.role_note || "", attendance_mode: secretary.attendance_mode || "" } : null,
    attendees: attendees.map(a => ({ name: a.name, title: a.title || "", role_note: a.role_note || "", attendance_mode: a.attendance_mode || "" })),
    sections,
    conclusions,
    tasks,
    needs_verification: needs,
    total_members: totalMembers,
    meeting_call: $("meeting_call").value.trim(),
    attendance_mode: $("attendance_mode").value.trim(),
    absent_members,
    votes,
    retention_location: $("retention_location").value.trim(),
    bilingual_note: $("bilingual_note").value.trim(),
    signature_refusal_note: $("signature_refusal_note").value.trim(),
    status: "draft"
  };
}

async function exportDocx() {
  const filename = $("export_name").value.trim() || "bien_ban_hop";
  const payload = { filename, document: buildDocumentPayload() };
  $("exportStatus").textContent = "Đang xuất...";
  const data = await api("/api/export-docx", { method: "POST", headers: {"Content-Type":"application/json"}, body: JSON.stringify(payload) });
  const warns = (data.warnings || []);
  $("exportStatus").textContent = `Đã lưu: ${data.saved}\n` + (warns.length ? ("Cảnh báo cần rà soát:\n- " + warns.join("\n- ")) : "Không có cảnh báo tự động.");
}

$("btnHealth").onclick = () => loadHealth().catch(e => $("health").textContent = e.message);
$("btnRefreshModels").onclick = () => loadHealth().catch(e => $("aiMode").textContent = "Lỗi tải model: " + e.message);
$("btnTranscribe").onclick = () => startTranscribe().catch(e => $("jobStatus").textContent = e.message);
$("btnLoad").onclick = () => loadTranscript().catch(e => $("jobStatus").textContent = e.message);
$("btnSaveReviewed").onclick = () => saveReviewed().catch(e => $("jobStatus").textContent = e.message);
$("btnSummarize").onclick = () => summarize().catch(e => { $("btnSummarize").disabled = false; $("aiMode").textContent = "Lỗi: " + e.message; });
$("btnExport").onclick = () => exportDocx().catch(e => $("exportStatus").textContent = "Lỗi: " + e.message);
loadHealth().catch(e => $("health").textContent = e.message);
