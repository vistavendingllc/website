document.documentElement.classList.add("js");

// Mobile menu
const toggle = document.querySelector(".nav-toggle");
const menu = document.querySelector(".menu");
if (toggle && menu) {
  toggle.addEventListener("click", () => {
    const open = menu.classList.toggle("open");
    toggle.setAttribute("aria-expanded", open);
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && menu.classList.contains("open")) { menu.classList.remove("open"); toggle.setAttribute("aria-expanded", false); toggle.focus(); }
  });
}

// Floating contact bubble
const bubbleBtn = document.querySelector(".bubble-btn");
const bubblePanel = document.getElementById("bubble-panel");
if (bubbleBtn && bubblePanel) {
  const setOpen = (open) => { bubblePanel.hidden = !open; bubbleBtn.setAttribute("aria-expanded", open); };
  bubbleBtn.addEventListener("click", () => setOpen(bubblePanel.hidden));
  document.addEventListener("click", (e) => { if (!e.target.closest(".bubble")) setOpen(false); });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") setOpen(false); });
}

// Keep the bubble clear of anything else pinned to the bottom-right corner
// (for example the "Powered by Netlify" badge on the demo link).
const bubble = document.querySelector(".bubble");
if (bubble) {
  const checkCorner = () => {
    bubble.style.visibility = "hidden";
    let el = document.elementFromPoint(window.innerWidth - 60, window.innerHeight - 26);
    bubble.style.visibility = "";
    let covered = false;
    while (el && el !== document.body && el !== document.documentElement) {
      if (getComputedStyle(el).position === "fixed") { covered = true; break; }
      el = el.parentElement;
    }
    bubble.classList.toggle("lifted", covered);
  };
  window.addEventListener("load", checkCorner);
  window.addEventListener("resize", checkCorner);
  [800, 2000, 4500].forEach((t) => setTimeout(checkCorner, t));
}

// Fade-in on scroll
const io = new IntersectionObserver((entries) => {
  entries.forEach((e) => { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } });
}, { threshold: 0.12 });
document.querySelectorAll(".reveal").forEach((el) => io.observe(el));

// Hero slider
const slider = document.querySelector(".slider");
if (slider) {
  const slides = [...slider.querySelectorAll(".slide")];
  const dots = [...slider.querySelectorAll(".dots button")];
  let i = 0, timer;
  const show = (n) => {
    i = (n + slides.length) % slides.length;
    slides.forEach((s, k) => s.classList.toggle("active", k === i));
    dots.forEach((d, k) => d.classList.toggle("active", k === i));
  };
  const auto = () => { clearInterval(timer); timer = setInterval(() => show(i + 1), 6000); };
  slider.querySelector(".prev")?.addEventListener("click", () => { show(i - 1); auto(); });
  slider.querySelector(".next")?.addEventListener("click", () => { show(i + 1); auto(); });
  dots.forEach((d, k) => d.addEventListener("click", () => { show(k); auto(); }));
  if (!window.matchMedia("(prefers-reduced-motion: reduce)").matches) auto();
}

// Footer year
document.querySelectorAll("[data-year]").forEach((el) => (el.textContent = new Date().getFullYear()));

// Quote form: sent to Netlify Forms (set email notifications in Netlify: Forms > Form notifications).
// Netlify keeps only one value per field name, so send all ticked boxes as one comma-separated field.
function formBody(form) {
  const data = new URLSearchParams();
  const multi = {};
  for (const [k, v] of new FormData(form)) {
    if (form.querySelectorAll(`input[type="checkbox"][name="${k}"]`).length > 1) (multi[k] = multi[k] || []).push(v);
    else data.append(k, v);
  }
  for (const k in multi) data.set(k, multi[k].join(", "));
  return data.toString();
}

document.querySelectorAll("form[data-ajax]").forEach((form) => {
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const ok = form.querySelector(".form-ok"), err = form.querySelector(".form-err");
    const btn = form.querySelector('button[type="submit"]');
    ok.style.display = err.style.display = "none";
    btn.disabled = true;
    try {
      const res = await fetch("/", {
        method: "POST",
        headers: { "Content-Type": "application/x-www-form-urlencoded" },
        body: formBody(form),
      });
      if (!res.ok) throw new Error(res.status);
      ok.style.display = "block";
      form.reset();
    } catch (_) {
      err.style.display = "block";
    } finally {
      btn.disabled = false;
    }
  });
});
