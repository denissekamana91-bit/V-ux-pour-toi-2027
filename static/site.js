const panels = [...document.querySelectorAll(".panel")];
const form = document.querySelector("#name-form");
const error = document.querySelector("#form-error");
const submitButton = document.querySelector("#submit-button");
const wishFields = document.querySelector("#wish-fields");
const wishCount = document.querySelector("#wish-count");
const addWishButton = document.querySelector("#add-wish-button");
const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
let currentMessage = "";
let animationFrame;

function showPanel(id) {
  for (const panel of panels) {
    const active = panel.id === id;
    panel.hidden = !active;
    panel.classList.toggle("active", active);
  }
}

function updateWishCount() {
  const count = wishFields.querySelectorAll("textarea[name='wish']").length;
  wishCount.textContent = `${count} sur 10`;
  addWishButton.hidden = count >= 10;
}

function addWishField() {
  const count = wishFields.querySelectorAll("textarea[name='wish']").length;
  if (count >= 10) return;

  const next = count + 1;
  const row = document.createElement("div");
  row.className = "wish-row wish-row-extra";

  const label = document.createElement("label");
  label.htmlFor = `wish-${next}`;
  label.textContent = `Vœu ${next}`;

  const textarea = document.createElement("textarea");
  textarea.id = `wish-${next}`;
  textarea.name = "wish";
  textarea.maxLength = 160;
  textarea.placeholder = "Un autre souhait qui te ressemble…";
  textarea.required = true;

  const remove = document.createElement("button");
  remove.className = "remove-wish";
  remove.type = "button";
  remove.setAttribute("aria-label", `Retirer le vœu ${next}`);
  remove.textContent = "×";
  remove.addEventListener("click", () => {
    row.remove();
    renumberWishFields();
  });

  row.append(label, textarea, remove);
  wishFields.append(row);
  updateWishCount();
  textarea.focus();
}

function renumberWishFields() {
  const rows = [...wishFields.querySelectorAll(".wish-row")];
  rows.forEach((row, index) => {
    const number = index + 1;
    row.querySelector("label").textContent = `Vœu ${number}`;
    row.querySelector("label").htmlFor = `wish-${number}`;
    const textarea = row.querySelector("textarea");
    textarea.id = `wish-${number}`;
    const remove = row.querySelector(".remove-wish");
    if (remove) remove.setAttribute("aria-label", `Retirer le vœu ${number}`);
  });
  updateWishCount();
}

document.querySelector("#start-button").addEventListener("click", () => {
  showPanel("form-panel");
  document.querySelector("#first-name").focus();
});

document.querySelector("#back-button").addEventListener("click", () => showPanel("intro-panel"));
addWishButton.addEventListener("click", addWishField);

document.querySelector("#another-button").addEventListener("click", () => {
  form.reset();
  [...wishFields.querySelectorAll(".wish-row-extra")].forEach(row => row.remove());
  renumberWishFields();
  error.textContent = "";
  document.body.removeAttribute("data-animation");
  showPanel("form-panel");
  document.querySelector("#first-name").focus();
});

function starPath(context, x, y, radius, points = 5) {
  context.beginPath();
  for (let point = 0; point < points * 2; point += 1) {
    const angle = point * Math.PI / points - Math.PI / 2;
    const distance = point % 2 ? radius * 0.42 : radius;
    const px = x + Math.cos(angle) * distance;
    const py = y + Math.sin(angle) * distance;
    if (point === 0) context.moveTo(px, py);
    else context.lineTo(px, py);
  }
  context.closePath();
}

