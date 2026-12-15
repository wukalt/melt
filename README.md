# Melt

**Melt** Mostly Elegant, Little Trash 

It provides a simple decorator-based API for registering commands and switches, automatic argument type conversion, and a built-in help generator.

## Quick Start

```python
from melt import Melt

app = Melt(
    name="Application Name",
    description="A simple command-line application.",
    version="1.0",
)


@app.command()
def greet(name: str, age: int):
    """Greet a user."""
    print(f"Hello {name}, you are {age} years old.")


@app.switch()
def version():
    """Display application version."""
    print("MyApp v1.0")


if __name__ == "__main__":
  app()
```

## Usage

### Commands

Commands are registered using the `@app.command()` decorator.

```python
@app.command()
def hello(name: str):
    """Say hello to someone."""
    print(f"Hello, {name}!")
```

Run the command:

```bash
python main.py hello Mehdi
```

### Switches

Switches are registered using the `@app.switch()` decorator.

Melt automatically generates a short switch name based on the function name.

```python
@app.switch()
def version():
    """Display application version."""
    print("Version 1.0")
```

The `version` function automatically generates the `-v` switch.

Run it:

```bash
python main.py -v
```

### Argument Type Conversion

Melt uses Python type hints to convert command-line arguments automatically.

```python
@app.command()
def calculate(a: int, b: float):
    """Calculate two numbers."""
    print(a + b)
```

Run:

```bash
python main.py calculate 10 5.5
```

### Help System

Melt automatically generates help documentation using function docstrings.

```bash
python main.py --help
```

Example output:

```text
A simple command-line application.

Usage: myapp [COMMANDS] [SWITCHES]
================================================

Commands:
  greet  Greet a user.

Switches:
  -v     Display application version.
```


### Debug Mode

Enable debug mode when initializing Melt:

```python
app = Melt(
    name="myapp",
    description="My CLI application.",
    debug_mode=True,
)
```

Debug mode enables DEBUG-level logging.
