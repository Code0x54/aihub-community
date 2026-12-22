"use strict";
const $ = (s) => document.querySelector(s),
  shell = $("#shell"),
  modal = $("#modal"),
  busy = $("#busy"),
  notice = $("#notice");
const token = location.hash.slice(1) || sessionStorage.getItem("access");
history.replaceState(null, "", "/");
if (token) sessionStorage.setItem("access", token);
const paths = {
  web:"M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0 M3 12h18 M12 3q-8 9 0 18q8-9 0-18",
  hub: "M5 7l7-4 7 4v10l-7 4-7-4z M5 7l7 5 7-5M12 12v9",
  home: "M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z",
  review: "M8 4H5v17h14V4h-3 M9 2h6v5H9z M8 14l3 3 5-6",
  records: "M4 3h16v18H4z M8 8h8M8 12h8M8 16h5",
  connect:
    "M10 13a5 5 0 0 0 7 0l3-3a5 5 0 0 0-7-7l-2 2 M14 11a5 5 0 0 0-7 0l-3 3a5 5 0 0 0 7 7l2-2",
  backup: "M3 5h18v5H3z M5 10v10h14V10M10 14h4",
  add: "M12 4v16M4 12h16",
  check: "M4 12l5 5L20 6",
  arrow: "M5 12h14m-6-6 6 6-6 6",
  refresh: "M20 5v6h-6M4 19v-6h6M20 11a8 8 0 0 0-15-3M4 13a8 8 0 0 0 15 3",
  projects: "M2 6h8l2 2h10v12H2z",
  close: "M5 5l14 14M19 5 5 19",
  lock: "M5 10h14v11H5z M8 10V7a4 4 0 0 1 8 0v3M12 14v3",
  clock: "M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0M12 7v5l4 2",
};
const ico = (k) =>
  k
    ? '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linejoin="round" stroke-linecap="round"><path d="' +
      paths[k] +
      '"/></svg>'
    : "";
