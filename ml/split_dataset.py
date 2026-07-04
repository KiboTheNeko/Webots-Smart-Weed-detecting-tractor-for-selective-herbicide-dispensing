"""Dataset splitting script for train/val split.

This script reads images from the host dataset directory (textures/),
performs an 80/20 train/val split, and copies files to the ml/dataset structure.
Idempotent: safe to run multiple times without duplicating files.
"""
import argparse
import shutil
from pathlib import Path
from random import shuffle

from utils import setup_logger, log_info, log_error, log_warning


# Image extensions to consider
IMG_EXTENSIONS = {".txt", ".jpg", ".jpeg", ".png", ".bmp", ".tiff"}

# Dataset classes (must exist in source directory)
CLASSES = ["crop", "soil", "weed"]

# Train/val split ratio
TRAIN_RATIO = 0.8


def count_files(directory: Path, extensions: set) -> int:
    """Count files with allowed extensions in a directory."""
    if not directory.exists():
        return 0
    return len([f for f in directory.iterdir() if f.suffix.lower() in extensions])


def get_image_files(directory: Path, extensions: set) -> list:
    """Get all image files from directory."""
    if not directory.exists():
        return []
    files = [f for f in directory.iterdir() if f.suffix.lower() in extensions]
    return sorted(files)


def split_files(files: list, train_ratio: float = 0.8):
    """Split files into train and val sets."""
    shuffled = files.copy()
    shuffle(shuffled)
    
    split_idx = int(len(files) * train_ratio)
    return shuffled[:split_idx], shuffled[split_idx:]


def copy_file_safe(src: Path, dst: Path) -> bool:
    """Copy file if destination doesn't exist. Returns True if copied."""
    if dst.exists():
        return False  # File already exists, skip
    
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    return True


def split_dataset(source_dir: Path, output_dir: Path, logger) -> dict:
    """Split dataset into train/val for all classes.
    
    Args:
        source_dir: Path to textures/ directory with class subdirectories
        output_dir: Path to ml/dataset/ directory
        logger: Logger instance
        
    Returns:
        Dictionary with split statistics
    """
    stats = {}
    total_copied = 0
    total_skipped = 0
    
    log_info(logger, f"Starting dataset split from {source_dir} to {output_dir}")
    
    for class_name in CLASSES:
        class_dir = source_dir / class_name
        
        if not class_dir.exists():
            log_warning(logger, f"Class directory not found: {class_dir}")
            stats[class_name] = {"train": 0, "val": 0, "total": 0}
            continue
        
        # Get all files for this class
        files = get_image_files(class_dir, IMG_EXTENSIONS)
        total_files = len(files)
        
        if total_files == 0:
            log_warning(logger, f"No image files found in {class_dir}")
            stats[class_name] = {"train": 0, "val": 0, "total": 0}
            continue
        
        log_info(logger, f"Processing class '{class_name}': {total_files} files")
        
        # Split files
        train_files, val_files = split_files(files, TRAIN_RATIO)
        
        train_count = 0
        val_count = 0
        skip_count = 0
        
        # Copy to train directory
        train_dir = output_dir / "train" / class_name
        for src_file in train_files:
            dst_file = train_dir / src_file.name
            if copy_file_safe(src_file, dst_file):
                train_count += 1
            else:
                skip_count += 1
        
        # Copy to val directory
        val_dir = output_dir / "val" / class_name
        for src_file in val_files:
            dst_file = val_dir / src_file.name
            if copy_file_safe(src_file, dst_file):
                val_count += 1
            else:
                skip_count += 1
        
        stats[class_name] = {
            "train": train_count,
            "val": val_count,
            "total": total_files,
            "skipped": skip_count
        }
        
        total_copied += train_count + val_count
        total_skipped += skip_count
        
        log_info(
            logger,
            f"  {class_name}: {train_count} train + {val_count} val = {train_count + val_count} "
            f"(skipped {skip_count} already present)"
        )
    
    return stats, total_copied, total_skipped


def print_summary(stats: dict, total_copied: int, total_skipped: int, logger) -> None:
    """Print dataset split summary."""
    log_info(logger, "\n" + "="*60)
    log_info(logger, "DATASET SPLIT SUMMARY")
    log_info(logger, "="*60)
    
    total_train = 0
    total_val = 0
    
    for class_name in CLASSES:
        if class_name in stats:
            train = stats[class_name].get("train", 0)
            val = stats[class_name].get("val", 0)
            total = stats[class_name].get("total", 0)
            
            total_train += train
            total_val += val
            
            log_info(
                logger,
                f"{class_name:8s}: Train={train:4d} | Val={val:4d} | Total={total:4d}"
            )
    
    log_info(logger, "-"*60)
    log_info(logger, f"{'TOTAL':8s}: Train={total_train:4d} | Val={total_val:4d} | "
                     f"Total={total_train+total_val:4d}")
    log_info(logger, f"Files copied: {total_copied}, Already present (skipped): {total_skipped}")
    log_info(logger, "="*60 + "\n")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Split dataset into train/val sets (80/20)"
    )
    parser.add_argument(
        "--source",
        type=Path,
        default=Path("../textures"),
        help="Path to source textures directory (default: ../textures)"
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("dataset"),
        help="Path to output dataset directory (default: dataset)"
    )
    
    args = parser.parse_args()
    
    # Setup logger
    logger = setup_logger(__name__)
    
    # Resolve paths (relative to this script's location)
    script_dir = Path(__file__).parent
    source_dir = (script_dir / args.source).resolve()
    output_dir = (script_dir / args.output).resolve()
    
    log_info(logger, f"Source: {source_dir}")
    log_info(logger, f"Output: {output_dir}")
    
    # Validate source directory
    if not source_dir.exists():
        log_error(logger, f"Source directory not found: {source_dir}")
        return 1
    
    # Split dataset
    try:
        stats, total_copied, total_skipped = split_dataset(source_dir, output_dir, logger)
        print_summary(stats, total_copied, total_skipped, logger)
        log_info(logger, "Dataset split completed successfully")
        return 0
    except Exception as e:
        log_error(logger, f"Error during dataset split: {e}", exc_info=True)
        return 1


if __name__ == "__main__":
    exit(main())
