# Local prototype
Python 3.10+. No third-party dependencies.

```sh
python honeycomb.py identity
python honeycomb.py probe
python honeycomb.py search example
python -m unittest discover -s tests -v
```

Probe creates and cleans a temporary folder under the supplied root. Use only an authorized test workspace. Tests are included but execution is not yet verified. Search returns literal substring matches and labels results untrusted; not a semantic retrieval engine. Checkpoint digest detects accidental changes, not authenticated tampering.
