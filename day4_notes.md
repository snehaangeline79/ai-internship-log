# Day 4: First machine learning model

## Key terms
- **Training data:** 
The data used by the model to train/ learn from to understand the patterns better.
- **Features:** 
They are the inputs that the model uses to learn from and perform on.
- **Labels:** 
They are what the user wants to be predicted
- **Validation:** 
This is where the model is being tested on the test data after it has learned from the training data.
- **Overfitting:** 
This is when the rmse between train and tests differs by a large number because the model has learned the training data so well that it cannot perform that well on new data that is the test data.

## My result
Random forest vs linear regression on pumpkin prices:
- Linear: test RMSE 2.84, R² 0.93
- Random forest: test RMSE 2.20, R² 0.96

The random forest predicted better, and neither model overfit much
(train and test errors were close).