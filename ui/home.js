export default function ({parentElement: root, data, setTriggerValue}) {
  const find = s => root.querySelector(s);
  const home = find(".home");
  const intro = find(".intro");
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  const first = !home.dataset.ready;
  if (first) {
    home.dataset.ready = "1";
    for (const sky of root.querySelectorAll(".dust")) {
      const count = sky.closest(".intro") ? 68 : 45;
      for (let i = 1; i <= count; i++) {
        const particle = document.createElement("i");
        const x = i * 61.8 % 100;
        particle.style.cssText = "left:" + x + "%;top:" + i*i*17.2%100 + "%;opacity:" + (.2+i%6/10);
        if (x > 45 || count === 68) sky.append(particle);
      }
    }
    // One static mesh. Animate the whole layer, never the individual curves.
    for (let i = 0; i < 38; i++) {
      const line = document.createElementNS("http://www.w3.org/2000/svg", "path");
      line.setAttribute("d", "M270 " + (430+i*5) + " C580 " + (650-i*7)
        + " 750 " + (90+i*7) + " 1020 " + (239+i*3)
        + " S1370 " + (265-i*5) + " 1510 " + (120+i*6));
      find(".strands").append(line);
    }
  }
  function finish() {
    intro.hidden = true;
    home.inert = false;
  }
  if (first && data.intro && !reduced.matches) {
    intro.hidden = false;
    home.inert = true;
    find(".skip").onclick = finish;
    intro.onanimationend = event => {
      if (event.target === intro) finish();
    };
  } else finish();
  const onMotion = () => { if (reduced.matches) finish(); };
  reduced.addEventListener("change", onMotion);
  for (const button of root.querySelectorAll("[data-scroll]")) {
    button.onclick = () => {
      const target = button.dataset.scroll === "modules" ? find("#modules") : home;
      if (target !== home) target.focus({preventScroll:true});
      target.scrollIntoView({behavior: reduced.matches ? "instant" : "smooth"});
    };
  }
  for (const button of root.querySelectorAll("[data-info]")) {
    button.onclick = () => find("#info-" + button.dataset.info).showModal();
  }
  for (const button of root.querySelectorAll("[data-open]")) {
    button.onclick = () => {
      home.scrollIntoView({behavior:"instant"});
      setTriggerValue("open", button.dataset.open);
    };
  }
  if (first) requestAnimationFrame(() => {
    (data.modules ? find("#modules") : home).scrollIntoView({behavior:"instant"});
  });
  return () => reduced.removeEventListener("change", onMotion);
}
