# CPU5006 — Car acceptability experiment

Python 3, standard library only. Run `python experiment.py` from this directory. It validates the supplied UCI data, applies two manually authored rule sets, prints metrics and writes predictions.csv. results.txt records the execution. The class spelling in the actual data is `vgood`, not `v-good` as in the accompanying description.

The rule sets are illustrative hypotheses, not the original DEX rules. No model fitting was performed. Results describe the complete supplied benchmark only; they do not establish external validity or isolate the causal effect of hierarchy.

Data: Bohanec, M. (1997), Car Evaluation, UCI Machine Learning Repository, https://doi.org/10.24432/C5JP48. Original metadata supplied alongside data. AI assistance: OpenAI ChatGPT, 26 November 2026, used to propose rules, implement code and draft analysis; student should independently rerun, review and adapt before submission.
