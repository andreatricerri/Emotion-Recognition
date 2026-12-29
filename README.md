# Emotion recognition in theme park photos

Can a model tell which emotion a face is showing? This project compares 14 machine learning and deep learning models on 35,887 grayscale photos and seven emotions. **The best convolutional network reaches 60.3% test accuracy**, against 47.2% for the best classical model and 24.7% for always answering "happy".

[![Tableau dashboard comparing the 14 models](images/tableau_models.png)](https://public.tableau.com/app/profile/andrea.tricerri/viz/EmotionRecognition_17985698430780/Models)

**[Open the interactive dashboard on Tableau Public](https://public.tableau.com/app/profile/andrea.tricerri/viz/EmotionRecognition_17985698430780/Models)**: one page compares the models, the other analyses the park visitors.

**Run the SQL yourself, with nothing to install:** [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/andreatricerri/Emotion-Recognition/blob/main/notebooks/04_sql_analysis.ipynb) and choose **Runtime > Run all**.

## Context

Team project from the Pontia.tech data science bootcamp ([original team repository](https://github.com/tecexbarto/Emotions_project)). The fictional client is a theme park, Pontia World, that photographs visitors on its rides and links each photo to waiting time, ticket, origin and rating. **My part: the SQL queries and the Tableau dashboard.** I also reviewed and reorganised the project in 2026.

## Results

| Model | Type | Test accuracy | Macro precision |
|---|---|---:|---:|
| CNN 7 | Deep learning | **60.3%** | 58.1% |
| CNN 8 | Deep learning | 58.2% | 60.0% |
| CNN 1 | Deep learning | 56.8% | 59.1% |
| CNN 4 | Deep learning | 56.5% | 56.2% |
| CNN 3 | Deep learning | 56.1% | 59.4% |
| CNN 6 | Deep learning | 53.0% | 45.2% |
| CNN 5 | Deep learning | 49.6% | 45.7% |
| Random Forest | Machine learning | 47.2% | 56.2% |
| Random Forest + mirrored images | Machine learning | 46.8% | 55.8% |
| KNN (k=7, rotated images) | Machine learning | 32.7% | 32.7% |
| SVM RBF | Machine learning | 31.6% | 85.4% |
| SGD one-vs-one | Machine learning | 29.5% | 27.4% |
| SVM linear | Machine learning | 28.7% | 24.7% |
| CNN 2 | Deep learning | 24.7% | 3.5% |

- The best network recognises 84% of happy faces but only 24% of frightened ones, which it often labels as sad.
- In the park data, emotion does not explain ratings: 8.5% of happy photos and 8.9% of angry ones come with a rating of 0.
- Cleaning kept 30,824 of 35,887 visitor records. The SQL version gives exactly the same count as the original notebook.
- Waiting time does not affect ratings (correlation 0.001), and the share of happy photos does not differ between the 35 attractions beyond chance (chi-square, p = 0.64). The visitor data behaves as if it had been generated at random, so I report no "happiest attraction".

## What I found when reviewing it

1. **CNN 5 and CNN 6 never saw an angry face.** Keras `validation_split` takes the last 20% of the data without shuffling, and the photos were sorted by emotion. Both networks score 0% on "angry".
2. **The augmented images never reached the networks.** CNN 7 and CNN 8 were trained on `X_train`, not `X_train_aug`.
3. **Macro precision is misleading on its own.** SVM RBF scores 85% because it answers "happy" for most photos.
4. **The checkpoint behind the best score has a different file name** from the one saved in the same section, so that run should be repeated before relying on the exact figure.

[`src/train_cnn.py`](src/train_cnn.py) corrects the first three points and evaluates the model it has just trained. It runs on the original photos, but a full training run has not been completed yet. The scores above are still those of the original notebooks.

## Repository

| Path | Content |
|---|---|
| `notebooks/01_eda.ipynb` | Cleaning, exploratory analysis and 21 business KPIs |
| `notebooks/02_machine_learning.ipynb` | Random Forest, SVM, SGD and KNN |
| `notebooks/03_deep_learning.ipynb` | Eight convolutional networks |
| `notebooks/04_sql_analysis.ipynb` | SQL queries with their charts, ready to run |
| `sql/models/` | Five queries on the model results |
| `sql/clean_park_data.sql` | Cleaning of the visitor data in SQL |
| `sql/park/` | Five business queries on the visitor data |
| `src/run_queries.py` | Runs the SQL files and draws a Matplotlib chart for each |
| `src/load_park_data.py` | Loads the raw visitor files into DuckDB |
| `src/train_cnn.py` | Corrected training script |
| `results/` | Metrics, confusion matrices and training history as CSV |
| `tableau/` | Tableau workbook, with its data |
| `docs/index.html` | Web version of the results, with the errors found |

Notebooks 01 to 03 are the original team work, in Spanish. The SQL layer was added in the 2026 review.

## Run the SQL queries

The queries use [DuckDB](https://duckdb.org), which runs inside Python without a server.

```bash
pip install -r requirements.txt
python src/run_queries.py models
```

![Accuracy of the 14 models](images/charts/models_01_model_ranking.png)

![Tableau dashboard about the park visitors](images/tableau_park.png)

The raw visitor files belong to the bootcamp and are not included, only aggregated results. With a copy of them in `data/raw`, this builds the clean table and runs the park queries too:

```bash
python src/load_park_data.py --data data/raw
python src/run_queries.py
```

## Run the corrected training

The image files match FER-2013 (48×48 pixels, 28,709 training and 7,178 test photos) and are not included. Arrange them as `train/<emotion>/*.jpg` and `test/<emotion>/*.jpg`, then:

```bash
pip install -r requirements.txt
python src/train_cnn.py --data path/to/fer2013
```

A GPU is recommended, for example a free Google Colab runtime.

**Tools:** Python, SQL, DuckDB, pandas, scikit-learn, TensorFlow/Keras, Matplotlib, Seaborn, Tableau
