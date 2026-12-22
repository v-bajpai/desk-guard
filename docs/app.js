// A quick version of python/guard.py, with shorter waits so it's easy to try.
const $ = (id) => document.getElementById(id);
const LEAVE = 3000, QUIET = 4000;
let onFrom = null, last = {};
const state = () => (onFrom == null ? "off" : performance.now() >= onFrom ? "on" : "leaving");
const say = (text) => { $("say").textContent = text; };

function alertPhone(message) {
  const li = document.createElement("li"), title = document.createElement("b");
  title.textContent = "Desk Guard"; li.append(title, message);
  $("alerts").prepend(li);
  while ($("alerts").children.length > 3) $("alerts").lastChild.remove();
}

function sense(kind, message) {
  const now = performance.now();
  if (state() === "off") return say("It's off, so nothing happens. Press the red button.");
  if (state() === "leaving") return say("Not yet. It gives you time to walk away first.");
  if (now - (last[kind] ?? -Infinity) < QUIET) return say("It already told you, so it stays quiet for a bit.");
  last[kind] = now;
  alertPhone(message); say("Caught! Check the phone.");
}

function press() {
  if (state() === "off") { onFrom = performance.now() + LEAVE; last = {}; say("Turning on. Walk away from the desk."); return; }
  const wasOn = state() === "on";
  onFrom = null;
  if (wasOn) alertPhone("Desk Guard was turned off.");
  say(wasOn ? "Off. Your phone hears about that too, in case it wasn't you." : "Off again.");
}

const acts = {
  laptop() { const e = $("laptop"); e.classList.remove("shake"); e.getBoundingClientRect(); e.classList.add("shake"); sense("bump", "Something bumped your laptop."); },
  drawer() {
    const open = $("drawer").classList.toggle("open");
    $("drawer").setAttribute("aria-label", open ? "Close the drawer" : "Open the drawer");
    if (open) sense("drawer", "Your drawer was opened.");
  },
  button: press,
};
for (const id in acts) {
  $(id).addEventListener("click", acts[id]);
  $(id).addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); acts[id](); } });
}

let before = "off";
setInterval(() => {
  const s = state(), now = performance.now();
  $("led").classList.toggle("lit", s === "on" || (s === "leaving" && Math.floor(now / 250) % 2 === 0));
  if (s === "on" && before === "leaving") say("It's on. Now bump the laptop or open the drawer.");
  before = s;
  $("phonetime").textContent = new Date().toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit" }).replace(/ .*/, "");
}, 100);
