"""Entrypoint for `python3 -m latent`."""

import sys

from latent.cli import main

if __name__ == "__main__":
    sys.exit(main())
