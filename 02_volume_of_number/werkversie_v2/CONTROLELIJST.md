
Controlelijst "Zuurpruimproef" — Boek 2 (werkversie_v2)


Overkoepelende structuur (main.tex & mappen)

• Twee sporen gescheiden: 2020_archief_onbewerkt bewaard op GitHub; alle aanpassingen staan uitsluitend in werkversie_v2.
• Hoofdstuksplitsing: chapter07.tex gesplitst bij Prime stretching; oude chapter08.tex hernoemd naar chapter09.tex en toegevoegd aan main.tex.
• Externe afbeeldingspaden: Verwijzingen naar ../../../../VON_... in chapter05.tex en chapter07.tex omgezet naar TeX_files/figures/....
• Bijgesneden afbeelding: Dubbele ingebakken caption in Figure 7.7 Geometric Primes and Pair correlation weggehaald.

Hoofdstuk 1 (chapter01.tex) — The Basel problem

• Openingsclaim gematigd: "an answer to the Riemann hypothesis" herformuleerd naar "a geometric ordering model for the distribution of the non-trivial zeta zeros".
• Som- en productgrenzen: \sum_{n=1}^{\infty} en \prod_{p \in \mathbb{P}} voorzien van ondergrenzen; dubbele 1 \times vooraan het Euler-product verwijderd.
• Spanning \(\mathbb{Q}\) vs. \(\mathbb{R}\) (§1.4): Duidelijk gemaakt dat rationele partiële sommen naar een transcendente limiet \(\frac{\pi^2}{6} \in \mathbb{R}\) convergeren, en dat de reeks wordt benaderd als weerspiegeling van een onderliggend geometrisch principe (first principles).
• Taal & opmaak: St. Petersburg, zeta zeros, Figure~\ref{...}.

Hoofdstuk 2 (chapter02.tex) — The spatial aspect of zeta

• Tabel 2.2 gecorrigeerd: Rekenfoutje bij \(s = 4\) hersteld (5.80276198 \(\rightarrow \) 5.805276198), onbepaalde vorm \frac{\pi^\infty}{\infty} vervangen door \lim_{s\to\infty}\zeta(s)=1, en tabelbreedte (\small + 3pt) binnen de paginamarge gebracht.
• Notatie & subscripts: <= en >= vervangen door \le en \ge; r_{end}3=2 gecorrigeerd naar r_{end}=2; vergelijking (2.24) vereenvoudigd tot \frac{2\pi}{x_{2\pi}}.
• Toelichting bij §2.4.2: Expliciet onderscheid tussen algebraïsche machtsverheffing (\(r^{3}\)) en fysische 3D-ruimte, inclusief jouw slotzin ("who or what cubed that value?").
• Methodologische noot onder Tabel 2.2: Openlijk benoemd dat de schaalstappen algebraïsche tautologieën zijn bedoeld als geometrische her-ijking, plus reflectie op verkennend rekenwerk vs. wiskundige kritiek.
• Taal & dubbele tekst: Dubbel Wikipedia-citaat in §2.4 verwijderd; prove, underlying, common ratios hersteld.

Hoofdstuk 3 (chapter03.tex) — The primorial function

• 4-decimalen resonantie (\(\Delta P_s\)): Eerlijk vermeld dat \(\lim_{n\to\infty}\Delta P_s = 1.002660989\dots\) en \sqrt{\qc} = 1.002651310\dots tot op 4 decimalen overeenkomen (\(\Delta \approx 9.68 \times 10^{-6}\)).
• Cantor & aftelbaarheid: Overaftelbaarheid van \(\mathbb{R}\) erkend en jouw kader neergezet als operationeel meet- en projectierooster (q \in \mathbb{Q} \leftrightarrow q\qc \in \qc\mathbb{Q} \subset \mathbb{R}) i.p.v. \(\mathbb{Q} = \mathbb{R}\).
• Zelfverklarende figuren: Bijschriften uitgebreid voor Figure 3.1 t/m Figure 3.4 (inclusief uitleg van de Vesica Piscis-passerconstructie voor \(60^{\circ }\)).
• Taal: up to, stepwise, leapfrogging, an intimate, hypothesis.

Hoofdstuk 4 (chapter04.tex) — The Triangular numbers

• \(\zeta(1) \equiv \frac{\pi^2}{4}\) verduidelijkt: Expliciet benoemd als de geometrische verzadigingsgrens (\(A_\square = \frac{1}{4}\pi^2\)) van kwadrant III en niet als de som van de divergente harmonische reeks.
• Continue diagonaalprojectie (\(a = \sqrt{2A}\)): Uitleg toegevoegd waarom niet-gehele oppervlaktes \(A\) via een gelijkbenige rechthoekige driehoek (\(A = \frac{1}{2}a^2\)) op continue \((x,y)\)-coördinaten worden afgebeeld.
• Formule- & symboolherstel: a=\sqrt{A_\Delta}=\sqrt{2(1/4)}=\sqrt{2}^{-1} in §4.5.1 rechtgezet; ASCII-pijlen → binnen \text{...} opgeruimd; SI-notatie 10^{-34}\;\mathrm{J\cdot s} toegepast.
• Zelfverklarende figuren & tabellen: Bijschriften uitgebreid voor Figure 4.1 t/m Figure 4.7 (inclusief \(\frac{1}{8} + \frac{1}{24} + \frac{1}{12} = \frac{1}{4}\)); Continuous projection plane en other than 2 gecorrigeerd.

