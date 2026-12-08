"""Why an incumbent approach misses, and the paper passage that was opened.

A degree is either arithmetic on rows already in the ledger or a number
copied from a passage read on read_on. A theory yield quoted here is a
claim. It is not inserted into measurement.
"""

from __future__ import annotations

import math
import sqlite3

READ_ON = "2026-12-07"

PAPERS = [
    (
        "planck-2018-h0",
        "Planck 2018 results. VI. Cosmological parameters",
        "Planck Collaboration (Aghanim et al.)",
        2020,
        "Astron. Astrophys. 641, A6 (2020)",
        "Planck Collaboration, Astron. Astrophys. 641, A6 (2020), arXiv:1807.06209",
        "10.1051/0004-6361/201833910",
        "1807.06209",
        "https://ar5iv.labs.arxiv.org/html/1807.06209",
        "section",
        "Section 3.2, equations (5) and (6)",
        READ_ON,
        "The rest of the paper, the maps, and the 2021 erratum were not opened.",
    ),
    (
        "h0dn-2026",
        "The Local Distance Network",
        "H0DN Collaboration (Casertano et al.)",
        2026,
        "Astron. Astrophys. 708, A166 (2026)",
        "H0DN Collaboration, Astron. Astrophys. 708, A166 (2026)",
        "10.1051/0004-6361/202557993",
        "2510.23823",
        "https://www.aanda.org/articles/aa/abs/2026/04/aa57993-25/aa57993-25.html",
        "abstract and one results passage",
        "Abstract result (6), and the results passage that quotes 73.50 ± 0.81 and the Planck, SPT+ACT, and DESI comparisons",
        READ_ON,
        "The other 50 pages, the covariance matrix, and the public software were not opened. The arXiv id is the one given by a citing paper; that HTML was not opened.",
    ),
    (
        "pdg-bbn-2024",
        "24. Big-Bang nucleosynthesis",
        "Particle Data Group (B. D. Fields, P. Molaro, and S. Sarkar, in the 2024 Review)",
        2024,
        "Phys. Rev. D 110, 030001 (2024), review 24",
        "S. Navas et al. (Particle Data Group), Phys. Rev. D 110, 030001 (2024), review 24, 31 May 2024",
        "10.1103/PhysRevD.110.030001",
        None,
        "https://pdg.lbl.gov/2024/reviews/rpp2024-rev-bbang-nucleosynthesis.pdf",
        "section",
        "Section 24.5 and the paragraph that states equation (24.4)",
        READ_ON,
        "The rest of the review was not opened. Reference [44] is the paper fields-2020.",
    ),
    (
        "lelli-2016",
        "SPARC: Mass models for 175 disk galaxies",
        "F. Lelli, S. S. McGaugh, and J. M. Schombert",
        2016,
        "Astron. J. 152, 157 (2016)",
        "F. Lelli, S. S. McGaugh, and J. M. Schombert, Astron. J. 152, 157 (2016), arXiv:1606.09251",
        "10.3847/0004-6256/152/6/157",
        "1606.09251",
        "https://ar5iv.labs.arxiv.org/html/1606.09251",
        "abstract, mass-model section, and sections 5.1 through 5.3.2",
        "Equation (2); equation (7); the paragraph that sets the science sample at 153 galaxies; section 5.3 text on Υ_disk = 0.5 and Υ_bul = 0.7",
        READ_ON,
        "Figures 6, 7, and 8 were not digitized. No mean ratio was copied from section 5.3. No halo was fit.",
    ),
    (
        "cirigliano-2024",
        "Anomalies in global SMEFT analyses: a case study of first-row CKM unitarity",
        "V. Cirigliano, W. Dekens, J. de Vries, E. Mereghetti, and T. Tong",
        2024,
        "J. High Energy Phys. 03, 033 (2024)",
        "V. Cirigliano et al., J. High Energy Phys. 03, 033 (2024), arXiv:2311.00021",
        "10.1007/JHEP03(2024)033",
        "2311.00021",
        "https://ar5iv.labs.arxiv.org/html/2311.00021",
        "abstract, introduction, sections 2.1, 4, 5, 6, and 7 through 7.4",
        "Equation (1.1); the cited Δ_CKM; equations (4.1)–(4.4); equation (5.1); Tables 3, 4, and 6; the scenario Δχ² table in section 7",
        READ_ON,
        "The supplemental material of the flavor-assumption-independent fit was not copied number by number. Wilson coefficients other than the two L2(RH) entries in Table 6 were not copied. arXiv:2208.11707 was not used. λ = 0.22497 ± 0.00027 was not loaded as a measurement.",
    ),
    (
        "thooft-1974",
        "One-loop divergencies in the theory of gravitation",
        "G. 't Hooft and M. Veltman",
        1974,
        "Ann. Inst. Henri Poincaré A 20, 69 (1974)",
        "G. 't Hooft and M. Veltman, Ann. Inst. Henri Poincaré A 20, 69 (1974)",
        None,
        None,
        "https://www.numdam.org/item/AIHPA_1974__20_1_69_0.pdf",
        "equations (5.20) through (5.24), equations (6.1) through (6.6), equation (7.1), and section 8",
        "Numdam PDF pages 20, 21, and 23, which are journal pages 87, 88, and 90",
        READ_ON,
        "Sections 1 through 4, the body of section 7 after equation (7.1), and the appendices were not copied number by number. Section 7 says that putting a to 1/12 is of little help and that the final result seems not to be of any simple form. That leftover coefficient was not invented. Alvarez equation (3) remains a different writing. The pypdf text layer is garbled and was not used. CERN file URLs for TH-1723 returned HTML, not this PDF.",
    ),
    (
        "goroff-1986",
        "The ultraviolet behavior of Einstein gravity",
        "M. H. Goroff and A. Sagnotti",
        1986,
        "Nucl. Phys. B 266, 709 (1986)",
        "M. H. Goroff and A. Sagnotti, Nucl. Phys. B 266, 709 (1986)",
        "10.1016/0550-3213(86)90193-8",
        None,
        "https://inspirehep.net/literature/216624",
        "abstract",
        "INSPIRE copy of the publisher abstract",
        READ_ON,
        "The journal article was not opened. Fatcat lists that file as not preserved, and the SNS copy 2looplong.pdf is closed. The coefficient 209/2880 on goroff-coefficient was copied from Gies equation (1), Alvarez equation (4), the author's Caltech thesis, and, separately, van de Ven equation (6.30). The thesis and the 1992 paper are not this article. A lecture extract, an Academia.edu snippet, and a ResearchGate OCR line were not used. CALT-68-1289 was not opened.",
    ),
    (
        "goroff-thesis-1986",
        "The Ultraviolet Divergences of Einstein Gravity",
        "Marc Howard Goroff",
        1986,
        "PhD thesis, California Institute of Technology, submitted 18 December 1985",
        "M. H. Goroff, The Ultraviolet Divergences of Einstein Gravity, PhD thesis, California Institute of Technology (1986), submitted 18 December 1985",
        "10.7907/zntd-4x91",
        None,
        "https://thesis.caltech.edu/11445/02/Goroff_MH_1986.pdf",
        "equation (6.10), the sentence under equation (6.11) that names the on-shell survivor, and the Total row of Table 1",
        "Thesis page 44, equation (6.10); thesis page 45, the sentence under equation (6.11); thesis page 63, Table 1 Total row",
        READ_ON,
        "This thesis is not Nucl. Phys. B 266 (1986). That journal article was not opened. Off-shell coefficients in equation (6.11) and the individual graph rows of Table 1 were on the page and were not copied. The file is a Paper Capture scan.",
    ),
    (
        "vandeven-1992",
        "Two-loop quantum gravity",
        "Anton E. M. van de Ven",
        1992,
        "Nucl. Phys. B 378, 309 (1992)",
        "A. E. M. van de Ven, Nucl. Phys. B 378, 309 (1992), DESY-91-115",
        "10.1016/0550-3213(92)90011-Y",
        None,
        "https://www-library.desy.de/preparch/desy/postpr/1991/desy91-115.pdf",
        "equation (6.30) and reference [4]",
        "DESY-91-115 PDF page 36, journal page 344, equation (6.30); PDF page 56, journal page 364, reference [4]",
        READ_ON,
        "The ScienceDirect PDF was not opened. This file is the DESY library scan DESY-91-115, 58 pages. Equation (6.30) was read from the page image. Equation (6.10) in this paper is a graph integrand, not the coefficient. Appendix E and equation (6.35) were not copied. The prefactor 1/(16π²)² and the overall minus were not rewritten as 1/(4π)^4 or as the thesis prefactor. This paper is not Nucl. Phys. B 266 (1986).",
    ),
    (
        "hawking-1970",
        "The singularities of gravitational collapse and cosmology",
        "S. W. Hawking and R. Penrose",
        1970,
        "Proc. R. Soc. Lond. A 314, 529 (1970)",
        "S. W. Hawking and R. Penrose, Proc. R. Soc. Lond. A 314, 529 (1970)",
        "10.1098/rspa.1970.0021",
        None,
        "https://royalsocietypublishing.org/rspa/article/314/1519/529/13052/The-singularities-of-gravitational-collapse-and",
        "abstract",
        "Abstract, including the four assumptions and the use of geodesic incompleteness",
        READ_ON,
        "The proof was not opened. A direct request for the PDF returned HTTP 403 on this date. Wayback copies of the article page are the abstract only. A search-index excerpt was not used as a reading. No central density was copied. The stored theorem remains the abstract's statement of geodesic incompleteness. John Earman, The Penrose–Hawking Singularity Theorems: History and Implications, DOI 10.1007/978-1-4612-0639-2_7, is a 1999 Birkhäuser chapter. OpenAIRE lists no open-access upload, and that chapter was not opened. Penrose's later Chapter 5, Singularity theorems, DOI 10.1142/9789813278677_0005, is a different document and was not opened. Neither was copied over this abstract.",
    ),
    (
        "carroll-2000",
        "The Cosmological Constant",
        "S. M. Carroll",
        2000,
        "arXiv:astro-ph/0004075, submitted to Living Reviews in Relativity",
        "S. M. Carroll, arXiv:astro-ph/0004075 (2000)",
        None,
        "astro-ph/0004075",
        "https://ar5iv.labs.arxiv.org/html/astro-ph/0004075v2",
        "section",
        "Equations (19), (20), and (54), and the paragraphs that state them",
        READ_ON,
        "The rest of the review, including its observational fits, was not used. The published Living Reviews pagination was not opened.",
    ),
    (
        "martin-2012",
        "Everything You Always Wanted To Know About The Cosmological Constant Problem (But Were Afraid To Ask)",
        "Jérôme Martin",
        2012,
        "arXiv:1205.3365",
        "J. Martin, arXiv:1205.3365 (2012)",
        None,
        "1205.3365",
        "https://ar5iv.labs.arxiv.org/html/1205.3365",
        "abstract, classical vacuum section, and section IX",
        "Equations (58), (59), (515), and (516), and the paragraph that compares equation (516) with 10^−47 GeV^4",
        READ_ON,
        "The ρ-versus-μ plot was not digitized. The rest of the review, including the solar-system and hydrogen calculations, was not used. Equation (516) was not added to the electroweak or QCD pieces.",
    ),
    (
        "pdg-vud-2024",
        "67. Vud, Vus, the Cabibbo angle, and CKM unitarity",
        "E. Blucher, G. D'Ambrosio, and W. J. Marciano, in the 2024 Review",
        2024,
        "Phys. Rev. D 110, 030001 (2024), review 67, revised March 2024",
        "S. Navas et al. (Particle Data Group), Phys. Rev. D 110, 030001 (2024), review 67, revised March 2024 by E. Blucher, G. D'Ambrosio, and W. J. Marciano",
        "10.1103/PhysRevD.110.030001",
        None,
        "https://pdg.lbl.gov/2024/reviews/rpp2024-rev-vud-vus.pdf",
        "section",
        "Equation (67.21) and the opening sentence of section 67.3",
        READ_ON,
        "The decay fits that feed equation (67.21) were not re-opened. This sum is not the uncorrelated reading of the three direct magnitudes stored as dial bars.",
    ),
    (
        "fields-2020",
        "Big-Bang Nucleosynthesis After Planck",
        "Brian D. Fields, Keith A. Olive, Tsung-Han Yeh, and Charles Young",
        2020,
        "JCAP 2020, 3, 010, as identified by PDG review 24 reference [44]",
        "B. D. Fields, K. A. Olive, T.-H. Yeh, and C. Young, arXiv:1912.01132 (December 2019). PDG review 24 reference [44] identifies this paper as JCAP 2020, 3, 010.",
        None,
        "1912.01132",
        "https://ar5iv.labs.arxiv.org/html/1912.01132",
        "equations (5), (6), (22)–(25), and (31)–(34), and the abstract's BBN-only N_ν",
        "Equations (22)–(25), the CMB+BBN means after the TT, TE, EE, lowE, and lensing baseline; equations (5) and (6), the paper's own observed abundances",
        READ_ON,
        "Table VI was not copied cell by cell. Equations (5) and (6) were not loaded as measurements. The abstract's N_ν = 2.86 ± 0.15 was not substituted for the stored Standard Model value 3.046 or the Planck extension. Equations (31)–(34) are stored as quotes and are not the comparison against the dials. The network code was not rerun.",
    ),
    (
        "wp25-2025",
        "The anomalous magnetic moment of the muon in the Standard Model: an update",
        "R. Aliberti et al.",
        2025,
        "Phys. Rept. 1143, 1 (2025)",
        "R. Aliberti et al., Phys. Rept. 1143 (2025) 1–158, arXiv:2505.21476",
        "10.1016/j.physrep.2025.08.002",
        "2505.21476",
        "https://arxiv.org/abs/2505.21476",
        "journal-version abstract, and the contribution table quoted by the Theory Initiative summary",
        "Abstract of arXiv:2505.21476v3: a_μ^SM = 116592033(62)×10^−11, and 38(63)×10^−11 against E821 plus Fermilab runs 1–6",
        READ_ON,
        "The 188-page narrative was not read. No QED contribution was copied. A runs 1–3 difference is not on the abstract that was opened and is not stored. The experimental dial bar was not replaced.",
    ),
    (
        "gies-2016",
        "The Gravitational Two-Loop Counterterm is Asymptotically Safe",
        "Holger Gies, Benjamin Knorr, Stefan Lippoldt, and Frank Saueressig",
        2016,
        "arXiv:1601.01800",
        "H. Gies, B. Knorr, S. Lippoldt, and F. Saueressig, arXiv:1601.01800",
        None,
        "1601.01800",
        "https://ar5iv.labs.arxiv.org/html/1601.01800",
        "equation (1) and the paragraphs that introduce it",
        "Equation (1): Γ_GS = (1/ε) (209/2880) 1/(16π²)² times the integral of the Weyl cube",
        READ_ON,
        "The asymptotic-safety fixed point was not scored. The Einstein-Hilbert fixed-point numbers in that paper were not stored.",
    ),
    (
        "alvarez-2022",
        "The fate of horizons under quantum corrections",
        "Enrique Álvarez, Jesús Anero, and Eduardo Velasco-Aja",
        2022,
        "arXiv:2207.12721",
        "E. Álvarez, J. Anero, and E. Velasco-Aja, arXiv:2207.12721",
        None,
        "2207.12721",
        "https://ar5iv.labs.arxiv.org/html/2207.12721",
        "equations (3) and (4), and bibliography entries [16] and [28]",
        "Equation (3), the one-loop formula they attribute to 't Hooft and Veltman; equation (4), the Goroff–Sagnotti coefficient 209/2880",
        READ_ON,
        "The spherical solutions later in the paper were not used. The two prefactors were not algebraically converted into the Gies writing.",
    ),
    (
        "nufit-2024",
        "NuFit-6.0: Updated global analysis of three-flavor neutrino oscillations",
        "Ivan Esteban, M. C. Gonzalez-Garcia, Michele Maltoni, Ivan Martinez-Soler, João Paulo Pinheiro, and Thomas Schwetz",
        2024,
        "JHEP 12 (2024) 216",
        "I. Esteban et al., JHEP 12 (2024) 216, arXiv:2410.05380",
        "10.1007/JHEP12(2024)216",
        "2410.05380",
        "https://ar5iv.labs.arxiv.org/html/2410.05380",
        "abstract and Table 1",
        "Table 1, the IC24 with SK atmospheric data block, normal and inverted ordering",
        READ_ON,
        "NuFIT 6.1 was not ingested. θ13 in degrees was read and was not given its own observable. The Jarlskog invariant was not loaded as a dial.",
    ),
    (
        "navarro-2026",
        "Theories of flavour from the Planck scale to the electroweak scale",
        "Mario Fernández Navarro",
        2026,
        "PhD thesis, arXiv:2406.18411v2 (13 February 2026)",
        "M. Fernández Navarro, arXiv:2406.18411v2 (13 February 2026). PhD thesis, eprints.soton.ac.uk/488650.",
        None,
        "2406.18411",
        "https://arxiv.org/html/2406.18411",
        "the 19-parameter paragraph and the 26- and 28-parameter sentence",
        "The sentence that lists 19 parameters, and the sentence that the flavour sector contains 26 parameters if neutrinos are Dirac, or 28 if they are Majorana",
        READ_ON,
        "The model-building chapters were not used. The quoted Higgs mass 125.25 ± 0.17 GeV was not loaded. The three counts were not collapsed into one number.",
    ),
]


