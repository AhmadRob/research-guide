# Research.guide · research methods, simply

A free study guide to research methods and experiment design in computing, built for **ICS 500 Research Methods & Experiment Design in Computing** at KFUPM (Dr. Moataz Ahmed, Term 261).

**Live site:** https://ahmadrob.github.io/research-guide/

## What's inside

- 26 topic pages in five parts: doing research, describing data, uncertainty and decisions, designing experiments, presenting and modelling. All slide modules 1–9.
- Focus on what the course stresses: confidence intervals, α and β, p-values, experiment design, interpretation, presentation and threats to validity.
- The Term 261 midterm, fully solved, with charts.
- Reference pages for research: *Which method?*, *A paper, step by step* (the course's example paper), and a formula sheet with the meaning of each formula.
- 30 charts, 7 interactive tools (CI explorer, α/β/power, p-value, CI coverage simulation, exact rank-sum test, sample size, counting), practice with answers, quizzes, a glossary and flashcards.
- Light and dark theme, search (press `/`), Quick revision mode, phone layouts.

## Editing

The pages are generated. The source is in `_source/` (Jekyll does not publish folders that start with `_`): `src/pages/*.html` (one file per page), `src/topics.json` (parts and order), `src/glossary.json`, `src/figs.py` (charts), `src/widgets.js` (tools), `src/rg.css`. Run `python3 build.py` inside `_source/`; it writes `_source/site/`. Copy those files to the repository root.

## Credit

Based on the course ICS 500 taught by Dr. Moataz Ahmed at King Fahd University of Petroleum and Minerals (KFUPM). Prepared by Ahmed Abu Alrob ([@AhmadRob](https://github.com/AhmadRob)). Not official course material. The earlier version is [ICS-500-Study-Notes](https://ahmadrob.github.io/ICS-500-Study-Notes/). Sister guides: [Metrics.guide](https://ahmadrob.github.io/software-metrics-guide/) and [Algo.guide](https://ahmadrob.github.io/algo-guide/).
