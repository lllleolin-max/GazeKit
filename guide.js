"use strict";

const zh = document.documentElement.lang === "zh-CN";
const message = (english, chinese) => zh ? chinese : english;

for (const button of document.querySelectorAll("[data-copy]")) {
  const field = document.getElementById(button.dataset.copy);
  const label = button.querySelector("span");
  const original = label.textContent;
  const status = document.getElementById(button.getAttribute("aria-describedby"));
  let reset;
  button.hidden = false;
  button.addEventListener("click", async () => {
    clearTimeout(reset);
    try {
      await navigator.clipboard.writeText(field.textContent);
      label.textContent = message("Copied ✓", "已复制 ✓");
      status.textContent = button.dataset.done;
      reset = setTimeout(() => {
        label.textContent = original;
        status.textContent = "";
      }, 3500);
    } catch {
      label.textContent = original;
      field.focus({preventScroll: true});
      const range = document.createRange();
      range.selectNodeContents(field);
      const selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      status.textContent = message(
        "Text selected. Use your device’s Copy command.",
        "已选中文字，请使用设备的复制功能。"
      );
    }
  });
}

const compare = document.getElementById("compare");
if (compare) {
  const result = document.getElementById("share");
  const caption = document.getElementById("caption");
  const original = caption.textContent;
  const languages = [...document.querySelectorAll(".locale a")];
  function show(all) {
    result.textContent = all ? "2 / 5 = 40%" : "2 / 4 = 50%";
    caption.textContent = all
      ? message("Counting the missing sample as a miss changes the answer. Its position is unknown.",
                "把丢失的点也算作未命中，答案就变了。这个点的位置其实未知。")
      : original;
    compare.textContent = all
      ? message("Use valid samples", "只算有效点")
      : message("Include the lost one", "把丢失点也算上");
    compare.dataset.all = String(all);
    for (const link of languages) link.hash = all ? "all" : "";
  }
  compare.hidden = false;
  show(location.hash === "#all");
  compare.addEventListener("click", () => {
    const all = compare.dataset.all !== "true";
    show(all);
    const target = new URL(location.href);
    target.hash = all ? "all" : "";
    history.replaceState(null, "", target);
  });
  window.addEventListener("hashchange", () => show(location.hash === "#all"));
}
