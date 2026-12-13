# Credit approval policy

The credit project keeps the model and the business rule separate. A calibrated logistic regression ranks applications, then a capacity setting decides how many can be approved. The threshold comes from the validation split, not from the test split.

Missing income and employment values are imputed inside the pipeline, so cross-validation never sees a leaked mean. Categorical purpose and housing fields are one-hot encoded with unknown categories ignored.

Every decision carries three reason codes. A reason code multiplies a model coefficient by the transformed value of one feature and reports whether it supports approval or rejection.

The fairness note is explicit: age is collected in the raw data but excluded from the model. The report does not claim the policy is fair, only that the excluded field cannot drive the score directly.

The model is a decision aid. A rejected applicant should be able to ask a person why, and the reason codes are the starting point for that conversation.
