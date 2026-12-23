from pathlib import Path

reader_pad = Path("docs/reader.html")
r_html = reader_pad.read_text(encoding="utf-8")

oude_blok = """    window.addEventListener("load", () => {
      const h = window.location.hash ? window.location.hash.replace(/^#/, "").trim() : "";
      if (h && typeof openAnchoredPart === "function") {
        setTimeout(() => openAnchoredPart(h), 350);
      }
    });"""

nieuwe_blok = """    window.addEventListener("load", () => {
      const h = window.location.hash ? window.location.hash.replace(/^#/, "").trim() : "";
      if (!h) return;
      let tries = 0;
      const timer = setInterval(() => {
        tries++;
        const ready = document.querySelector("aside button, aside a, aside li, .chapter-item, .ch-btn, [data-ch], [data-chapter]");
        if (ready && typeof openAnchoredPart === "function") {
          clearInterval(timer);
          openAnchoredPart(h);
        } else if (tries > 35) {
          clearInterval(timer);
        }
      }, 150);
    });"""

assert oude_blok in r_html, "Kon het vorige load-blok niet vinden in docs/reader.html"
r_html = r_html.replace(oude_blok, nieuwe_blok, 1)
reader_pad.write_text(r_html, encoding="utf-8")
print("[OK] Dynamische deeplink-wachtlus geïnstalleerd in docs/reader.html!")
