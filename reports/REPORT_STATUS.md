# Model Evaluation Status

## Training completed

The Spam Email Detector has been trained and evaluated using the Apache SpamAssassin Public Mail Corpus.

### Dataset
- Total emails: 4,513
- Ham: 2,722
- Spam: 1,791
- Training samples: 3,610
- Testing samples: 903

### Model
TF-IDF vectorization with Multinomial Naive Bayes (alpha = 0.5).

### Evaluation results

| Metric | Result |
|---|---:|
| Accuracy | 97.67% |
| Spam Precision | 99.13% |
| Spam Recall | 94.97% |
| Spam F1-score | 97.00% |

### Confusion Matrix

| Actual / Predicted | Ham | Spam |
|---|---:|---:|
| Ham | 542 | 3 |
| Spam | 18 | 340 |

### Limitations
- The dataset is historical and may not represent modern spam patterns.
- Evaluation uses one stratified 80/20 train-test split.
- Independent external validation has not been performed.
- The model does not authenticate senders, inspect attachments, or verify link destinations.
- Predicted probabilities should not be interpreted as calibrated guarantees.

The verified metrics are stored in `evaluation.json`. Use these results in the final academic report and presentation.