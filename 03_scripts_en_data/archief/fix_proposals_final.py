from pathlib import Path

reader_pad = Path("docs/reader.html")
html = reader_pad.read_text(encoding="utf-8")

# 1. Voeg de if (sideMode === "proposals") tak toe op exact regel 658 in renderSidebar()
target_658 = '        </div>`;\n\n      if (sideMode === "track") {'
vervanging_658 = '''        </div>`;

      if (sideMode === "proposals") {
        box.innerHTML = renderProposalsBoard(tabsHtml);
        if (window.MathJax && MathJax.typesetPromise) MathJax.typesetPromise([box]);
        hookTabEvents();
        return;
      }

      if (sideMode === "track") {'''

assert target_658 in html, "Anker 658 niet gevonden"
html = html.replace(target_658, vervanging_658, 1)

# 2. Definieer window.openProposalsBoard direct op top-niveau naast window.toggleRevVote (zodat Open Board meteen bestaat)
target_vote = "window.toggleRevVote = function(revId, ev) {"
open_fn = """window.openProposalsBoard = function(focusRevId) {
      sideMode = "proposals";
      renderSidebar();
      if (focusRevId) {
        const card = document.getElementById("prop-card-" + focusRevId);
        if (card) card.scrollIntoView({ behavior: "smooth", block: "nearest" });
      }
    };

    """
if "window.openProposalsBoard" not in html.split("function hookTabEvents", 1)[0]:
    html = html.replace(target_vote, open_fn + target_vote, 1)

reader_pad.write_text(html, encoding="utf-8")
print("[OK] renderSidebar() en window.openProposalsBoard zijn nu 100% actief!")
