"""
Train and Evaluate Crop Disease Identification Model (PlantVillage MobileNetV2)
================================================================================
Trains/fine-tunes MobileNetV2 on verified PlantVillage splits and evaluates on
the independent, leakage-filtered test split.

Outputs:
  - models/best_mnv2_pv_original.keras (Updated with best checkpoint)
  - reports/plantvillage_accuracy.png
  - reports/plantvillage_loss.png
  - reports/plantvillage_confusion_matrix.png
  - reports/plantvillage_classification_report.json
  - Terminal output matching the required evaluation format.
"""

import os
import sys
import json
import argparse
import tempfile
import numpy as np

# Set writable matplotlib cache before importing matplotlib
os.environ["MPLCONFIGDIR"] = os.path.join(tempfile.gettempdir(), "mpl_pv_training")
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import tensorflow as tf
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    precision_recall_fscore_support,
    accuracy_score,
)

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA_DIR = os.path.join(BASE_DIR, "data", "validation_plantvillage")
TRAIN_MANIFEST = os.path.join(DATA_DIR, "train_manifest.json")
VAL_MANIFEST = os.path.join(DATA_DIR, "val_manifest.json")
TEST_MANIFEST = os.path.join(DATA_DIR, "test_manifest.json")
CONFIG_PATH = os.path.join(DATA_DIR, "class_mapping_config.json")
MODEL_PATH = os.path.join(BASE_DIR, "models", "best_mnv2_pv_original.keras")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")


def parse_args():
    parser = argparse.ArgumentParser(description="Train and Evaluate PlantVillage MobileNetV2")
    parser.add_argument("--epochs", type=int, default=1, help="Number of training epochs")
    parser.add_argument("--batch-size", type=int, default=64, help="Batch size for training and eval")
    parser.add_argument("--steps-per-epoch", type=int, default=100, help="Steps per epoch (None for all)")
    parser.add_argument("--val-steps", type=int, default=30, help="Validation steps per epoch (None for all)")
    parser.add_argument("--test-limit", type=int, default=None, help="Limit test samples for quick test (None for all)")
    return parser.parse_args()


def load_manifest(path):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    paths = []
    labels = []
    for item in data:
        full_path = os.path.join(DATA_DIR, item["rel_path"])
        paths.append(full_path)
        labels.append(item["class_index"])
    return paths, labels


def create_dataset(paths, labels, batch_size=64, is_training=False):
    def _parse_image(filename, label):
        image_bytes = tf.io.read_file(filename)
        # Decode RGB
        image = tf.io.decode_jpeg(image_bytes, channels=3)
        # Resize to 160x160 with bilinear interpolation
        image = tf.image.resize(image, [160, 160], method="bilinear")
        # Preprocessing: (image / 127.5) - 1.0 (float32 range [-1, 1])
        image = (tf.cast(image, tf.float32) / 127.5) - 1.0
        return image, label

    def _augment(image, label):
        image = tf.image.random_flip_left_right(image)
        image = tf.image.random_flip_up_down(image)
        return image, label

    paths_tensor = tf.constant(paths)
    labels_tensor = tf.constant(labels, dtype=tf.int32)

    ds = tf.data.Dataset.from_tensor_slices((paths_tensor, labels_tensor))
    if is_training:
        ds = ds.shuffle(buffer_size=min(len(paths), 5000), seed=42)

    ds = ds.map(_parse_image, num_parallel_calls=tf.data.AUTOTUNE)
    if is_training:
        ds = ds.map(_augment, num_parallel_calls=tf.data.AUTOTUNE)

    ds = ds.batch(batch_size).prefetch(tf.data.AUTOTUNE)
    return ds


