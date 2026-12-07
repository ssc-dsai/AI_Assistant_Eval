#!/usr/bin/env python3
"""Create a file that is too large to upload: python3 make_large_file.py 101

The argument is the size in megabytes. Pick a size just above the platform's
limit. The file is readable text, so only the size check should reject it.
"""
import sys

if len(sys.argv) != 2 or not sys.argv[1].isdigit():
    sys.exit(__doc__)
line = ("Ligne de texte synthétique pour vérifier la limite de taille des fichiers. " * 4).encode() + b"\n"
size = int(sys.argv[1]) * 1024 * 1024
with open("fichier-volumineux.txt", "wb") as fh:
    for _ in range(size // len(line) + 1):
        fh.write(line)
print("fichier-volumineux.txt")
