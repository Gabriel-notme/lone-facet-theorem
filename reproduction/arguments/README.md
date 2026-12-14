# Mathematical documentation of the verifiers

These are reference notes for individual calculations. For direct reading, open [Principles](principles.pdf), [Registers](registers.pdf), [Front](front.pdf), [Ordinary](ordinary.pdf), [Marked](marked.pdf) or [Arms](arms.pdf). The article is the single file built from `main.tex` in the manuscript sources. The documents here expand the hypotheses, formulas, geometric regions, integer bounds, exceptional cases and implementation details used by the programs. They have their own joint numbering, independent of the article.

| Read this file | Content | Article |
|---|---|---|
| [principles.tex](principles.tex), Sections 1–5 | Polar comparisons and perturbation, the complete four-edge family, centroid weights, bounds on central sections, and the two-sided test with interpolation | Sections 2–6 |
| [registers.tex](registers.tex), Sections 6–7 and Appendix E | Orbit counting, data sets, proof obligations for subdivisions, repairs of earlier tests, verification levels | Sections 7 and 9 |
| [front.tex](front.tex), Appendix A | Initial domain and ordinary reductions through register 59 | Section 7.1 |
| [ordinary.tex](ordinary.tex), Appendix B | Further ordinary exclusions, passage to maximizing parents, tests for comparison changes | Section 7.2 |
| [marked.tex](marked.tex), Appendix C | Marked paths, the 147 groups of exclusions and the last ten orbits | Section 7.3 |
| [arms.tex](arms.tex), Appendix D | Five pairs of paths, geometry of the charts, terminal bounds, weights and scores | Section 8 |

Compile any one source from this directory with XeLaTeX twice, or with Tectonic, for example `tectonic arms.tex`. The two diagrams used by `principles.tex` are included in `figures`. Each source carries the numerical labels it needs from the other files. No auxiliary files from the article are needed. The preamble switches off hyperlinks across separate PDFs. The public source numbering is stable as delivered. If editing these notes, regenerate any external label whose target number changes.

For a first reading, start with the article through Section 6. For a full check, read the general inequalities together with the stated local specializations. Look up the step in the assignment, then the driver and the matching subsection. Tables of signs document the output to check. The executable calculations are also necessary. The [main instructions](../README.md) distinguish a record check, a domain check and a complete arithmetic replay.
