// The picture on each button comes alive while you point at it (or, on a
// phone, while it is on screen). Still pictures for people who want less motion.
if (!matchMedia("(prefers-reduced-motion: reduce)").matches) {
  const touch = matchMedia("(hover: none)").matches;
  for (const slab of document.querySelectorAll(".slab")) {
    const img = slab.querySelector("img");
    const still = img.src;
    const loop = new Image();
    let wanted = false;
    const play = () => {
      wanted = true;
      loop.onload = () => { if (wanted) img.src = loop.src; };
      if (loop.src) loop.onload(); else loop.src = img.dataset.loop;
    };
    const stop = () => { wanted = false; img.src = still; };
    if (touch) {
      new IntersectionObserver(([e]) => (e.isIntersecting ? play() : stop()), { threshold: 0.7 }).observe(img);
    } else {
      slab.addEventListener("pointerenter", play);
      slab.addEventListener("pointerleave", stop);
      slab.addEventListener("focus", play);
      slab.addEventListener("blur", stop);
    }
  }
}
