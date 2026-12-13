"use strict";
const $ = (id) => document.getElementById(id);
const text = (id, value) => {
  $(id).textContent = value;
};
const el = (tag, cls, label) => {
  const e = document.createElement(tag);
  e.className = cls;
  e.textContent = label;
  return e;
};
let jobs = [],
  selected = 0,
  result = null,
  busy = false,
  dirty = false,
  epoch = 0;
let speed = 20,
  zoom = 1,
  dx = 0,
  dy = 0,
  last = 0,
  elapsed = 0,
  duration = 0,
  playing = false,
  moves = [],
  drag;
const canvas = $("paper"),
  ctx = canvas.getContext("2d");
function clock(sec) {
  const n = Math.round(sec),
    part = (x) => String(x).padStart(2, "0");
  return (
    (n >= 3600
      ? Math.floor(n / 3600) + ":" + part(Math.floor(n / 60) % 60)
      : Math.floor(n / 60)) +
    ":" +
    part(n % 60)
  );
}
function distanceLabel(mm) {
  return mm < 1000 ? Math.round(mm) + " mm" : (mm / 1000).toFixed(2) + " m";
}
function count() {
  return jobs.reduce((n, j) => n + j.copies, 0);
}
function error(message = "") {
  $("error").hidden = !message;
  text("error", message);
}
function stop() {
  playing = false;
  text("play", "▶");
  $("play").setAttribute("aria-label", "Play drawing");
}
function time() {
  $("scrub").value = duration ? (elapsed / duration) * 10000 : 0;
  text("time", clock(elapsed));
}
function frame(now) {
  if (!playing) return;
  if (last)
    elapsed = Math.min(
      duration,
      elapsed + Math.min(0.15, (now - last) / 1000) * speed,
    );
  last = now;
  time();
  paint();
  if (elapsed >= duration) stop();
  else requestAnimationFrame(frame);
}
function portion(s, m, d) {
  if (!d || !m[8]) return 1;
  const [limit, , , , , entry, peak, exit, a] = m;
  const up = (peak - entry) / a,
    down = (peak - exit) / a,
    left = limit - s;
  const distance =
    s < up
      ? s * (entry + (a * s) / 2)
      : left < down
        ? d - left * (exit + (a * left) / 2)
        : peak * s - (a * up * up) / 2;
  return Math.min(1, Math.max(0, distance / d));
}
function paint() {
  const w = canvas.clientWidth,
    h = canvas.clientHeight,
    dpr = Math.min(3, window.devicePixelRatio || 1);
  if (!w || !h) return;
  const cw = Math.round(w * dpr),
    ch = Math.round(h * dpr);
  if (canvas.width !== cw || canvas.height !== ch) {
    canvas.width = cw;
    canvas.height = ch;
  }
  const s = Math.min((w - 40) / 297, (h - 60) / 210) * zoom;
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.clearRect(0, 0, w, h);
  dx = Math.max((-w * (zoom - 1)) / 2, Math.min((w * (zoom - 1)) / 2, dx));
  dy = Math.max((-h * (zoom - 1)) / 2, Math.min((h * (zoom - 1)) / 2, dy));
  ctx.translate(w / 2 + dx, (h - 10) / 2 + dy);
  ctx.scale(s, s);
  ctx.translate(-148.5, -105);
  ctx.save();
  ctx.shadowColor = "#22353344";
  ctx.shadowBlur = 15 * dpr;
  ctx.shadowOffsetY = 6 * dpr;
  ctx.fillStyle = "#fffefb";
  ctx.fillRect(0, 0, 297, 210);
  ctx.restore();
  ctx.translate(18.5, 12);
  if ($("bounds").checked) {
    ctx.strokeStyle = "#becec9";
    ctx.lineWidth = 0.9 / s;
    ctx.setLineDash([4 / s, 4 / s]);
    ctx.strokeRect(0, 0, 260, 195);
    ctx.setLineDash([]);
  }
  ctx.translate(0, 195);
  ctx.scale(1, -1);
  let x = 0,
    y = 0,
    z = 4,
    t = 0,
    mark = "";
  ctx.lineCap = ctx.lineJoin = "round";
  function mode(value) {
    if (mark === value) return;
    if (mark) ctx.stroke();
    mark = value;
    ctx.beginPath();
    ctx.strokeStyle = value === "air" ? "#dd732b99" : value;
    ctx.setLineDash(value === "air" ? [3 / s, 3 / s] : []);
    ctx.lineWidth = value === "air" ? 0.8 / s : Math.max(0.35, 1 / s);
    ctx.moveTo(x, y);
  }
  for (const layer of moves) {
    for (const m of layer.moves) {
      if (t >= elapsed) break;
      const [dt, u, v, r, ink] = m;
      const f =
        t + dt <= elapsed
          ? 1
          : portion(elapsed - t, m, Math.hypot(u - x, v - y, r - z));
      const a = x + (u - x) * f,
        b = y + (v - y) * f;
      if (a !== x || b !== y) {
        if (ink || $("air").checked) {
          mode(ink ? layer.color : "air");
          ctx.lineTo(a, b);
        } else if (mark) ctx.moveTo(a, b);
      }
      x = a;
      y = b;
      z += (r - z) * f;
      t += dt;
    }
  }
  if (mark) ctx.stroke();
  if (elapsed < duration) {
    ctx.setLineDash([]);
    ctx.beginPath();
    ctx.arc(x, y, 5.5 / s, 0, Math.PI * 2);
    ctx.lineWidth = 2 / s;
    ctx.strokeStyle = "#fff";
    ctx.fillStyle = z < 0.5 ? "#e5521b" : "#496579";
    ctx.fill();
    ctx.stroke();
  }
}
function changeZoom(n) {
  zoom = Math.max(1, Math.min(4, n));
  text("fit", zoom === 1 ? "Fit" : Math.round(zoom * 100) + "%");
  canvas.classList.toggle("pan", zoom > 1);
  paint();
}
function show() {
  stop();
  moves = result?.jobs[selected]?.layers || [];
  const sum = (key) => moves.reduce((n, a) => n + a[key], 0);
  elapsed = duration = sum("seconds");
  text("duration", clock(duration));
  time();
  for (const key of ["feed", "ink", "turns", "strokes"]) {
    text(
      key,
      !moves.length
        ? "—"
        : ["feed", "ink"].includes(key)
          ? distanceLabel(sum(key))
          : sum(key).toLocaleString(),
    );
  }
  const current = jobs[selected];
  text("current", current?.name || "New drawing");
  $("empty").hidden = !!current;
  if (current) {
    $("copies").value = current.copies;
    $("size").value = current.actual ? "actual" : "fit";
    const pick = $("color");
    pick.replaceChildren(new Option("All colours", ""));
    for (const [n, col] of current.choices || [])
      pick.add(new Option(n + " · " + col, n));
    pick.value = current.layer || "";
  }
  const list = $("list"),
    n = count();
  list.replaceChildren();
  text("number", n + " / 10");
  jobs.forEach((j, i) => {
    const row = el("div", "job" + (i === selected ? " chosen" : ""), "");
    const pick = el("button", "pick", j.name);
    pick.title = j.name;
    const stats = result?.jobs[i]?.layers;
    const label = stats
      ? stats.map((l) => l.color).join(" · ")
      : "Update preview";
    pick.append(el("span", "", j.copies + " ×  " + label));
    pick.onclick = () => {
      selected = i;
      show();
    };
    row.append(el("span", "n", String(i + 1).padStart(2, "0")), pick);
    if (jobs.length > 1)
      for (const d of [-1, 1]) {
        const b = el("button", "swap", d < 0 ? "↑" : "↓");
        b.title = d < 0 ? "Move earlier" : "Move later";
        b.disabled = busy || !jobs[i + d];
        b.onclick = () => {
          jobs.splice(i + d, 0, ...jobs.splice(i, 1));
          selected = i + d;
          invalidate();
        };
        row.append(b);
      }
    list.append(row);
  });
  $("settings").hidden = !n;
  $("intro").hidden = !!n;
  $("files").value = "";
  $("rehearse").hidden = !result;
  const batch = result?.batch;
  const plot = result
    ? result.jobs.reduce(
        (acc, j) =>
          acc +
          j.copies *
            (Number($("dry").value) +
              j.layers.reduce((t, a) => t + a.seconds, 0)),
        0,
      )
    : 0;
  $("details").hidden = !batch;
  $("faults").hidden = !batch;
  $("status").classList.toggle("warning", !!batch?.fault);
  text(
    "status",
    batch
      ? batch.fault
        ? "Held on sheet " + (batch.completed + 1) + " · " + batch.fault
        : batch.completed +
          " of " +
          n +
          (n === 1 ? " sheet" : " sheets") +
          " simulated · fabric pocket"
      : "Manual pen changes. Select one matching colour across all sheets for a batch rehearsal.",
  );
  text("trace", batch?.trace.join("\n") || "");
  text(
    "total",
    n
      ? (n === 1 ? "1 sheet" : n + " sheets") +
          (batch?.fault
            ? " · held"
            : batch
              ? " · estimated"
              : " · drawing + drying")
      : "Queue empty",
  );
  text(
    "estimate",
    result
      ? (batch?.fault ? "Until hold " : "") + clock(batch?.seconds ?? plot)
      : "",
  );
  $("at").max = n || 1;
  if (Number($("at").value) > n) $("at").value = 1;
  controls();
  changeZoom(1);
}
function controls() {
  $("play").disabled = $("scrub").disabled = !duration || busy;
  $("wait").hidden = !busy;
  $("export").disabled =
    !result || busy || dirty || !!result.batch?.fault || !!$("fault").value;
  for (const id of [
    "files",
    "sample",
    "add",
    "run",
    "delete",
    "size",
    "copies",
    "color",
    "dry",
    "at",
    "fault",
    "refresh",
  ])
    $(id).disabled = busy;
  $("refresh").hidden = !dirty || !jobs.length;
  $("add").disabled = busy || count() >= 10;
  document.querySelectorAll(".swap").forEach((e) => {
    if (busy) e.disabled = true;
  });
}
function invalidate() {
  result = null;
  dirty = true;
  epoch++;
  error();
  $("fault").value = "";
  show();
}
async function request(action) {
  if (busy) return;
  const payload = {
    dry: Number($("dry").value),
    jobs: jobs.map(({ choices, ...j }) => j),
    fault: $("fault").value || null,
    sheet: Number($("at").value),
  };
  const token = epoch;
  busy = true;
  stop();
  error();
  controls();
  text(
    "wait",
    action === "export" ? "Packing manual sheets…" : "Preparing pen paths…",
  );
  try {
    const response = await fetch("/" + action, {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-OpenPlotter": "1" },
      body: JSON.stringify(payload),
    });
    if (!response.ok)
      throw Error(
        (await response.json()).error || "Could not prepare this file.",
      );
    if (token !== epoch) return;
    if (action === "export") {
      const a = document.createElement("a");
      a.href = URL.createObjectURL(await response.blob());
      a.download = "OpenPlotter-manual.zip";
      a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 10000);
    } else {
      result = await response.json();
      dirty = false;
      result.jobs.forEach((j, i) => (jobs[i].choices = j.choices));
    }
  } catch (e) {
    error(e.message);
    if (action === "preview") {
      result = null;
      dirty = true;
    }
  } finally {
    busy = false;
    show();
  }
}
async function add(files) {
  if (busy) return;
  try {
    if (files.length + count() > 10)
      throw Error(
        "The queue holds ten sheets. Remove a sheet or reduce copies first.",
      );
    if (
      files.some((f) => !f.name.toLowerCase().endsWith(".svg") || f.size > 2e6)
    )
      throw Error("Choose plain SVG files up to 2 MB each.");
    const more = await Promise.all(
      files.map(async (f) => ({
        name: f.name,
        svg: await f.text(),
        copies: 1,
        actual: false,
        layer: null,
      })),
    );
    selected = jobs.length;
    jobs.push(...more);
    invalidate();
    await request("preview");
  } catch (e) {
    error(e.message);
  }
}
$("sample").onclick = async () => {
  try {
    const r = await fetch("/example.svg");
    if (!r.ok) throw Error("Example unavailable");
    await add([new File([await r.blob()], "Landfall.svg")]);
  } catch (e) {
    error(e.message);
  }
};
$("add").onclick = () => $("files").click();
$("files").onchange = (e) => {
  if (e.target.files.length) add([...e.target.files]);
};
$("delete").onclick = () => {
  jobs.splice(selected, 1);
  selected = Math.max(0, Math.min(selected, jobs.length - 1));
  invalidate();
};
$("copies").onchange = (e) => {
  jobs[selected].copies = Math.min(
    10 - count() + jobs[selected].copies,
    Math.max(1, Math.floor(Number(e.target.value))),
  );
  invalidate();
};
$("dry").onchange = (e) => {
  e.target.value = Math.min(3600, Math.max(0, Math.trunc(e.target.value)));
  invalidate();
};
$("size").onchange = (e) => {
  jobs[selected].actual = e.target.value === "actual";
  invalidate();
};
$("color").onchange = (e) => {
  jobs[selected].layer = Number(e.target.value) || null;
  invalidate();
};
$("fault").onchange = $("at").onchange = () => {
  dirty = true;
  controls();
};
$("refresh").onclick = $("run").onclick = () => request("preview");
$("export").onclick = () => request("export");
$("help").onclick = () => $("guide").showModal();
$("details").onclick = () => $("log").showModal();
$("play").onclick = () => {
  if (playing) {
    stop();
    return;
  }
  if (elapsed >= duration) elapsed = 0;
  playing = true;
  last = 0;
  text("play", "Ⅱ");
  $("play").setAttribute("aria-label", "Pause drawing");
  requestAnimationFrame(frame);
};
$("scrub").oninput = (e) => {
  stop();
  elapsed = (Number(e.target.value) * duration) / 10000;
  time();
  paint();
};
$("rate").onchange = (e) => (speed = Number(e.target.value));
$("air").onchange = $("bounds").onchange = paint;
$("in").onclick = () => changeZoom(zoom * 1.5);
$("out").onclick = () => changeZoom(zoom / 1.5);
$("fit").onclick = () => changeZoom(1);
canvas.onpointerdown = (e) => {
  if (zoom > 1) {
    drag = [e.clientX - dx, e.clientY - dy];
    canvas.setPointerCapture(e.pointerId);
  }
};
canvas.onpointermove = (e) => {
  if (drag) {
    dx = e.clientX - drag[0];
    dy = e.clientY - drag[1];
    paint();
  }
};
canvas.onlostpointercapture = () => (drag = null);
window.ondragover = (e) => {
  e.preventDefault();
  $("drop").classList.add("drag");
};
window.ondragleave = () => $("drop").classList.remove("drag");
window.ondrop = (e) => {
  e.preventDefault();
  $("drop").classList.remove("drag");
  if (e.dataTransfer.files.length) add([...e.dataTransfer.files]);
};
new ResizeObserver(paint).observe(canvas);
show();
