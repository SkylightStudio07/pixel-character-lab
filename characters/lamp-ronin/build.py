"""Render every move of this character into out/."""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / 'gen')]
import parts
from px_moves import Moves

if __name__ == '__main__': Moves(parts).save(HERE / 'out', sys.argv[1:] or None)
