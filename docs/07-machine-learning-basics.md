# Machine Learning Basics

Machine learning is a way to write programs that learn patterns from data instead of following rules written by hand. You give a model many examples, and it adjusts itself to make better predictions.

## Supervised and unsupervised learning

In supervised learning, every training example has a label, which is the correct answer. Classification predicts a category, such as spam or not spam. Regression predicts a number, such as the price of a house.

In unsupervised learning, the data has no labels. Clustering groups similar items together, for example to find groups of customers with similar buying habits.

## Training, validation, and test data

Split the data into three parts. The training set is used to fit the model. The validation set is used to tune settings such as the learning rate. The test set is used only once, at the end, to estimate how well the model works on new data.

Never train on the test set. If you do, your score is too optimistic and the model may fail on real data.

## Overfitting and underfitting

Overfitting happens when a model memorizes the training data, including its noise. It scores high on training data and low on new data. Underfitting happens when a model is too simple to capture the pattern, so it scores poorly on both.

Common fixes for overfitting are more data, simpler models, regularization, and early stopping. Regularization adds a penalty for large weights. Early stopping ends training when the validation score stops improving.

## Metrics

Accuracy is the share of correct predictions. It is misleading when classes are unbalanced. If 99 percent of emails are not spam, a model that always says "not spam" gets 99 percent accuracy but is useless.

Precision answers: of the items the model marked positive, how many were really positive? Recall answers: of all the real positive items, how many did the model find? The F1 score is the harmonic mean of precision and recall. Choose the metric that matches the cost of mistakes: a spam filter that loses real emails should favor precision.

## Embeddings

An embedding is a list of numbers that represents the meaning of text, an image, or another item. Similar items get similar vectors. Embeddings let a search system find relevant text even when the question uses different words from the document.
