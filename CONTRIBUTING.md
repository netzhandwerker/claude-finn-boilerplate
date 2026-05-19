# Contributing

Pull requests are welcome. For major changes, please open an issue first to discuss what you would like to change.

## Development setup

```bash
git clone https://github.com/netzhandwerker/claude-finn-boilerplate.git
cd claude-finn-boilerplate
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Set ANTHROPIC_API_KEY in .env
uvicorn app.main:app --reload
```

## Code style

- Python: PEP 8, type hints where helpful, no over-engineering
- JS: vanilla, no build step, no transpilation
- Keep dependencies minimal

## Tests

Currently no test suite. PRs that add pytest coverage for `app/knowledge.py` and `app/routes.py` are very welcome.

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
