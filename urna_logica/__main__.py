"""Ponto de entrada: python3 -m urna_logica."""

import sys

from urna_logica.interface.cli import principal

if __name__ == "__main__":
    sys.exit(principal(sys.argv[1:]))
