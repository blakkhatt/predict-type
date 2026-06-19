# pred / predict-type

**Predict what you're going to type next.** A fast, zero-dependency Python CLI that learns from your shell history and gives you accurate command suggestions.

Save hours of typing. Works beautifully in both **bash** and **zsh**.

![Demo](examples/demo.png)

## Features

- Extremely fast prefix + bigram-based predictions from `~/.bash_history` / `$HISTFILE`
- Interactive mode (`pred`) with readline completion
- `--top` flag — perfect for scripting / automation: `cmd=$(pred --top "docker run")`
- Next-word suggestions ("Next word ideas: ...")
- Zero Python dependencies
- Full bash + zsh integration (aliases + fzf keybindings + zoxide)
- Optional real **ghost-text prediction** via zsh-autosuggestions
- One-command installer (pure bash)

## Quick Install

### One-liner (recommended)

```bash
# From a git clone (after you publish)
git clone https://github.com/YOUR_USERNAME/predict-type.git
cd predict-type
./scripts/install.sh
```

Or run the installer directly after cloning.

### Using pip (after publish to PyPI or from git)

```bash
pip install git+https://github.com/YOUR_USERNAME/predict-type.git
# or after release:
# pip install predict-type
```

The commands `pred` and `predict-type` will be available.

### Manual

```bash
cp bin/pred bin/predict-type ~/.local/bin/
chmod +x ~/.local/bin/pred ~/.local/bin/predict-type
export PATH="$HOME/.local/bin:$PATH"
```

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
- Use **TAB** for readline completion
- Type `!3` to print the 3rd suggestion
- `quit` or Ctrl-D to exit

## Make It Even Better (Highly Recommended)

```bash
# Fuzzy history search (Ctrl-R), file search (Ctrl-T), smart cd
sudo apt install -y fzf zoxide

# Real ghost-text prediction (zsh)
sudo apt install -y zsh zsh-autosuggestions zsh-syntax-highlighting
zsh
# Start typing... suggestions appear in gray. Accept with →
```

After installing fzf + zoxide the installer (or manual `.bashrc`/`.zshrc` block) wires everything up.

## How Predictions Work

1. Loads your recent history
2. Prefers **exact prefix matches** (most recent first)
3. Uses simple **bigrams** to predict the next token when you're in the middle of a word
4. Falls back to "contains all words" search

It gets dramatically better the more you use your shell.

## Shell Integration (what gets added)

The installer appends a guarded block to `~/.bashrc` and/or `~/.zshrc`:

- `pred` and `p` aliases
- fzf keybindings when available
- zoxide initialization
- Sensible FZF_DEFAULT_OPTS

## Project Structure

```
predict-type/
├── bin/                  # Executable entry points (pred, predict-type)
├── predict_type/         # Python package
│   ├── __init__.py
│   ├── cli.py
│   └── predictor.py
├── scripts/
│   └── install.sh        # Robust bash installer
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
