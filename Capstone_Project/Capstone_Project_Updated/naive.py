"""Run synthetic document operations with the workspace interpreter."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'src'))
from naive_rag.cli import main
if __name__=='__main__':raise SystemExit(main(ROOT))
