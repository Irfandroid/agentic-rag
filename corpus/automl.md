# AutoML and the blood donation project

The first project searches a small, explicit pipeline space instead of trusting one model. Each candidate combines a scaler with a classifier, and four-fold stratified cross-validation ranks them by ROC AUC.

The search space contains logistic regression, a shallow random forest, and histogram gradient boosting. The winner is refit on the training split and evaluated once on a holdout split. No test row influences preprocessing or model choice.

The decision threshold is not 0.5 by default. It is the lowest threshold that still reaches seventy percent recall on the holdout set, because a missed repeat donor costs more than an extra reminder.

Feature importance is reported for the chosen pipeline. Probabilities are calibrated enough for ranking, but the report treats them as scores, not clinical risk. The CSV is synthetic and generated with a fixed seed.