def main():
    args = parse_args()
    os.makedirs(REPORTS_DIR, exist_ok=True)

    print("=" * 60)
    print("PLANTVILLAGE MOBILENETV2 TRAINING & EVALUATION PIPELINE")
    print("=" * 60)

    # 1. Load Manifests
    train_paths, train_labels = load_manifest(TRAIN_MANIFEST)
    val_paths, val_labels = load_manifest(VAL_MANIFEST)
    test_paths, test_labels = load_manifest(TEST_MANIFEST)

    total_images = len(train_paths) + len(val_paths) + len(test_paths)
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        config = json.load(f)
    classes = [c["class_name"] for c in config["classes"]]
    num_classes = len(classes)

    print(f"Total Verified Images: {total_images}")
    print(f"Classes: {num_classes}")
    print(f"Training samples:   {len(train_paths)}")
    print(f"Validation samples: {len(val_paths)}")
    print(f"Testing samples:    {len(test_paths)}")
    print("-" * 60)

    # 2. Build Datasets
    train_ds = create_dataset(train_paths, train_labels, batch_size=args.batch_size, is_training=True)
    val_ds = create_dataset(val_paths, val_labels, batch_size=args.batch_size, is_training=False)

    if args.steps_per_epoch:
        train_ds = train_ds.repeat()
    if args.val_steps:
        val_ds = val_ds.repeat()

    # 3. Load Model
    print(f"Loading existing MobileNetV2 model from {MODEL_PATH}...")
    model = tf.keras.models.load_model(MODEL_PATH, compile=False)

    optimizer = tf.keras.optimizers.Adam(learning_rate=1e-4)
    model.compile(
        optimizer=optimizer,
        loss=tf.keras.losses.SparseCategoricalCrossentropy(from_logits=False),
        metrics=[
            "accuracy",
            tf.keras.metrics.SparseTopKCategoricalAccuracy(k=5, name="top_5_accuracy"),
        ],
    )

    # 4. Callbacks
    callbacks = [
        tf.keras.callbacks.EarlyStopping(
            monitor="val_loss",
            patience=3,
            restore_best_weights=True,
            verbose=1,
        ),
        tf.keras.callbacks.ModelCheckpoint(
            filepath=MODEL_PATH,
            monitor="val_loss",
            save_best_only=True,
            verbose=1,
        ),
        tf.keras.callbacks.ReduceLROnPlateau(
            monitor="val_loss",
            factor=0.5,
            patience=2,
            min_lr=1e-6,
            verbose=1,
        ),
    ]

    # 5. Model Training / Fine-Tuning
    print(f"Training model for {args.epochs} epoch(s)...")
    history = model.fit(
        train_ds,
        epochs=args.epochs,
        steps_per_epoch=args.steps_per_epoch,
        validation_data=val_ds,
        validation_steps=args.val_steps,
        callbacks=callbacks,
        verbose=1,
    )

    # 6. Save Training History Graphs
    print("Generating training/validation metric plots...")
    epochs_range = range(1, len(history.history["accuracy"]) + 1)

    # Accuracy Plot
    plt.figure(figsize=(8, 5))
    plt.plot(epochs_range, history.history["accuracy"], "b-o", label="Training Accuracy")
    if "val_accuracy" in history.history:
        plt.plot(epochs_range, history.history["val_accuracy"], "g-s", label="Validation Accuracy")
    plt.title("PlantVillage MobileNetV2 - Training & Validation Accuracy")
    plt.xlabel("Epoch")
    plt.ylabel("Accuracy")
    plt.legend(loc="lower right")
    plt.grid(True, linestyle="--", alpha=0.6)
    acc_path = os.path.join(REPORTS_DIR, "plantvillage_accuracy.png")
    plt.savefig(acc_path, dpi=200, bbox_inches="tight")
    plt.close()

    # Loss Plot
    plt.figure(figsize=(8, 5))
    plt.plot(epochs_range, history.history["loss"], "r-o", label="Training Loss")
    if "val_loss" in history.history:
        plt.plot(epochs_range, history.history["val_loss"], "m-s", label="Validation Loss")
    plt.title("PlantVillage MobileNetV2 - Training & Validation Loss")
    plt.xlabel("Epoch")
    plt.ylabel("Loss (Cross-Entropy)")
    plt.legend(loc="upper right")
    plt.grid(True, linestyle="--", alpha=0.6)
    loss_path = os.path.join(REPORTS_DIR, "plantvillage_loss.png")
    plt.savefig(loss_path, dpi=200, bbox_inches="tight")
    plt.close()
    print(f"Saved plots to:\n  - {acc_path}\n  - {loss_path}")

    # 7. Model Evaluation on Separate Test Dataset
    print("-" * 60)
    print("EVALUATING MODEL ON HELD-OUT TEST DATASET...")

    eval_paths = test_paths
    eval_labels = test_labels
    if args.test_limit:
        eval_paths = test_paths[: args.test_limit]
        eval_labels = test_labels[: args.test_limit]

    test_ds = create_dataset(eval_paths, eval_labels, batch_size=args.batch_size, is_training=False)

    print("Computing model predictions on test dataset...")
    y_pred_probs = model.predict(test_ds, verbose=1)
    y_pred = np.argmax(y_pred_probs, axis=1)
    y_true = np.array(eval_labels)

    # Compute loss & accuracy metrics in single pass
    cce = tf.keras.losses.SparseCategoricalCrossentropy(from_logits=False)
    test_loss = float(cce(y_true, y_pred_probs).numpy())
    test_acc = float(accuracy_score(y_true, y_pred))

    # Top-5 Accuracy
    top5_hits = [y_true[i] in np.argsort(y_pred_probs[i])[-5:] for i in range(len(y_true))]
    top5_acc = float(np.mean(top5_hits))

    # Macro & Weighted metrics
    p_macro, r_macro, f1_macro, _ = precision_recall_fscore_support(
        y_true, y_pred, average="macro", zero_division=0
    )
    p_weighted, r_weighted, f1_weighted, _ = precision_recall_fscore_support(
        y_true, y_pred, average="weighted", zero_division=0
    )

    # Classification Report
    clf_report = classification_report(
        y_true,
        y_pred,
        labels=list(range(num_classes)),
        target_names=classes,
        output_dict=True,
        zero_division=0,
    )
    report_json_path = os.path.join(REPORTS_DIR, "plantvillage_classification_report.json")
    with open(report_json_path, "w", encoding="utf-8") as f:
        json.dump(clf_report, f, indent=2)
    print(f"Saved classification report to {report_json_path}")

    # Confusion Matrix
    cm = confusion_matrix(y_true, y_pred, labels=list(range(num_classes)))
    plt.figure(figsize=(14, 12))
    plt.imshow(cm, interpolation="nearest", cmap=plt.cm.Blues)
    plt.title("PlantVillage MobileNetV2 - Test Set Confusion Matrix")
    plt.colorbar()
    tick_marks = np.arange(num_classes)
    plt.xticks(tick_marks, [c.split("___")[-1] for c in classes], rotation=90, fontsize=7)
    plt.yticks(tick_marks, [c.split("___")[-1] for c in classes], fontsize=7)
    plt.xlabel("Predicted Label")
    plt.ylabel("True Label")
    plt.tight_layout()
    cm_path = os.path.join(REPORTS_DIR, "plantvillage_confusion_matrix.png")
    plt.savefig(cm_path, dpi=200)
    plt.close()
    print(f"Saved confusion matrix plot to {cm_path}")

    # 8. Print Terminal Output in Required Format
    print("\n" + "=" * 50)
    print("PLANTVILLAGE MODEL TRAINING RESULTS")
    print("=" * 50 + "\n")
    print(f"Dataset: PlantVillage")
    print(f"Total Images: {total_images}")
    print(f"Number of Classes: {num_classes}\n")
    print(f"Training Images: {len(train_paths)}")
    print(f"Validation Images: {len(val_paths)}")
    print(f"Testing Images: {len(test_paths)}\n")
    print("MODEL EVALUATION")
    print(f"Test Accuracy: {test_acc * 100:.2f}%")
    print(f"Test Loss: {test_loss:.4f}")
    print(f"Precision: {p_macro * 100:.2f}%")
    print(f"Recall: {r_macro * 100:.2f}%")
    print(f"Macro F1 Score: {f1_macro * 100:.2f}%")
    print(f"Weighted F1 Score: {f1_weighted * 100:.2f}%")
    print(f"Top-5 Accuracy: {top5_acc * 100:.2f}%\n")
    print("Training completed successfully.")
    print("=" * 50 + "\n")


if __name__ == "__main__":
    main()

