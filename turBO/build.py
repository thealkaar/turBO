import os
import sys
import shutil
import subprocess
from pathlib import Path


def build():
    project_root = Path(__file__).parent
    dist_dir = project_root / "dist"
    build_dir = project_root / "build"

    for d in [dist_dir, build_dir]:
        if d.exists():
            shutil.rmtree(d)

    icon_path = project_root / "resources" / "icons" / "app.ico"
    if not icon_path.exists():
        icon_path = None

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--name=turBO",
        "--onefile",
        "--noconsole",
        "--clean",
        f"--distpath={dist_dir}",
        f"--workpath={build_dir}",
        f"--specpath={project_root}",
    ]

    if icon_path:
        cmd.append(f"--icon={icon_path}")

    cmd.extend([
        f"--add-data={project_root / 'resources'};resources",
        f"--add-data={project_root / 'data'};data",
        f"--add-data={project_root / 'config.json'};.",
        f"--add-data={project_root / 'ui'};ui",
        f"--add-data={project_root / 'core'};core",
        "main.py"
    ])

    print("Building turBO...")
    print("Command:", " ".join(cmd))

    result = subprocess.run(cmd, cwd=project_root)

    if result.returncode == 0:
        exe_path = dist_dir / "turBO.exe"
        if exe_path.exists():
            print(f"\nBuild successful!")
            print(f"Executable: {exe_path}")
            print(f"\nTo run: {exe_path}")
            print(f"\nData folder will be created next to the executable on first run.")
        else:
            print("Build completed but executable not found!")
    else:
        print("Build failed!")
        sys.exit(1)


def build_dev():
    project_root = Path(__file__).parent
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--name=turBO-dev",
        "--onedir",
        "--noconsole",
        "--clean",
        f"--distpath={project_root / 'dist'}",
        f"--workpath={project_root / 'build'}",
        f"--specpath={project_root}",
        f"--add-data={project_root / 'resources'};resources",
        f"--add-data={project_root / 'data'};data",
        f"--add-data={project_root / 'config.json'};.",
        f"--add-data={project_root / 'ui'};ui",
        f"--add-data={project_root / 'core'};core",
        "main.py"
    ]

    print("Building turBO (dev mode)...")
    subprocess.run(cmd, cwd=project_root)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "dev":
        build_dev()
    else:
        build()