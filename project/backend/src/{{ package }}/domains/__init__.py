"""The business areas of the app (accounts, billing, chat...), one subpackage each, made by the new-domain skill.
Inside one: models (the data and rules, no I/O) <- repository (database) <- service (what it does) <- schemas (what the
API takes and gives) <- routes (the endpoints, thin). A domain uses another only through that one's __init__.py.
Imports platform and core.
"""
