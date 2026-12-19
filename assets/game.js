const screen_ = document.querySelector(".screen");
const frame = screen_.querySelector("iframe");

// The game only hears the keyboard while it has focus.
const focusGame = () => frame.contentWindow.focus();
frame.addEventListener("load", focusGame);
addEventListener("focus", focusGame);

const full = document.querySelector("#fullscreen");
if (screen_.requestFullscreen) {
  full.addEventListener("click", () => screen_.requestFullscreen().then(focusGame));
} else {
  full.remove();
}

// On-screen buttons press the same keys a keyboard would.
const KEYS = { Space: [" ", 32], Enter: ["Enter", 13], Escape: ["Escape", 27],
  ArrowLeft: ["ArrowLeft", 37], ArrowUp: ["ArrowUp", 38], ArrowRight: ["ArrowRight", 39], ArrowDown: ["ArrowDown", 40] };
function send(type, code) {
  const [key, keyCode] = KEYS[code] || [code.slice(3).toLowerCase(), code.charCodeAt(3)];
  const win = frame.contentWindow;
  const target = win.document.querySelector("#canvas") || win;
  target.dispatchEvent(new win.KeyboardEvent(type, { key, code, keyCode, which: keyCode, bubbles: true, cancelable: true }));
}
for (const button of document.querySelectorAll(".pad button")) {
  const code = button.dataset.code;
  const up = () => { if (button.classList.contains("down")) { button.classList.remove("down"); send("keyup", code); } };
  button.addEventListener("pointerdown", (e) => {
    e.preventDefault();
    button.setPointerCapture(e.pointerId);
    button.classList.add("down");
    send("keydown", code);
  });
  for (const type of ["pointerup", "pointercancel", "lostpointercapture"]) button.addEventListener(type, up);
  button.addEventListener("contextmenu", (e) => e.preventDefault());
}
