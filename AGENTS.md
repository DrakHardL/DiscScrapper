# AGENTS.md

This document provides guidelines for AI agents working in this repository.

## Project Overview

YTDownload is a Flet-based desktop/web application for downloading YouTube videos. Built with Python 3.10+, flet>=0.80.1, and pytubefix.

## Build & Run Commands

### Development

```bash
# Run as desktop app (default)
flet run

# Run as web app
flet run --web

# Run with hot reload
flet run --watch

# Run with verbose logging
flet run -v
```

### Installation

```bash
# Create virtual environment
python -m venv .

# Activate virtual environment (PowerShell)
.venv/Scripts/Activate.ps1

# Activate virtual environment (CMD)
.venv/Scripts/activate.bat

# Install dependencies
pip install -r requirements.txt
```

### Building Distribution

```bash
# Build for all platforms
flet pack

# Build for specific platform
flet pack --linux
flet pack --macos
flet pack --windows
```

## Testing

No tests are currently configured. When adding tests:

```bash
# Run all tests
pytest

# Run a single test file
pytest tests/test_main.py

# Run a single test
pytest tests/test_main.py::test_function_name

# Run with coverage
pytest --cov=src
```

## Linting & Formatting

```bash
# Format code
black src/
ruff check src/
ruff format src/

# Type checking
mypy src/
```

## Code Style Guidelines

### Imports

- Standard library imports first, then third-party, then local
- Use absolute imports
- Group imports by type with blank lines between groups

```python
import os
from pathlib import Path

import flet as ft
from pytubefix import YouTube

from utils import format_duration
```

### Formatting

- Line length: 100 characters
- Use Black for automatic formatting
- Use 4 spaces for indentation

### Type Hints

- Use type hints for all function parameters and return values
- Prefer explicit types over `Any`
- Use `Optional[T]` instead of `T | None`

```python
from typing import Optional

def get_video_info(url: str) -> Optional[dict]:
    ...
```

### Naming Conventions

- **Functions**: `snake_case` - `def download_video()`
- **Variables**: `snake_case` - `video_url = "..."`
- **Constants**: `UPPER_SNAKE_CASE` - `MAX_RETRIES = 3`
- **Classes**: `PascalCase` - `class DownloadManager`
- **Private methods/attributes**: `_leading_underscore`

### Error Handling

- Use specific exception types
- Log errors with context
- Provide user-friendly error messages in UI

```python
try:
    yt = YouTube(url)
except Exception as e:
    page.show_snack_bar(ft.SnackBar(f"Error: {str(e)}"))
```

### Flet-Specific

- Use `ft.` prefix for all Flet controls
- Keep page logic in `main()` function
- Use async handlers for I/O operations
- Call `page.update()` after modifying controls
- Use `data` attribute for storing state on controls

```python
def on_download_click(e: ft.ControlEvent) -> None:
    progress.visible = True
    page.update()
```

### File Structure

```
src/
  main.py          # App entry point
  views/           # Page views
  controls/        # Reusable controls
  utils/           # Helper functions
  services/        # External integrations
```

### Async/Await

- Use `async def` for I/O operations
- Always await async calls
- Handle asyncio exceptions

```python
async def download_video(url: str) -> None:
    try:
        await asyncio.to_thread(yt.streams.first().download)
    except Exception as e:
        log.error(f"Download failed: {e}")
```
