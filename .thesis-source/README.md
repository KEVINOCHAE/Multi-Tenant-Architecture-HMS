# Nankai University Master's Thesis — Research-Focused Draft

Editable XeLaTeX / Overleaf project formatted against the predecessor thesis supplied by the author.

## Applied corrections
- Cover author: **OCHAYE KEVIN ODHIAMBO**.
- Cover research area: **系统架构与信息安全** (System Architecture and Information Security).
- Thesis committee chair retained as **宫云战**; reviewer corrected to **朱献忠教授** (Professor Zhu Xianzhong).
- Cover retains the shared supervisor and College of Software details from the supplied predecessor template.
- Author information table uses **Ochaye Kevin Odhiambo** on one line, student number **2120256036**, defence date **2027年5月23日**, email **kevinochae.ko@gmail.com**, and telephone **+86 18322775734**.
- Chinese abstract has been aligned in meaning and coverage with the English abstract; it is a translation, not a character-for-character copy.
- List of Tables and List of Figures headings are in English.
- Chapter 6 contains 6.1 Appendix A (alphabetically ordered glossary with bold terms and hyphen definitions), 6.2 Appendix B (alphabetical abbreviation table), and 6.3 Appendix C (illustrative key code implementation).
- Acknowledgements and the author's résumé have been populated from the author's supplied wording and details. The acknowledgement's additional professor name remains a placeholder for confirmation.
- All 69 bibliography entries are retained, and the current LaTeX citation record confirms that all 69 reference keys are cited in the thesis text.

## Formatting
- A4 paper, equal 2.5 cm left and right margins, centered page layout.
- Cover and author-information table follow the supplied Nankai College of Software thesis layout.
- Chinese/English front matter, contents, English lists of tables and figures, six numbered chapters, references, acknowledgements and author résumé.
- Running chapter headers and centered page numbers.

## Research and evidence status
- The approved research direction remains focused on secure multi-tenancy, hierarchical organisational authorisation, tenant-aware APIs/data access, controlled AI-agent tool integration, auditability and a deterministic simulated triage workflow.
- Chapter 4 and Chapter 5 remain evidence-dependent reporting frameworks. Replace them with actual implementation and evaluation evidence after the system is developed. No test results or implementation status should be represented as completed unless verified.
- Healthcare data and triage examples are synthetic; the simulated triage component is not clinically validated.
- Bibliographic entries are preserved from the existing thesis draft; bibliographic metadata and source details still require a final verification pass.

## Compile
Use XeLaTeX twice:

```bash
xelatex main.tex
xelatex main.tex
```

Upload the ZIP contents to Overleaf and select XeLaTeX as the compiler.
