import hashlib
import json
import re
from pathlib import Path

work_dir = Path("02_volume_of_number/werkversie_v2")
tex_dir = work_dir / "TeX_files"
foundation_dir = Path("docs/works/V2-VON/foundation")
assets_dir = foundation_dir / "assets"
out_manifest = foundation_dir / "manifest.json"
ann_path = Path("docs/works/V2-VON/reviews/annotations.json")

bestanden = [
    ("preface.tex", "PREF"),
    ("chapter01.tex", "C01"),
    ("chapter02.tex", "C02"),
    ("chapter03.tex", "C03"),
    ("chapter04.tex", "C04"),
    ("chapter05.tex", "C05"),
    ("chapter06.tex", "C06"),
    ("chapter07.tex", "C07"),
    ("chapter08.tex", "C08"),
    ("chapter09.tex", "C09"),
    ("companion_guide.tex", "APP"),
]

# 1. Lees alle .aux-bestanden recursief voor echte nummers
aux_labels = {}
for aux_file in work_dir.rglob("*.aux"):
    aux_txt = aux_file.read_text(encoding="utf-8", errors="ignore")
    for m in re.finditer(r"\\newlabel\{([^}]+)\}\{\{([^}]*)\}", aux_txt):
        aux_labels[m.group(1)] = m.group(2)

# Bewaar koppeling van oude manifest-ID's -> plaatjes en annotaties voor migratie
oude_manifest = json.loads(out_manifest.read_text(encoding="utf-8")) if out_manifest.exists() else {"parts": {}}
oude_parts = oude_manifest.get("parts", {})

def kort_hash(tekst: str) -> str:
    basis = re.sub(r"[^a-z0-9]", "", tekst.lower())[:60]
    return hashlib.sha1(basis.encode("utf-8")).hexdigest()[:4]

def schoon_label_id(prefix: str, lbl, fallback_nr: int) -> str:
    if lbl:
        slug = re.sub(r"^(?:fig|tab|eq|sec|subsec):", "", lbl)
        slug = re.sub(r"[^a-zA-Z0-9_-]", "", slug)
        return f"{prefix}-{slug}"
    return f"{prefix}-{fallback_nr:02d}"

def vervang_commando(tekst: str, cmd: str, formatter) -> str:
    patroon = "\\" + cmd + "{"
    while patroon in tekst:
        idx = tekst.find(patroon)
        start = idx + len(patroon)
        diepte, i = 1, start
        while i < len(tekst) and diepte > 0:
            if tekst[i] == "{": diepte += 1
            elif tekst[i] == "}": diepte -= 1
            i += 1
        if diepte == 0:
            tekst = tekst[:idx] + formatter(tekst[start:i - 1]) + tekst[i:]
        else:
            break
    return tekst

def vervang_href(tekst: str) -> str:
    patroon = r"\href{"
    while patroon in tekst:
        idx = tekst.find(patroon)
        s1 = idx + len(patroon)
        d, i = 1, s1
        while i < len(tekst) and d > 0:
            if tekst[i] == "{": d += 1
            elif tekst[i] == "}": d -= 1
            i += 1
        url = tekst[s1:i - 1]
        if i < len(tekst) and tekst[i] == "{":
            s2 = i + 1
            d, j = 1, s2
            while j < len(tekst) and d > 0:
                if tekst[j] == "{": d += 1
                elif tekst[j] == "}": d -= 1
                j += 1
            tekst = tekst[:idx] + f'<a href="{url}" target="_blank" rel="noopener">{tekst[s2:j - 1]}</a>' + tekst[j:]
        else:
            break
    return tekst

def zet_lijsten_om(tekst: str) -> str:
    def vervang_lijst(match):
        omgeving = match.group(1)
        inhoud = match.group(2)
        tag = "ol" if omgeving == "enumerate" else "ul"
        items = re.split(r"\\item(?:\[([^\]]*)\])?\s*", inhoud)
        li_html = []
        # items[0] is eventuele tekst vóór het eerste \item (meestal leeg)
        idx = 1
        while idx < len(items):
            opt_label = items[idx]
            item_tekst = items[idx + 1].strip() if idx + 1 < len(items) else ""
            if item_tekst:
                prefix = f"<strong>{opt_label}</strong> " if opt_label else ""
                li_html.append(f"<li style=\"margin-bottom:0.35rem;\">{prefix}{item_tekst}</li>")
            idx += 2
        return f"<{tag} style=\"margin:0.5rem 0 0.5rem 1.35rem; padding:0;\">{''.join(li_html)}</{tag}>"

    return re.sub(
        r"\\begin\{(itemize|enumerate)\}([\s\S]*?)\\end\{\1\}",
        vervang_lijst,
        tekst,
    )

