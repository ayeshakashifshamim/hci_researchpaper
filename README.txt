HCI PROJECT — Grocery application usability and Sahulat

IEEE_Paper.pdf — Research paper
Phase_3a_Report.pdf — Results compilation report
HCI_Overleaf_Source.zip — Editable LaTeX and figures; compile main.tex or report.tex using pdfLaTeX.
Data/ — Original participant, task, questionnaire, observation and navigation materials, including both Sahulat datasets.
Analysis/ — Recalculated statistical outputs and Python analysis script. Use these outputs in preference to earlier summary tables embedded in the original workbooks.

Reproduce the analysis: python Analysis/analyze_records.py
Dependencies: pandas (2.2+), numpy, scipy, statsmodels, openpyxl.
The supplementary observations use a separate identifier scheme and scale. Sahulat participant IDs correspond to the commercial IDs after removing the initial S. Timing start rules differ across stages.

Data verification: the authors confirm the sessions were conducted and recorded. Earlier documentation identifies matching generated task and questionnaire records, and the original commercial workbook contains a generation-seed entry. Verification against original observations remains necessary before treating the numerical estimates as established empirical findings. Original data files are preserved unchanged.

Prototype: https://sahulat-grocery-study.akshamim1990.chatgpt.site/
