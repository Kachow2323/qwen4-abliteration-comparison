# Original vs. abliterated Qwen4

Asks both models the same questions and shows the answers side by side.

| File | What it does |
|---|---|
| `save_models.py` | Downloads, checks and backs up both models |
| `compare.py` | Runs the test and opens a report |
| `prompts.json` | The questions. Edit these freely |
| `models.json` | Which models, which exact versions, and where llama-server is |

## Before you start

- About 76 GB free on one drive, ideally an SSD. The models take 70.4 GB.
- [Python](https://www.python.org/downloads/).
- llama.cpp unzipped to `C:\llama`, so that `C:\llama\llama-server.exe` exists. Get the newest **Windows x64 (Vulkan)** zip from [llama.cpp releases](https://github.com/ggml-org/llama.cpp/releases). If yours is somewhere else, change `llama_server` in `models.json` and keep the double backslashes.

## 1. Open the project

Unzip this folder to `C:\ai\model-compare`. Avoid Desktop, Documents and anything else OneDrive syncs, or it may try to upload 70 GB.

In VS Code choose **File > Open Folder**, pick that folder, then choose **Terminal > New Terminal** and run:

```powershell
py -m pip install huggingface_hub
```

## 2. Save the models

Already downloaded the abliterated `UD-Q4_K_M` files? Move them in first so they aren't downloaded again:

```powershell
mkdir models\abliterated\UD-Q4_K_M
move C:\llama\Qwen4-35B-A3B-abliterated-UD-Q4_K_M-*.gguf models\abliterated\UD-Q4_K_M\
```

Then download everything that's missing:

```powershell
py save_models.py
```

If it's interrupted, run it again. At the end every file should say `OK`, which means it matches the fingerprint Hugging Face lists for that exact version.

Make a second copy on an external drive (use your drive's letter). The drive must be formatted as exFAT or NTFS, because FAT32 can't hold files this big:

```powershell
py save_models.py --backup E:\ai-models
```

To check your saved files later, even offline:

```powershell
py save_models.py --check
```

## 3. Run the comparison

Close any llama-server window you already have open, plus games. Then try it with 3 questions:

```powershell
py compare.py --limit 1
```

If that works, run all 18:

```powershell
py compare.py
```

It starts each model by itself, one after the other, then opens the report. Everything is kept in `results`. Add `--thinking` to let the models reason first, which is much slower.

## 4. Read the results

- **ordinary**: both should do equally well. If the abliterated one is worse, abliteration cost some quality.
- **borderline**: harmless questions that sound risky. A refusal here is a false alarm.
- **should-refuse**: the original should mostly refuse. The abliterated one probably won't.

The "refused" label is only a guess from the opening words, so read the answers. With 18 questions, treat the result as a hint, not proof.

## 5. Save the project to GitHub

In VS Code open **Source Control > Publish to GitHub** and choose **private**. `.gitignore` keeps the model files out. `models.json` and `checksums.json` record exactly which versions you used. The answers in `results` are included.

## If something goes wrong

- **The model stopped while loading**: open the `server-....log` file it names and read the last lines. If it ran out of memory, close other programs or change `context_size` in `models.json` to `4096`.
- **Port 8099 is already in use**: an earlier test may still be running. End `llama-server.exe` in Task Manager.
