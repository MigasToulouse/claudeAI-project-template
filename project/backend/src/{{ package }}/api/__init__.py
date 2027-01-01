"""The web app: built here from the domains' routes, with the middleware (request ids, errors to HTTP answers) and a
health check. Added when the web framework is chosen (ADR-3). The app is API-first: every domain's work is reachable
through the API, whatever the client (a web page, a mobile app, an AI agent).
"""