def latex_naar_html(tekst: str) -> str:
    tekst = re.sub(r"(?<!\\)%.*", "", tekst).replace(r"\xout{", r"\cancel{")
    tekst = re.sub(r"\$([^$]+)\$", lambda m: "$" + m.group(1).replace("<", " &lt; ").replace(">", " &gt; ") + "$", tekst)
    tekst = vervang_href(tekst)
    tekst = vervang_commando(tekst, "textbf", lambda s: f"<strong>{s}</strong>")
    tekst = vervang_commando(tekst, "textit", lambda s: f"<em>{s}</em>")
    tekst = vervang_commando(tekst, "emph", lambda s: f"<em>{s}</em>")
    tekst = vervang_commando(tekst, "texttt", lambda s: f"<code>{s}</code>")
    tekst = vervang_commando(tekst, "sout", lambda s: f"<del>{s}</del>")
    tekst = vervang_commando(tekst, "footnote", lambda s: f' <span class="fn-note">[Note: {s}]</span>')

    def repl_ref(m, haakjes=False):
        lbl = m.group(1)
        num = aux_labels.get(lbl, "?")
        badge = f'<span class="ref-badge" data-label="{lbl}" title="{lbl}">{num}</span>'
        return f"({badge})" if haakjes else badge

    tekst = re.sub(r",?\s*(?:on\s+)?page(?:~|\s|\\,)*\\pageref\{[^}]+\}", "", tekst)
    tekst = re.sub(r"\\pageref\{[^}]+\}", "", tekst)
    tekst = re.sub(r"\\eqref\{([^}]+)\}", lambda m: repl_ref(m, True), tekst)
    tekst = re.sub(r"\\ref\{([^}]+)\}", lambda m: repl_ref(m, False), tekst)

    tekst = tekst.replace("---", "&mdash;").replace("--", "&ndash;")
    tekst = tekst.replace("``", "&ldquo;").replace("''", "&rdquo;")
    tekst = tekst.replace(r"\%", "%").replace(r"\&", "&").replace(r"\S ", "§").replace(r"\S", "§")
    tekst = zet_lijsten_om(tekst)
    tekst = tekst.replace("~", " ")
    tekst = re.sub(r"\\\\\s*", " ", tekst)
    delen = re.split(r"(\$\$[\s\S]*?\$\$|\$[^$]+\$)", tekst)
    for idx in range(0, len(delen), 2):
        delen[idx] = re.sub(r"(?<!\\)\\,(?!\d)", " ", delen[idx])
    tekst = "".join(delen)
    tekst = re.sub(r"\\(?:begin|end)\{(?:quote|itemize|enumerate|center|figure|tikzpicture|table|tabular)\}", "", tekst)
    tekst = re.sub(r"\\(?:item|centering|noindent|hline|toprule|bottomrule|midrule)\b", "", tekst)
    tekst = re.sub(r"\\label\{[^}]+\}", "", tekst)
    return re.sub(r"\s+", " ", tekst).strip()

manifest = {
    "workID": "V2-VON",
    "title": "On the Volume of Number, Zeta Zeros and Particle Repulsion",
    "foundation_version": "1.0",
    "status": "frozen_for_review",
    "chapters": [],
    "parts": {}
}

token_re = re.compile(
    r"(\\chapter\*?\{[^}]+\}|"
    r"\\section\*?\{[^}]+\}|"
    r"\\subsection\*?\{[^}]+\}|"
    r"\\begin\{figure\}.*?\\end\{figure\}|"
    r"\\begin\{table\}.*?\\end\{table\}|"
    r"\\begin\{equation\}.*?\\end\{equation\})",
    re.DOTALL
)

id_migratie = {}  # oud_pid -> nieuw_pid

