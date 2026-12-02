# Sources

Each entry: identity check, what was inspected, and the limits of the use.

- **schonfinkel1924.** Crossref record matches (Math. Ann. 92(3-4), 305-316, 1924). Original German not read; content taken from the translation below. Title carries `language: de`.
- **vanheijenoort1967.** Read the translation with Quine's introduction from an author-hosted course PDF of the reprint (pages 355-366). Used for the C and S equations (pp. 361-362), the J reduction (p. 366) and Quine's remark on set theory (p. 357). Book identity checked in OpenLibrary (van Heijenoort, 1967).
- **curry1930.** Crossref record matches. Not read; cited for the formal development of combinatory logic.
- **curryfeys1958.** Identity from OpenLibrary and Bellot's reference list ("with two sections by W. Craig"). Not inspected. Craig's theorem is attributed through Bellot's extract.
- **bellot1985.** Crossref matches. Read the publisher's first-page extract only: definitions, theorem statement, Lemma 1 and its first proof line, and the reference list. The extension in Theorem A is ours and does not rely on the unread remainder.
- **barendregt1984.** OpenLibrary edition record (revised edition, North-Holland, 1984, Studies in Logic 103, ISBN 0444875085). Not inspected; cited for standard content.
- **hindley2008.** Crossref matches; abstract read. Cited for bracket abstraction and representability, which are standard; no locator claimed.
- **brodadamas1997.** Crossref matches; abstract read.
- **fokker1992.** Crossref matches; abstract read. The formula for X comes from Barker's page, which quotes Fokker; the two reductions were checked in the recorded run.
- **barker2001.** Internet Archive capture of 15 December 2002 read (section 1). No DOI; issued year set to the capture year 2002, since the page is undated apart from a March 2002 update note.
- **goldberg2001.** BRICS report PDF read (abstract, Example 3.3, section 4).
- **dauchet1989, dauchet1992.** Crossref records match. Full texts not accessible here. Cited in prose for the well-known one-rule simulation and the undecidability of one-rule termination; no source claim is bound. The rule analysed in Proposition B is stated in full in the paper, following the transcription in the seed notes, and Proposition B is proved for that stated rule. Whether the transcription matches Dauchet's figures in every detail is an open verification item.
- **waldmann2000.** Crossref matches; abstract read.
- **statman2000.** Crossref matches; not read. Cited only together with the open-problem page that points to it.
- **rtaloop96, rtaloop97.** Problem source files read on the RTA List of Open Problems site. The list may lag the literature; no search for later resolutions was made beyond the list.
- **cook2004.** The Crossref record for DOI 10.25088/complexsystems.15.1.1 matches title, year, volume and pages but lists an empty first author before Matthew Cook, which the identity checker reads as a mismatch; the DOI is therefore omitted from the bibliography and the entry carries the publisher's abstract URL. Abstract and Figure 2 caption read in the publisher PDF.
- **landauer1961.** Crossref matches; abstract read by OCR of the scanned 2000 reprint.
- **bennett1973.** Crossref matches; abstract read by OCR of a scanned copy.
- **nishida2018.** Crossref matches (JLAMP 94, 128-149, 2018). Read section 3.1 of the author-hosted manuscript: trace terms record rule label, position and the bindings of erased variables (Definition 3); footnote 2 notes that the substitution is the identity for non-erasing rules.
- **abramsky2005.** Crossref matches; abstract read via Semantic Scholar (compositional mapping of functional programs into reversible automata of size linear in the term). Full text not read.
- **bennett1989.** Crossref matches; abstract read in the Crossref record (reversible simulation in time O(T^(1+eps)) and space O(S log T)).
- **lange2000.** Crossref matches; abstract and introduction of the public preprint read (reversible simulation of S(n)-space machines in space S(n)).
- **lloyd2000.** Crossref matches the Nature article; the arXiv preprint quant-ph/9908043 was read. Numbers from Lloyd are not quoted in the paper.

No reference title contains an arrow or other glyph missing from Palatino.

Revision 1 (December 2026) added the four entries above after the referee pointed to the reversible-rewriting and time-space literature.

Seed material (chats/seed) was used as leads only. Seed checks performed: four of the five seed Lean files compile under Lean 4.15.0; CurryObstruction.lean fails under 4.15.0 (an elaboration difference for the `▸` notation) and compiles under Lean 4.36.0. The seed's Dauchet example numbers (initial size 23, size 71 after one rewrite, closed form 2t^2+42t+29 from t = 2, halting after n+1 rewrites) were reproduced independently by the recorded run.