Hoofdstuk 5 (chapter05.tex) — Chords

• Taalgebruik geprofessionaliseerd: "abuse the Pythagorean theorem" vervangen door "projective re-indexing of the right triangle's orthogonal legs".
• Reken- & straalverhouding rechtgezet: Groeifactor van \(\overline{BC}=1\) naar \(\overline{BD}=\frac{\sqrt{5}}{2}\) gecorrigeerd naar \(3:5\) (\(1\frac{2}{3}\)); onderscheid tussen het \(8\pi^2\)-vlak (\(r = \sqrt{2\pi}\)) en één \(270^{\circ }\)-octant (\(r = \sqrt{2}^{-1}\)) helder gemaakt.
• Zelfverklarende figuren & notatie: \cos, \sin, \arctan en \le netjes opgemaakt; losse dubbele kopregel boven Figure 5.8 weggehaald; bijschriften voor Figure 5.1 t/m Figure 5.8 uitgebreid.

Hoofdstuk 6 (chapter06.tex) — A cartesian M-brane mono surface

• Oppervlakte- vs. hoeknotatie: A = \angle AFG = \frac{1}{2} gecorrigeerd naar A_{\triangle AFG} = \frac{1}{2}; gebroken sectiereferentie vervangen door Section~4.8.
• Goniometrische notatie & opmaak: \cos(\arctan(\frac{1}{3})) en \sin(\arctan(\frac{1}{3})) rechtop gezet; losse dubbele kopregel boven Figure 6.5 verwijderd.
• Zelfverklarende figuren: Bijschriften uitgebreid voor Figure 6.1 t/m Figure 6.6 (inclusief de sexagesimale verdeling \(\frac{9}{60} + \frac{1}{60} = \frac{1}{6}\)).
• Taal: vice versa, cannot, an equilibrium, an integrated slotting mechanism.

Hoofdstuk 7 (chapter07.tex) — Quadrature Geometric Framework

• Positionering \(\zeta \)-nulpunten: Claim "QED for the Riemann hypothesis" vervangen door "geometric ordering model" langs de kritieke lijn \(\operatorname{Re}(s) = \frac{1}{2}\).
• Reken- & tekenherstel: In §7.2.2 A_{\triangle} = 0.54 (\(T_n = 100 \times 0.54 = 54\)) rechtgezet; in §7.7.4 het minteken bij \(Z_5 = (-0.5989176875, -1.037355864)\) gelijkgetrokken met Tabel 7.5.
• Kruisverwijzingen & figuren: Alle [eq:...]-placeholders gekoppeld aan echte \label-nummers; dubbele backslashes bij \sin/\cos opgelost; zelfverklarende bijschriften toegevoegd.

Hoofdstuk 8 (chapter08.tex) — Prime stretching in the projection plane

• Zelfstandig hoofdstuk: Losgemaakt uit het oude Hoofdstuk 7 zodat de opbouw evenwichtig is.
• Verwijzingen & uitlijning: Figure~\ref{fig:primerhytmintheplane} gekoppeld aan het juiste plot (priemgetallen 7 en 11); \centering toegevoegd bij Figure 8.6; referenties naar Section~4.8 en Equation~\eqref{eq:surface-2-area-beauty} hersteld.
• Eenheden & tekst: Hoekverhouding \(\frac{288^\circ}{180^\circ} = 1.6 = 10 \times \frac{1}{2.5^2}\) (dimensieloos) rechtgezet; radiale stapgrootte \(50 \times 0.16 = 8\) verduidelijkt; numerologische uitstapjes rond \(828^{\circ }\) en \(e\) verplaatst naar een voetnoot; alle 8 losse dubbele kopregels boven de figuren opgeruimd.

Hoofdstuk 9 (chapter09.tex) — Spectrum of volume + Epiloog

• Notatieherstel: \lfloor \dots \rfloor bij de rest modulo 1 vervangen door \operatorname{frac}\!\left(\dots\right); \prod(n) vervangen door \pi(n); ontbrekende $-tekens bij D_1 = 2\times 3 = 6$ and $D_0 = \dots hersteld; losse dubbele kopregels opgeruimd.
• Nieuwe Epiloog toegevoegd: Epilogue: The Pinched Nozzle, Bulk Resonance, and Large Numbers sluit het boek af door Tabel 4.2, Figure 5.8 (M-brane spiraal), bulk-resonantie/deeltjesstabiliteit en Dirac's Large Numbers Hypothesis (\(10^{40} / 10^{80}\)) samen te brengen