function celebrate(animation) {
  if (reduceMotion.matches) return;
  const canvas = document.querySelector("#celebration");
  const context = canvas.getContext("2d");
  const pixelRatio = Math.min(window.devicePixelRatio || 1, 2);
  const width = window.innerWidth;
  const height = window.innerHeight;
  canvas.width = width * pixelRatio;
  canvas.height = height * pixelRatio;
  context.setTransform(pixelRatio, 0, 0, pixelRatio, 0, 0);

  if (animationFrame) cancelAnimationFrame(animationFrame);
  const palette = animation === "petals"
    ? ["#dca6a2", "#e7c2a3", "#a9b69f", "#f1dfbd"]
    : animation === "comets"
      ? ["#e6c991", "#d1dfed", "#b2c7ca", "#fff4d8"]
      : ["#e6c991", "#f7f2e7", "#a9c5b5", "#c5b5d7"];
  const particles = Array.from({ length: animation === "golden-rings" ? 9 : 115 }, (_, index) => ({
    x: animation === "golden-rings" ? width / 2 : Math.random() * width,
    y: animation === "golden-rings" ? height * (0.32 + index * 0.04) : height * (0.15 + Math.random() * 0.46),
    vx: (Math.random() - 0.5) * (animation === "comets" ? 1.6 : 0.7),
    vy: animation === "petals" || animation === "falling-stars" ? 0.55 + Math.random() * 1.3 : -1.6 - Math.random() * 2.4,
    size: 2 + Math.random() * (animation === "golden-rings" ? 17 : 3.5),
    angle: Math.random() * Math.PI * 2,
    spin: (Math.random() - 0.5) * 0.08,
    life: 130 + Math.random() * 90,
    color: palette[Math.floor(Math.random() * palette.length)]
  }));
  const started = performance.now();

  function draw(now) {
    context.clearRect(0, 0, width, height);
    const elapsed = now - started;
    for (const particle of particles) {
      particle.x += particle.vx;
      particle.y += particle.vy;
      particle.angle += particle.spin;
      particle.life -= 1;
      if (particle.y < -10 && particle.vy < 0) particle.y = height + 10;
      if (particle.y > height + 10 && particle.vy > 0) particle.y = -10;
      context.globalAlpha = Math.min(1, particle.life / 35) * Math.max(0, 1 - elapsed / 6500);
      context.fillStyle = particle.color;
      context.strokeStyle = particle.color;

      if (animation === "golden-rings") {
        context.lineWidth = 1.2;
        context.beginPath();
        context.arc(particle.x, particle.y, (elapsed / 30 + particle.size) % 46, 0, Math.PI * 2);
        context.stroke();
      } else if (animation === "comets" || animation === "falling-stars") {
        context.lineWidth = particle.size * 0.7;
        context.beginPath();
        context.moveTo(particle.x, particle.y);
        context.lineTo(particle.x - particle.vx * 15, particle.y - particle.vy * 9);
        context.stroke();
      } else {
        context.save();
        context.translate(particle.x, particle.y);
        context.rotate(particle.angle);
        if (animation === "petals") {
          context.beginPath();
          context.ellipse(0, 0, particle.size * 1.45, particle.size * 0.55, 0, 0, Math.PI * 2);
          context.fill();
        } else if (animation === "night-sky") {
          starPath(context, 0, 0, particle.size * 1.8);
          context.fill();
        } else if (animation === "fireflies" || animation === "soft-glow") {
          context.shadowBlur = animation === "fireflies" ? 14 : 22;
          context.shadowColor = particle.color;
          context.beginPath();
          context.arc(0, 0, particle.size * (animation === "soft-glow" ? 1.7 : 0.8), 0, Math.PI * 2);
          context.fill();
        } else {
          context.beginPath();
          context.arc(0, 0, particle.size, 0, Math.PI * 2);
          context.fill();
        }
        context.restore();
      }
    }
    context.globalAlpha = 1;
    if (elapsed < 6500) animationFrame = requestAnimationFrame(draw);
    else {
      animationFrame = null;
      context.clearRect(0, 0, width, height);
    }
  }

  animationFrame = requestAnimationFrame(draw);
}

form.addEventListener("submit", async event => {
  event.preventDefault();
  error.textContent = "";
  const wishes = [...wishFields.querySelectorAll("textarea[name='wish']")]
    .map(field => field.value.trim())
    .filter(Boolean);
  if (wishes.length < 5 || wishes.length > 10) {
    error.textContent = "Écris entre 5 et 10 vœux avant de continuer.";
    return;
  }

  submitButton.disabled = true;
  submitButton.textContent = "Je prépare ton message…";

  try {
    const response = await fetch("/api/wishes", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        firstName: form.elements.firstName.value,
        lastName: form.elements.lastName.value,
        wishes
      })
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error || "Le message n'a pas pu être préparé.");

    currentMessage = result.message;
    document.querySelector("#result-name").textContent = result.name;
    document.querySelector("#result-intro").textContent = result.intro;
    document.querySelector("#result-ending").textContent = result.ending;
    const list = document.querySelector("#wish-list");
    list.replaceChildren(...result.wishes.map(wish => {
      const item = document.createElement("li");
      item.textContent = wish;
      return item;
    }));
    document.querySelector("#copy-status").textContent = "";
    document.body.dataset.animation = result.animation;
    showPanel("result-panel");
    celebrate(result.animation);
  } catch (requestError) {
    error.textContent = requestError.message || "Une erreur est survenue. Réessaie dans un instant.";
  } finally {
    submitButton.disabled = false;
    submitButton.textContent = "Composer mon message";
  }
});

document.querySelector("#copy-button").addEventListener("click", async () => {
  const status = document.querySelector("#copy-status");
  try {
    await navigator.clipboard.writeText(currentMessage);
    status.textContent = "Ton message a été copié.";
  } catch {
    status.textContent = "La copie automatique n'est pas disponible sur cet appareil.";
  }
});

updateWishCount();