def _one(conn: sqlite3.Connection, sql: str, args: tuple = ()) -> sqlite3.Row:
    row = conn.execute(sql, args).fetchone()
    if row is None:
        raise SystemExit(sql)
    return row


def _dial(conn: sqlite3.Connection, observable: str, variant: str | None = None) -> sqlite3.Row:
    if variant is None:
        sql = "SELECT value_real, unc_plus FROM measurement WHERE observable_id = ? AND use_for_dial = 1"
        args: tuple = (observable,)
    else:
        sql = (
            "SELECT value_real, unc_plus FROM measurement "
            "WHERE observable_id = ? AND variant = ? AND use_for_dial = 1"
        )
        args = (observable, variant)
    rows = conn.execute(sql, args).fetchall()
    if len(rows) != 1:
        raise SystemExit(f"{observable} {variant}: {len(rows)} dial rows")
    return rows[0]


def seed_failures(conn: sqlite3.Connection) -> None:
    conn.executemany(
        """
        INSERT INTO paper (
          id, title, authors, year, venue, citation, doi, arxiv, url_read,
          read_extent, read_locator, read_on, not_read
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        PAPERS,
    )
    conn.executemany(
        """
        INSERT INTO theory_quote (
          id, paper_id, observable_id, quantity, value_real, unc, unit, locator, quote
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            (
                "fields-yp",
                "fields-2020",
                "Y_p",
                "Y_p",
                0.24691,
                0.00018,
                "1",
                "equation (22)",
                "CMB+BBN mean and 1σ variance after the TT, TE, EE, lowE, and lensing baseline. The peak in parentheses is 0.24691. Not a measurement.",
            ),
            (
                "fields-dh",
                "fields-2020",
                "D_H",
                "D/H",
                2.57e-5,
                0.13e-5,
                "1",
                "equation (23)",
                "CMB+BBN mean (2.57 ± 0.13)×10^−5. The peak in parentheses is 2.57×10^−5. Not the PDG dial, and not a measurement.",
            ),
            (
                "fields-he3",
                "fields-2020",
                None,
                "He3/H",
                10.03e-6,
                0.90e-6,
                "1",
                "equation (24)",
                "CMB+BBN mean (10.03 ± 0.90)×10^−6. The peak in parentheses is 10.03×10^−6. No helium-3 dial bar exists, so no residual is computed.",
            ),
            (
                "fields-li7",
                "fields-2020",
                "Li7_H",
                "Li7/H",
                4.72e-10,
                0.72e-10,
                "1",
                "equation (25)",
                "CMB+BBN mean (4.72 ± 0.72)×10^−10. The peak in parentheses is 4.71×10^−10. The PDG review rounds the uncertainty to ±0.7. Not a measurement.",
            ),
            (
                "fields-yp-nnu",
                "fields-2020",
                "Y_p",
                "Y_p",
                0.24465,
                0.00410,
                "1",
                "equation (31)",
                "Free-N_ν CMB+BBN mean. Peak 0.24498. Not the comparison used against the dial.",
            ),
            (
                "fields-dh-nnu",
                "fields-2020",
                "D_H",
                "D/H",
                2.53e-5,
                0.15e-5,
                "1",
                "equation (32)",
                "Free-N_ν CMB+BBN mean (2.53 ± 0.15)×10^−5. Peak 2.52×10^−5. Not the comparison used against the dial.",
            ),
            (
                "fields-he3-nnu",
                "fields-2020",
                None,
                "He3/H",
                9.97e-6,
                0.91e-6,
                "1",
                "equation (33)",
                "Free-N_ν CMB+BBN mean (9.97 ± 0.91)×10^−6. Peak 9.96×10^−6. No residual is computed.",
            ),
            (
                "fields-li7-nnu",
                "fields-2020",
                "Li7_H",
                "Li7/H",
                4.76e-10,
                0.74e-10,
                "1",
                "equation (34)",
                "Free-N_ν CMB+BBN mean (4.76 ± 0.74)×10^−10. Peak 4.75×10^−10. Not the comparison used against the dial.",
            ),
            (
                "fields-nnu",
                "fields-2020",
                "N_eff",
                "N_ν",
                2.86,
                0.15,
                "1",
                "abstract",
                "BBN-only effective number after the lithium problem is set aside. Not substituted for the stored Standard Model value 3.046 or the Planck extension 2.99 ± 0.17.",
            ),
            (
                "wp25-ew",
                "wp25-2025",
                "a_mu",
                "a_mu electroweak",
                154.4e-11,
                0.4e-11,
                "1",
                "equation (8.12), as printed on the Theory Initiative summary table",
                "Electroweak piece 154.4(4) in units of 10^−11. A contribution, not the dial bar. The 188-page narrative was not read.",
            ),
            (
                "wp25-hvp",
                "wp25-2025",
                "a_mu",
                "a_mu hadronic vacuum polarization",
                7045e-11,
                61e-11,
                "1",
                "equation (9.1), as printed on the Theory Initiative summary table",
                "Lattice leading-order hadronic vacuum polarization plus higher-order hadronic vacuum polarization, 7045(61) in units of 10^−11. A contribution, not the dial bar.",
            ),
            (
                "wp25-hlbl",
                "wp25-2025",
                "a_mu",
                "a_mu hadronic light-by-light",
                115.5e-11,
                9.9e-11,
                "1",
                "equation (9.3), as printed on the Theory Initiative summary table",
                "Hadronic light-by-light piece 115.5(9.9) in units of 10^−11. A contribution, not the dial bar.",
            ),
            (
                "wp25-sm",
                "wp25-2025",
                "a_mu",
                "a_mu Standard Model",
                116592033e-11,
                62e-11,
                "1",
                "abstract and equation (9.4)",
                "The journal-version abstract and the summary table both give 116592033(62)×10^−11. Same center already stored beside the experimental bar. Not a measurement.",
            ),
            (
                "wp25-diff",
                "wp25-2025",
                "a_mu",
                "a_mu experiment minus Standard Model",
                38e-11,
                63e-11,
                "1",
                "abstract and equation (9.6)",
                "Against E821 plus Fermilab runs 1–6. The abstract says this is no tension at the current precision. Not a replacement of the experimental dial bar.",
            ),
            (
                "gies-gs",
                "gies-2016",
                None,
                "Goroff-Sagnotti coefficient",
                209 / 2880,
                None,
                "coefficient_quoted",
                "equation (1)",
                "Γ_GS = (1/ε) (209/2880) / (16π²)² times the integral of the Weyl cube. They say this cancels the two-loop divergence in dimensional regularization, and with power counting it signals infinitely many counterterms. Not taken from the 1986 pages. The asymptotic-safety fixed point was not scored.",
            ),
            (
                "alvarez-gs",
                "alvarez-2022",
                None,
                "Goroff-Sagnotti coefficient",
                209 / 2880,
                None,
                "coefficient_quoted",
                "equation (4)",
                "L_∞^(2) = 1/(n−4) (209/2880) / (4π)^4 times the Weyl cube. Bibliography [16] is Goroff and Sagnotti, Nucl. Phys. B 266, 709 (1986), and van de Ven, Nucl. Phys. B 378, 309 (1992). Stored as written. Not converted into the Gies prefactor.",
            ),
            (
                "alvarez-r2",
                "alvarez-2022",
                None,
                "one-loop R^2 coefficient",
                1 / 60,
                None,
                "coefficient_quoted",
                "equation (3)",
                "Their writing of the one-loop counterterm: 1/(n−4) × 1/(4π)² times the integral of (1/60) R² + (7/10) R_μν². They say the on-shell counterterm [28] vanishes at one loop, and that these coefficients can be set to zero without fine tuning. [28] is 't Hooft and Veltman 1974. The Numdam pages write 1/120 and 7/20 in equation (5.24), with a different prefactor. Twice 1/120 is 1/60. That arithmetic was not used to replace either writing.",
            ),
            (
                "alvarez-ricci",
                "alvarez-2022",
                None,
                "one-loop R_μν^2 coefficient",
                7 / 10,
                None,
                "coefficient_quoted",
                "equation (3)",
                "The Ricci-squared coefficient in the same equation (3). Equation (5.24) of the 1974 paper writes 7/20 for its own Ricci-squared term. Twice 7/20 is 7/10. That arithmetic was not used to replace either writing.",
            ),
            (
                "thooft-r2",
                "thooft-1974",
                None,
                "off-shell pure-gravity R^2 coefficient",
                1 / 120,
                None,
                "coefficient_quoted",
                "equation (5.24)",
                "Read from journal page 87: Δℒ_grav = √g/ε times ((1/120) R² + (7/20) R_αβ R^{αβ}), off shell, for pure gravity. Not Alvarez equation (3). Twice 1/120 is 1/60. That arithmetic was not used to replace either writing.",
            ),
            (
                "thooft-ricci",
                "thooft-1974",
                None,
                "off-shell pure-gravity Ricci-squared coefficient",
                7 / 20,
                None,
                "coefficient_quoted",
                "equation (5.24)",
                "The Ricci-squared coefficient in the same equation (5.24). Twice 7/20 is 7/10. That arithmetic was not used to replace Alvarez equation (3).",
            ),
            (
                "thooft-onshell-zero",
                "thooft-1974",
                None,
                "on-shell pure-gravity one-loop counterterm",
                0.0,
                None,
                "coefficient_quoted",
                "equation (6.6)",
                "After equation (6.4), R^μ_ν = 0 and R = 0, the pure-gravity counterterm is Δℒ_grav = 0. Section 8 says these divergences can be transformed away by a field renormalization, because R_αβν R^{αβν} − 4 R_αβ R^{αβ} + R² is a total derivative in four dimensions only.",
            ),
            (
                "thooft-scalar",
                "thooft-1974",
                None,
                "on-shell gravity-plus-scalar counterterm",
                203 / 80,
                None,
                "coefficient_quoted",
                "equation (6.5)",
                "Δℒ_grav.scal = √g/ε times (203/80) R² after inserting equation (6.3). The text on journal page 88 says this counterterm is not of a type present in Lagrangian (4.1) and is therefore non-renormalizable. Not a cross section.",
            ),
            (
                "goroff-thesis-610",
                "goroff-thesis-1986",
                None,
                "on-shell two-loop coefficient",
                209 / 2880,
                None,
                "coefficient_quoted",
                "equation (6.10) and Table 1 Total",
                "Thesis page 44, equation (6.10), writes Γ_∞^(2) with prefactor 209/(2880 (4π)^4 ε) times the integral of the Riemann cube. Table 1, thesis page 63, totals 209/(2880 ε) in both the background-field column and the non-background-field column. The table header already carries a factor (4π)^4. Same coefficient as Gies equation (1) and Alvarez equation (4). The journal article was not opened. Off-shell pieces of equation (6.11) were not copied.",
            ),
            (
                "vandeven-630",
                "vandeven-1992",
                None,
                "on-shell two-loop coefficient",
                209 / 2880,
                None,
                "coefficient_quoted",
                "equation (6.30)",
                "Journal page 344, equation (6.30): the divergent part is minus (1/ε) times (209/2880) times 1/(16π²)² times the integral dυ of C_kl^{mn} C_mn^{pq} C_pq^{kl}. The sentence says this agrees with the final result of reference [4]. Reference [4], journal page 364, is M. H. Goroff and A. Sagnotti, Phys. Lett. B 160 (1985) 81, and Nucl. Phys. B 266 (1986) 709. The equation number is (6.30), not (6.10). The overall minus and the (16π²)² prefactor were left as printed. They were not rewritten as the Alvarez prefactor or the thesis prefactor. Appendix E was not copied.",
            ),
            (
                "cirigliano-delta",
                "cirigliano-2024",
                "Vud",
                "Delta_CKM",
                -1.48e-3,
                0.53e-3,
                "1",
                "introduction, citing reference [13]",
                "Best-fit Δ_CKM = −1.48(53)×10^−3, as obtained for example in [13], deviates from zero at the 3σ level. The 3σ is their wording. Not the abstract's separate ~3σ, not the PDG about 2σ, and not the uncorrelated ledger reading.",
            ),
            (
                "cirigliano-lambda",
                "cirigliano-2024",
                None,
                "lambda = Vus in the SM fit to L",
                0.22497,
                0.00027,
                "1",
                "equation (5.1)",
                "SM fit to the L observables only: λ = 0.22497 ± 0.00027, χ²_min = 53, χ²/dof = 1.1. Not a measurement and not the dial |Vus|. They say the good χ²/dof is partly because the anomaly is diluted by other observables that agree with the SM.",
            ),
            (
                "cirigliano-chi2",
                "cirigliano-2024",
                None,
                "chi^2_min of the SM fit to L",
                53.0,
                None,
                "chi2",
                "equation (5.1)",
                "χ²_min = 53 for the SM fit to the L observables, with χ²/dof = 1.1.",
            ),
            (
                "cirigliano-table4",
                "cirigliano-2024",
                None,
                "U(3)^5 Delta AIC, LEW1, CDF included",
                57.0,
                None,
                "delta_AIC",
                "Table 4",
                "Including the CDF W mass. Bottom rows, columns EW, LEW1, LEW2, CLEW: Δχ² = 66, 73, 77, 73 and ΔAIC = 50, 57, 59, 55. Wilson coefficients in that table were not copied. Figure 3 marks the CDF W mass as a 7.7σ deviation. That mark is not a new W-mass dial.",
            ),
            (
                "cirigliano-cdf",
                "cirigliano-2024",
                None,
                "CDF mW deviation as marked by this paper",
                7.7,
                None,
                "sigma_quoted",
                "Figure 3 caption",
                "They mark the CDF W mass as a 7.7σ deviation. Not loaded as a measurement and not a replacement of the PDG W mass.",
            ),
            (
                "cirigliano-nocdf",
                "cirigliano-2024",
                None,
                "U(3)^5 Delta AIC, LEW, CDF excluded",
                7.0,
                None,
                "delta_AIC",
                "sections 6.2 and 6.3",
                "Excluding CDF, the U(3)^5 LEW fit has Δχ² = 21 and ΔAIC = 7. Section 6.3 says that including CDF the same class of fit has ΔAIC = 57 and four Wilson coefficients are 3–4σ from zero. Section 6.1 names three of them. The fourth was not identified in the sentences that were read. Those central values were not copied.",
            ),
            (
                "cirigliano-scenarios",
                "cirigliano-2024",
                None,
                "2(RH) Delta AIC",
                18.0,
                None,
                "delta_AIC",
                "section 7 scenario table",
                "CDF excluded in the printed L, LEW, and CLEW columns. Δχ² and ΔAIC: 2(RH) 22 and 18 on all three; 6(SPS) 13 and 0; 8(RS) 25 and 9; 6(LH) 12 and 0 on L and LEW, and 7 and −5 on CLEW; 12(LH) 12/−12, 16/−8, 22/−2; 7(V) 23/9, 27/13, 27/13. L22 has Δχ² = 26. CLEW22: every Wilson coefficient is consistent with zero within 2σ, and three eigenvectors deviate more than 2σ from zero. The supplemental material was not copied.",
            ),
            (
                "cirigliano-hud11",
                "cirigliano-2024",
                None,
                "[C_Hud]_11 in L2(RH)",
                -0.030,
                0.008,
                "TeV^-2",
                "Table 6, L2(RH) column",
                "L2(RH) fit to low-energy charged currents. They say [C_Hud]_11 and [C_Hud]_12 are nonzero at more than 3σ. Not a measurement.",
            ),
            (
                "cirigliano-hud12",
                "cirigliano-2024",
                None,
                "[C_Hud]_12 in L2(RH)",
                -0.040,
                0.011,
                "TeV^-2",
                "Table 6, L2(RH) column",
                "The second right-handed coefficient in the same column of Table 6. Equation (7.1) writes the eigenvectors as 4.2σ and 2.1σ from zero. Those are their words.",
            ),
            (
                "navarro-19",
                "navarro-2026",
                None,
                "SM parameter count",
                19.0,
                None,
                "count",
                "the 19-parameter paragraph",
                "All things considered, the SM contains 19 parameters: the three gauge couplings and θ-bar_QCD, nine fermion masses and four quark mixing parameters, the Higgs VEV and the mass of the Higgs boson. He also writes |θ-bar_QCD| < 10^−10. Not a measurement.",
            ),
            (
                "navarro-26",
                "navarro-2026",
                None,
                "flavour-sector count, Dirac neutrinos",
                26.0,
                None,
                "count",
                "the Dirac/Majorana sentence",
                "Therefore, the flavour sector now contains 26 parameters if neutrinos are Dirac. Stored as his sentence. 19 + 7 = 26 was not written in as his arithmetic.",
            ),
            (
                "navarro-28",
                "navarro-2026",
                None,
                "flavour-sector count, Majorana neutrinos",
                28.0,
                None,
                "count",
                "the Dirac/Majorana sentence",
                "Or 28 if they are Majorana. Not dropped, and not averaged with 19 or 26.",
            ),
        ),
    )

    planck = _dial(conn, "H0", "planck_2018_lcdm")
    local = _dial(conn, "H0", "h0dn_2026_local")
    h0_sigma = math.sqrt(planck["unc_plus"] ** 2 + local["unc_plus"] ** 2)
    h0_z = (local["value_real"] - planck["value_real"]) / h0_sigma

    vud, vus, vub = (_dial(conn, "Vud"), _dial(conn, "Vus"), _dial(conn, "Vub"))
    ckm_sum = vud["value_real"] ** 2 + vus["value_real"] ** 2 + vub["value_real"] ** 2
    ckm_sigma = math.sqrt(
        (2 * vud["value_real"] * vud["unc_plus"]) ** 2
        + (2 * vus["value_real"] * vus["unc_plus"]) ** 2
        + (2 * vub["value_real"] * vub["unc_plus"]) ** 2
    )
    ckm_z = (ckm_sum - 1.0) / ckm_sigma

    def _theory(sid: str) -> float:
        value = _one(conn, "SELECT result_real FROM solution WHERE id = ?", (sid,))["result_real"]
        if value is None:
            raise SystemExit(f"{sid} has no stored result")
        return float(value)

    def _residual(observable: str, theory: float) -> float:
        measured = _dial(conn, observable)
        if not measured["unc_plus"]:
            raise SystemExit(f"{observable} has no dial uncertainty")
        z = (measured["value_real"] - theory) / measured["unc_plus"]
        if abs(z) > 1:
            raise SystemExit(f"{observable} residual {z} is outside the bar")
        return z

    neff_z = _residual("N_eff", _theory("N-eff"))
    lens_z = _residual("lensing", _theory("lensing"))
    llr_z = _residual("llr_ep", _theory("llr"))
    red_z = _residual("redshift", _theory("redshift"))

    def _quote_gap(observable: str, quote_id: str) -> float:
        measured = _dial(conn, observable)
        quote = _one(
            conn,
            "SELECT value_real, unc FROM theory_quote WHERE id = ?",
            (quote_id,),
        )
        if quote["unc"] is None or not measured["unc_plus"]:
            raise SystemExit(f"{quote_id} missing uncertainty")
        sigma = math.sqrt(quote["unc"] ** 2 + measured["unc_plus"] ** 2)
        if sigma == 0:
            raise SystemExit(quote_id)
        return (quote["value_real"] - measured["value_real"]) / sigma

    li_z = _quote_gap("Li7_H", "fields-li7")
    dh_z = _quote_gap("D_H", "fields-dh")
    yp_z = _quote_gap("Y_p", "fields-yp")

    def _gap_kind(z: float) -> str:
        return "not_a_failure" if abs(z) <= 1 else "ledger_reading"

    bary = conn.execute(
        """
        SELECT ratio, shortfall FROM sparc_baryon
        WHERE outermost = 1 AND v_bar IS NOT NULL AND ratio IS NOT NULL
        ORDER BY ratio
        """
    ).fetchall()
    if not bary:
        raise SystemExit("SPARC baryon ledger has no scored outermost points")
    n_outer = conn.execute(
        "SELECT COUNT(*) AS n FROM sparc_baryon WHERE outermost = 1"
    ).fetchone()["n"]
    n_science = conn.execute(
        "SELECT COUNT(DISTINCT galaxy) AS n FROM sparc_baryon WHERE in_science = 1"
    ).fetchone()["n"]
    n_neg = conn.execute(
        "SELECT COUNT(*) AS n FROM sparc_baryon WHERE outermost = 1 AND v_bar IS NULL"
    ).fetchone()["n"]
    n_points = conn.execute(
        """
        SELECT COUNT(*) AS n FROM sparc_baryon
        WHERE in_science = 1 AND v_bar IS NOT NULL AND ratio IS NOT NULL
        """
    ).fetchone()["n"]
    n_point_short = conn.execute(
        """
        SELECT COUNT(*) AS n FROM sparc_baryon
        WHERE in_science = 1 AND shortfall = 1
          AND v_bar IS NOT NULL AND ratio IS NOT NULL
        """
    ).fetchone()["n"]
    n_short = sum(row["shortfall"] for row in bary)
    sparc_fraction = n_short / len(bary)
    mid = len(bary) // 2
    if len(bary) % 2 == 1:
        sparc_median = float(bary[mid]["ratio"])
    else:
        sparc_median = 0.5 * (float(bary[mid - 1]["ratio"]) + float(bary[mid]["ratio"]))
    science_pts = conn.execute(
        """
        SELECT galaxy, radius_kpc, v_bar, ratio, shortfall FROM sparc_baryon
        WHERE in_science = 1 AND v_bar IS NOT NULL AND ratio IS NOT NULL
        """
    ).fetchall()
    rbar_best: dict[str, sqlite3.Row] = {}
    for point in science_pts:
        current = rbar_best.get(point["galaxy"])
        if current is None or point["v_bar"] > current["v_bar"] or (
            point["v_bar"] == current["v_bar"] and point["radius_kpc"] > current["radius_kpc"]
        ):
            rbar_best[point["galaxy"]] = point
    rbar_rows = sorted(rbar_best.values(), key=lambda point: point["ratio"])
    if len(rbar_rows) != n_science:
        raise SystemExit(f"SPARC R_bar sample {len(rbar_rows)} does not match the science sample")
    n_rbar_short = sum(point["shortfall"] for point in rbar_rows)
    rbar_mid = len(rbar_rows) // 2
    if len(rbar_rows) % 2 == 1:
        rbar_median = float(rbar_rows[rbar_mid]["ratio"])
    else:
        rbar_median = 0.5 * (
            float(rbar_rows[rbar_mid - 1]["ratio"]) + float(rbar_rows[rbar_mid]["ratio"])
        )
    n_neg_all = conn.execute(
        "SELECT COUNT(*) AS n FROM sparc_baryon WHERE radicand < 0"
    ).fetchone()["n"]

    rows = [
        (
            "h0-dial-bars",
            "cosmology",
            "H0-local",
            "correspondence",
            "H0",
            "measurement_tension",
            "Flat ΛCDM, given the Planck 2018 acoustic scale, returns 67.36 ± 0.54. The local distance ladder returns 73.50 ± 0.81. Neither number was edited. The miss is that one expansion history does not land in both bars. The separation below uses only those two dial uncertainties added in quadrature. It ignores the covariance between rungs and is not the 7.1σ printed by the local paper, because that 7.1σ uses 67.24 ± 0.35 rather than the Planck dial bar.",
            h0_z,
            "sigma",
            f"Ledger separation of the two dial bars: z = {h0_z:.2f}.",
            "(73.50 − 67.36) / sqrt(0.81² + 0.54²), taken from the stored dial centers and uncertainties.",
            "One predeclared H0, with its uncertainty, sits inside both dial bars, or the two measurements are shown to share an error large enough to bring this z to 1 or below. Averaging the two centers is not a pass.",
        ),
        (
            "h0-paper-early",
            "cosmology",
            "H0-local",
            "correspondence",
            "H0",
            "quoted_discrepancy",
            "The local-distance paper states its own comparisons. They use an early-universe number and a DESI number that this ledger stores but does not use as the Planck dial bar. Those quoted significances stay attached to the sentence that printed them.",
            7.1,
            "sigma_quoted",
            "The paper says 7.1σ against 67.24 ± 0.35, 5.0σ against the DESI DR2 BBN+BAO value 68.51 ± 0.58, and more than 6σ against Planck-calibrated ΛCDM. The more-than-6σ phrase was not turned into a sharper number.",
            "Quoted from the paper. Not recomputed.",
            "A later edition of that comparison, read the same way, prints a significance of 1 or below.",
        ),
        (
            "lithium-review",
            "cosmology",
            "Li7_H",
            "correspondence",
            "Li7_H",
            "quoted_discrepancy",
            "The observed dial bar remains (1.6 ± 0.3) × 10^−10. The review compares that abundance with a theory value it attributes to reference [44], (4.72 ± 0.7) × 10^−10, and calls the difference a factor of 3.1 and 4.4σ. Reference [44] is now opened. Its equation (25) prints (4.72 ± 0.72)×10^−10, so the review's ±0.7 is a rounding of that uncertainty. The 4.4σ and the factor 3.1 stay the review's numbers. The ledger residual that uses ±0.72 is a separate row. Neither theory value is a measurement.",
            4.4,
            "sigma_quoted",
            "PDG review section 24.5: factor 3.1, and 4.4σ, between equation (24.4) and the cited theory value (4.72 ± 0.7) × 10^−10. Not recomputed from equation (25).",
            "Quoted from section 24.5. The factor 3.1 and the 4.4σ were not replaced by the Fields uncertainty.",
            "Equation (25), read with the uncertainty printed on it, lands inside the observed bar, and the review withdraws the 4.4σ. Clearing one of those two readings does not clear the other.",
        ),
        (
            "fields-lithium",
            "cosmology",
            "Li7_H",
            "correspondence",
            "Li7_H",
            _gap_kind(li_z),
            "Fields equation (25) is the CMB+BBN lithium yield (4.72 ± 0.72)×10^−10. The dial bar is the observed (1.6 ± 0.3)×10^−10. The gap below adds those two uncertainties in quadrature and does not use the review's rounded ±0.7, its factor 3.1, or its 4.4σ. Equation (6) of the same paper prints the same observed abundance as the dial and was not loaded again. Equation (34), the free-N_ν yield, is stored as a quote and is not this residual.",
            li_z,
            "sigma",
            f"Ledger residual of equation (25) against the lithium dial: z = {li_z:.2f}. The review's 4.4σ stays on lithium-review.",
            "(4.72×10^−10 − 1.6×10^−10) / sqrt((0.72×10^−10)^2 + (0.3×10^−10)^2), from the quote and the dial.",
            "Equation (25) lands inside the observed dial bar. The review row is a separate reading.",
        ),
        (
            "bbn-deuterium-helium",
            "cosmology",
            "D_H",
            "correspondence",
            "D_H",
            "not_a_failure",
            "The PDG review says that, once lithium is set aside because of its systematic uncertainty, deuterium and helium-4 agree. That sentence is this row. Fields equations (23) and (22) are compared on fields-deuterium and fields-helium. Those residuals are not copied back onto the review's statement.",
            None,
            None,
            "No residual. The review's statement is agreement between D/H and helium-4 after lithium is excluded.",
            None,
            "A later reading of the review withdraws the agreement. The Fields residuals are scored on their own rows.",
        ),
        (
            "fields-deuterium",
            "cosmology",
            "D_H",
            "correspondence",
            "D_H",
            _gap_kind(dh_z),
            "Fields equation (23) is the CMB+BBN deuterium yield (2.57 ± 0.13)×10^−5. The dial bar is the PDG recommendation (25.47 ± 0.29)×10^−6. Equation (5) of the same paper prints an observed (2.55 ± 0.03)×10^−5, which is not the PDG dial and was not loaded as a measurement. The gap uses equation (23) and the dial only.",
            dh_z,
            "sigma",
            f"Ledger residual of equation (23) against the deuterium dial: z = {dh_z:.2f}.",
            "((2.57±0.13)×10^−5 − dial) / quadrature sum of the two uncertainties.",
            "This comparison moves outside |z| ≤ 1. It does not rewrite the review's statement of agreement.",
        ),
        (
            "fields-helium",
            "cosmology",
            "Y_p",
            "correspondence",
            "Y_p",
            _gap_kind(yp_z),
            "Fields equation (22) is the CMB+BBN helium mass fraction 0.24691 ± 0.00018. The dial bar is the PDG HII-region recommendation 0.245 ± 0.003. The Planck damping-tail helium fraction is a different measurement and is not this residual.",
            yp_z,
            "sigma",
            f"Ledger residual of equation (22) against the helium dial: z = {yp_z:.2f}.",
            "(0.24691 − 0.245) / sqrt(0.00018² + 0.003²).",
            "This comparison moves outside |z| ≤ 1.",
        ),
        (
            "sparc-baryons",
            "gravity",
            "rotation",
            "correspondence",
            "rotation",
            "ledger_reading",
            "Newtonian gravity plus the observed gas and the 3.6 μm light, at one mass-to-light ratio fixed before the ratio is computed, does not put V_bar inside the tabulated error of V_obs on every curve. Equation (2) is V_bar = sqrt(|V_gas| V_gas + Υ_disk |V_disk| V_disk + Υ_bul |V_bul| V_bul), with the disk and bulge velocities tabulated at Υ⋆ = 1. Equation (7) sets Υ_bul = 1.4 Υ_disk, and Υ⋆ thereafter means the disk. This row uses Υ_disk = 0.5 and Υ_bul = 0.7, the values Figure 5 adopts and the SPS normalization section 5.1 prefers to 0.2. The science cut is the paper's: quality below 3 and inclination at least 30 degrees. The paper states that cut leaves 153 galaxies. "
            f"This cut returns {n_science} galaxies and {n_outer} outermost points, of which {n_neg} have a negative radicand and are not scored. "
            f"Of the {len(bary)} scored outermost points, {n_short} have V_obs − V_bar larger than the tabulated V_obs error. "
            f"Across all scored science-sample points the same test fails {n_point_short} of {n_points}. "
            f"The median outermost ratio, averaging the two middle values when the count is even, is {sparc_median:.3f}. "
            f"Section 5.3 instead uses R_bar, the radius where V_bar is largest. At that radius the same error test fails {n_rbar_short} of {len(rbar_rows)}, and the median ratio is {rbar_median:.3f}. That count is not the degree. "
            f"{n_neg_all} points in the whole table have a negative radicand and were left without a real V_bar. "
            "Section 5.3 says that at this normalization dwarf galaxies stay near 0.3 to 0.6 and that high-luminosity high-surface-brightness galaxies are nearly maximal. Those sentences were not turned into a mean, and Figures 6–8 were not digitized. No χ² was copied. No halo was fit. Distances were not refit. The 40 galaxies with V_flat left at 0 are the paper's own flag for curves that never flatten.",
            sparc_fraction,
            "fraction_ledger",
            f"Ledger fraction of scored outermost science-sample points with V_obs − V_bar above the tabulated error: {n_short}/{len(bary)} = {sparc_fraction:.3f}. Not a section 5.3 mean and not a χ².",
            "Equation (2) at Υ_disk = 0.5 and Υ_bul = 0.7. Shortfall when V_obs > 0 and V_obs − V_bar > V_obs error. Degree is that count divided by the scored outermost points.",
            "Every scored outermost science-sample point has V_bar inside the tabulated V_obs error at these two declared ratios. A halo fit is not a substitute for that.",
        ),
        (
            "ckm-uncorrelated",
            "electroweak",
            "ckm-row1",
            "correspondence",
            "Vud",
            "ledger_reading",
            "Unitarity says the three first-row magnitudes squared sum to 1. Dropping the correlations and using only the three stored direct uncertainties puts the sum under 1. The incumbent solution already records that this reading is not the PDG correlated fit, whose quoted result in that solution is 0.9983(7). The CKM review was not re-opened for this row.",
            ckm_z,
            "sigma",
            f"Uncorrelated reading z = {ckm_z:.2f}, sum = {ckm_sum:.5f}. Not a replacement for the PDG fit.",
            "(|Vud|² + |Vus|² + |Vub|² − 1) / σ, with σ from the three dial uncertainties and no correlations.",
            "The correlated PDG fit, or a later one read from the review, is inside |z| ≤ 1 and is the row that gets scored. This uncorrelated reading does not become that fit by being stored.",
        ),
        (
            "ckm-abstract",
            "electroweak",
            "ckm-row1",
            "correspondence",
            "Vud",
            "quoted_discrepancy",
            "The abstract says Cabibbo-universality tests are in about 3σ tension. The body was read. The introduction cites Δ_CKM = −1.48(53)×10^−3 from reference [13] and calls that a 3σ deviation. That cited deficit is ckm-cited-delta. Equation (5.1), Table 4, the ΔAIC values, and the scenario table are quotes. None of them replaces this abstract 3.0, the PDG review's about 2σ, or the uncorrelated reading of the three PDG magnitudes.",
            3.0,
            "sigma_quoted",
            "Abstract: about 3σ in Cabibbo-universality tests. The tilde is the paper's. It was not sharpened.",
            "Quoted from the abstract. Not recomputed.",
            "The paper, once the body is read, or a later PDG fit, puts the first-row deficit inside 1σ on a declared extraction.",
        ),
        (
            "qed-alpha",
            "qed",
            "alpha",
            "no-free-parameters",
            "alpha",
            "not_derived",
            "QED takes α from experiment and then predicts the series in α. The ε0 identity closing is a check that the ledger used the definition. It is not a derivation of α.",
            None,
            None,
            "No residual. α is an input. One free dimensionless parameter remains at the start of the electromagnetic sector.",
            None,
            "A predeclared expression, with no fit to α, lands inside the CODATA bar.",
        ),
        (
            "electroweak-inputs",
            "electroweak",
            None,
            "no-free-parameters",
            None,
            "not_derived",
            "The Yukawa couplings, the Higgs self-coupling, and the CKM angles are measured and then inserted. The W and Z masses are measured lineshape inputs. The theory relates them. It does not produce the set.",
            None,
            None,
            "No residual. These couplings are inputs.",
            None,
            "The same expression that is scored on α also lands inside the Yukawa and CKM bars without refitting them.",
        ),
        (
            "qcd-nucleon",
            "qcd",
            None,
            "no-free-parameters",
            "m_p",
            "not_derived",
            "Most of the proton mass is QCD binding energy. No lattice number is stored, so there is no residual against the CODATA proton mass. The failure at present is that the ledger has no evaluation to score, not that a stored evaluation missed.",
            None,
            None,
            "Unscored. No lattice proton mass is in the ledger.",
            None,
            "A published lattice result, read from its paper, is loaded and compared with the CODATA proton mass.",
        ),
        (
            "flavor-angles",
            "flavor",
            None,
            "no-free-parameters",
            None,
            "not_derived",
            "The oscillation fit determines the angles and the two splittings. The dial for every stored angle and for δ_CP is the with-Super-Kamiokande normal-ordering row. Normal ordering is preferred once Super-Kamiokande is included, by Δχ² = 6.1, and that preference is not a theorem. The absolute mass is only a floor plus a cosmological ceiling. A sourced count of 19, 26, and 28 parameters is on sm-parameter-count. It is not a residual against these angles.",
            None,
            None,
            "No residual against a predicted angle. The parameters are fit.",
            None,
            "The angles and splittings come out of the same expression that produces the quark masses, inside the NuFIT bars, with the ordering fixed rather than fit.",
        ),
        (
            "gravity-G",
            "gravity",
            None,
            "no-free-parameters",
            "G",
            "not_derived",
            "General relativity takes G from experiment. The Newtonian limit is a correspondence success once G is inserted. Producing the tiny dimensionless G m_p² / (ℏ c) is a different demand, and that combination is not given its own failure residual here.",
            None,
            None,
            "No residual. G is an input.",
            None,
            "A predeclared expression lands inside the CODATA interval for G.",
        ),
        (
            "lcdm-parameters",
            "cosmology",
            None,
            "no-free-parameters",
            None,
            "not_derived",
            "The six base parameters are fit to the maps. Ω_m, Ω_Λ, and σ8 are outputs of that same fit, so scoring them again double-counts it. The theory does not say why the six numbers have those values.",
            None,
            None,
            "No residual. The six parameters are inputs to the fit.",
            None,
            "Those six numbers are outputs of an expression that was not adjusted to the Planck likelihood.",
        ),
        (
            "si-definitions",
            "si",
            None,
            None,
            None,
            "not_a_failure",
            "The exact digits of h and c are the unit system. A theory is not asked to predict them. Matching an exact identity checks arithmetic.",
            None,
            None,
            "Not a miss. Exact SI values are definitions.",
            None,
            "This row stays a non-failure. A candidate that treats h or c as a measured dimensionless output is using the ledger backwards.",
        ),
        (
            "metrology-conventions",
            "metrology",
            None,
            None,
            None,
            "not_a_failure",
            "Standard gravity and the 1990 electrical conventions are agreed reference numbers. Matching them tests nothing about a force.",
            None,
            None,
            "Not a miss. These rows are conventions.",
            None,
            "This row stays a non-failure.",
        ),
        (
            "gravity-loops",
            "gravity",
            None,
            "consistency",
            None,
            "stated_miss",
            "Journal pages 87, 88, and 90 of the Numdam PDF were opened. Off shell, equation (5.24) is √g/ε times ((1/120) R² + (7/20) R_αβ R^{αβ}) for pure gravity. On shell, equation (6.4) sets R^μ_ν = 0 and R = 0, and equation (6.6) sets that counterterm to zero. Section 8 says the one-loop divergences of pure gravitation can be transformed away by a field renormalization, using an identity that holds in four dimensions only. Gravity plus a scalar leaves equation (6.5), √g/ε times (203/80) R², which the paper says is not in Lagrangian (4.1). Those two results are thooft-onshell and thooft-scalar. Alvarez equation (3) still writes (1/60) R² + (7/10) R_μν² with a different prefactor. Twice 1/120 is 1/60, and twice 7/20 is 7/10. That arithmetic was not used to replace either writing. The 1986 journal pages were not opened. The author's Caltech thesis, a different document, writes the same 209/2880 in equation (6.10) and in both columns of Table 1. Van de Ven equation (6.30) writes the same 209/2880 with prefactor 1/(16π²)² and an overall minus. That equation number is (6.30). Appendix E of that paper was not copied. That coefficient stays on goroff-coefficient. It is not a sigma against a measured cross section.",
            None,
            None,
            "No numeric degree on this row. Equation (6.6) is thooft-onshell. Equation (6.5) is thooft-scalar. The coefficient 209/2880 is goroff-coefficient.",
            None,
            "A calculation that was opened, with its assumptions written down, shows the divergences absent through the order the spec requires, or the counterterm is absorbed into a quantity already on the dial.",
        ),
        (
            "gravity-singularity",
            "gravity",
            None,
            "consistency",
            None,
            "stated_miss",
            "Hawking and Penrose prove that a singularity is expected if the universe is spatially closed, or a trapped surface forms, or a past light cone reconverges. Their four assumptions are Einstein's equation with zero or negative cosmological constant, an energy condition on the density and the principal pressures, no closed timelike curves, and a generic condition that every causal geodesic meets curvature that is not specially aligned with it. In the paper, singularity means that a timelike or null geodesic cannot be extended. The theorem states no density at r = 0. The GW150914 ringdown frequency remains a measurement of a remnant.",
            None,
            None,
            "No numeric degree. The theorem concludes geodesic incompleteness under the assumptions in the abstract.",
            None,
            "A passage that was opened shows the interior density staying finite under assumptions that still cover the measured collapse and the measured cosmology, or it states which of the four assumptions fails.",
        ),
        (
            "vacuum-energy",
            "cosmology",
            None,
            "no-free-parameters",
            "Omega_L",
            "quoted_discrepancy",
            "Carroll compares a vacuum estimate cut off at the Planck scale with an observational ceiling. He writes M_Pl = (8 π G)^(−1/2) ~ 10^18 GeV and ρ ~ (10^18 GeV)^4 ~ 2 × 10^110 erg/cm^3, against |ρ| ≤ (10^−12 GeV)^4 ~ 2 × 10^−10 erg/cm^3, and he calls the ratio of those two displays 120 orders of magnitude. He says the cutoff is the scale past which the field theory is no longer trusted. The Ω_Λ row in this ledger is an output of the Planck fit. It is a different quantity from this ratio. The same paper later calls 10^120 an unfair packing of a density, and gives the mass-scale ratio separately. Martin's equations (58), (59), and (516) are stored on their own rows. They do not replace this 120.",
            120.0,
            "orders_quoted",
            "Carroll, equations (19) and (20): 120 orders of magnitude in energy density, at a cutoff M_Pl ~ 10^18 GeV. Not a residual against Ω_Λ.",
            "Ratio of equation (19) to equation (20). Cutoff M_Pl = (8 π G)^(−1/2) ~ 10^18 GeV.",
            "A vacuum calculation whose cutoff and renormalization are both written down lands inside the observational ceiling used in that passage, or the paper withdraws the ratio.",
        ),
        (
            "vacuum-mass-scale",
            "cosmology",
            None,
            "no-free-parameters",
            "Omega_L",
            "quoted_discrepancy",
            "The same review rewrites the cutoff comparison as a mass. With ρ = M^4 he has M_theory ~ M_Pl ~ 10^18 GeV and M_obs ~ 10^−3 eV, and equation (54) is their ratio, about 10^30. He calls this the fairer statement of the same comparison. It is not a second measurement, and it does not replace the 120.",
            30.0,
            "orders_quoted",
            "Carroll, equation (54): about 30 orders of magnitude between the Planck mass and a vacuum mass of about 10^−3 eV.",
            "Equation (54), M_vac(theory) / M_vac(obs) ~ 10^30.",
            "The same conditions that would clear the density ratio clear this rewriting of it.",
        ),
        (
            "vacuum-renormalized",
            "cosmology",
            None,
            "no-free-parameters",
            "Omega_L",
            "quoted_discrepancy",
            "Section IX evaluates the renormalized zero-point sum at μ ≃ 3×10^−25 GeV, the scale he takes from a supernova photon near 500 nm and a Hubble energy. Equation (516) then reads ρ_vac ≃ −2×10^8 GeV^4 plus the bare term, the electroweak piece, the QCD piece, and further contributions. Those other pieces are left as written. They are not added into the −2×10^8. He says that, regardless of μ, this is very far from the often-quoted 10^72 GeV^4. Later he compares equation (516) with the observational 10^−47 GeV^4 and calls the mismatch something like 54 orders, and much less than the often-quoted 122. The 54 is his hedge and is not sharpened here. Carroll's 120 and 30 stay on their own rows. The ρ-versus-μ figure was not digitized.",
            -2e8,
            "GeV4_quoted",
            "Equation (516): −2×10^8 GeV^4 at μ ≃ 3×10^−25 GeV, plus pieces that are not added in. He also says something like 54 orders against 10^−47 GeV^4, which is not stored as a second degree.",
            "Copied from equation (516). Not recomputed from the masses he lists under equation (515).",
            "A renormalized estimate whose every term is written down lands inside the observational ceiling used in that passage. Carroll's cutoff comparison is a separate row.",
        ),
        (
            "vacuum-ew",
            "cosmology",
            None,
            "no-free-parameters",
            "Omega_L",
            "quoted_discrepancy",
            "Equation (58) is the classical electroweak vacuum, ρ_vac^EW ≃ −1.2×10^8 GeV^4 ≃ −10^55 ρ_cri, with ρ_cri ≃ 10^−47 GeV^4. He reaches it from the Higgs potential after writing v ≃ 175 GeV, and he notes that a Higgs mass near 125 GeV was not yet established when the paper was written. He says the result contradicts observations. This is not the cutoff estimate, and it is not added into equation (516).",
            55.0,
            "orders_quoted",
            "Equation (58): about 10^55 times the critical density, for the electroweak piece alone.",
            "Copied from equation (58). Not recomputed.",
            "The electroweak piece he writes lands inside the critical density he uses, or he withdraws the ratio.",
        ),
        (
            "vacuum-qcd",
            "cosmology",
            None,
            "no-free-parameters",
            "Omega_L",
            "quoted_discrepancy",
            "Equation (59) says the same classical problem appears at the QCD transition: ρ_vac^QCD ≃ 10^−2 GeV^4 ≃ 10^45 ρ_cri. He calls it the same problem. It is not added into equation (516).",
            45.0,
            "orders_quoted",
            "Equation (59): about 10^45 times the critical density, for the QCD piece alone.",
            "Copied from equation (59). Not recomputed.",
            "The QCD piece he writes lands inside the critical density he uses, or he withdraws the ratio.",
        ),
        (
            "ckm-pdg-2024",
            "electroweak",
            "ckm-row1",
            "correspondence",
            "Vud",
            "quoted_discrepancy",
            "Review 67 gives its own first-row sum, with the correlations and scale factors of that review. Equation (67.21) is 0.9983(6)(4). The text says this is about an overall 2 sigma deviation from unitarity, and that the deviation increases to 3 sigma if nuclear structure uncertainties are ignored. Section 67.3 writes the same disagreement as 2 sigma with the sum 0.9983(7). The 2 was not replaced by the uncorrelated ledger reading, and the parenthetical 3 was not substituted for the 2.",
            2.0,
            "sigma_quoted",
            "Review 67: about 2 sigma, sum 0.9983(7), with a parenthetical 3 sigma if nuclear structure uncertainties are ignored.",
            "Quoted from equation (67.21) and section 67.3. Not recomputed from the three dial bars.",
            "A later edition of this review, read the same way, prints a first-row deficit of 1 sigma or below on the extraction it actually uses.",
        ),
        (
            "neff-sm",
            "cosmology",
            "N-eff",
            "correspondence",
            "N_eff",
            "not_a_failure",
            "The Standard Model value stored on solution N-eff sits inside the Planck-plus-BAO extension bar. The white-paper source of 3.046 was not re-opened for this row. The residual is the ledger arithmetic on that stored result and the dial uncertainty.",
            neff_z,
            "sigma",
            f"Ledger residual of the stored Standard Model value against the dial bar: z = {neff_z:.2f}.",
            "(N_eff dial − solution N-eff) / dial uncertainty.",
            "A later stored Standard Model value falls outside that bar.",
        ),
        (
            "lensing-amplitude",
            "cosmology",
            "lensing",
            "correspondence",
            "lensing",
            "not_a_failure",
            "Flat ΛCDM, as stored on the lensing solution, predicts an amplitude of 1. The dial measurement of A_φ over multipoles 8 to 400 contains that prediction. The maps were not opened, so a change in the shape of the spectrum is not scored.",
            lens_z,
            "sigma",
            f"Ledger residual of A_φ = 1 against the dial amplitude: z = {lens_z:.2f}.",
            "(A_φ − 1) / dial uncertainty.",
            "The stored prediction 1 falls outside the dial amplitude, or a map-level test is loaded and failed.",
        ),
        (
            "llr-earth-moon",
            "gravity",
            "llr",
            "correspondence",
            "llr_ep",
            "not_a_failure",
            "General relativity predicts zero Earth-Moon gravitational-to-inertial mass difference. The EPM21 dial residual contains zero. The lunar normal points were not copied, and this row does not convert the mass ratio into a Nordtvedt parameter.",
            llr_z,
            "sigma",
            f"Ledger residual from zero: z = {llr_z:.2f}.",
            "Δ(m_g/m_i) / dial uncertainty.",
            "The dial center moves more than its uncertainty away from zero.",
        ),
        (
            "redshift-skytree",
            "gravity",
            "redshift",
            "correspondence",
            "redshift",
            "not_a_failure",
            "General relativity predicts a fractional redshift deviation of zero. The Tokyo Skytree dial bar contains zero. The millimetre-scale gradient is a different quantity and is not this test.",
            red_z,
            "sigma",
            f"Ledger residual from zero: z = {red_z:.2f}.",
            "α / dial uncertainty.",
            "The Skytree center moves more than its uncertainty away from zero.",
        ),
        (
            "isl-yukawa",
            "gravity",
            "isl",
            "correspondence",
            "isl",
            "not_a_failure",
            "General relativity predicts a Yukawa strength of zero at every range. The dial point is an upper limit, |α| < 1 at 38.6 μm, and zero sits under it. The exclusion contour was not copied, so another range is not scored by this row.",
            None,
            None,
            "No sigma. The prediction sits under a one-point upper limit.",
            None,
            "A predeclared strength at 38.6 μm exceeds 1, or the contour is loaded and a declared range fails it.",
        ),
        (
            "proton-stable",
            "electroweak",
            "proton-decay",
            "falsifiable",
            "proton_decay",
            "not_a_failure",
            "The Standard Model conserves baryon number perturbatively and predicts no observable proton decay. The dial is a lower limit on τ/B(p→e+π0). The incumbent solution stores no lifetime, so there is no residual. The limit is the test for a candidate that does predict a short lifetime.",
            None,
            None,
            "No residual. The incumbent solution stores no lifetime.",
            None,
            "A candidate partial lifetime in the dial channel falls below the stored limit.",
        ),
        (
            "snia-w0",
            "cosmology",
            "snia",
            "correspondence",
            "snia",
            "not_a_failure",
            "Flat ΛCDM says w0 = −1. The incumbent solution quotes a combined fit w0 = −1.03 ± 0.03 and does not recompute it from the 1701 moduli. The STAT+SYS covariance file is stored and hashed. It is not used in this residual. The quoted interval contains −1. This row stores no new residual.",
            None,
            None,
            "No residual. The quoted combined fit was not recomputed, and −1 sits inside the quoted uncertainty.",
            None,
            "A declared fit of the loaded moduli, with the covariance, puts w0 outside |z| ≤ 1 of −1.",
        ),
        (
            "muon-g-2-now",
            "qed",
            "a-mu",
            "correspondence",
            "a_mu",
            "not_a_failure",
            "The journal-version abstract of the 2025 white paper gives a_μ^SM = 116592033(62)×10^−11 and, against E821 plus Fermilab runs 1–6, a difference of 38(63)×10^−11. It says there is no tension at that precision. The same two numbers are already the Standard Model row and solution a-mu. The experimental dial bar was not changed. The contribution table lists an electroweak piece 154.4(4), a hadronic-vacuum-polarization piece 7045(61), and a hadronic-light-by-light piece 115.5(9.9), each in units of 10^−11. Those are quotes. They were not added up again, and no QED piece was copied. The 188-page narrative was not read.",
            None,
            None,
            "No new residual. The abstract's 38(63)×10^−11 matches the difference already stored on solution a-mu, and that difference sits inside the experimental bar.",
            "Quoted from the journal-version abstract. Not recomputed by subtracting the contribution table.",
            "A later white paper, read the same way, moves the Standard Model value outside the experimental bar.",
        ),
        (
            "goroff-coefficient",
            "gravity",
            None,
            "consistency",
            None,
            "quoted_discrepancy",
            "Four opened writings give the same two-loop coefficient, 209/2880. Gies, Knorr, Lippoldt, and Saueressig equation (1) multiplies it by 1/ε and 1/(16π²)². Alvarez, Anero, and Velasco-Aja equation (4) multiplies it by 1/(n−4) and 1/(4π)^4. Their bibliography [16] is Goroff and Sagnotti, Nucl. Phys. B 266, 709 (1986), and van de Ven, Nucl. Phys. B 378, 309 (1992). Goroff's Caltech thesis equation (6.10) multiplies it by 1/(ε (4π)^4), and Table 1 totals 209/(2880 ε) in both columns. Van de Ven equation (6.30), read from journal page 344 of the DESY-91-115 scan, writes the divergent part as minus (1/ε) times (209/2880) times 1/(16π²)² times the integral of the Weyl cube. Reference [4] on journal page 364 names the 1985 letter and the 1986 journal together. The equation number in that paper is (6.30), not (6.10). The journal article was not opened. The Gies, Alvarez, thesis, and van de Ven prefactors were not converted into each other. Alvarez equation (3) remains 1/60 and 7/10. Equation (5.24) remains 1/120 and 7/20. This degree is the shared coefficient. It is not a sigma against a cross section. The asymptotic-safety fixed point in the Gies paper was not scored.",
            209 / 2880,
            "coefficient_quoted",
            "Shared coefficient 209/2880, from Gies equation (1), Alvarez equation (4), Goroff's thesis equation (6.10) and Table 1, and van de Ven equation (6.30). The 1986 journal article was not opened. Not a cross-section residual.",
            "209/2880, as printed in the opened equations.",
            "A calculation that was opened shows this coefficient absent through the order the spec requires, or absorbs it into a quantity already on the dial.",
        ),
        (
            "ckm-cited-delta",
            "electroweak",
            "ckm-row1",
            "correspondence",
            "Vud",
            "quoted_discrepancy",
            "The introduction of Cirigliano et al. writes Δ_CKM = −1.48(53)×10^−3, as obtained for example in their reference [13], and says it deviates from zero at the 3σ level. The 3σ is their wording. Dividing 1.48 by 0.53 was not stored as a sigma. This number is not the abstract's ~3σ, not the PDG review's about 2σ, and not the uncorrelated reading of the three direct PDG magnitudes. Equation (5.1) gives λ = 0.22497 ± 0.00027 with χ²_min = 53 when the SM is fit to the L observables only. That λ is a quote, not the dial |Vus|. Table 3 counts 41, 53, 145, 94, and 239 measurements. Table 4, with the CDF W mass included, reports Δχ² = 66, 73, 77, 73 and ΔAIC = 50, 57, 59, 55. Excluding CDF, section 6.3 reports ΔAIC = 7. The scenario table gives 2(RH) a ΔAIC of 18. Figure 3 marks the CDF W mass at 7.7σ. That mark was not loaded as a W mass.",
            -1.48e-3,
            "delta_CKM_quoted",
            "Cited Δ_CKM = −1.48(53)×10^−3. Their word for it is 3σ. Not recomputed, and not a replacement for the other three CKM rows.",
            "Copied from the introduction, which attributes the fit to reference [13].",
            "A later extraction that this paper or the PDG review adopts puts Δ_CKM inside the uncertainty they print, on a declared fit.",
        ),
        (
            "sm-parameter-count",
            "flavor",
            None,
            "no-free-parameters",
            None,
            "not_derived",
            "Mario Fernández Navarro's thesis writes three counts, not one. The SM contains 19 parameters: the three gauge couplings and θ-bar_QCD, nine fermion masses and four quark mixing parameters, the Higgs vacuum value, and the Higgs mass. If neutrinos are Dirac, he writes that the flavour sector contains 26 parameters. If they are Majorana, 28. The wording is his. Adding 7 or 9 to 19 is ledger arithmetic and was not substituted for the sentences. The three counts are quotes. None is a measurement, and none is a sigma. The Higgs mass he quotes, 125.25 ± 0.17 GeV, was not loaded. The rows for α, the electroweak inputs, the CKM angles, and the neutrino angles already say those inputs are not derived. This row is the sourced list behind the range the spec called about 19 to 26, and it keeps the 28.",
            None,
            None,
            "No single degree. The thesis lists 19, 26, and 28. They were not collapsed.",
            None,
            "One predeclared expression produces the gauge couplings, the fermion masses, the mixings, and the Higgs parameters that this thesis enumerates, inside the dial bars, without a separate fit for each.",
        ),
        (
            "thooft-onshell",
            "gravity",
            None,
            "consistency",
            None,
            "not_a_failure",
            "On shell, pure gravity at one loop has a vanishing counterterm. Equation (6.4) is R^μ_ν = 0 and R = 0. Equation (6.6) is Δℒ_grav = 0. Section 8 says the one-loop divergences of pure gravitation can be transformed away by a field renormalization. The identity used there, R_αβν R^{αβν} − 4 R_αβ R^{αβ} + R² equal to a total derivative, is stated to hold in four dimensions only. This row does not clear equation (6.5), and it does not clear the two-loop coefficient.",
            0.0,
            "coefficient_quoted",
            "Equation (6.6): the on-shell pure-gravity one-loop counterterm is 0. Not a sigma. Not a clearance of the scalar counterterm or of 209/2880.",
            "Equation (6.6), using equation (6.4).",
            "This row stays a non-failure for on-shell pure gravity at one loop. Gravity plus a scalar is thooft-scalar. The two-loop coefficient is goroff-coefficient.",
        ),
        (
            "thooft-scalar",
            "gravity",
            None,
            "consistency",
            None,
            "quoted_discrepancy",
            "Inserting the scalar equations of motion, equation (6.3), into equations (5.22) and (5.24) produces equation (6.5): Δℒ_grav.scal = √g/ε times (203/80) R². The paper says this counterterm is not of a type present in the original Lagrangian (4.1), and is therefore non-renormalizable. Section 8 says divergences of physically meaningful quantities remain and cannot be absorbed in the parameters of the theory. Setting the improvement coefficient a to 1/12 reduces one class of divergences and still leaves divergences. The authors say the final result seems not to be of any simple form, and that they are less than sure there is no way out. No leftover coefficient was invented for that caveat. This 203/80 is not a sigma against a cross section, and it does not replace equation (6.6) or 209/2880.",
            203 / 80,
            "coefficient_quoted",
            "Equation (6.5): 203/80. A counterterm coefficient, not a residual against a measured cross section.",
            "Equation (6.5).",
            "An opened calculation absorbs this counterterm into a parameter already on the dial, or shows the coefficient is zero under the assumptions written in section 6.",
        ),
    ]

    conn.executemany(
        """
        INSERT INTO failure (
          id, theory_id, solution_id, criterion_id, observable_id, kind,
          how, degree_value, degree_unit, degree_text, formula, would_pass_if
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        rows,
    )

    links = [
        (
            "h0-dial-bars",
            "planck-2018-h0",
            "Section 3.2 gives H0 = (67.36 ± 0.54) km s^−1 Mpc^−1 at 68% for TT,TE,EE+lowE+lensing, and calls it the best estimate assuming base ΛCDM.",
        ),
        (
            "h0-dial-bars",
            "h0dn-2026",
            "The abstract and the results passage give the baseline H0 = 73.50 ± 0.81 km s^−1 Mpc^−1.",
        ),
        (
            "h0-paper-early",
            "h0dn-2026",
            "The abstract says that baseline is 7.1σ from 67.24 ± 0.35 and 5.0σ from the DESI DR2 value 68.51 ± 0.58. The results passage says the result differs by more than 6σ from Planck-calibrated ΛCDM and by more than 7σ from the Planck+SPT+ACT value 67.24 ± 0.35.",
        ),
        (
            "lithium-review",
            "pdg-bbn-2024",
            "Section 24.5 says Li/H from reference [44], (4.72 ± 0.7) × 10^−10, is a factor 3.1 higher than equation (24.4) and that this is a 4.4σ discrepancy. Equation (24.4) is the observed (1.6 ± 0.3) × 10^−10.",
        ),
        (
            "bbn-deuterium-helium",
            "pdg-bbn-2024",
            "The review says that if the lithium constraint is excluded, D/H and helium-4 are in agreement. The concordant baryon density is then the one from deuterium.",
        ),
        (
            "sparc-baryons",
            "lelli-2016",
            "Equation (2) is the baryonic velocity. Equation (7) sets Υ_bul = 1.4 Υ_disk. Figure 5 uses Υ_disk = 0.5 and Υ_bul = 0.7. The science sample drops Q = 3 and i < 30° and is stated as 153 galaxies. Section 5.3 says dwarf ratios stay near 0.3 to 0.6 at Υ⋆ = 0.5. The fraction on this row is the ledger's arithmetic, not a mean read off the figures.",
        ),
        (
            "ckm-abstract",
            "cirigliano-2024",
            "The abstract says recent Standard Model analyses find about 3σ tensions in Cabibbo-universality tests of meson, neutron, and nuclear beta decays. The body was read. The cited Δ_CKM and the fit tables are on other rows and do not replace this abstract wording.",
        ),
        (
            "gravity-loops",
            "thooft-1974",
            "Equation (5.24) is the off-shell pure-gravity counterterm, with coefficients 1/120 and 7/20. Equation (6.6) sets the on-shell pure-gravity counterterm to zero. Equation (6.5) is √g/ε times (203/80) R² for gravity plus a scalar, and the text says that term is not in Lagrangian (4.1). Section 8 says the pure-gravity one-loop divergences can be transformed away by a field renormalization in four dimensions, while the scalar case cannot be absorbed.",
        ),
        (
            "gravity-loops",
            "goroff-1986",
            "The abstract says a two-loop calculation shows that the S-matrix of Einstein gravity contains non-renormalizable ultraviolet divergences in four dimensions.",
        ),
        (
            "gravity-singularity",
            "hawking-1970",
            "The abstract says singularities, meaning timelike or null geodesic incompleteness, are expected for a closed universe, a trapped surface, or a reconverging past light cone, if Einstein's equation holds with zero or negative cosmological constant, the energy condition holds, there are no closed timelike curves, and the generic curvature condition holds.",
        ),
        (
            "vacuum-energy",
            "carroll-2000",
            "Equations (19) and (20) are a Planck-cutoff density ~ (10^18 GeV)^4 and an observational ceiling (10^−12 GeV)^4. The text says their ratio is the famous discrepancy of 120 orders of magnitude.",
        ),
        (
            "vacuum-mass-scale",
            "carroll-2000",
            "Equation (54) rewrites the same cutoff comparison as a ratio of mass scales, about 10^30, and the text calls that the fairer characterization.",
        ),
        (
            "vacuum-renormalized",
            "martin-2012",
            "Equation (516) is −2×10^8 GeV^4 plus the bare, electroweak, and QCD pieces, at μ ≃ 3×10^−25 GeV. He says this is very far from 10^72 GeV^4 for any μ, and later that the mismatch with 10^−47 GeV^4 is something like 54 orders, much less than 122. The other pieces are not added in.",
        ),
        (
            "vacuum-ew",
            "martin-2012",
            "Equation (58) is ρ_vac^EW ≃ −1.2×10^8 GeV^4 ≃ −10^55 ρ_cri, with ρ_cri ≃ 10^−47 GeV^4. He says a Higgs mass near 125 GeV was not yet established, and that the result contradicts observations.",
        ),
        (
            "vacuum-qcd",
            "martin-2012",
            "Equation (59) is ρ_vac^QCD ≃ 10^−2 GeV^4 ≃ 10^45 ρ_cri. He calls it the same problem as the electroweak piece.",
        ),
        (
            "lithium-review",
            "fields-2020",
            "Equation (25) prints Li7/H = (4.72 ± 0.72)×10^−10, with peak 4.71×10^−10. The PDG's ±0.7 is a rounding of this uncertainty. The review's 4.4σ is not recomputed here.",
        ),
        (
            "fields-lithium",
            "fields-2020",
            "Equation (25) is the yield. Equation (6) prints the observed (1.6 ± 0.3)×10^−10, the same center as the dial. The residual uses the yield and the dial, with ±0.72, and does not use the review's 4.4σ.",
        ),
        (
            "fields-deuterium",
            "fields-2020",
            "Equation (23) is (2.57 ± 0.13)×10^−5. Equation (5) prints an observed (2.55 ± 0.03)×10^−5, which was not loaded as a measurement.",
        ),
        (
            "fields-helium",
            "fields-2020",
            "Equation (22) is Y_p = 0.24691 ± 0.00018. The peak in parentheses is the same number.",
        ),
        (
            "muon-g-2-now",
            "wp25-2025",
            "The journal-version abstract gives 116592033(62)×10^−11 and a difference 38(63)×10^−11 against E821 plus Fermilab runs 1–6. The summary table lists the electroweak, hadronic-vacuum-polarization, and hadronic-light-by-light pieces. No QED piece was copied.",
        ),
        (
            "ckm-pdg-2024",
            "pdg-vud-2024",
            "Equation (67.21) is 0.9983(6)(4), described as about an overall 2 sigma deviation, rising to 3 sigma if nuclear structure uncertainties are ignored. Section 67.3 states a 2 sigma disagreement with the sum written 0.9983(7).",
        ),
        (
            "goroff-coefficient",
            "gies-2016",
            "Equation (1) is Γ_GS = (1/ε) (209/2880) 1/(16π²)² times the integral of the Weyl cube. The text says that counterterm cancels the two-loop divergence in dimensional regularization.",
        ),
        (
            "goroff-coefficient",
            "alvarez-2022",
            "Equation (4) is 1/(n−4) (209/2880) 1/(4π)^4 times the Weyl cube. Bibliography [16] is Goroff and Sagnotti 1986 and van de Ven 1992. Equation (3) writes (1/60) R² + (7/10) R_μν² and cites 't Hooft and Veltman as [28].",
        ),
        (
            "gravity-loops",
            "gies-2016",
            "Equation (1) supplies the coefficient that the 1986 pages did not. The fixed-point conclusion of this paper was not scored.",
        ),
        (
            "gravity-loops",
            "alvarez-2022",
            "Equation (3) is their writing of the one-loop formula, 1/60 and 7/10. Equation (4) is their writing of the two-loop coefficient. Equation (5.24) of the 1974 paper is a different writing, 1/120 and 7/20, and was not substituted for equation (3).",
        ),
        (
            "ckm-cited-delta",
            "cirigliano-2024",
            "The introduction writes Δ_CKM = −1.48(53)×10^−3, citing reference [13], and calls it a 3σ deviation. Equation (5.1), Tables 3 and 4, and the scenario table were read and stored as quotes.",
        ),
        (
            "sm-parameter-count",
            "navarro-2026",
            "The thesis says the SM contains 19 parameters, and that the flavour sector contains 26 parameters if neutrinos are Dirac, or 28 if they are Majorana.",
        ),
        (
            "flavor-angles",
            "nufit-2024",
            "Table 1 gives the with-SK normal-ordering dial: sin²θ13 = 0.02215 +0.00056/−0.00058 and δ_CP = 212 +26/−41 degrees. The abstract says normal ordering is preferred by Δχ² = 6.1 only when the Super-Kamiokande table is included. NuFIT 6.1 was not loaded.",
        ),
        (
            "thooft-onshell",
            "thooft-1974",
            "Equation (6.6) is Δℒ_grav = 0 after equation (6.4), R^μ_ν = 0 and R = 0. Section 8 says the one-loop divergences of pure gravitation can be transformed away by a field renormalization, because R_αβν R^{αβν} − 4 R_αβ R^{αβ} + R² is a total derivative in four dimensions only.",
        ),
        (
            "thooft-scalar",
            "thooft-1974",
            "Equation (6.5) is √g/ε times (203/80) R². The text says this counterterm is not of a type present in Lagrangian (4.1) and is therefore non-renormalizable. Section 8 says divergences of physically meaningful quantities remain and cannot be absorbed. Setting a to 1/12 is of little help. The leftover coefficient of section 7 was not given in a simple form and was not invented.",
        ),
        (
            "goroff-coefficient",
            "goroff-thesis-1986",
            "Equation (6.10) writes 209/(2880 (4π)^4 ε) in front of the Riemann-cube integral. Table 1 totals 209/(2880 ε) in both columns. This thesis is not the 1986 journal article, which was not opened. Off-shell coefficients in equation (6.11) were not copied.",
        ),
        (
            "gravity-loops",
            "goroff-thesis-1986",
            "The thesis writes the same 209/2880 already stored from Gies equation (1) and Alvarez equation (4). It is not the journal article.",
        ),
        (
            "goroff-coefficient",
            "vandeven-1992",
            "Equation (6.30), journal page 344, is minus (1/ε) times (209/2880) times 1/(16π²)² times the Weyl-cube integral. The text says this agrees with reference [4]. Reference [4] is Goroff and Sagnotti, Phys. Lett. B 160 (1985) 81 and Nucl. Phys. B 266 (1986) 709. The equation number is (6.30), not (6.10).",
        ),
        (
            "gravity-loops",
            "vandeven-1992",
            "Equation (6.30) is an independent calculation of 209/2880. It is not the 1986 journal article. Appendix E was not copied.",
        ),
    ]
    conn.executemany(
        "INSERT INTO failure_paper (failure_id, paper_id, claim) VALUES (?, ?, ?)",
        links,
    )
