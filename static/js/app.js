const $ = id => document.getElementById(id);
document.querySelectorAll("time").forEach(t => t.textContent = new Date(t.dateTime).toLocaleString());
document.querySelectorAll("[data-confirm]").forEach(f =>
  f.addEventListener("submit", e => { if (!confirm(f.dataset.confirm)) e.preventDefault(); }));
document.querySelectorAll("[data-copy]").forEach(b => b.addEventListener("click", async () => {
  await navigator.clipboard.writeText($(b.dataset.copy).textContent);
  b.textContent = "Copied";
}));

if ($("up")) {
  const file = $("file"), drop = $("drop");
  const fail = msg => { $("err").textContent = msg; $("err").hidden = false; };
  const show = () => {
    const f = file.files[0];
    if (f) $("info").textContent = `${f.name} (${(f.size / 1048576).toFixed(2)} MB)`;
  };
  file.addEventListener("change", show);
  ["dragover", "dragleave", "drop"].forEach(type => drop.addEventListener(type, e => {
    e.preventDefault();
    drop.classList.toggle("over", type === "dragover");
    if (type === "drop" && e.dataTransfer.files.length) { file.files = e.dataTransfer.files; show(); }
  }));
  $("up").addEventListener("submit", async e => {
    e.preventDefault();
    $("err").hidden = $("result").hidden = true;
    const f = file.files[0];
    if (!f) return fail("Choose an audio file first.");
    if (f.size > 25 * 1048576) return fail("File is larger than 25 MB.");
    $("go").disabled = true; $("wait").hidden = false;
    try {
      const res = await fetch("/upload", { method: "POST", body: new FormData($("up")) });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error);
      $("text").textContent = data.text;
      $("dl").href = `/transcript/${data.id}/download`;
      $("result").hidden = false;
    } catch (err) {
      fail(err.message || "Upload failed. Refresh the page and try again.");
    } finally {
      $("go").disabled = false; $("wait").hidden = true;
    }
  });
}
