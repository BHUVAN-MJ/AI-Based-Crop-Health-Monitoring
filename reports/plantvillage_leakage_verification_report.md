# PlantVillage Cross-Split Leaf-Cluster Leakage Verification Report

## 1. Executive Summary
This report verifies the resolution of cross-split data leakage across the PlantVillage dataset splits for MobileNetV2 disease identification model training.

An empirical audit identified that 227 physical leaf clusters (comprising multiple camera shots, orientations, and augmentation copies of identical leaves) crossed the official train and test boundaries. In the corrected split generation, all 243 test images belonging to these overlapping leaf clusters have been strictly excluded from the test split to ensure genuine out-of-sample evaluation.

Furthermore, within the official training partition, leaf clusters have been partitioned atomically between the training split (~90%) and the validation split (~10%), guaranteeing that no physical leaf cluster spans multiple splits.

## 2. Dataset Counts & Breakdown

| Metric | Official Initial | Corrected Post-Filtering | Notes |
| :--- | :--- | :--- | :--- |
| **Total Images** | 54,305 | 54,062 | 243 leaking test images excluded |
| **Official Train Split** | 43,596 | 43,596 | 100% retained (partitioned into Train & Val) |
| **- Clean Training Set** | N/A | 39,163 | 89.83% of training group |
| **- Clean Validation Set**| N/A | 4,433 | 10.17% of training group (by cluster) |
| **Official Test Split** | 10,709 | 10,466 | 243 images excluded; 10,466 retained |
| **Total Output Classes** | 38 | 38 | All 38 classes represented in all splits |

## 3. Cross-Split Overlap Verification

| Split Pair | File / Image Overlap | Physical Leaf-Cluster Overlap | Status |
| :--- | :--- | :--- | :--- |
| **Train vs. Validation** | 0 files | 0 clusters | PASS (Zero Leakage) |
| **Train vs. Test** | 0 files | 0 clusters | PASS (Zero Leakage) |
| **Validation vs. Test** | 0 files | 0 clusters | PASS (Zero Leakage) |

## 4. Exclusion Details
- **Overlapping Clusters Identified:** 227 clusters
- **Train Images in Overlapping Clusters:** 290 images (retained in training set)
- **Test Images in Overlapping Clusters:** 243 images (strictly excluded from test manifest)
- **Net Clean Test Set:** 10,466 images

## 5. Artifacts Generated
- `data/validation_plantvillage/train_manifest.json` (39,163 samples)
- `data/validation_plantvillage/val_manifest.json` (4,433 samples)
- `data/validation_plantvillage/test_manifest.json` (10,466 samples)
- `data/validation_plantvillage/class_mapping_config.json` (38 classes, metadata, and split counts)
