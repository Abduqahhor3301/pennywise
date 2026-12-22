// Pennywise. The pages work through normal links and forms;
// this file adds the parts that react while you type.

// ---------- Money helpers ----------

// "1 800 000" -> 1800000
function toNumber(text) {
  return Number(text.replace(/\D/g, ""));
}

// 1800000 -> "1 800 000"
function toMoney(number) {
  return String(number).replace(/\B(?=(\d{3})+$)/g, " ");
}

// Put spaces into money inputs while typing, and keep the cursor after the same digit.
// One listener on the document also covers inputs that are added later.
document.addEventListener("input", (event) => {
  const input = event.target;
  if (!input.matches("[data-money]")) return;

  const digitsBeforeCursor = input.value.slice(0, input.selectionStart).replace(/\D/g, "").length;
  const digits = input.value.replace(/\D/g, "").slice(0, 12);
  input.value = digits === "" ? "" : toMoney(Number(digits));

  let cursor = 0;
  let seen = 0;
  while (seen < digitsBeforeCursor && cursor < input.value.length) {
    if (input.value[cursor] !== " ") seen += 1;
    cursor += 1;
  }
  input.setSelectionRange(cursor, cursor);
});

// ---------- Phone menu ----------

const menuButton = document.querySelector(".menu-button");
menuButton.addEventListener("click", () => {
  const isOpen = document.querySelector("#site-nav").classList.toggle("open");
  menuButton.setAttribute("aria-expanded", isOpen);
  menuButton.setAttribute("aria-label", isOpen ? "Close menu" : "Open menu");
});

// ---------- Ask before deleting ----------

document.querySelectorAll("form[data-confirm]").forEach((form) => {
  form.addEventListener("submit", (event) => {
    if (!confirm(form.dataset.confirm)) event.preventDefault();
  });
});

// ---------- Add or edit an expense ----------

const expenseForm = document.querySelector("#expense-form");
if (expenseForm) {
  const data = expenseForm.dataset;

  function updateExpense() {
    const amount = toNumber(expenseForm.elements.amount.value);
    const inThisMonth = expenseForm.elements.date.value.startsWith(data.month);

    // "Groceries has 680 000 so'm left this month."
    const picked = expenseForm.querySelector("[name=category_id]:checked");
    let categoryText = "";
    if (picked && inThisMonth) {
      const left = Number(picked.dataset.left);
      categoryText = left < 0
        ? `${picked.dataset.name} is already over by ${toMoney(-left)} so'm.`
        : `${picked.dataset.name} has ${toMoney(left)} so'm left in ${data.monthName}.`;
    }
    document.querySelector("#category-left").textContent = categoryText;

    // The "After this expense" card is only on the page when the month has a budget
    if (data.left === "") return;
    document.querySelector("#after-numbers").hidden = !inThisMonth;
    document.querySelector("#after-other-month").hidden = inThisMonth;

    const before = Number(data.left);
    const after = before - amount;
    document.querySelector("#after-label").textContent = after < 0 ? "Over budget this month" : "Left to spend this month";
    document.querySelector("#after-left").textContent = toMoney(Math.abs(after));
    document.querySelector("#after-left").parentElement.classList.toggle("over-text", after < 0);
    document.querySelector("#after-before").textContent = amount > 0 && before >= 0 ? `Down from ${toMoney(before)}` : "";

    const safe = document.querySelector("#after-safe");
    if (safe) {
      // Same rule as the server: split over the days left, rounded down to a whole 1 000
      const days = Math.max(Number(data.daysLeft), 1);
      safe.textContent = toMoney(Math.floor(Math.max(after, 0) / days / 1000) * 1000);
    }
  }

  expenseForm.addEventListener("input", updateExpense);
  updateExpense();
}

// ---------- Budget ----------

const budgetForm = document.querySelector("#budget-form");
if (budgetForm) {
  const limits = document.querySelector("#limits");

  function updateBudget() {
    const toSpend = toNumber(budgetForm.elements.salary.value) - toNumber(budgetForm.elements.savings.value);
    let given = 0;
    limits.querySelectorAll("[data-money]").forEach((input) => { given += toNumber(input.value); });
    const left = toSpend - given;

    const leaves = document.querySelector("#leaves");
    leaves.textContent = toSpend < 0
      ? `That is ${toMoney(-toSpend)} so'm more than your salary`
      : `Leaves ${toMoney(toSpend)} so'm to spend`;
    leaves.classList.toggle("over-text", toSpend < 0);

    const available = Math.max(toSpend, 0);
    document.querySelector("#where").textContent = available ? `Where the ${toMoney(available)} goes` : "Where the money goes";

    const leftToGive = document.querySelector("#left-to-give");
    leftToGive.textContent = left < 0 ? `${toMoney(-left)} so'm too much` : `${toMoney(left)} so'm left to give out`;
    leftToGive.classList.toggle("over-text", left < 0);

    const bar = document.querySelector("#given-bar");
    bar.style.width = given >= available ? (given ? "100%" : "0") : `${(given / available) * 100}%`;
    bar.classList.toggle("over", left < 0);

    document.querySelector("#given-note").textContent =
      `${toMoney(given)} of ${toMoney(available)} given out.` + (left === 0 && given > 0 ? " Every so'm has a job." : "");
  }

  document.querySelector("#add-category").addEventListener("click", () => {
    const copy = document.querySelector("#new-category").content.cloneNode(true);
    limits.append(copy);
    limits.lastElementChild.querySelector(".new-name").focus();
  });

  limits.addEventListener("click", (event) => {
    if (!event.target.matches(".remove")) return;
    event.target.closest(".limit-row").remove();
    updateBudget();
  });

  budgetForm.addEventListener("input", updateBudget);
  updateBudget();
}
