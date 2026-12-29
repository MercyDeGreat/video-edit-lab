// The builder inlines this file so an exported preview can stay offline.
const draftKey = "vel-studio-v2:" + project.projectID;
let typography = project.typography,
  dirty = false;
const snapshot = () => ({ shots, index, edits, typography });
function restore(state) {
  if (
    !state ||
    !Array.isArray(state.shots) ||
    !state.shots.length ||
    !Number.isInteger(state.index) ||
    !state.shots[state.index] ||
    !["sans", "serif", "bold"].includes(state.typography) ||
    !state.edits ||
    Object.values(state.edits).some((v) => typeof v !== "string") ||
    state.shots.some(
      (s) =>
        !roles.includes(s.role) ||
        !media[s.source] ||
        media[s.source].broll ||
        !Array.isArray(s.pictures) ||
        check(s),
    )
  )
    throw Error("Bad recovery data");
  ({ shots, index, edits, typography } = state);
}
function persist() {
  if (!dirty || !$("autosave").checked) return;
  try {
    localStorage.setItem(draftKey, JSON.stringify(snapshot()));
    $("recovery").textContent = "Draft saved in this browser.";
    dirty = false;
  } catch {
    $("recovery").textContent = "Draft unavailable. Export your story now.";
  }
}
function recover() {
  try {
    const raw = localStorage.getItem(draftKey);
    if (raw === "off") {
      $("autosave").checked = false;
      return;
    }
    if (raw) {
      restore(JSON.parse(raw));
      $("recovery").textContent = "Recovered the last local draft.";
    }
  } catch {
    $("recovery").textContent = "Recovery unavailable. Export your story before closing.";
  }
}
$("autosave").onchange = () => {
  if ($("autosave").checked) {
    dirty = true;
    persist();
    return;
  }
  try {
    localStorage.setItem(draftKey, "off");
    $("recovery").textContent = "Local draft cleared.";
  } catch {
    $("recovery").textContent = "Unable to clear storage. Check browser settings.";
  }
};
window.addEventListener("pagehide", persist);
$("type").onchange = () => {
  remember();
  typography = $("type").value;
  persist();
};
$("transition").onchange = () =>
  change((s) => {
    s.transition = $("transition").value;
  });

function active(s) {
  return s.pictures.filter((p) => p.at >= s.start && p.at < s.start + s.seconds);
}
function picture(s) {
  const frame = active(s);
  return frame[Math.floor(frame.length / 2)];
}
function dominant(frames) {
  const counts = new Map();
  for (const p of frames) if (p.label) counts.set(p.label, (counts.get(p.label) || 0) + 1);
  const first = [...counts].sort((a, b) => b[1] - a[1])[0];
  return first && first[1] >= 2 && first[1] > frames.length / 2 ? first[0] : "";
}
function words(text) {
  const stop = new Set(
    "this that with from when then into about there what your their shot show clip keep some have near only real where were which other after before footage video review full source".split(
      " ",
    ),
  );
  return new Set(
    (text.toLowerCase().match(/[\p{L}\p{N}]+/gu) || []).filter(
      (w) => w.length > 2 && !stop.has(w) && !/^\d+$/.test(w),
    ),
  );
}
function matches(s) {
  const m = media[s.source],
    label = dominant(active(s));
  const lines = m.speech.map((r, j) =>
    r.start < s.start + s.seconds && r.end > s.start ? (edits[s.source + "-" + j] ?? r.text) : "",
  );
  const query = words([s.why, m.tags, ...lines].join(" "));
  const results = [];
  for (const a of footage) {
    const visual = dominant(a.pictures);
    const terms = words(a.tags + " " + visual);
    const match = [...query].filter((w) => terms.has(w));
    const related = visual && visual === label;
    if (related) match.push("picture · " + visual);
    if (!match.length) continue;
    const score = match.reduce((sum, w) => sum + 1 + 0.25 * (project.votes[w] || 0), 0) + (related ? 1 : 0);
    results.push({ clip: a.clip, match, score });
  }
  return results.sort((a, b) => b.score - a.score || a.clip.localeCompare(b.clip)).slice(0, 4);
}
function suggestions() {
  const s = shot();
  s.matches = matches(s);
  const rec = s.matches[0];
  $("suggest").textContent = rec
    ? "Suggested " + rec.clip + " · " + rec.match.join(", ")
    : "No matching description. Keep the source or choose a shot.";
}
function signature(s) {
  const p = picture(s);
  return {
    role: s.role,
    seconds: s.seconds,
    transition: s.transition,
    typography,
    light: p?.light,
    fingerprint: p?.fingerprint,
  };
}
function similar(a, b) {
  if (
    !a.fingerprint ||
    !b.fingerprint ||
    Math.abs(a.light - b.light) > 14 ||
    !/^[0-9a-f]{16}$/.test(b.fingerprint)
  )
    return false;
  let mask = BigInt("0x" + a.fingerprint) ^ BigInt("0x" + b.fingerprint);
  return mask.toString(2).replaceAll("0", "").length <= 5;
}
function preference(key, values) {
  const choices = project.profile.approved.filter((x) => x.role === shot().role && values.includes(x[key]));
  return values.find((v) => choices.filter((x) => x[key] === v).length > choices.length / 2);
}
function review() {
  field("type", typography);
  field("transition", shot().transition);
  const past = project.profile.approved,
    here = signature(shot()),
    messages = [];
  const previous = shots.slice(0, index).map(signature);
  const copy = previous.findIndex((p) => similar(here, p));
  if (copy !== -1) messages.push("Similar framing to shot " + (copy + 1) + ".");
  if (past.some((p) => similar(here, p))) messages.push("Similar frame in an approved edit.");
  if (index >= 2 && previous.slice(-2).every((p) => Math.abs(p.seconds - here.seconds) <= 1 / fps))
    messages.push("Three nearly identical shot lengths.");
  if (index >= 2 && here.transition === "dip" && previous.slice(-2).every((p) => p.transition === "dip"))
    messages.push("Three consecutive dips to black.");
  if (index >= 2) {
    const trio = [...previous.slice(-2), here];
    if (
      past.some(
        (p, i) =>
          p.batch &&
          trio.every((q, j) => {
            const x = past[i + j];
            return (
              x &&
              x.batch === p.batch &&
              x.role === q.role &&
              x.transition === q.transition &&
              Math.abs(x.seconds - q.seconds) < 0.12
            );
          }),
      )
    )
      messages.push("This three-shot rhythm appeared in an approved sequence.");
  }
  const label = dominant(active(shot()));
  $("observations").textContent = [label ? "Possible scene · " + label : "", ...messages].join(" ");
  const transition = preference("transition", ["cut", "dip"]),
    type = preference("typography", ["sans", "serif", "bold"]);
  show("style", !!(transition || type));
  $("style").textContent = "Apply approved look · " + [transition, type].filter(Boolean).join(" / ");
  $("style").onclick = () => {
    remember();
    if (type) typography = type;
    if (transition) shot().transition = transition;
    select(index);
  };
}
function speechForStory() {
  const output = Object.create(null);
  media.forEach((m, i) => {
    const rows = m.speech.flatMap((r, j) =>
      shots.some((s) => s.source === i && r.end > s.start && r.start < s.start + s.seconds)
        ? [
            edits[i + "-" + j] === undefined
              ? r
              : { start: r.start, end: r.end, text: edits[i + "-" + j], speaker: r.speaker },
          ]
        : [],
    );
    if (rows.length) output[m.clip] = rows;
  });
  return output;
}
