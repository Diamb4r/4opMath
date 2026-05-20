from datetime import datetime
from pathlib import Path
import shutil


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'instance' / 'app.db'
BACKUP_DIR = ROOT / 'backups'


def main():
    if not SOURCE.exists():
        raise SystemExit(f'Base introuvable: {SOURCE}')
    BACKUP_DIR.mkdir(exist_ok=True)
    stamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    target = BACKUP_DIR / f'app_{stamp}.db'
    shutil.copy2(SOURCE, target)
    print(target)


if __name__ == '__main__':
    main()
