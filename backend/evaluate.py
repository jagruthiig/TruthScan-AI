"""Evaluate TruthScan on a held-out folder arranged as REAL/ and FAKE/."""

import argparse
import json
from pathlib import Path

import cv2
from sklearn.metrics import (
    accuracy_score, classification_report, confusion_matrix, f1_score,
    precision_score, recall_score, roc_auc_score,
)

from main import predict_image

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


def calculate_metrics(y_true: list[int], real_scores: list[float]) -> dict:
    """Calculate binary metrics using REAL as the positive class."""
    if len(y_true) != len(real_scores) or not y_true:
        raise ValueError("Labels and scores must be non-empty and have equal lengths.")
    y_pred = [int(score >= 0.5) for score in real_scores]
    has_both_classes = len(set(y_true)) == 2
    return {
        "samples": len(y_true),
        "threshold": 0.5,
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "precision_real": float(precision_score(y_true, y_pred, zero_division=0)),
        "recall_real": float(recall_score(y_true, y_pred, zero_division=0)),
        "f1_real": float(f1_score(y_true, y_pred, zero_division=0)),
        "roc_auc": float(roc_auc_score(y_true, real_scores)) if has_both_classes else None,
        "confusion_matrix_labels": ["FAKE", "REAL"],
        "confusion_matrix": confusion_matrix(y_true, y_pred, labels=[0, 1]).tolist(),
        "classification_report": classification_report(
            y_true, y_pred, labels=[0, 1], target_names=["FAKE", "REAL"],
            output_dict=True, zero_division=0,
        ),
    }


def load_labeled_images(data_dir: Path):
    """Yield (label, path) pairs from FAKE/ and REAL/ directories."""
    for class_name, label in (("FAKE", 0), ("REAL", 1)):
        class_dir = data_dir / class_name
        if not class_dir.is_dir():
            raise FileNotFoundError(
                f"Missing class directory: {class_dir}. Expected REAL/ and FAKE/."
            )
        for image_path in sorted(class_dir.rglob("*")):
            if image_path.is_file() and image_path.suffix.lower() in IMAGE_EXTENSIONS:
                yield label, image_path


def evaluate_directory(data_dir: Path) -> dict:
    """Run model inference over a labeled directory and return metrics."""
    labels: list[int] = []
    scores: list[float] = []
    for label, image_path in load_labeled_images(data_dir):
        image = cv2.imread(str(image_path), cv2.IMREAD_COLOR)
        if image is None:
            raise ValueError(f"Could not decode image: {image_path}")
        _, _, real_score = predict_image(image)
        labels.append(label)
        scores.append(real_score)
    if not labels:
        raise ValueError(f"No supported images found under {data_dir}")
    return calculate_metrics(labels, scores)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, required=True,
                        help="Held-out dataset containing REAL/ and FAKE/ folders.")
    parser.add_argument("--output", type=Path, default=Path("evaluation-results.json"),
                        help="Path for the JSON metrics report.")
    args = parser.parse_args()
    results = evaluate_directory(args.data_dir)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(json.dumps(results, indent=2))
    print(f"Saved evaluation report to: {args.output}")


if __name__ == "__main__":
    main()
