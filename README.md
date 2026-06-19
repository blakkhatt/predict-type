# pred / predict-type

**Predict what you're going to type next.** A fast, zero-dependency Python CLI that learns from your shell history and gives you accurate command suggestions.

Works great on **Linux, macOS, WSL, Git Bash, and Windows** (PowerShell 5.1 / PowerShell 7+).

Save hours of typing. Runs natively in PowerShell, Git Bash, CMD, and Unix shells.

## Features

- Cross-platform: Linux • macOS • WSL • Git Bash • Windows (PowerShell + pwsh)
- Smart auto-detection of history file (bash, zsh, PowerShell `ConsoleHost_history.txt`)
- Extremely fast prefix + bigram predictions
- Interactive mode with graceful TAB support (full readline on Unix, basic on Windows)
- `--top` flag — perfect for scripting / automation: `cmd=$(pred --top "docker run")`
- Next-word suggestions ("Next word ideas: ...")
- Zero Python dependencies — just works
- Bash installer + PowerShell installer
- Optional excellent experience with fzf + zoxide + zsh-autosuggestions

## Quick Install

### Linux / macOS / WSL / Git Bash

```bash
git clone https://github.com/YOUR_USERNAME/predict-type.git
cd predict-type
./scripts/install.sh
```

### Windows (PowerShell)

```powershell
git clone https://github.com/YOUR_USERNAME/predict-type.git
cd predict-type
.\scripts\install.ps1
```

Or use pip (works everywhere):

```bash
pip install git+https://github.com/YOUR_USERNAME/predict-type.git
```

The commands `pred` and `predict-type` become available after adding the install directory to PATH.

## Usage

```bash
# Interactive explorer
pred

# Get suggestions for what you're about to type
pred "git co"
pred "apt install"
p "docker run"          # short alias

# Best for automation / scripts
cmd=$(pred --top "python -m pip install")
echo "$cmd"
```

In interactive mode:
- Type partial command and press **Enter**
- Use **TAB** for readline completion (full support on Linux/macOS/Git Bash, basic input on Windows)
- Type `!3` to print the 3rd suggestion
- `quit` or Ctrl-D / Ctrl-C to exit

## Windows Support

The predictor works natively on Windows:

| Environment         | History Used                              | Installer          | Notes                              |
|---------------------|-------------------------------------------|--------------------|------------------------------------|
| PowerShell 7+ (pwsh)| `ConsoleHost_history.txt` (recommended)   | `install.ps1`      | Best Windows experience            |
| Windows PowerShell  | `ConsoleHost_history.txt`                 | `install.ps1`      | Good                               |
| Git Bash / MSYS2    | `~/.bash_history`                         | `install.sh`       | Full readline + TAB completion     |
| WSL                 | Same as Linux                             | `install.sh`       | Recommended if you use WSL         |
| Command Prompt      | Limited (falls back to any .bash_history) | Manual             | Use Git Bash or PowerShell instead |

### Recommended Windows Setup

1. Install via PowerShell:
   ```powershell
   .\scripts\install.ps1
   ```
2. (Strongly recommended) Install fzf for fuzzy history:
   ```powershell
   winget install fzf
   ```
3. Use inside **Windows Terminal** with PowerShell 7 or Git Bash.

The Python code automatically finds your PowerShell history. Just run:

```powershell
pred "git push"
pred --top "docker"
```

You can also use the same repo inside Git Bash — `pred` will find `~/.bash_history`.

## Make It Even Better (Highly Recommended)

```bash
# Linux / macOS / Git Bash
sudo apt install -y fzf zoxide   # or brew install ...

# Real ghost-text prediction (zsh)
sudo apt install -y zsh zsh-autosuggestions zsh-syntax-highlighting
zsh
```

After installing fzf + zoxide the shell config added by the installers gives you Ctrl-R history search and smart `z` directory jumping.

## How Predictions Work

1. Auto-detects the right history file for your platform and shell
2. Loads recent commands (supports bash, zsh extended, and PowerShell formats)
3. Prefers **exact prefix matches** (most recent first)
4. Uses simple **bigrams** to predict the next token when you're mid-word
5. Falls back to "contains all words"

It gets dramatically better the more you use your shell.

## Shell Integration

**Bash / zsh / Git Bash** — the `install.sh` adds:
- `pred` / `p` aliases
- fzf keybindings (Ctrl-R, Ctrl-T)
- zoxide (`z` smart cd)

**PowerShell** — the `install.ps1` adds the commands to your user PATH.

## Project Structure

```
predict-type/
├── bin/                     # Executable entry points (pred, predict-type)
├── predict_type/            # Pure Python package (cross-platform)
│   ├── __init__.py
│   ├── cli.py
│   └── predictor.py
├── scripts/
│   ├── install.sh           # Linux / macOS / Git Bash
│   └── install.ps1          # Windows PowerShell
├── completions/
│   └── pred.bash
├── pyproject.toml
├── README.md
└── LICENSE
```

## Development

```bash
git clone https://github.com/YOUR_USERNAME/predict-type.git
cd predict-type
python -m pip install -e .
pred --version
```

## Publishing to GitHub

1. Create a new repo on GitHub called `predict-type`
2. In this directory:
   ```bash
   git remote add origin git@github.com:YOUR_USERNAME/predict-type.git
   git push -u origin main
   ```

## Cross-Platform Notes

The core suggestion engine is 100% Python and runs identically on Linux and Windows.  
Only the interactive TAB completion and shell installers are platform-specific (which is expected and optimal).

## License

MIT © Your Name

## Contributing

Pull requests and ideas are welcome! Especially:
- Better prediction models (trigrams, recency weighting, ML-lite)
- Fish / PowerShell support
- Tighter editor integration (readline, ble.sh, etc.)
- Packaging improvements

---

Made with ❤️ in the terminal. Stop typing the same commands over and over.
