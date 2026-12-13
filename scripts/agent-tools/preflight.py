import argparse, json, shutil, subprocess, sys
from pathlib import Path

def run(args, cwd):
    try:
        p = subprocess.run(args, cwd=cwd, capture_output=True, text=True, errors="replace", timeout=15)
        return {"exit": p.returncode, "first_line": p.stdout.splitlines()[0][:200] if p.stdout.splitlines() else None}
    except (OSError, subprocess.TimeoutExpired):
        return {"exit": None, "first_line": None}

def main():
    a=argparse.ArgumentParser(); a.add_argument("--repo",default="."); a.add_argument("--xampp",default=r"D:\xampp"); a.add_argument("--scope",choices=["git","wordpress","all"],default="git"); n=a.parse_args()
    root=Path(n.repo).resolve(); x=Path(n.xampp); data={"scope":n.scope}
    if n.scope in ("git","all"):
        git=shutil.which("git"); data["git"]=run([git,"--no-optional-locks","status","--short","--branch","--untracked-files=normal"],root) if git else None
    if n.scope in ("wordpress","all"):
        data.update(python=run([sys.executable,"--version"],root),codex_available=bool(shutil.which("codex")),php=run([str(x/"php"/"php.exe"),"-v"],root),mariadb_client=run([str(x/"mysql"/"bin"/"mysql.exe"),"--version"],root),wp_core_file_present=(x/"htdocs"/"ca-di-malanca"/"wp-includes"/"version.php").is_file())
    print(json.dumps(data,indent=2,ensure_ascii=False))
if __name__=="__main__": main()
