# AGENTS.md

This file provides guidance to agents when working with code in this repository.

## Project Stack
- Python 3.10+ (specified in .python-version)
- FastAPI web framework (main dependency)
- Package manager: uv (modern Python package manager)
- Project configuration: pyproject.toml (PEP 518)

## Essential Commands
- Install dependencies: `uv sync`
- Run application: `uv run python main.py`
- Add dependencies: `uv add package_name`

## FastAPI Best Practices (Critical)
- Use `async` routes for I/O operations, `sync` routes for CPU-intensive tasks
- Always use `uv run` instead of `python` to execute commands with project's virtual environment
- FastAPI app should be created with `fastapi.FastAPI()` - not imported from elsewhere
- Use dependencies for validation beyond Pydantic (e.g., database constraints)
- Chain dependencies to avoid code repetition and leverage FastAPI's caching
- Prefer async dependencies over sync dependencies for better performance

## Configuration Management (Critical)
- Use pydantic-settings for all configuration management
- All configuration MUST be accessed through `src.config` module
- NEVER read environment variables directly using `os.getenv()` anywhere in the code
- Configuration should be centralized in `src.config` with proper Pydantic models
- Use Pydantic validators for configuration validation and type conversion
- Environment variables should only be read in the `src.config` module
- All other modules must import configuration from `src.config`

### Modular Configuration Pattern
- Configuration is organized into modular groups using `__` separator in environment variables
- Each configuration module has its own Pydantic model with specific env_prefix
- Example environment variables:
  - `LOG__LEVEL=DEBUG` (for logging configuration)
  - `SERVER__HOST=0.0.0.0` (for server configuration)
  - `CORS__ORIGINS=http://localhost:3000,https://example.com` (for CORS configuration)
  - `API__DOCS_URL=/api/docs` (for API documentation configuration)
- Main Settings class composes all configuration modules
- Backward compatibility properties are provided for existing code
- When adding new configuration, create a separate module with its own env_prefix

## Project Structure Recommendations
- Current main.py is placeholder - implement proper FastAPI app initialization
- Recommended structure: domain-based modules (auth, posts, etc.) with router.py, schemas.py, models.py
- Each module should have: router.py, schemas.py, models.py, service.py, dependencies.py, constants.py
- Store all domain directories inside `src` folder when scaling beyond single file

## Testing Best Practices (Critical)
- Use `TestClient` from `fastapi.testclient` for all FastAPI testing
- Write synchronous test functions (`def` not `async def`)
- Test client calls should be synchronous (no `await`)
- Use pytest fixtures for creating test clients
- Test files should be named `test_*.py` and placed in the `tests/` directory
- Run tests with `uv run pytest tests/ -v`
- No need for pytest-asyncio when using TestClient (synchronous testing)

## Type Hinting Rules (Critical)
- Use native Python type hints instead of typing module alternatives
- Use `dict` instead of `typing.Dict`
- Use `list` instead of `typing.List`
- Use `tuple` instead of `typing.Tuple`
- Use `str | None` instead of `typing.Optional[str]`
- Use `int | str` instead of `typing.Union[int, str]` - **NEVER use `Union` syntax, always use `|` operator**
- Use `type[ClassName]` instead of `typing.Type[ClassName]`
- **Exception**: `Any` must be imported from `typing` as it has no native equivalent
- Only import from typing when absolutely necessary (e.g., for complex generics, Callable, Any, etc.)
- This applies to all Python files in the project

## Development Notes
- Uses uv.lock for deterministic dependency management
- .venv directory exists for virtual environment
- No linting/formatting tools configured yet - consider adding ruff (replaces black, isort, autoflake)
- Empty README.md suggests this is a new/early-stage project
- Testing is set up with pytest and FastAPI's TestClient (not httpx AsyncClient)