"""Render every move of this character into out/."""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / 'gen')]
import parts
from moves import Courier

if __name__ == "__main__": Courier(parts).save(HERE / 'out', sys.argv[1:] or None)
