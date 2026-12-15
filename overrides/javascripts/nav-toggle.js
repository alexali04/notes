// Collapse buttons for the left site nav and the right TOC.
// State persists across pages via localStorage.
document$.subscribe(function () {
  const toggles = [
    { cls: "nav-toggle--left",  key: "navHidden", bodyCls: "nav-hidden", open: "‹", closed: "›" },
    { cls: "nav-toggle--right", key: "tocHidden", bodyCls: "toc-hidden", open: "›", closed: "‹" },
  ];

  for (const t of toggles) {
    if (document.querySelector("." + t.cls)) continue;

    const btn = document.createElement("button");
    btn.className = "nav-toggle " + t.cls;
    const sync = () => {
      const hidden = localStorage.getItem(t.key) === "1";
      document.body.classList.toggle(t.bodyCls, hidden);
      btn.textContent = hidden ? t.closed : t.open;
      btn.title = (hidden ? "Show " : "Hide ") + (t.key === "navHidden" ? "navigation" : "table of contents");
    };
    btn.onclick = () => {
      localStorage.setItem(t.key, localStorage.getItem(t.key) === "1" ? "0" : "1");
      sync();
    };
    document.body.appendChild(btn);
    sync();
  }
});
