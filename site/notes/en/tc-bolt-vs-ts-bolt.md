---
title: TC bolt vs TS bolt: same method, different standards and grades
desc: TC bolts and TS bolts are both torque-shear types tightened until the pintail breaks off. The standards and grades to confirm before quoting.
date: 2026-12-04
lib: ks-b-2819, t-f10t, astm-f3125, gr-f3125-a325, gr-f3125-a490, ks-b-1010, p-structural-set
---
RFQs and BOMs for steel structure bolts say "TC bolt" in some places and "TS bolt" in others. People often ask whether these are different products. Looking only at how they are tightened, they are the same kind. What decides the quotation is not the name but **which grade of which standard**.

This note covers what the two names refer to, how the Korean S10T differs from the US TC types, and how not to confuse them with F10T sets.

## Both names refer to the torque-shear type

- **TS** means torque-shear. The Korean standard is KS B 2819 (sets of torque-shear type high-strength bolts, hex nuts and plain washers for structures), and on site these sets are commonly called S10T, T/S bolts or TS bolts.
- **TC** (tension control) is the name for the US F1852 and F2280 sets. In ASTM F3125 they are the twist-off type grades, and their head markings are A325TC and A490TC.
- The two methods are the same. On Korean sites an S10T set is sometimes also called a TC bolt.

In short, a line that says only "TC bolt" does not tell you whether it is a Korean S10T set or F1852/F2280 from a US drawing. Ask this first.

## How they are tightened: until the pintail breaks off

There is a pintail outside the breaking groove at the thread end. The tightening tool takes the reaction force on the pintail while tightening, and when the groove twists and breaks off, the specified axial force has been introduced.

- For positions where the tightening tool does not fit, decide the tightening method separately at the design stage.
- For hex sets (F10T), torque-controlled tightening sets the tightening torque after checking the torque coefficient value of the set (on the certificate). Because the tightening methods differ, **S10T and F10T sets are not used interchangeably.**

## Korean S10T and US F1852/F2280 are different standards

The method is the same, but the strength systems and dimensions differ.

- **S10T (KS B 2819)**: specified as sets used mainly for steel structures in the range of 0 °C to 60 °C. The strength values are not KS values but those of the equivalent Japanese set (JSS II 09): tensile strength 1000 to 1200 MPa and yield strength 900 MPa or more.
- **F1852 (ASTM F3125)**: an inch set, 120 ksi class (Group 120), 1/2" to 1-1/4".
- **F2280 (ASTM F3125)**: an inch set, 150 ksi class (Group 150), 1/2" to 1-1/4".

Since 2015, F1852 and F2280 have been grouped as grades within ASTM F3125. F3125 is specified on US design drawings, and the Korean standards for the same use are the KS B 1010 (F10T) and KS B 2819 (S10T) sets. **Their strength systems and dimensions differ, so they are not interchanged.**

## Do not confuse them with F10T sets

In the grade marking, F is the friction grip hex set, S is the torque-shear type set, and the number is the lower limit of tensile strength (× 100 MPa). By Japanese standards, F10T and S10T both have a tensile strength of 1000 to 1200 MPa and a yield strength of 900 MPa or more (F10T per JIS B 1186, S10T per JSS II 09; not KS values).

Even at the same strength level, the set type and tightening method differ. Common cases in BOMs:

- **A line that says only "HTB"**: check whether it is an F10T set or S10T, and the nominal size and length.
- **A line that says only "high-strength bolt"**: it often means 8.8 or 10.9 hex bolts rather than a structural set. Check the set standard and grade marking.
- **Substitution with 10.9 hex bolts**: do not replace an F10T set with general 10.9 hex bolts and nuts. The strength and torque coefficient requirements per set differ.

## What to check in an RFQ

1. **Standard and grade**: KS B 2819 S10T, or ASTM F3125 Grade F1852 or F2280. If it says only "TC bolt", ask back.
2. **Nominal size and length**: confirm metric or inch at the same time.
3. **Set lot**: receive sets with the bolt, nut and washer grouped in one lot. Do not mix parts from other lots or other standards, and do not reuse a set that has been used once.
4. **Service conditions**: for KS B 2819 sets used outside 0 °C to 60 °C, or positions where the tightening tool does not fit, write it on the C&D list as a point for the designer to confirm.
5. **Coating**: the higher the strength, the more sensitive to hydrogen delayed fracture. RCSC does not permit hot-dip or mechanical galvanizing for the 150 ksi class of US ASTM F3125 (A490 and F2280). For Korean sets such as S10T the standards glossary has no basis for permitting a coating, so for a line that specifies a coating, confirm that it was decided at the design stage.

Related product pages: [Tension control structural bolt set](/en/products/tension-control-structural-bolt-set), [Metric high-strength structural bolting assembly](/en/products/high-strength-structural-bolting-assembly-metric) and [High-strength structural bolt set A325/A490](/en/products/high-strength-structural-bolt-set-a325-a490). See also the glossary entries [KS B 2819](/en/lib/ks-b-2819), [F10T and S10T grades](/en/lib/t-f10t) and [ASTM F3125](/en/lib/astm-f3125).

## Summary

- TC bolts and TS bolts are both torque-shear types tightened until the pintail breaks off. Check the standard and grade rather than the name.
- Korean S10T (KS B 2819) and US F1852/F2280 (ASTM F3125) differ in strength system and dimensions, so they are not interchanged.
- S10T and F10T sets are not used interchangeably because their tightening methods differ. Ask back on any line that says only "HTB".
