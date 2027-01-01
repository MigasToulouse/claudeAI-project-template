"""Connections to the outside that every domain shares, one subpackage each, added when the stack is chosen (ADR-3):
db/ (database engine and sessions), auth/ (checks the identity provider's tokens: no passwords of our own), ai/ (the
only caller of the model provider: retries, timeouts, token and cost logs, input and output checks), storage/ (files
in cloud storage). Imports only core.
"""
