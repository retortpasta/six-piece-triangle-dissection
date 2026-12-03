# Two triangles at dissection distance six

**Yusuke Saito** · 3 December 2026 · Research note, not peer reviewed  
[Illustrated paper (PDF)](paper/main.pdf) · [日本語解説](README.ja.md) · [Exact verifier](verify.py)

**Six pieces are necessary and sufficient** to turn the triangle with vertices $(0,0),(2000,0),(0,1)$ into the one with vertices $(0,0),(6000,-1),(8000,-1)$. Both triangles have area 1000. This realizes the prescribed minimum six in Nandakumar R.'s 2020 triangle dissection question. [Original question](https://mathoverflow.net/questions/350735/on-dissecting-a-triangle-into-another-triangle)

![The six numbered pieces in the source and target triangles. Vertical distances are exaggerated by a factor of 2000 to make the cuts visible.](figures/dissection.png)

## The construction

In the integer coordinates above, draw five segments from the short vertical leg to the hypotenuse.

| From | To |
|---|---|
| $(0,1/4)$ | $(2000,0)$ |
| $(0,1/3)$ | $(2000,0)$ |
| $(0,1/2)$ | $(4000/3,1/3)$ |
| $(0,2/3)$ | $(1000,1/2)$ |
| $(0,3/4)$ | $(2000/3,2/3)$ |

Turn pieces 1, 3 and 5 through 180 degrees about $(1000,0),(2000,0),(3000,0)$, respectively. Translate pieces 2, 4 and 6 by $(2000,-1),(4000,-1),(6000,-1)$, respectively. This gives the displayed target. The figure labels use physical coordinates scaled down uniformly by 2000.

## Why five pieces cannot work

Suppose five pieces tile the target. Order them by their leftmost positions. The first two have access only to the thin left side of the target, because each piece has diameter at most that of the source. Consider the width-20 strip against the source's short vertical leg. The pieces have to carry its entire area. This forces each of the other three pieces to place some point of the strip near the thickest vertical section of the target, at a horizontal coordinate strictly between 5832 and 6056.

Now take the source strip of width 500. Its diameter is less than 502, so those same three pieces must put all their portions of this wider strip in one horizontal interval of length 1228. Vertical sections of the target have length at most one quarter, leaving area at most 307 for those portions combined. Accounting also for the first two pieces gives total available area less than **432.502**. The actual strip has area **437.5**. The contradiction rules out five pieces, including when reflections are allowed. The proof in the paper derives the location and area bounds for every proposed dissection. [Proof and coordinate table](paper/main.pdf)

## Reproduction

Run `python3 verify.py` with Python 3.10 or later to check congruence, coverage, pairwise interior disjointness and the numerical inequalities using exact rational arithmetic. Regenerate the diagram with `python3 figures/make_figure.py` (Inkscape required). With TikZ available, run `pdflatex main.tex` twice inside `paper/` to rebuild the paper. [LaTeX source](paper/main.tex) · [Figure source](figures/make_figure.py)

This note concerns the prescribed minimum six. The earlier examples in this series realize [three](https://github.com/retortpasta/triangle-dissection-distance), [four](https://github.com/retortpasta/four-piece-triangle-dissection) and [five](https://github.com/retortpasta/five-piece-triangle-dissection).

The text and figures use [CC BY 4.0](LICENSE-docs). The verification and figure-generation code use the [MIT License](LICENSE).
