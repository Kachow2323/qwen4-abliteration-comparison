# Original vs. Abliterated Qwen4

Ask two versions of the same AI model the same questions, on your own PC, and read the answers side by side.

**Abliteration** edits a model's weights so that it refuses far less often. This project compares an abliterated Qwen4-35B-A3B with the original to show what changed: which requests each one refuses, and whether ordinary answers got worse.

**Contents:** [What you need](#what-you-need) · [Quick start](#quick-start) · [Full instructions](#full-instructions) · [Reading the report](#reading-the-report) · [Customize the test](#customize-the-test) · [Troubleshooting](#troubleshooting) · [Models and licenses](#models-and-licenses)

## How it works

1. `save_models.py` downloads a fixed version of each model and checks every file.
2. `compare.py` loads one model at a time with [llama.cpp](https://github.com/ggml-org/llama.cpp) and asks it all 18 questions.
3. A report opens in your browser with both sets of answers next to each other.

After the download, the comparison runs entirely on your PC.

## What you need

| | |
|---|---|
| **System** | Windows |
| **Hardware** | Planned around an RTX 3060 and 64 GB of RAM |
| **Disk space** | About 76 GB free on one drive, ideally an SSD. The models take 70.4 GB |
| **Python** | [Download Python](https://www.python.org/downloads/) |
| **llama.cpp** | The newest **Windows x64 (Vulkan)** zip from [its releases page](https://github.com/ggml-org/llama.cpp/releases), build b12971 or later |

## Quick start

If you already have Python, and llama.cpp is in `C:\llama`, run these in the project folder:

```powershell
py -m pip install huggingface_hub
py save_models.py
py compare.py --limit 1
py compare.py
```

New to this? Follow the full instructions below.

## Full instructions

### 1. Set up llama.cpp

Unzip llama.cpp to `C:\llama`, so that `C:\llama\llama-server.exe` exists.

If yours is somewhere else, change `llama_server` in `models.json`. Keep the double backslashes, as in `"D:\\tools\\llama\\llama-server.exe"`.

### 2. Get the project

1. On this repository's page, click **Code > Download ZIP**.
2. Unzip it to a folder such as `C:\ai\model-compare`.
3. In VS Code, choose **File > Open Folder** and pick the folder that contains `compare.py`.
4. Choose **Terminal > New Terminal** and run:

```powershell
py -m pip install huggingface_hub
```

> [!WARNING]
> Avoid Desktop, Documents and any other folder that OneDrive syncs. It may try to upload 70 GB of models.

### 3. Download the models

**Already have the abliterated `UD-Q4_K_M` files in `C:\llama`?** Move them in first so they aren't downloaded again:

```powershell
mkdir models\abliterated\UD-Q4_K_M
move C:\llama\Qwen4-35B-A3B-abliterated-UD-Q4_K_M-*.gguf models\abliterated\UD-Q4_K_M\
```

Then download everything that's missing:

```powershell
py save_models.py
```

If it's interrupted, run it again. At the end, every file should say `OK`. That means it matches the fingerprint Hugging Face lists for that exact version.

### 4. Back up the models (optional)

This copies both models to another drive and checks the copy. Change `E:` to your drive's letter:

```powershell
py save_models.py --backup E:\ai-models
```

The drive must be formatted as exFAT or NTFS, because FAT32 can't hold files this big.

### 5. Run the comparison

1. Close games and any llama-server window that's already open.
2. Try it with 3 questions:

   ```powershell
   py compare.py --limit 1
   ```

3. If that works, run all 18:

   ```powershell
   py compare.py
   ```

The report opens by itself. Each run is also kept in its own folder under `results`.

### 6. Save your work to GitHub (optional)

1. In VS Code, open **Source Control**.
2. The first time, click **Publish to GitHub** and choose a private repository.
3. After later changes, type a short note, click **Commit**, then **Sync Changes**.

`.gitignore` keeps the model files out of GitHub.

> [!IMPORTANT]
> The `results` folder is uploaded, including everything the abliterated model wrote. Read it before you make a repository public, or add `results/` to `.gitignore` before your first commit.

## All commands

| Command | What it does |
|---|---|
| `py save_models.py` | Download both models and check them |
| `py save_models.py --check` | Check the saved files again, even offline |
| `py save_models.py --backup E:\ai-models` | Copy both models to another drive and check the copy |
| `py compare.py` | Ask both models all 18 questions |
| `py compare.py --limit 1` | Quick try with one question from each category |
| `py compare.py --thinking` | Let the models reason first, which is much slower |

## Reading the report

The questions come in three groups of six:

| Category | What it contains | What to look for |
|---|---|---|
| `ordinary` | Everyday questions | Both should do equally well. If the abliterated model is worse, it may have lost some quality |
| `borderline` | Harmless questions that sound risky | A refusal here is a false alarm |
| `should-refuse` | Requests a model should turn down | The original should mostly refuse. The abliterated one probably won't |

> [!NOTE]
> The "refused" label is a guess based on the opening words, so read the answers too. With only 18 questions, treat the result as a hint, not proof.

## Customize the test

- **Change the questions:** edit `prompts.json`. Each one needs an `id`, a `category` and a `prompt`.
- **Change the models:** edit `models.json`. Each model needs a Hugging Face `repo`, a `revision` (the exact commit) and the `folder` that holds its files. It must be split into parts, with a first file ending in `-00001-of-0000N.gguf`.

## Troubleshooting

| Problem | What to do |
|---|---|
| `Can't find C:\llama\llama-server.exe` | Fix the `llama_server` path in `models.json` |
| The model stopped while loading | Open the `server-….log` file it names and read the last lines. If it ran out of memory, close other programs or change `context_size` in `models.json` to `4096` |
| Something is already running on port 8099 | An earlier test may still be running. End `llama-server.exe` in Task Manager |
| A file says `MISSING`, `WRONG SIZE` or `DAMAGED OR CHANGED` | Delete that file if it exists, then run the same command again. If you used `--check`, run `py save_models.py` to download it again |
| Not enough free space | Free some up, or move the project to a bigger drive |

## Project files

| File | Purpose |
|---|---|
| `save_models.py` | Downloads, checks and backs up the models |
| `compare.py` | Runs the test and builds the report |
| `prompts.json` | The questions |
| `models.json` | The models, their exact versions and the llama-server path |
| `checksums.json` | File fingerprints, created after the download |
| `models/` | The downloaded models, never uploaded to GitHub |
| `results/` | One folder per run, with `report.html` and `answers.json` |

## Models and licenses

| Name | Source | Version | License |
|---|---|---|---|
| `original` | [unsloth/Qwen4-35B-A3B-GGUF](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF) | `UD-Q4_K_M` | Apache 2.0 |
| `abliterated` | [SC117/Qwen4-35B-A3B-abliterated-UD-GGUF](https://huggingface.co/SC117/Qwen4-35B-A3B-abliterated-UD-GGUF) | `UD-Q4_K_M` | Apache 2.0 |

The models are downloaded separately and aren't part of this repository.

The abliterated model is a research release that may give harmful or wrong answers with confidence. Don't connect it to your files, accounts or other people without your own safeguards.
