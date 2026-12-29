"""Train and evaluate a CNN on the FER-2013 image folders.

Corrected version of notebooks/03_deep_learning.ipynb:
  - validation images are drawn from every class (stratified, shuffled)
  - mirrored images are added to the training set only, and are used in training
  - the checkpoint with the lowest validation loss is the one evaluated
  - macro F1 is reported next to accuracy, because the classes are unbalanced

Usage: python src/train_cnn.py --data path/to/fer2013
The folder must contain train/<emotion>/*.jpg and test/<emotion>/*.jpg
"""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import train_test_split

EMOTIONS = ["angry", "disgust", "fear", "happy", "neutral", "sad", "surprise"]
SEED = 42


def load_split(folder):
    """Return images scaled to 0-1 with shape (n, 48, 48, 1) and integer labels."""
    images, labels = [], []
    for label, emotion in enumerate(EMOTIONS):
        files = sorted((folder / emotion).glob("*.jpg"))
        if not files:
            raise SystemExit(f"No .jpg files found in {folder / emotion}")
        for path in files:
            with Image.open(path) as image:
                images.append(np.asarray(image.convert("L").resize((48, 48))))
            labels.append(label)
    return np.stack(images)[..., None].astype("float32") / 255, np.array(labels)


def build_model():
    from tensorflow import keras
    from tensorflow.keras import layers

    model = keras.Sequential([keras.Input((48, 48, 1))])
    for filters in (32, 64, 128, 256):
        model.add(layers.Conv2D(filters, 3, padding="same", use_bias=False))
        model.add(layers.BatchNormalization())
        model.add(layers.Activation("relu"))
        model.add(layers.MaxPooling2D())
        model.add(layers.Dropout(0.2))
    model.add(layers.GlobalAveragePooling2D())
    model.add(layers.Dense(128, activation="relu"))
    model.add(layers.Dropout(0.4))
    model.add(layers.Dense(len(EMOTIONS), activation="softmax"))
    model.compile("adam", "sparse_categorical_crossentropy", metrics=["accuracy"])
    return model


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=Path("results/retrained"))
    parser.add_argument("--epochs", type=int, default=60)
    parser.add_argument("--batch-size", type=int, default=64)
    args = parser.parse_args()

    from tensorflow import keras

    keras.utils.set_random_seed(SEED)
    x, y = load_split(args.data / "train")
    x_test, y_test = load_split(args.data / "test")
    x_train, x_val, y_train, y_val = train_test_split(
        x, y, test_size=0.2, stratify=y, random_state=SEED
    )
    # Mirror after the split, so no validation face has its twin in training.
    x_train = np.concatenate([x_train, x_train[:, :, ::-1]])
    y_train = np.concatenate([y_train, y_train])

    args.out.mkdir(parents=True, exist_ok=True)
    callbacks = [
        keras.callbacks.EarlyStopping("val_loss", patience=8, restore_best_weights=True),
        keras.callbacks.ReduceLROnPlateau("val_loss", factor=0.5, patience=3),
        keras.callbacks.CSVLogger(str(args.out / "history.csv")),
    ]
    model = build_model()
    model.fit(
        x_train, y_train, validation_data=(x_val, y_val), epochs=args.epochs,
        batch_size=args.batch_size, callbacks=callbacks, verbose=2,
    )
    model.save(args.out / "model.keras")

    predicted = model.predict(x_test, verbose=0).argmax(axis=1)
    labels = range(len(EMOTIONS))
    report = classification_report(
        y_test, predicted, labels=labels, target_names=EMOTIONS, digits=3, zero_division=0
    )
    print(report)
    (args.out / "report.txt").write_text(report)
    np.savetxt(
        args.out / "confusion_matrix.csv", confusion_matrix(y_test, predicted, labels=labels),
        fmt="%d", delimiter=",", header=",".join(EMOTIONS), comments="",
    )


if __name__ == "__main__":
    main()
