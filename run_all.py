"""
One-command runner for the Hybrid RAG Assistant project.

Usage from the project root:
    python run_all.py

What it does:
1. Installs Python requirements from requirements.txt
2. Checks Ollama and pulls required local models
3. Builds the knowledge-base index
4. Runs evaluation
5. Runs live demo

Optional flags:
    python run_all.py --skip-install
    python run_all.py --skip-models
    python run_all.py --skip-eval
    python run_all.py --skip-demo
"""

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path


AGENT_MODEL = "llama3.2:3b"
JUDGE_MODEL = "qwen2.5:3b"


def print_step(title: str) -> None:
    print("\n" + "=" * 80)
    print(title)
    print("=" * 80)


def run_command(command, *, check=True, env=None):
    print(f"\n> {' '.join(command)}")
    result = subprocess.run(command, env=env)
    if check and result.returncode != 0:
        raise SystemExit(f"\nCommand failed with exit code {result.returncode}: {' '.join(command)}")
    return result.returncode


def project_root() -> Path:
    return Path(__file__).resolve().parent


def ensure_project_root(root: Path) -> None:
    required = [
        root / "requirements.txt",
        root / "run_eval.py",
        root / "scripts" / "build_index.py",
        root / "scripts" / "run_demo.py",
        root / "src",
    ]
    missing = [str(p) for p in required if not p.exists()]
    if missing:
        print("This script must be placed in the project root folder.")
        print("Missing required files/folders:")
        for item in missing:
            print(f"  - {item}")
        raise SystemExit(1)


def build_env_with_ollama_path():
    env = os.environ.copy()

    # Windows Ollama default install path. This helps Anaconda Prompt find ollama.exe.
    local_appdata = env.get("LOCALAPPDATA")
    if local_appdata:
        ollama_dir = Path(local_appdata) / "Programs" / "Ollama"
        if ollama_dir.exists():
            env["PATH"] = str(ollama_dir) + os.pathsep + env.get("PATH", "")

    return env


def find_ollama(env) -> str | None:
    # Try current PATH first.
    exe = shutil.which("ollama", path=env.get("PATH"))
    if exe:
        return exe

    # Windows fallback path.
    local_appdata = env.get("LOCALAPPDATA")
    if local_appdata:
        candidate = Path(local_appdata) / "Programs" / "Ollama" / "ollama.exe"
        if candidate.exists():
            return str(candidate)

    return None


def install_requirements(root: Path) -> None:
    print_step("1/5 Installing Python requirements")
    run_command([sys.executable, "-m", "pip", "install", "-r", str(root / "requirements.txt")])


def pull_ollama_models(env) -> None:
    print_step("2/5 Checking Ollama and pulling local models")

    ollama = find_ollama(env)
    if not ollama:
        print("Ollama was not found.")
        print("Install Ollama first from: https://ollama.com/download/windows")
        print("Then restart the terminal and run this script again.")
        raise SystemExit(1)

    run_command([ollama, "--version"], env=env)

    for model in [AGENT_MODEL, JUDGE_MODEL]:
        print(f"\nPulling model: {model}")
        run_command([ollama, "pull", model], env=env)

    print("\nInstalled Ollama models:")
    run_command([ollama, "list"], env=env, check=False)


def build_index(root: Path, env) -> None:
    print_step("3/5 Building knowledge-base index")
    run_command([sys.executable, str(root / "scripts" / "build_index.py")], env=env)


def run_eval(root: Path, env) -> None:
    print_step("4/5 Running evaluation")
    run_command([sys.executable, str(root / "run_eval.py")], env=env)


def run_demo(root: Path, env) -> None:
    print_step("5/5 Running live demo")
    run_command([sys.executable, str(root / "scripts" / "run_demo.py")], env=env)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the complete Hybrid RAG Assistant project.")
    parser.add_argument("--skip-install", action="store_true", help="Skip pip install -r requirements.txt")
    parser.add_argument("--skip-models", action="store_true", help="Skip Ollama model pulling")
    parser.add_argument("--skip-eval", action="store_true", help="Skip run_eval.py")
    parser.add_argument("--skip-demo", action="store_true", help="Skip scripts/run_demo.py")
    args = parser.parse_args()

    root = project_root()
    ensure_project_root(root)

    env = build_env_with_ollama_path()

    print_step("Hybrid RAG Assistant - full project runner")
    print(f"Project root: {root}")
    print(f"Python: {sys.executable}")
    print(f"Agent model: {AGENT_MODEL}")
    print(f"Judge model: {JUDGE_MODEL}")

    if not args.skip_install:
        install_requirements(root)
    else:
        print_step("1/5 Skipping Python requirements installation")

    if not args.skip_models:
        pull_ollama_models(env)
    else:
        print_step("2/5 Skipping Ollama model pulling")

    build_index(root, env)

    if not args.skip_eval:
        run_eval(root, env)
    else:
        print_step("4/5 Skipping evaluation")

    if not args.skip_demo:
        run_demo(root, env)
    else:
        print_step("5/5 Skipping live demo")

    print("\n" + "=" * 80)
    print("DONE")
    print("=" * 80)
    print("Important outputs:")
    print("  - outputs/results.csv")
    print("  - outputs/comparison_table.csv")
    print("  - outputs/plots/")
    print("  - outputs/traces/")


if __name__ == "__main__":
    main()