const esc = (v) =>
  String(v ?? "")
    .replace(/[&<>"']/g, (c) => "&#" + c.charCodeAt(0) + ";")
    .replace(
      /[\u0000-\u0008\u000b-\u001f\u007f-\u009f\u202a-\u202e\u2066-\u2069]/g,
      "�",
    );
const b = (a, t, k = "", cls = "", id = "") =>
  '<button type="button" data-a="' +
  a +
  '" data-id="' +
  esc(id) +
  '" class="' +
  cls +
  '">' +
  ico(k) +
  esc(t) +
  "</button>";
const label = (t, c = "", k = "") =>
  '<span class="badge ' + c + '">' + ico(k) + esc(t) + "</span>";
const dt = (t) =>
  t
    ? esc(
        new Date(typeof t === "number" ? t * 1000 : t).toLocaleString(L.lang, {
          dateStyle: "medium",
          timeStyle: "short",
        }),
      )
    : "—";
const zone = Intl.DateTimeFormat().resolvedOptions().timeZone;
const brand =
  '<div class="brand"><span class="logo">' +
  ico("hub") +
  "</span> AI Hub</div>";
const art = () =>
  '<div class="art">' +
  brand +
  '<svg aria-hidden="true" viewBox="0 0 350 230"><g stroke="#837cd8" fill="none"><ellipse cx="175" cy="115" rx="161" ry="69" transform="rotate(-24 175 115)"/><ellipse cx="175" cy="115" rx="161" ry="69" transform="rotate(24 175 115)"/><circle cx="175" cy="115" r="90" stroke-dasharray="3 6"/></g><g fill="#b6acf9"><circle cx="285" cy="128" r="5"/><circle cx="94" cy="69" r="4"/><circle cx="203" cy="30" r="3"/></g><g fill="#f7f6ff"><rect x="19" y="123" width="64" height="54" rx="13"/><rect x="267" y="52" width="64" height="54" rx="13"/></g><path d="M37 141l9 8-9 8m13 0h14 M282 70h34m-34 9h25m-25 9h17" fill="none" stroke="#6652d9" stroke-width="4" stroke-linecap="round"/><rect x="131" y="71" width="88" height="88" rx="23" fill="#7262f6" stroke="#a198ff"/><path d="M154 115l14 14 28-30" stroke="#fff" stroke-width="8" stroke-linecap="round" stroke-linejoin="round" fill="none"/></svg><div><h2>' + T("k0") + '</h2><p>' + T("k1") + '</p></div></div>';
const pages = () => ({
  home: T("k2"),
  review: T("k3"),
  records: T("k4"),
  connect: T("k5"),
  web: T("u11"),
  projects: T("k6"),
  backup: T("k7"),
});
const msgs = () => ({
  CLIENT_MISSING:
    T("k8"),
  EDITED:
    T("k9"),
  PROJECT_NOT_FOUND: T("k10"),
  DATABASE_ERROR: T("k11"),
  NOT_FOUND: T("k12"),
  FORBIDDEN:
    T("k13"),
  INVALID_INPUT: T("k14"),
  ALREADY_EXISTS: T("k15"),
  ALREADY_REVIEWED: T("k16"),
  REVISION_CONFLICT:
    T("k17"),
  BUSY: T("k18"),
  BACKUP_INVALID:
    T("k19"),
  STORAGE_ERROR:
    T("k20"),
  RECOVERY_REQUIRED:
    T("k21"),
  SCHEMA_INVALID:
    T("k22"),
});
let resume = true,
  store = "data",
  page = "home",
  project = "",
  projects = [],
  view = {},
  status = {},
  links = null,
  backups = [],
  working = false,
  timer;
async function api(op, x = {}) {
  const res = await fetch("/api", {
    method: "POST",
    headers: {
      Authorization: "Bearer " + token,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ op, store, project, ...x }),
  });
  const v = await res.json();
  if (v.error) throw new Error(v.error);
  return v;
}
function tell(t) {
  notice.textContent = t;
  notice.hidden = false;
  clearTimeout(timer);
  timer = setTimeout(() => (notice.hidden = true), 4800);
}
function warn(e) {
  lastError=e; if(!modal.open)screen="error";
  let message =
    msgs()[e.message] || T("k23");
  if (modal.open) {
    modal.querySelector(".formerror").textContent = message;
    return;
  }
  if (!$("#main"))
    shell.innerHTML =
      '<div class="start"><section class="stack"><h1>AI Hub</h1><div id="main"></div></section></div>';
  $("#main").innerHTML =
    '<section role="alert" class="stack"><h2>' + T("k24") + '</h2><p>' +
    esc(message) +
    '</p><div class="actions">' +
    b("refresh", T("k25"), "refresh", "primary") +
    b("backup", T("k7"), "backup") +
    "</div></section>";
}
async function task(fn, msg = T("k26")) {
  if (working) return;
  working = true;
  busy.textContent = msg;
  busy.hidden = false;
  notice.hidden = true;
  let target = modal.open ? modal : shell;
  target.setAttribute("aria-busy", "true");
  if (modal.open) {
    modal.querySelector(".formerror").textContent = T("k26");
    modal.querySelectorAll("button").forEach((x) => (x.disabled = true));
  }
  try {
    await fn();
  } catch (e) {
    warn(e);
  } finally {
    target.removeAttribute("aria-busy");
    modal.querySelectorAll("button").forEach((x) => (x.disabled = false));
    working = false;
    busy.hidden = true;
  }
}
function setup(title, step, body) {
  screen = "setup";
  shell.innerHTML =
    '<div class="start"><section class="setup">' +
    art() +
    '<div class="stack"><span class="step">' +
    step +
    "</span><h1>" +
    title +
    "</h1>" +
    body +
    "</div></section></div>";
}
const empty = (title, desc, cta = "", k = "projects") =>
  '<div class="empty"><div class="symbol">' +
  ico(k) +
  "</div><h3>" +
  title +
  "</h3><p>" +
  desc +
  "</p>" +
  cta +
  "</div>";
const txt = (v) => '<div class="text">' + esc(v) + "</div>";
const pending = () =>
  view.proposals?.filter((q) => q.status === "proposed" && !q.line_closed) ||
  [];
const active = () => view.decisions?.filter((d) => d.status === "active") || [];
const record = (id) => view.records.find((r) => r.id === id);
const name = () => projects.find((p) => p.id === project)?.name || "";
const result = (r) =>
  ({ not_run: T("k27"), pass: T("k28"), fail: T("k29") })[r.reported] ||
  T("k30");
function recordBox(r) {
  return (
    '<div class="tile stack tight"><div class="actions">' +
    label(
      r.verification ? T("k31") : T("k32"),
      r.verification ? "green" : "amber",
    ) +
    label(result(r), "gray") +
    '<span class="small">' +
    esc(r.source) +
    " · " +
    esc(r.client) +
    " · " +
    dt(r.created_at) +
    "</span></div>" +
    (r.check_name ? "<strong>" + esc(r.check_name) + "</strong>" : "") +
    (r.body.length > 320
      ? txt(r.body.slice(0, 220) + "…") +
        "<details><summary>" + T("length",[...r.body].length) + "</summary>" + txt(r.body) +
        "</details>"
      : txt(r.body)) +
    (r.verification
      ? '<p class="small">' +
        esc(r.verification.reviewer) +
        " · " +
        dt(r.verification.verified_at) +
        " · " +
        esc(r.verification.note) +
        "</p>"
      : r.kind === "test" && r.reported !== "not_run"
        ? b("verify", T("k33"), "check", "", r.id)
        : "") +
    "<details><summary>" + T("k34") + "</summary>" +
    txt(r.id) +
    txt(r.content_hash) +
    "</details></div>"
  );
}
function decision(d) {
  const q = view.proposals.find((q) => q.id === d.proposal_id);
  return (
    '<section class="decision stack"><div class="spread">' +
    label(T("k35"), "green", "check") +
    "<small>" +
    esc(d.key) +
    "</small></div><div><h2>" +
    esc(d.statement) +
    "</h2><p>" +
    esc(d.reason) +
    '</p></div><div class="next stack tight"><strong>' +
    ico("arrow") +
    " " + T("k36") + "</strong>" +
    txt(d.next) +
    "</div><small>" +
    esc(d.approved_by) +
    " · " +
    dt(d.valid_from) +
    " · " +
    esc(zone) +
    '</small><details><summary>' + T("basis",d.record_ids.length) + '</summary><div class="stack tight">' + txt(q?.review_note) +
    d.record_ids.map((id) => recordBox(record(id))).join("") +
    txt(d.proposal_id) +
    "</div></details></section>"
  );
}
function overview() {
  const s = view.state,
    waiting = pending(),
    verified = view.records
      .filter((r) => r.verification)
      .map((r) => r.verification.verified_at)
      .sort()
      .pop();
  const tests = view.records.filter((r) => r.kind === "test");
  return (
    '<div class="columns"><div class="stack">' +
    (active().map(decision).join("") ||
      "<section>" +
        empty(
          T("k37"),
          T("k38"),
          b("review", T("k39"), "review"),
          "review",
        ) +
        "</section>") +
    '<section class="stack"><h2>' + T("k40") + '</h2><dl><dt>' + T("k41") + '</dt><dd>' +
    esc(s.current || T("k42")) +
    "</dd><dt>" + T("k36") + "</dt><dd>" +
    esc(s.next || T("k42")) +
    "</dd></dl>" +
    b("patch", T("k43"), "add") +
    '</section><section class="stack"><div class="spread"><h2>' + T("k44") + '</h2>' +
    b("records", T("k45"), "arrow", "quiet") +
    "</div><p>" + T("k46") + "</p>" +
    view.records.slice(0, 3).map(recordBox).join("") +
    (view.records.length ? "" : b("add", T("k47"), "add")) +
    '</section></div><div class="stack"><section class="stack"><div class="spread"><h2>' + T("k48") + '</h2>' +
    label(T("count",waiting.length)) +
    "</div>" +
    waiting
      .slice(0, 3)
      .map(
        (q) =>
          '<div class="item"><h3>' +
          esc(q.payload.statement || q.payload.next || q.payload.current) +
          "</h3><small>" +
          esc(q.proposed_by) +
          " · " +
          dt(q.created_at) +
          "</small></div>",
      )
      .join("") +
    (waiting.length
      ? b("review", T("k49"), "arrow", "primary")
      : "<p>" + T("k50") + "</p>") +
    '</section><section class="stack"><h2>' + T("k51") + '</h2><small>' + T("k52") + ' ' +
    (verified ? dt(verified) + " " + esc(zone) : T("k53")) +
    "</small>" +
    tests
      .slice(0, 4)
      .map(
        (t) =>
          '<div class="spread item"><strong>' +
          esc(t.check_name) +
          "</strong>" +
          label(
            result(t),
            t.reported === "pass" && t.verification ? "green" : "amber",
          ) +
          "<small>" +
          dt(t.created_at) +
          " · " +
          (t.verification
            ? T("k31")
            : t.reported === "not_run"
              ? T("k54")
              : T("k32")) +
          "</small></div>",
      )
      .join("") +
    b("records", T("k55"), "records") +
    '</section><section class="stack"><h3>' + T("k56") + '</h3><p>' + T("k57") + '</p>' +
    b("connect", T("k58"), "connect") +
    "</section></div></div>"
  );
}
function comparison(q) {
  const d = q.kind === "decision",
    prev = d ? active().find((v) => v.key === q.payload.key) : view.state;
  const side = (v, title, cls) =>
    '<div class="tile stack tight ' +
    cls +
    '"><small>' +
    title +
    "</small>" +
    (!v
      ? T("k42")
      : (d ? txt(v.statement) : txt(v.current || T("k42"))) +
        "<small>" + T("k36") + "</small>" +
        txt(v.next || T("k42"))) +
    "</div>";
  return (
    '<div class="pair">' +
    side(prev, T("k59"), "") +
    side(d ? q.payload : { ...prev, ...q.payload }, T("k60"), "after") +
    "</div>"
  );
}
function reviewPage() {
  let list = view.proposals;
  return (
    '<div class="spread"><p>' + T("total",list.length) + '</p><div class="actions">' + b("patch", T("k61")) +
    b("propose", T("k62"), "add", "primary") +
    "</div></div>" +
    (!list.length
      ? "<section>" +
        empty(
          T("k63"),
          T("k64"),
          "",
          "review",
        ) +
        "</section>"
      : "") +
    [
      ...pending(),
      ...list.filter((q) => q.status !== "proposed" || q.line_closed),
    ]
      .map((q) => {
        const open = q.status === "proposed",
          fail = q.status === "failed",
          d = q.kind === "decision",
          old = d ? active().find((x) => x.key === q.payload.key) : view.state,
          stale =
            open &&
            ((old?.revision || 0) !== q.base_revision ||
              (d && (old?.id || null) !== q.payload.supersedes_id));
        return (
          '<section class="stack"><div class="spread"><div class="actions">' +
          label(
            {
              proposed: q.line_closed
                ? T("k65")
                : T("k48"),
              committed: T("k66"),
              rejected: T("k67"),
              failed: T("k68"),
              superseded: T("k69"),
            }[q.status],
            open
              ? "amber"
              : fail
                ? "red"
                : q.status === "committed"
                  ? "green"
                  : "gray",
          ) +
          "<strong>" +
          esc(d ? q.payload.key : T("k70")) +
          "</strong></div><small>" +
          esc(q.proposed_by) +
          " · " +
          dt(q.created_at) +
          "</small></div><h2>" +
          esc(q.reason) +
          "</h2>" +
          (q.retry_of
            ? "<small>" + T("k71") + " " + esc(q.retry_of) + "</small>"
            : "") +
          (q.replaced_by
            ? "<small>" + T("k72") + " " + esc(q.replaced_by) + "</small>"
            : "") +
          "<details><summary>" + T("k73") + "</summary>" +
          txt(q.id) +
          "</details>" +
          (open
            ? comparison(q)
            : txt(q.payload.statement || q.payload.next || q.payload.current)) +
          (q.record_ids.length
            ? "<details " +
              (open ? "open" : "") +
              '><summary>' + T("evidence",q.record_ids.length) + '</summary><div class="stack tight">' + q.record_ids.map((id) => recordBox(record(id))).join("") +
              "</div></details>"
            : "") +
          ((stale || fail) &&
          q.line_available &&
          !pending().some((item) => item.retry_of === q.id)
            ? '<div class="warning">' + T("k74") + '</div>' +
              b("retry", T("k75"), "refresh", "", q.id)
            : "") +
          (open
            ? '<div class="actions">' +
              (!stale && q.line_available
                ? b("approve", T("k76"), "check", "primary", q.id)
                : "") +
              b(
                "reject",
                q.line_closed ? T("k77") : T("k78"),
                "close",
                "danger",
                q.id,
              ) +
              "</div>"
            : "<p>" +
              esc(q.review_note) +
              " · " +
              esc(q.reviewed_by) +
              " · " +
              dt(q.reviewed_at) +
              "</p>") +
          "</section>"
        );
      })
      .join("")
  );
}

const remoteURL="https://mcp.centurymin.com/mcp";
const question=()=>T("ask",project);
function connections(){
  const desc={READY:T("u14"), MISSING:T("k80"), EDITED:T("k81"),
    NOT_CONFIGURED:T("k82"), PROJECT_NOT_FOUND:T("k83"), UNREACHABLE:T("k84")};
  const card=([n,v])=>{
    const codex=n.includes("codex"),ready=v==="READY";
    const missing=links.detected?.[n]===false;
    const open=links.manual||missing?"":b("launch",codex?T("k91"):T("k92"),"arrow","primary",n);
    return '<section class="stack client"><div class="spread"><h2>'+(codex?"Codex":"Claude Code")+'</h2>'+
      label(desc[v],ready?"":"amber")+'</div>'+
      (missing?"<small>"+esc(T("k8"))+"</small>":"")+(ready?open+(links.reads?.[n]?'<strong class="received">'+ico("check")+esc(T("u15"))+" · "+dt(links.reads[n])+'</strong>':"")+
        '<details><summary>'+T("u19")+'</summary><div class="stack tight">'+
        (!links.manual&&!missing?b("isolated",T("u16"),"lock","",n):"")+b("copy",T("k93"),"connect","",n)+
        txt(links.commands[n])+b("reset",T("k89"),"","danger",n)+'</div></details>'
       :v==="EDITED"?'<p class="warning">'+esc(msgs().EDITED)+'</p><small>'+esc(links.folder)+" / "+esc(n)+'</small>'
       :v==="UNREACHABLE"||v==="PROJECT_NOT_FOUND"?'<p>'+esc(desc[v])+'</p>':
       b("connectNow",T("u13"),"connect","primary",n))+'</section>';
  };
  return '<div class="stack"><div class="spread"><strong>'+esc(name())+'</strong>'+b("connect",T("k88"),"refresh","quiet")+'</div>'+
    '<p>'+esc(T("u9"))+'</p><div class="grid">'+Object.entries(links.status).map(card).join("")+'</div>'+
    '<section class="stack tight"><div class="spread"><h3>'+T("k95")+'</h3>'+b("question",T("u17"),"records")+'</div>'+
    txt(question())+'<small>'+T("k96")+'</small></section></div>';
}
async function setGuide(step){
  await api("guide",{step});
  status.guide={step,project,store};
}
function welcome(step){
  screen="setup";
  const index=["start","note","clients"].indexOf(step);
  const options=b("new",T("k135"),"add","primary")+b("sample",T("k136"),"projects")+b("backup",T("k137"),"backup","quiet");
  const intro=step==="start", clients=step==="clients", empty=step==="done";
  const steps=[T("k114"),T("u4"),T("k5")].map((t,i)=>
    '<li class="'+(i<=index?"on":"")+'" '+(i===index?'aria-current="step"':'')+'><span>'+(i<index?ico("check"):i+1)+'</span>'+esc(t)+'</li>').join("");
  const inside=(intro||empty)?'<p>'+esc(T("u2"))+'</p><div class="choices">'+options+'</div>':
    clients?connections():'<label>'+esc(name())+'<textarea id="first" maxlength="8192" rows="5" placeholder="'+esc(T("u5"))+'"></textarea></label>';
  shell.innerHTML='<main class="tour" id="main" tabindex="-1"><div class="tourbox">'+
    '<div class="spread">'+brand+(empty?b("guide",T("u0"),"arrow"):clients?b("web",T("u11"),"web","quiet"):b("finish",T("u3"),"","quiet"))+'</div>'+
    (empty?"":'<ol class="steps">'+steps+'</ol>')+
    '<div class="tourcontent stack"><h1>'+esc(T(empty?"u20":intro?"u1":clients?"u8":"u4"))+'</h1>'+inside+
    (step==="note"?'<div class="actions">'+b("firstNote",T("u6"),"check","primary")+b("later",T("u7"),"arrow","quiet")+'</div>':"")+
    (clients?'<div class="actions">'+b("finish",T("u10"),"arrow","primary")+'</div>':"")+
    '</div></div></main>';
  $(".tour").focus();
}
function content() {
  if (page === "projects")
    return (
      '<div class="grid">' +
      projects
        .map(
          (p) =>
            '<section class="stack"><h2>' +
            esc(p.name) +
            "</h2><small>" +
            esc(p.id) +
            " " + T("k97") + " " +
            p.revision +
            "</small>" +
            b("choose", T("k98"), "arrow", "", p.id) +
            "</section>",
        )
        .join("") +
      "</div>"
    );
  if (page === "backup")
    return (
      '<section class="stack"><h2>' + T("k99") + '</h2><p>' + T("k100") + '</p><small>' +
      esc(status.folder) +
      " / " +
      esc(store) +
      '</small><label>' + T("k101") + '<select id="store">' +
      status.stores
        .map(
          (k) =>
            '<option value="' +
            esc(k) +
            '" ' +
            (store === k ? "selected" : "") +
            ">" +
            esc(k === "data" ? T("k102") : k) +
            "</option>",
        )
        .join("") +
      "</select></label>" +
      b("saveBackup", T("k103"), "backup", "primary") +
      '</section><section class="stack"><h2>' + T("k104") + '</h2>' +
      (backups.length
        ? backups
            .map(
              (x) =>
                '<div class="spread item"><div>' +
                dt(x.created) +
                " · " +
                new Intl.NumberFormat(L.lang).format(Math.ceil(x.size / 1024)) +
                " KB<br><small>" +
                esc(x.id) +
                "</small></div>" +
                b("restore", T("k105"), "refresh", "", x.id) +
                "</div>",
            )
            .join("")
        : "<p>" + T("k106") + "</p>") +
      "</section>"
    );
  if (page === "connect") return connections();
  if (page === "web") return '<section class="stack"><p>'+esc(T("u12"))+'</p><div class="spread"><code>'+remoteURL+'</code>'+b("url","MCP URL","connect")+'</div></section>'+cloudCard();
  if (page === "review") return reviewPage();
  if (page === "records")
    return (
      '<div class="actions">' +
      b("propose", T("k107"), "review") +
      b("add", T("k108"), "add", "primary") +
      '</div><label>' + T("k109") + '<input id="query" type="search" placeholder="' + T("k110") + '"></label><div id="results" class="stack"></div>'
    );
  return '<div class="stats">'+[["records",view.records.length],["review",pending().length],["projects",projects.length]]
    .map(([k,count])=>'<button data-a="'+k+'">'+ico(k)+esc(pages()[k])+'<strong>'+count+'</strong></button>').join("")+'</div>'+overview();
}
function results() {
  const q = $("#query").value.normalize("NFC").toLowerCase(),
    rs = view.records.filter((r) =>
      [r.body, r.source, r.check_name, r.client]
        .join(" ")
.normalize("NFC").toLowerCase()
        .includes(q),
    );
  $("#results").innerHTML =
    "<small>" + T("results",rs.length) + "</small>" + (rs.length
      ? rs.map((r) => "<section>" + recordBox(r) + "</section>").join("")
      : "<section>" +
        empty(
          T("k111"),
          T("k112"),
          "",
          "records",
        ) +
        "</section>");
}
function render() {
  screen = "main";
  shell.innerHTML =
    '<div class="layout"><aside><div class="brandline stack">' +
    brand +
    '<label><span class="small">' + T("k113") + '</span><select aria-label="' + T("k113") + '" id="select">' +
    projects
      .map(
        (p) =>
          '<option value="' +
          esc(p.id) +
          '" ' +
          (project === p.id ? "selected" : "") +
          ">" +
          esc(p.name) +
          "</option>",
      )
      .join("") +
    "</select></label></div><nav>" +
    Object.entries(pages())
      .map(
        ([k, v]) =>
          '<button data-a="' +
          k +
          '" ' +
          (page === k ? 'class="current" aria-current="page"' : "") +
          ">" +
          ico(k) +
          v +
          (k === "review" && pending().length
            ? '<span class="count">' + pending().length + "</span>"
            : "") +
          "</button>",
      )
      .join("") +
    "</nav>" +
    b("new", T("k114"), "add", "desk") +
    '<div class="foot"><div class="small">' +
    ico("lock") +
    " " + T("k115") + "</div>" +
    b("exit", T("k116"), "close") +
    '</div></aside><div><header class="spread"><div class="row"><strong class="location">' +
    esc(name() || "AI Hub") +
    "</strong><small>" +
    esc(project) +
    '</small></div><div class="row">' +
    b("guide",T("u0"),"hub","quiet") +
    b("refresh", T("k117"), "refresh", "quiet") +
    b("exit", T("k118"), "", "mobile") +
    '<span class="initial desk" aria-label="' + T("k119") + '">' + T("k120") + '</span></div></header><main id="main" tabindex="-1"><div class="heading spread"><div><h1>' +
    pages()[page] +
    "</h1><small>" +
    esc(store === "data" ? T("k121") : T("k122")) +
    " · " +
    esc(zone) +
    (view.revision ? " " + T("k97") + " " + view.revision : "") +
    "</small></div>" +
    (page === "home"
      ? b("add", T("k108"), "add", "primary")
      : page === "projects"
        ? b("new", T("k114"), "add", "primary")
        : "") +
    "</div>" +
    (store !== "data" && (page === "home" || page === "connect")
      ? '<p class="warning">' + T("k123") + '</p>'
      : "") +
    content() +
    "</main></div></div>";
  if (page === "records") results();
  window.scrollTo(0, 0);
  $("#main").focus({ preventScroll: true });
}
async function load(next = page) {
  page = next;
  if (!repainting) status = await api("status");
  if (!status.installed) {
    setup(
      T("k124"),
      T("k125"),
      '<p>' + T("k126") + "</p><p>" + esc(T("platform")) + '</p><div class="tile stack tight"><strong>Community</strong><small>' +
        esc(status.folder) +
        "</small><small>" + T("k127") + "</small></div>" +
        b("install", T("k128"), "arrow", "primary"),
    );
    return;
  }
  if (resume) {
    resume = false;
    if (status.selection !== null) {
      if (!status.stores.includes(status.selection.store)) {
        store = "";
      } else {
        store = status.selection.store;
        project = status.selection.project;
      }
    }
  }
  if (!status.stores.includes(store)) {
    setup(
      T("k129"),
      T("k130"),
      status.stores
        .map((k) =>
          b("openStore", k === "data" ? T("k131") : k, "backup", "", k),
        )
        .join("") + b("exit", T("k118"), "close"),
    );
    return;
  }
  if (page === "backup") {
    backups = (await api("backups")).backups;
    render();
    return;
  }
  if (!repainting) projects = (await api("projects")).projects;
  if (!projects.length) {
    welcome(status.guide?.step==="done"?"done":"start");
    return;
  }
  if (!projects.some((p) => p.id === project)) {
    view = {};
    setup(
      T("k138"),
      project ? T("k139") : T("k140"),
      projects
        .map((p) => b("choose", p.name + " · " + p.id, "projects", "", p.id))
        .join("") +
        b("backup", T("k7"), "backup") +
        b("exit", T("k118"), "close"),
    );
    return;
  }
  view = await api("view");
  const guide=status.guide;
  if(guide?.store===store && guide.project===project && ["note","clients"].includes(guide.step) && ["home","connect"].includes(page)){
    if(guide.step==="clients"&&!repainting) links=await api("diagnose");
    return welcome(guide.step);
  }
  if (page === "connect") links = await api("diagnose");
  render();
}
const field = (n, t, v = "", limit = 512, extra = "") =>
  "<label>" +
  t +
  '<input name="' +
  n +
  '" required maxlength="' +
  limit +
  '" value="' +
  esc(v) +
  '" ' +
  extra +
  "></label>";
const area = (n, t, v = "", max = 512) =>
  "<label>" +
  t +
  '<textarea required name="' +
  n +
  '" maxlength="' +
  max +
  '">' +
  esc(v) +
  "</textarea></label>";
let submit;
function form(title, body, ok, fn) {
  modal.innerHTML =
    '<div class="spread"><h2 id="title">' +
    title +
    "</h2>" +
    b("cancel", T("k141"), "close", "quiet") +
    '</div><form class="stack">' +
    body +
    '<div role="alert" class="formerror"></div><div class="actions">' +
    b("cancel", T("k142")) +
    '<button type="submit" class="primary">' +
    ok +
    "</button></div></form>";
  modal.setAttribute("aria-labelledby", "title");
  submit = fn;
  lastError=null;
  modal.insertAdjacentHTML("afterbegin",'<div class="langBox"></div>');
  modal.querySelector(".actions").insertAdjacentHTML("beforebegin","<small>"+esc(T("keyboard"))+"</small>");
  L.dialog();
  if(!modal.open){modal.showModal(); modal.querySelector("form input:not([readonly]), form textarea,form select")?.focus({preventScroll:true});}
}
function done(msg) {
  modal.close();
  tell(msg);
}
async function create(id, title, sample) {
  await api("create", { project: id, name: title, key: crypto.randomUUID() });
  project = id;
  if (sample) {
    let r = await api("add", {
      kind: "test",
      reported: "not_run",
      check_name: T("k143"),
      body: T("k144"),
      source: T("k145"),
      key: crypto.randomUUID(),
    });
    await api("propose", {
      kind: "decision",
      base: 0,
      payload: {
        key: "release",
        statement: T("k146"),
        next: T("k147"),
        supersedes_id: null,
      },
      ids: [r.id],
      reason: T("k148"),
      key: crypto.randomUUID(),
    });
    await api("add", {
      kind: "claim",
      source: T("k149"),
      body: T("k150"),
      key: crypto.randomUUID(),
    });
  }
  done(T("k151"));
  if (!sample && $(".steps")) await setGuide("note");
  await load(sample ? "review" : "home");
}
function proposal(q, patch) {
  if (!patch && !view.records.length) {
    tell(T("k152"));
    return;
  }
  const old = q?.payload || {},
    s = view.state;
  const body = patch
    ? field("current", T("k41"), old.current ?? s.current) +
      field("next", T("k36"), old.next ?? s.next)
    : field(
        "topic",
        T("k153"),
        old.key || "release",
        64,
        'pattern="[a-z0-9][a-z0-9_\\-]{0,63}"' + (q ? " readonly" : ""),
      ) +
      "<small>" + T("k154") + "</small>" +
      field("statement", T("k155"), old.statement) +
      field("next", T("k36"), old.next);
  form(
    patch ? T("k43") : T("k62"),
    body +
      area("reason", T("k156"), q?.reason) +
      "<fieldset><legend>" + T("k157") + " " +
      (patch ? T("k158") : T("k159")) +
      "</legend>" +
      view.records
        .map(
          (r) =>
            '<label class="check"><input type="checkbox" name="evidence" value="' +
            esc(r.id) +
            '" ' +
            (q?.record_ids.includes(r.id) ? "checked" : "") +
            ">" +
            esc(r.body.slice(0, 120)) +
            "</label>",
        )
        .join("") +
      "</fieldset>",
    T("k160"),
    async (f, fd, key) => {
      const d = active().find((d) => d.key === f.topic);
      const ids = fd.getAll("evidence");
      if (!patch && !ids.length) throw Error("INVALID_INPUT");
      await api("propose", {
        key,
        ...(q ? { retry_of: q.id } : {}),
        kind: patch ? "state_patch" : "decision",
        base: patch ? s.revision : d?.revision || 0,
        payload: patch
          ? { current: f.current, next: f.next }
          : {
              key: f.topic,
              statement: f.statement,
              next: f.next,
              supersedes_id: d?.id || null,
            },
        ids,
        reason: f.reason,
      });
      done(T("k161"));
      await load("review");
    },
  );
}

async function action(a, id) {
  dialogArgs=[a,id];
  if(a==="guide"){
    if(!projects.length){status.guide={};return welcome("start");}
    await setGuide("note");return load("home");
  }
  if(a==="finish"||a==="web"){
    await setGuide("done");return load(a==="web"?"web":"home");
  }
  if(a==="firstNote"||a==="later"){
    if(a==="firstNote"){
      const input=$("#first"),body=input.value.trim();
      if(!body){input.focus();return tell(T("u5"))}
      await api("add",{kind:"reference",source:T("k181"),body,key:crypto.randomUUID()});
    }
    await setGuide("clients");return load("connect");
  }
  if(a==="url"||a==="question"){
    await navigator.clipboard.writeText(a==="url"?remoteURL:question());return tell(T("u18"));
  }
  if (a === "cancel") {
    modal.close();
    return;
  }
  if (a === "refresh") return load();
  if (Object.hasOwn(pages(), a)) return load(a);
  if (a === "openStore") {
    store = id;
    project = "";
    projects = [];
    view = {};
    return load("home");
  }
  if (a === "choose") {
    project = id;
    return load("home");
  }
  if (a === "install") {
    setup(
      T("k162"),
      T("k163"),
      "<p>" + T("k164") + "</p>",
    );
    await api("install");
    return load("home");
  }
  if (a === "sample")
    return create(
      "example-" + crypto.randomUUID().slice(0, 6),
      T("k165"),
      true,
    );
  if (a === "new") {
    form(
      T("k114"),
      field(
        "name",
        T("k166"),
        "",
        128,
        'placeholder="' + T("k167") + '"',
      ) +
        field(
          "id",
          T("k168"),
          "project-" + crypto.randomUUID().slice(0, 6),
          64,
          'pattern="[a-z0-9][a-z0-9_\\-]{0,63}"',
        ) +
        "<small>" + T("k169") + "</small>",
      T("k170"),
      (f) => create(f.id, f.name, false),
    );
    return;
  }
  if (a === "add") {
    form(
      T("k108"),
      '<label>' + T("k171") + '<select name="kind" id="kind"><option value="claim">' + T("k172") + '</option><option value="test">' + T("k173") + '</option><option value="reference">' + T("k174") + '</option></select></label><div class="stack tight" id="testFields" hidden><label>' + T("k175") + '<input name="check_name" maxlength="64"></label><label>' + T("k176") + '<select name="reported"><option value="not_run">' + T("k27") + '</option><option value="pass">' + T("k177") + '</option><option value="fail">' + T("k178") + '</option></select></label></div>' +
        area("body", T("k179"), "", 8192) +
        field("source", T("k180"), T("k181"), 256) +
        "<small>" + T("k182") + "</small>",
      T("k183"),
      async (f, fd, key) => {
        await api("add", { key, ...f });
        done(T("k184"));
        await load("records");
      },
    );
    return;
  }
  if (a === "propose" || a === "patch") return proposal(null, a === "patch");
  if (a === "retry") {
    if (!repainting) await load("review");
    const q = view.proposals.find((v) => v.id === id);
    return proposal(q, q.kind === "state_patch");
  }
  if (["approve", "reject", "verify"].includes(a)) {
    const q = view.proposals.find((v) => v.id === id),
      test = a === "verify",
      yes = a === "approve",
      title = test ? T("k33") : yes ? T("k185") : T("k186");
    form(
      title,
      "<strong>" +
        esc(name()) +
        " · " +
        esc(project) +
        "</strong>" +
        (test
          ? txt(record(id).body) + label(result(record(id)))
          : comparison(q) + txt(q.reason)) +
        "<p>" +
        (test
          ? T("k187")
          : yes
            ? T("k188")
            : T("k189")) +
        "</p>" +
        area("note", T("k190")),
      T(a+"Confirm"),
      async (f, fd, key) => {
        try {
          await api(test ? "verify" : "review", {
            id,
            key,
            revision: q?.revision,
            note: f.note,
            approve: yes,
          });
        } catch (e) {
          if (!["REVISION_CONFLICT", "ALREADY_REVIEWED"].includes(e.message))
            throw e;
          modal.close();
          await load();
          tell(msgs()[e.message]);
          return;
        }
        done(T(a+"Done"));
        await load();
      },
    );
    return;
  }
  if (a === "connectNow") {
    links = await api("connect",{client:id});
    screen==="setup"?welcome("clients"):render();
    tell(T("k191"));
    return;
  }
  if (a === "reset") {
    form(
      T("k89"),
      "<p>" + T("k192") + "</p>",
      T("k193"),
      async () => {
        links = await api("reset",{client:id});
        done(T("k194"));
        screen==="setup"?welcome("clients"):render();
      },
    );
    return;
  }
  if (a === "launch" || a === "isolated") {
    form(
      T("k195"),
      "<p>" +
        esc(T("launch",name()))+" "+esc(a==="isolated"?T("u16"):T("u9")) + "</p>",
      T("k196"),
      async () => {
        await api("launch", { client: id, isolated:a==="isolated" });
        done(T("k197"));
      },
    );
    return;
  }
  if (a === "copy") {
    await navigator.clipboard.writeText(links.commands[id]);
    tell(T("k198"));
    return;
  }
  if (a === "saveBackup" || a === "restore") {
    const save = a === "saveBackup";
    form(
      save ? T("k199") : T("k200"),
      "<p>" +
        (save
          ? T("k201")
          : T("k202")) +
        "</p>" +
        txt(id),
      save ? T("k203") : T("k204"),
      async () => {
        let r = await api(save ? "backup" : "restore", { id });
        if (!save) {
          store = r.folder;
          view = {};
          projects = [];
        }
        done(save ? T("k205") : T("k206"));
        await load(save ? "backup" : "home");
      },
    );
    return;
  }
  if (a === "exit") {
    await api("exit");
    sessionStorage.removeItem("access");
    $("#language").hidden=true;
    setup(T("k207"), T("k118"), "<p>" + T("k208") + "</p>");
  }
}
function start(a, id) {
  task(
    () => action(a, id),
    a === "install"
      ? T("k209")
      : a === "connect" || a === "connectNow"
        ? T("k210")
        : T("k26"),
  );
}
document.addEventListener("click", (e) => {
  let button = e.target.closest("[data-a]");
  if (button) start(button.dataset.a, button.dataset.id);
});
document.addEventListener("change", (e) => {
  const t = e.target;
  if (t.id === "select") start("choose", t.value);
  if (t.id === "store" && !working) {
    store = t.value;
    view = {};
    projects = [];
    project = "";
    start("home");
  }
  if (t.id === "kind") {
    $("#testFields").hidden = t.value !== "test";
    $("#testFields input").required = t.value === "test";
  }
});
document.addEventListener("input", (e) => {
  if (e.target.id === "query") results();
});
modal.addEventListener("close", () => {
  if (!modal.open) modal.replaceChildren();
});
modal.addEventListener("cancel", (e) => {
  if (working) e.preventDefault();
});
modal.addEventListener("submit", (e) => {
  e.preventDefault();
  const fd = new FormData(e.target);
  task(() => submit(Object.fromEntries(fd), fd, crypto.randomUUID()));
});
let screen, lastError, repainting=false, dialogArgs;
async function repaint(){
  const expanded=[...document.querySelectorAll("details")].map(d=>d.open);
  const first=$("#first")?.value;
  const query=$("#query")?.value;
  const draft=[...modal.querySelectorAll("[name]")].map(f=>[f.value,f.checked]);
  const error=lastError;
  notice.hidden=true;
  repainting=true;
  try{
    if(screen==="main")render();
    else if(screen==="error")warn(error);
    else if(screen==="setup")await load();
    if(first!=null && $("#first"))$("#first").value=first;
    if(query!=null && $("#query")){$("#query").value=query;results()}
    if(modal.open){
      await action(...dialogArgs);
      modal.querySelectorAll("[name]").forEach((f,i)=>{
        f.value=draft[i][0];if(f.type==="checkbox")f.checked=draft[i][1];
      });
      $("#kind")?.dispatchEvent(new Event("change",{bubbles:true}));
      if(error)warn(error);
    }
    document.querySelectorAll("details").forEach((d,i)=>d.open=expanded[i]);
  }finally{repainting=false}
}
L.start(()=>task(() => load(), T("k211")),repaint);

const cloudText=k=>T("cloud_"+k);
const cloudHome="https://aihub.centurymin.com/billing/cloud";
function cloudCard(){
  const t=cloudText;
  const options=(title,rows,key)=>!rows.length?"":'<div><h3>'+esc(title)+'</h3>'+rows.map(s=>
    '<label class="check"><input type="checkbox" name="'+key+'"><span>'+esc(s)+'</span></label>').join("")+'</div>';
  return '<details open id="remote"><summary><span>'+esc(t("title"))+'</span><small>Free · 1 &nbsp; / &nbsp; Pro · 10</small></summary>'+
    '<p>'+esc(t("intro"))+'</p><a target="_blank" rel="noreferrer noopener" href="'+cloudHome+'">'+esc(t("open"))+' ↗</a>'+
    '<h3>'+esc(project)+' · '+esc(t("version"))+' '+esc(view.revision)+'</h3>'+
    '<fieldset>'+options(T("k44"),view.records.map(r=>r.body),"notes")+options(t("decisions"),active().map(d=>d.statement),"decisions")+
    options(t("next"),view.state?.next?[view.state.next]:[],"next")+'</fieldset>'+
    '<p class="cloudNotice">'+esc(t("privacy"))+'</p>'+
    '<div class="actions"><button disabled class="primary" type="button" id="remoteBegin">'+esc(t("pick"))+'</button><small id="remoteCount" aria-live="polite">0 / 48 KiB</small></div>'+
    '<div id="remoteConfirm" aria-live="polite"></div></details>';
}
function selection(){
  const fields=$("#remote fieldset");
  const checked=(k,rows)=>Array.from(fields.querySelectorAll('[name="'+k+'"]')).flatMap((v,i)=>v.checked?[rows[i]]:[]);
  return {project,revision:view.revision,notes:checked("notes",view.records.map(r=>r.body)),
    decisions:checked("decisions",active().map(d=>d.statement)),next:checked("next",[view.state?.next])[0]||""};
}
function checkCloud(){
  if(!$("#remote")||$("#remote fieldset").disabled)return;
  const d=selection(),rows=[...d.notes,...d.decisions,d.next];
  const bytes=new TextEncoder().encode(JSON.stringify(d)).length;
  const over=bytes>49152||rows.some(s=>Array.from(s).length>8000)||d.notes.length>50||d.decisions.length>50;
  $("#remoteCount").textContent=over?cloudText("large"):(bytes/1024).toFixed(1)+" / 48 KiB";
  $("#remoteBegin").disabled=over||!rows.some(s=>s.trim());
  $("#remoteConfirm").replaceChildren();
}
document.addEventListener("change",e=>{if(e.target.closest("#remote fieldset"))checkCloud()});
document.addEventListener("click",async event=>{
  if(!["remoteBegin","remoteSend","remoteReset"].includes(event.target.id))return;
  const box=$("#remoteConfirm"),fields=$("#remote fieldset"),start=$("#remoteBegin"),t=cloudText;
  if(!box)return;
  const reset=()=>{box.replaceChildren();fields.disabled=false;checkCloud()};
  if(event.target.id==="remoteReset"){
    const challenge=box.dataset.challenge;
    reset();await api("cloud_cancel",{challenge}).catch(()=>{});return;
  }
  event.target.disabled=true;
  try{
    if(event.target===start){
      fields.disabled=true;
      const snapshot=selection();
      const pair=await api("cloud_prepare",{snapshot});
      box.dataset.challenge=pair.challenge;
      box.innerHTML='<section><h3>'+esc(t("match"))+' &nbsp; <code>'+esc(pair.challenge.slice(0,8))+'</code></h3>'+
       '<p>'+esc(t("time"))+'</p><a href="'+esc(pair.url)+'" target="_blank" rel="noreferrer noopener">'+esc(t("get"))+' ↗</a>'+
       '<label>'+esc(t("code"))+'<input autocomplete="off" spellcheck="false" maxlength="12" id="remoteCode" placeholder="•••• •••• ••••"></label>'+
       '<div class="actions"><button class="primary" id="remoteSend" type="button" disabled>'+esc(t("send"))+'</button><button type="button" id="remoteReset">'+esc(t("change"))+'</button></div></section>';
      const code=box.querySelector("input");
      code.oninput=()=>{box.querySelector("#remoteSend").disabled=!/^[a-fA-F0-9]{12}$/.test(code.value.trim())};
      const timer=setTimeout(()=>{if(box.isConnected&&box.dataset.challenge===pair.challenge&&box.querySelector("#remoteReset:not(:disabled)")){reset();box.textContent=t("retry")}},300000);
      box.querySelector("#remoteReset").addEventListener("click",()=>clearTimeout(timer));
      box.querySelector("a").focus();
    }else{
      const confirm=$("#remoteCode").value;
      $("#remoteReset").disabled=true;
      const result=await api("cloud_send",{confirm,challenge:box.dataset.challenge});
      reset();
      box.innerHTML='<p>'+esc(result.project)+' · '+esc(t("version"))+' '+esc(result.revision)+' · '+esc(t("sent"))+'</p>'+
        '<a href="'+cloudHome+'" target="_blank" rel="noreferrer noopener">'+esc(t("open"))+' ↗</a>';
    }
  }catch(e){
    reset();
    box.textContent=t(({empty:"large",too_large:"large",invalid_grant:"retry",plan_limit:"limit",revision_conflict:"conflict",stale:"conflict"})[e.message]||"unknown");
  }
});
