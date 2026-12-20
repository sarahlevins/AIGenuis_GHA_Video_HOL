/* Deterministic illustrated scenes. Hyperframes supplies the seek clock. */
const canvas = document.querySelector("canvas");
const ctx = canvas.getContext("2d");
const W = 540, H = 960;
const plan = window.PLAN;
const stars = Array.from({ length: 130 }, (_, i) => ({
  x: ((i * 197 + 41) % 541), y: ((i * 313 + 17) % 961), r: i % 4 === 0 ? 1.5 : .6
}));
function circle(x, y, r, color) {
  ctx.beginPath(); ctx.arc(x, y, Math.max(r, .1), 0, Math.PI * 2);
  ctx.fillStyle = color; ctx.fill();
}
function line(x1, y1, x2, y2, color, width = 1) {
  ctx.strokeStyle = color; ctx.lineWidth = width; ctx.beginPath();
  ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke();
}
function earth(x, y, r) {
  ctx.save(); circle(x, y, r + 5, "#4cc9ff22");
  const g = ctx.createRadialGradient(x - r * .4, y - r * .5, r * .1, x, y, r);
  g.addColorStop(0, "#75eced"); g.addColorStop(.4, "#2479c7"); g.addColorStop(1, "#07152d");
  circle(x, y, r, g); ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.clip();
  ctx.fillStyle = "#64b99c";
  for (let i = 0; i < 9; i++) {
    ctx.beginPath();
    ctx.ellipse(x + Math.sin(i * 3) * r * .8, y + Math.cos(i * 7) * r * .7,
      r * .28, r * .11, i, 0, 7); ctx.fill();
  }
  ctx.strokeStyle = "#ffffff77"; ctx.lineWidth = r * .05;
  for (let i = 0; i < 4; i++) {
    ctx.beginPath(); ctx.ellipse(x, y - r * .6 + i * r * .35, r * .9, r * .12, -.3, 0, 3.2); ctx.stroke();
  }
  ctx.restore();
}
function moon(x, y, r) {
  ctx.save();
  const g = ctx.createRadialGradient(x - r * .4, y - r * .4, 0, x + r * .3, y, r * 1.2);
  g.addColorStop(0, "#e5e0d6"); g.addColorStop(.55, "#969ea5"); g.addColorStop(1, "#202b37");
  circle(x, y, r, g); ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.clip();
  for (let i = 0; i < 21; i++) {
    const a = i * 2.4, d = ((i * 37) % 100) / 110 * r;
    const cx = x + Math.sin(a) * d, cy = y + Math.cos(a) * d;
    circle(cx, cy, r * (.025 + (i % 4) * .013), "#26344433");
    ctx.strokeStyle = "#eff1e333"; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.arc(cx, cy + 1, r * (.025 + (i % 4) * .013), .1, 2.5); ctx.stroke();
  }
  ctx.restore();
}
function capsule(x, y, scale = 1, flame = false) {
  ctx.save(); ctx.translate(x, y); ctx.scale(scale, scale);
  if (flame) {
    const g = ctx.createLinearGradient(0, 40, 0, 180);
    g.addColorStop(0, "#fff1bd"); g.addColorStop(.3, "#ff8e4a"); g.addColorStop(1, "#ef442200");
    ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(-14, 40);
    ctx.lineTo(0, 170); ctx.lineTo(14, 40); ctx.fill();
  }
  ctx.fillStyle = "#d7e4ea"; ctx.beginPath();
  ctx.moveTo(0, -55); ctx.lineTo(31, 35); ctx.lineTo(-31, 35); ctx.closePath(); ctx.fill();
  circle(0, 0, 11, "#123c52"); line(-25, 30, 25, 30, "#ed7546", 5);
  ctx.restore();
}
function astronaut(x, y, scale, t) {
  ctx.save(); ctx.translate(x, y); ctx.scale(scale, scale);
  circle(0, -39, 20, "#ecede1"); circle(2, -40, 14, "#d59e52");
  ctx.fillStyle = "#d6e5e7"; ctx.fillRect(-18, -18, 36, 44);
  const a = Math.sin(t * 3) * 10;
  line(-16, -12, -32, 13 + a, "#d6e5e7", 12);
  line(16, -12, 31, 11 - a, "#d6e5e7", 12);
  line(-9, 22, -15, 55 + a * .3, "#d6e5e7", 12);
  line(9, 22, 16, 55 - a * .3, "#d6e5e7", 12);
  ctx.fillStyle = "#ff754a"; ctx.fillRect(-9, -6, 18, 9); ctx.restore();
}
function surface(t, future = false) {
  ctx.fillStyle = "#788391"; ctx.beginPath(); ctx.moveTo(0, 670);
  for (let x = 0; x <= 550; x += 10)
    ctx.lineTo(x, 660 + 13 * Math.sin(x / 60) + 8 * Math.cos(x / 27));
  ctx.lineTo(540, 960); ctx.lineTo(0, 960); ctx.fill();
  for (let i = 0; i < 14; i++) {
    ctx.strokeStyle = "#34445255"; ctx.beginPath();
    ctx.ellipse((i * 103) % 540, 700 + (i * 47) % 260, 12 + i % 4 * 13, 4 + i % 3 * 3, 0, 0, 7);
    ctx.stroke();
  }
  if (future) {
    ctx.fillStyle = "#243e4d"; ctx.beginPath(); ctx.ellipse(370, 662, 140, 80, 0, Math.PI, 7); ctx.fill();
    ctx.strokeStyle = "#64d9da"; ctx.lineWidth = 2; ctx.stroke();
    for (let i = 0; i < 5; i++) line(275 + i * 43, 620, 275 + i * 43, 663, "#64d9da66", 3);
    ctx.fillStyle = "#101f32"; ctx.fillRect(10, 620, 160, 10);
    for (let i = 0; i < 5; i++) line(20 + i * 32, 620, 20 + i * 32, 640, "#547db9", 10);
  }
}
function cockpit(t) {
  ctx.strokeStyle = "#0e1c2b"; ctx.lineWidth = 24;
  ctx.beginPath(); ctx.ellipse(270, 450, 320, 420, 0, 0, 7); ctx.stroke();
  line(10, 860, 100, 730, "#101c2a", 26); line(530, 860, 440, 730, "#101c2a", 26);
  ctx.fillStyle = "#0b1725"; ctx.beginPath();
  ctx.moveTo(0, 820); ctx.quadraticCurveTo(270, 735, 540, 820); ctx.lineTo(540, 960); ctx.lineTo(0, 960); ctx.fill();
  for (let i = 0; i < 3; i++) {
    ctx.fillStyle = "#113342"; ctx.fillRect(78 + i * 135, 827, 114, 55);
    line(90 + i * 135, 861, 176 + i * 135, 839 + Math.sin(t + i) * 8, "#60e8d0", 2);
  }
}
function landingScene(shot, u, t) {
  if (shot < 3) {
    earth(85, 330, 24);
    moon(360, 530 + shot * 70, 110 + (shot + u) * 80);
    if (shot === 1) {
      ctx.save();
      ctx.translate(120 + 160 * (1 - (1 - u) ** 2), 370);
      ctx.rotate(-Math.PI / 2);
      capsule(0, 0, .65, true);
      ctx.restore();
    }
  } else {
    earth(420, 330, 40);
    surface(t);
    if (shot === 5) astronaut(175 + u * 150, 606 - Math.sin(Math.PI * u) * 95, 1, t);
    else {
      const y = shot === 3 ? 340 + 220 * u : 560 + 60 * (1 - (1 - u) ** 2);
      capsule(270, y, .85, shot === 3 || u < .75);
    }
  }
}
function futureScene(shot, u, t) {
  earth(420, 250, 48);
  if (shot === 1) {
    ctx.strokeStyle = "#40788b"; ctx.lineWidth = 18; ctx.strokeRect(45, 320, 450, 320);
    ctx.fillStyle = "#e9cbb0"; ctx.fillRect(200, 470, 90, 110);
    ctx.strokeStyle = "#f3e7d2"; ctx.lineWidth = 10; ctx.strokeRect(200, 462, 90, 10);
    ctx.beginPath(); ctx.arc(306, 516, 29, -.5 * Math.PI, .5 * Math.PI); ctx.stroke();
    for (let i = 0; i < 6; i++) circle(215 + i * 16, 416 - Math.sin(t + i) * 34, 4, "#b78352");
    astronaut(120, 470 + Math.sin(t) * 18, .8, t);
  } else {
    surface(t, true);
    const jump = shot === 2 ? Math.sin(Math.PI * u) * 120 : 0;
    astronaut(190 + (shot === 2 ? u * 150 : 0), 620 - jump, 1, t);
    if (shot === 3) {
      ctx.strokeStyle = "#75bca8"; ctx.lineWidth = 4;
      for (let i = 0; i < 6; i++) {
        line(280 + i * 30, 650, 280 + i * 30, 610, "#6ecbb1", 3);
        circle(272 + i * 30, 620, 9, "#a2d677");
      }
    }
    if (shot === 4) {
      for (let i = 0; i < 4; i++) {
        ctx.strokeStyle = `rgba(99,225,222,${1 - ((u + i / 4) % 1)})`;
        ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(270, 500, ((u + i / 4) % 1) * 180 + 20, 3.5, 5.8); ctx.stroke();
      }
    }
  }
}
window.renderAt = function (time) {
  const t = Math.max(0, Math.min(29.999, time));
  const shot = Math.floor(t / 5), u = t / 5 - shot;
  const sky = ctx.createLinearGradient(0, 0, 0, H);
  sky.addColorStop(0, "#030a18"); sky.addColorStop(1, shot === 0 ? "#17405a" : "#101c30");
  ctx.fillStyle = sky; ctx.fillRect(0, 0, W, H);
  ctx.save();
  if (plan.project === "cinematic") {
    const zoom = 1 + .035 * u;
    ctx.translate(270, 480); ctx.scale(zoom, zoom); ctx.translate(-270, -480);
  }
  for (const s of stars) circle(s.x, (s.y + t * (shot < 2 ? 10 : 1)) % H, s.r, "#d5e5ea");
  if (plan.sequence === "landing") landingScene(shot, u, t);
  else if (plan.project === "future") {
    const scene = plan.sequence === "coffee-first" ? [1, 2, 3, 4, 4, 5][shot] : shot;
    futureScene(scene, u, t);
  }
  else {
    if (shot === 0) {
      earth(270, 1080 + u * 120, 560);
      for (let i = 0; i < 6; i++) {
        ctx.fillStyle = `rgba(220,242,242,${.15 - u * .12})`;
        ctx.beginPath(); ctx.ellipse((i * 167) % 600 - 30, (i * 190 + t * 180) % 1100, 210, 25, -.1, 0, 7); ctx.fill();
      }
    } else if (shot === 1) earth(210 - u * 40, 730 + u * 100, 300 - u * 80);
    else if (shot === 2) {
      earth(125, 530, 130 - u * 30); moon(435, 340, 23 + u * 15);
      ctx.setLineDash([5, 8]); ctx.strokeStyle = "#6edbc3"; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.moveTo(160, 500); ctx.quadraticCurveTo(220, 280, 430, 340); ctx.stroke(); ctx.setLineDash([]);
      capsule(180 + u * 200, 430 - Math.sin(u * 3) * 80, .35, false);
    } else if (shot === 3) {
      moon(280, 430, 100 + u * 140); earth(65, 265, 26 - u * 10);
    } else if (plan.sequence === "journey") {
      const progress = (shot - 4 + u) / 2;
      moon(280, 430, 240 - 150 * progress);
      earth(65, 265, 16);
      capsule(55 + progress * 430, 590 - 165 * Math.sin(progress * Math.PI), .5);
    } else {
      earth(420, 330, 40); surface(t);
      if (shot === 4 && plan.project !== "baseline") capsule(270, 435 + u * 135, .85, true);
      if (shot === 5 && plan.project !== "baseline") astronaut(210, 620 - Math.sin(Math.PI * u) * 50, 1, t);
    }
    if (plan.project === "baseline") cockpit(t);
  }
  ctx.restore();
  if (plan.project === "cinematic") {
    const vignette = ctx.createRadialGradient(270, 440, 130, 270, 440, 520);
    vignette.addColorStop(0, "#02081000"); vignette.addColorStop(1, "#020810b0");
    ctx.fillStyle = vignette; ctx.fillRect(0, 0, W, H);
    line(54, 285, 105, 285, "#f3ac7a", 2);
    line(54, 285, 54, 306, "#f3ac7a", 2);
    line(486, 615, 435, 615, "#f3ac7a", 2);
    line(486, 615, 486, 594, "#f3ac7a", 2);
  }
  ctx.strokeStyle = "#68dcd2"; ctx.lineWidth = 1; ctx.globalAlpha = .45;
  line(245, 480, 260, 480, "#68dcd2"); line(280, 480, 295, 480, "#68dcd2");
  line(270, 455, 270, 470, "#68dcd2"); line(270, 490, 270, 505, "#68dcd2");
  ctx.globalAlpha = 1;
  const scene = plan.scenes[shot];
  document.querySelector("#title").textContent = scene.title;
  document.querySelector("#narration").textContent = scene.narration;
  document.querySelector("#caption").textContent = scene.caption;
  document.querySelector("#phase").textContent = `0${shot + 1} / 06`;
  document.querySelector("#clock").textContent = `T+${t.toFixed(1).padStart(4, "0")}s`;
  document.querySelector("#progress").style.width = `${t / 30 * 100}%`;
  document.querySelector("#title").style.opacity = String(Math.min(1, u * 8 + .1));
};
window.addEventListener("hf-seek", event => window.renderAt(event.detail.time));
window.renderAt(0);
