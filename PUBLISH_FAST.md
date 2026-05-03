# Fast GitHub Publish Commands

Replace `YOUR_USERNAME` and run from the directory where you want the repo.

```bash
cd "$HOME"
unzip /path/to/thoth-control-center-oss.zip
cd thoth-control-center

python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest

git init
git add .
git commit -m "Initial public release of Thoth Control Center"
git branch -M main
gh repo create thoth-control-center --public --source=. --remote=origin --push
```

If GitHub CLI is not logged in:

```bash
gh auth login
```

If `gh` is missing on Fedora Silverblue:

```bash
toolbox enter datavault-v2
sudo dnf install -y gh
```
