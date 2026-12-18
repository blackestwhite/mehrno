# Sources and attribution

Mehrno is a derivative typeface. Its starting font is **Noto Naskh Arabic 2.021**. The project keeps its OpenType shaping, much of its drawing, and the supporting Latin design. It adds compatible master drawings for Persian forms, dots, digits and related glyphs, changes proportions and mark positioning, and extends the character set. Mitra was a visual reference. No Mitra font data is distributed here.

The original Noto Naskh Arabic design credits include the Monotype Design Team, David Williams, Mohamad Dakak, Nizar Qandah and Khaled Hosny. Thank you to the Noto contributors and to the authors of Vazirmatn for their work on open typography.

All upstream binaries are unmodified and pinned to the same [Google Fonts revision](https://github.com/google/fonts/tree/ad2e6647e3d97ad5a8b6b5f95042f99161af5915/ofl). The build checks their SHA-256 digests before using them.

| File | Project | Purpose |
| --- | --- | --- |
| [upstream.ttf](sources/upstream.ttf) | [Noto Naskh Arabic 2.021](https://github.com/google/fonts/tree/ad2e6647e3d97ad5a8b6b5f95042f99161af5915/ofl/notonaskharabic) | Shaping, spacing, base glyphs and variation data |
| [serif.ttf](sources/serif.ttf) | [Noto Serif 2.015](https://github.com/google/fonts/tree/ad2e6647e3d97ad5a8b6b5f95042f99161af5915/ofl/notoserif) | Matching Latin letters, punctuation and spaces |
| [math.ttf](sources/math.ttf) | [Noto Sans Math 3.000](https://github.com/google/fonts/tree/ad2e6647e3d97ad5a8b6b5f95042f99161af5915/ofl/notosansmath) | Additional symbols and arrows, at a constant weight |

The corresponding notices are in [upstream-OFL.txt](sources/upstream-OFL.txt), [serif-OFL.txt](sources/serif-OFL.txt) and [math-OFL.txt](sources/math-OFL.txt). The derived fonts and their drawing sources are licensed under the [SIL Open Font License 1.1](OFL.txt). The separate website and test code are available under the [MIT license](LICENSE-CODE).

The coverage fixture lists 811 Unicode scalar values from [Vazirmatn](https://github.com/rastikerdar/vazirmatn) version 33.003 with SHA-256 `696249a2c74b39ffdef55de4df2809c5b639d3ff80d618d8160a095d2fd49dca`. It is used to test character coverage. The set comparison says nothing about identical outlines, number of weights or supported features. No Vazirmatn font is bundled.