for fname, c_code in bestanden:
    fpath = tex_dir / fname
    if not fpath.exists():
        continue

    raw_orig = fpath.read_text(encoding="utf-8")
    ch_match = re.search(r"\\chapter\*?\{([^}]+)\}", raw_orig)
    ch_title = latex_naar_html(ch_match.group(1)) if ch_match else fname

    sec_nr = fig_nr = tab_nr = eq_nr = 0
    cur_sec_id = f"V2-{c_code}-S00"
    manifest["chapters"].append({"code": c_code, "file": fname, "title": ch_title})

    for brok in token_re.split(raw_orig):
        b = brok.strip()
        if not b or b.startswith("\\chapter") or b.startswith("\\addcontentsline"):
            continue

        sec_m = re.match(r"\\(?:sub)?section\*?\{([^}]+)\}", b)
        if sec_m:
            sec_nr += 1
            lbl = re.search(r"\\label\{([^}]+)\}", b)
            cur_sec_id = schoon_label_id(f"V2-{c_code}-S", lbl.group(1) if lbl else None, sec_nr)
            manifest["parts"][cur_sec_id] = {
                "type": "section",
                "chapter": c_code,
                "title": latex_naar_html(sec_m.group(1)),
                "source_file": fname
            }
            continue

        if b.startswith(r"\begin{figure}"):
            fig_nr += 1
            lbl = re.search(r"\\label\{([^}]+)\}", b)
            lbl_str = lbl.group(1) if lbl else None
            pid = schoon_label_id(f"V2-{c_code}-F", lbl_str, fig_nr)
            oud_pid = f"V2-{c_code}-F{fig_nr:02d}"
            id_migratie[oud_pid] = pid

            # Zoek bestaand handmatig bijgesneden plaatje zonder te overschrijven
            bestaande_img = None
            for kandidaat in (f"{pid}.png", f"{oud_pid}.png"):
                if (assets_dir / kandidaat).exists():
                    bestaande_img = f"works/V2-VON/foundation/assets/{kandidaat}"
                    break

            cap_html = f"Figure {aux_labels.get(lbl_str, fig_nr)}"
            if r"\caption{" in b:
                tmp = vervang_commando(b, "caption", lambda s: f"@@CAP@@{s}@@ENDCAP@@")
                cm = re.search(r"@@CAP@@(.*?)@@ENDCAP@@", tmp, re.DOTALL)
                if cm:
                    cap_html = latex_naar_html(cm.group(1))

            manifest["parts"][pid] = {
                "type": "figure",
                "chapter": c_code,
                "section": cur_sec_id,
                "number": aux_labels.get(lbl_str, str(fig_nr)),
                "caption": cap_html,
                "latex_label": lbl_str,
                "rendered_img": bestaande_img,
                "source_file": fname
            }
            continue

        if b.startswith(r"\begin{table}"):
            tab_nr += 1
            lbl = re.search(r"\\label\{([^}]+)\}", b)
            lbl_str = lbl.group(1) if lbl else None
            pid = schoon_label_id(f"V2-{c_code}-T", lbl_str, tab_nr)
            oud_pid = f"V2-{c_code}-T{tab_nr:02d}"
            id_migratie[oud_pid] = pid

            bestaande_img = None
            for kandidaat in (f"{pid}.png", f"{oud_pid}.png"):
                if (assets_dir / kandidaat).exists():
                    bestaande_img = f"works/V2-VON/foundation/assets/{kandidaat}"
                    break

            cap_html = f"Table {aux_labels.get(lbl_str, tab_nr)}"
            if r"\caption{" in b:
                tmp = vervang_commando(b, "caption", lambda s: f"@@CAP@@{s}@@ENDCAP@@")
                cm = re.search(r"@@CAP@@(.*?)@@ENDCAP@@", tmp, re.DOTALL)
                if cm:
                    cap_html = latex_naar_html(cm.group(1))

            manifest["parts"][pid] = {
                "type": "table",
                "chapter": c_code,
                "section": cur_sec_id,
                "number": aux_labels.get(lbl_str, str(tab_nr)),
                "caption": cap_html,
                "latex_label": lbl_str,
                "rendered_img": bestaande_img,
                "source_file": fname
            }
            continue

        if b.startswith(r"\begin{equation}"):
            eq_nr += 1
            lbl = re.search(r"\\label\{([^}]+)\}", b)
            lbl_str = lbl.group(1) if lbl else None
            pid = schoon_label_id(f"V2-{c_code}-E", lbl_str, eq_nr)
            id_migratie[f"V2-{c_code}-E{eq_nr:02d}"] = pid
            eq_body = re.sub(r"\\begin\{equation\}|\\end\{equation\}|\\label\{[^}]+\}", "", b).strip()
            eq_body = re.sub(r",?\s*(?:on\s+)?page(?:~|\s|\\,)*\\pageref\{[^}]+\}", "", eq_body)
            eq_body = re.sub(r"\\ref\{([^}]+)\}", lambda m: aux_labels.get(m.group(1), "?"), eq_body)
            eq_refs = re.findall(r"\\ref\{([^}]+)\}", b)
            manifest["parts"][pid] = {
                "type": "equation",
                "refs": eq_refs,
                "chapter": c_code,
                "section": cur_sec_id,
                "number": aux_labels.get(lbl_str, str(eq_nr)),
                "latex": eq_body,
                "latex_label": lbl_str,
                "source_file": fname
            }
            continue

        # Alinea's splitsen + inhouds-hash (of handmatige % @partID: naam)
        b_clean = re.sub(r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}", "", b, flags=re.DOTALL)
        for alinea in re.split(r"\n\s*\n", b_clean):
            if any(k in alinea for k in (r"\draw", r"\filldraw", r"\node", r"\coordinate", r"\tkz")):
                continue
            custom_m = re.search(r"%\s*@partID:\s*([a-zA-Z0-9_-]+)", alinea)
            clean_p = latex_naar_html(alinea)
            if len(clean_p) > 25 and not clean_p.startswith("\\"):
                tag = custom_m.group(1) if custom_m else kort_hash(clean_p)
                pid = f"V2-{c_code}-P-{tag}"
                # Voorkom botsing bij identieke beginwoorden
                teller = 2
                basis_pid = pid
                while pid in manifest["parts"]:
                    pid = f"{basis_pid}-{teller}"
                    teller += 1

                # Zoek of deze tekst onder een oude P01.. ID al in annotations stond
                for oud_k, oud_v in oude_parts.items():
                    if oud_v.get("type") == "paragraph" and oud_v.get("text", "")[:45] == clean_p[:45]:
                        id_migratie[oud_k] = pid

                manifest["parts"][pid] = {
                    "type": "paragraph",
                    "chapter": c_code,
                    "section": cur_sec_id,
                    "text": clean_p,
                    "source_file": fname
                }

