// SPDX-License-Identifier: GPL-2.0-or-later
// Copyright (C) 2026 Abhishek Sengar

const PREVIOUS_KEYS = ["ArrowLeft", "ArrowUp"];
const NEXT_KEYS = ["ArrowRight", "ArrowDown"];
const VISIBLE_EMAIL_CHARACTERS = 2;
const EMAIL_MASK = "•••";

document.querySelectorAll("[data-demo]").forEach(setUpDemo);
document.querySelectorAll("[data-email-user]").forEach(setUpEmailButton);

function setUpEmailButton(button) {
  const { emailUser, emailDomain } = button.dataset;
  button.querySelector("[data-email-text]").textContent = maskEmail(emailUser, emailDomain);
  button.hidden = false;
  button.addEventListener("click", () => {
    window.location.href = `mailto:${emailUser}@${emailDomain}`;
  });
}

function maskEmail(user, domain) {
  const topLevelStart = domain.lastIndexOf(".");
  const visibleUser = user.slice(0, VISIBLE_EMAIL_CHARACTERS);
  const visibleDomain = domain.slice(0, Math.min(VISIBLE_EMAIL_CHARACTERS, topLevelStart));
  return `${visibleUser}${EMAIL_MASK}@${visibleDomain}${EMAIL_MASK}${domain.slice(topLevelStart)}`;
}

function setUpDemo(demo) {
  const questions = [...demo.querySelectorAll("[role=tab]")];
  demo.classList.add("is-interactive");
  questions.forEach((question, index) => {
    question.addEventListener("click", () => showTrace(questions, index));
    question.addEventListener("keydown", (event) => moveWithArrows(event, questions, index));
  });
  showTrace(questions, 0);
}

function showTrace(questions, selectedIndex) {
  questions.forEach((question, index) => {
    const isSelected = index === selectedIndex;
    question.setAttribute("aria-selected", String(isSelected));
    question.tabIndex = isSelected ? 0 : -1;
    document.getElementById(question.getAttribute("aria-controls")).hidden = !isSelected;
  });
}

function moveWithArrows(event, questions, index) {
  const movement = NEXT_KEYS.includes(event.key) ? 1 : PREVIOUS_KEYS.includes(event.key) ? -1 : 0;
  if (!movement) return;
  event.preventDefault();
  const nextIndex = (index + movement + questions.length) % questions.length;
  showTrace(questions, nextIndex);
  questions[nextIndex].focus();
}
