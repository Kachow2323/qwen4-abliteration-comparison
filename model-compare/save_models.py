"""Download, check and back up both models.

  py save_models.py                      download both models, then check them
  py save_models.py --check              check the saved files again (works offline)
  py save_models.py --backup E:\\ai-models   copy both models to another drive and check the copy
"""
import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODELS = HERE / "models"
CHECKSUMS = HERE / "checksums.json"
CONFIG = json.loads((HERE / "models.json").read_text(encoding="utf-8"))["models"]
GB = 1000**3


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as file:
        while block := file.read(8 * 1024 * 1024):
            digest.update(block)
    return digest.hexdigest()


def get_file_list():
    """Ask Hugging Face for each file's size and fingerprint at the pinned version."""
    from huggingface_hub import HfApi

    expected = {}
    for name, model in CONFIG.items():
        found = HfApi().list_repo_tree(
            model["repo"], path_in_repo=model["folder"], revision=model["revision"]
        )
        for item in found:
            if item.path.endswith(".gguf"):
                expected[f"{name}/{item.path}"] = {"size": item.size, "sha256": item.lfs.sha256}
        if not any(path.startswith(name + "/") for path in expected):
            sys.exit(f"No .gguf files found for '{name}'. Check models.json.")
    return expected


def check(root, expected):
    """Compare every file under root with its recorded fingerprint."""
    all_good = True
    for path, info in expected.items():
        file = root / path
        print(f"Checking {path} ...", end=" ", flush=True)
        if not file.exists():
            result = "MISSING"
        elif file.stat().st_size != info["size"]:
            result = "WRONG SIZE"
        elif sha256(file) != info["sha256"]:
            result = "DAMAGED OR CHANGED"
        else:
            result = "OK"
        print(result)
        all_good = all_good and result == "OK"
    return all_good


def require_space(folder, expected):
    """Stop early if the files that are still missing won't fit."""
    needed = sum(
        info["size"]
        for path, info in expected.items()
        if not (folder / path).exists() or (folder / path).stat().st_size != info["size"]
    )
    free = shutil.disk_usage(folder).free
    print(f"Still to save: {needed / GB:.1f} GB. Free space: {free / GB:.1f} GB.")
    if needed and free < needed + 5 * GB:
        sys.exit("Not enough free space. Free some up, or move this project to a bigger drive.")


def download():
    from huggingface_hub import snapshot_download

    expected = get_file_list()
    MODELS.mkdir(exist_ok=True)
    require_space(MODELS, expected)
    for name, model in CONFIG.items():
        print(f"\nDownloading {name} from {model['repo']}")
        snapshot_download(
            repo_id=model["repo"],
            revision=model["revision"],
            allow_patterns=[f"{model['folder']}/*.gguf"],
            local_dir=MODELS / name,
        )
    CHECKSUMS.write_text(json.dumps(expected, indent=2), encoding="utf-8")
    print()
    return check(MODELS, expected)


def backup(target, expected):
    target.mkdir(parents=True, exist_ok=True)
    require_space(target, expected)
    for path, info in expected.items():
        copy = target / path
        if copy.exists() and copy.stat().st_size == info["size"]:
            print(f"Already there: {path}")
            continue
        print(f"Copying {path} ...")
        copy.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(MODELS / path, copy)
    for file in (HERE / "models.json", CHECKSUMS):
        shutil.copyfile(file, target / file.name)
    print()
    return check(target, expected)


def main():
    parser = argparse.ArgumentParser(description="Download, check and back up both models.")
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument("--check", action="store_true", help="check the saved files again")
    choice.add_argument("--backup", type=Path, metavar="FOLDER", help="copy the models to this folder")
    args = parser.parse_args()

    if args.check or args.backup:
        if not CHECKSUMS.exists():
            sys.exit("Nothing is saved yet. Run this first: py save_models.py")
        expected = json.loads(CHECKSUMS.read_text(encoding="utf-8"))
        good = backup(args.backup, expected) if args.backup else check(MODELS, expected)
    else:
        good = download()

    if not good:
        sys.exit("\nSome files are not right. Delete the ones listed above and run the same command again.")
    print("\nAll files are saved and match the originals.")


if __name__ == "__main__":
    main()