# 2. Migreer bestaande annotations.json automatisch naar de nieuwe verschuivingsvrije ID's
if ann_path.exists():
    ann_data = json.loads(ann_path.read_text(encoding="utf-8"))
    oude_ann = ann_data.get("annotations", {})
    nieuwe_ann = {}
    for k, v in oude_ann.items():
        nieuwe_k = id_migratie.get(k, k)
        v.setdefault("foundation_version", "1.0")
        v.setdefault("status", "open")
        nieuwe_ann[nieuwe_k] = v
    ann_data["foundation_version"] = "1.0"
    ann_data["annotations"] = nieuwe_ann
    ann_path.write_text(json.dumps(ann_data, indent=2, ensure_ascii=False), encoding="utf-8")


# --- Zorg dat 'Open Mathematical Questions' een eigen hoofdstuk (OMQ) + 5 losse onderdelen krijgt ---
cg_pad = tex_dir / "companion_guide.tex"
if cg_pad.exists():
    cg_txt = cg_pad.read_text(encoding="utf-8")
    marker = r"\section*{Open Mathematical Questions: Roadmap Toward a Rigorous Hypothesis}"
    if marker in cg_txt:
        # Verwijder eventuele losse titel-part uit APP
        for k in list(manifest["parts"].keys()):
            if k.startswith("V2-APP-") and "Open Mathematical Questions" in str(manifest["parts"][k].get("title", "")):
                del manifest["parts"][k]

        if not any(c["code"] == "OMQ" for c in manifest["chapters"]):
            manifest["chapters"].append({
                "code": "OMQ",
                "title": "Open Mathematical Questions",
                "file": "companion_guide.tex"
            })

        omq_deel = cg_txt.split(marker, 1)[1]
        omq_deel = re.sub(r"\\addcontentsline\{toc\}\{section\}\{[^}]+\}", "", omq_deel).strip()

        # Splits in intro-alinea + de 5 losse \item-vragen uit \begin{enumerate}
        m_enum = re.search(r"\\begin\{enumerate\}([\s\S]*?)\\end\{enumerate\}", omq_deel)
        blokken_omq = []
        if m_enum:
            intro = omq_deel[:m_enum.start()].strip()
            if intro:
                blokken_omq.append(intro)
            raw_items = re.split(r"\\item\s+", m_enum.group(1).strip())
            nr = 1
            for it in raw_items:
                it_clean = it.strip()
                if it_clean:
                    blokken_omq.append(f"<strong>{nr}.</strong> " + it_clean)
                    nr += 1
        else:
            blokken_omq.append(omq_deel)

        for ruw_b in blokken_omq:
            html_b = latex_naar_html(ruw_b)
            h = kort_hash(html_b)
            pid = f"V2-OMQ-P-{h}"
            manifest["parts"][pid] = {
                "type": "paragraph",
                "chapter": "OMQ",
                "section": None,
                "source_file": "companion_guide.tex",
                "text": html_b
            }

out_manifest.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
print(f"Sync voltooid! {len(manifest['parts'])} verschuivingsvrije parts in manifest.json; handmatige plaatjes behouden.")