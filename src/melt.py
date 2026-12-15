import sys
import os
import inspect
import logging
from types import FunctionType
from typing import Any, get_type_hints


logger = logging.getLogger("melt")

if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("[%(levelname)s] %(message)s"))
    logger.addHandler(handler)

logger.propagate = False


class Melt:
    def __init__(
        self,
        *,
        name: str,
        description: str,
        version: str = "1.0",
        beta: bool = False,
        debug_mode: bool = False,
    ) -> None:
        self.name = name
        self.description = description
        self.version = version
        self.beta = beta

        self.switches_names: list[str] = []
        self.handlers: dict[str, dict[str, Any]] = {}

        self.debug_mode = debug_mode

        logger.setLevel(logging.DEBUG if debug_mode else logging.INFO)

    def _generate_switch(self, function_name: str) -> str:
        for index in range(1, len(function_name) + 1):
            short_name = function_name[:index]

            if short_name not in self.switches_names:
                self.switches_names.append(short_name)
                return f"-{short_name}"

        raise ValueError(f"Cannot generate a unique switch for {function_name}")

    def command(self):
        def execute(func: FunctionType):
            self.handlers[func.__name__] = {
                "handler": func,
                "is_switch": False,
            }
            return func

        return execute

    def switch(self):
        def execute(func: FunctionType):
            name = self._generate_switch(func.__name__)

            self.handlers[name] = {
                "handler": func,
                "is_switch": True,
            }
            return func

        return execute

    def _convert_arguments(
        self,
        func: FunctionType,
        arguments: list[str],
    ) -> list[Any]:

        signature = inspect.signature(func)
        hints = get_type_hints(func)

        parameters = list(signature.parameters.values())

        converted = []

        for parameter, value in zip(parameters, arguments):
            annotation = hints.get(parameter.name, str)

            if annotation is bool:
                converted.append(value.lower() in ("true", "1", "yes"))
            else:
                converted.append(annotation(value))

        return converted

    def _execute(self, name: str, arguments: list[str]) -> None:
        data = self.handlers[name]
        handler = data["handler"]

        try:
            converted = self._convert_arguments(handler, arguments)

            handler(*converted)

        except (ValueError, TypeError) as error:
            logger.error("%s: %s", name, error)

        except Exception:
            logger.exception("An unexpected error occurred.")

    def __call__(self) -> None:
        arguments = sys.argv[1:]

        if "--help" in arguments or "-h" in arguments:
            self.show_help()
            return

        if "--version" in arguments:
            print(f"{self.name} {self.version}")
            return

        index = 0

        while index < len(arguments):
            arg = arguments[index]

            if arg not in self.handlers:
                logger.error("Unknown command or switch: %s", arg)
                return

            handler = self.handlers[arg]["handler"]

            parameters = inspect.signature(handler).parameters

            required = sum(
                1
                for parameter in parameters.values()
                if parameter.default is inspect.Parameter.empty
                and parameter.kind
                in (
                    inspect.Parameter.POSITIONAL_ONLY,
                    inspect.Parameter.POSITIONAL_OR_KEYWORD,
                )
            )

            available = len(parameters)

            values = arguments[index + 1 : index + 1 + available]

            if len(values) < required:
                logger.error(
                    "Not enough arguments for '%s'. Expected at least %d.",
                    arg,
                    required,
                )
                return

            self._execute(arg, values)

            index += 1 + len(values)

    def show_help(self) -> None:
        width = os.get_terminal_size().columns if sys.stdout.isatty() else 80
        separator = "=" * width

        commands = {
            name: data for name, data in self.handlers.items() if not data["is_switch"]
        }

        switches = {
            name: data for name, data in self.handlers.items() if data["is_switch"]
        }

        print(self.description)
        print(f"\nUsage: {self.name} [COMMANDS] [SWITCHES]")
        print(separator)

        for title, collection in (
            ("Commands", commands),
            ("Switches", switches),
        ):
            print(f"\n{title}:")

            if not collection:
                print("  No entries available.")
                continue

            longest = max(map(len, collection))

            for name, data in collection.items():
                handler = data["handler"]

                doc = inspect.getdoc(handler) or "No help provided."

                print(f"  {name.ljust(longest)}  {doc}")

        print()
