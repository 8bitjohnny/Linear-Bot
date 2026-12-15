# Linear Algebra Bot

Ask linear algebra theory questions or get step-by-step numerical solutions.

## Try it online

Open the [Linear Algebra Bot website](https://8bitjohnny.github.io/Linear-Bot/).

The GitHub Pages version runs the existing Python knowledge base and solver in
your browser with Pyodide. No server or installation is required. The first
load downloads the Python runtime from jsDelivr.

## Run locally

Requires Python 3.7 or newer. From this folder, run:

```powershell
python localhost.py
```

Open the localhost URL printed in the terminal. The command-line bot is also
available with `python Virus.py`.

## GitHub Pages deployment

Pushes to `main` deploy the static site using the workflow in
`.github/workflows/deploy-pages.yml`. In the repository settings, set
**Pages → Build and deployment → Source** to **GitHub Actions**.

The site files are `index.html`, `Virus.py`, and `la_solver.py`.
