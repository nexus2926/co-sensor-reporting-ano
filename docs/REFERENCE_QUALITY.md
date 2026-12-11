# Reference quality and interpretation

The main results use the archive reference labels after the notebook's standard preprocessing. A post hoc screen identified the ten Oslo site-hours with an hourly reference mean above 2 ppm. Two device-file copies per hour showed 7–24 consecutive reported minutes at or above 30 ppm. Hourly means were 5.27–15.62 ppm and median minute readings were 0.13–0.37 ppm. The copies refer to the same instrument. Site or maintenance records are needed to establish what caused the episodes.

The sensitivity leaves the supervised split boundaries, sensor features and fault sequences intact. It masks the screened reference labels and refits the models and reporting thresholds. It is run from the exported hourly table. The unscreened Antwerp control uses the same exported table and software, so the screened and unscreened fits use the same input precision.

For simulated six-hour CO-only loss in held-out Antwerp, the unscreened control yields a mean absolute error of 0.1470 ppm for ungated fallback and 0.0647 ppm for the gated policy. Both are approximately 0.0637 ppm after screening. Coverage during actual CO gaps stayed between 0.2% and 9.6% across cities in the screened analysis.

The validation objective averages error fractions across site-hours with accepted predictions. In the test conditional-risk calculation, site-hours with only partial release contribute proportionally less. The 10% empirical validation objective describes tuning on the validation set.

The baseline archive retains the exploratory grouped attribution table and figure. The clean refit weighting gives repeated draws of a site-hour the same aggregate weight as a single draw. Interpret those plots as descriptive refit comparisons. The separate paired error intervals resample site-time block totals and are independent of the attribution refits.
