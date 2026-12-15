import os
import sys
from types import FunctionType
from typing import Any

import logging


logger = logging.getLogger("melt")

logger.setLevel(logging.DEBUG)

handler = logging.StreamHandler()
handler.setFormatter(logging.Formatter("[%(levelname)s] %(message)s"))

logger.addHandler(handler)


def find_function(handlers, function_name: str) -> FunctionType:
    for handler_name in handlers:
        if handler_name == function_name:
            return handlers[handler_name].get("handler")

    raise KeyError(function_name)


def generate_auto_switch(switches_names, function_name: str, index: int = 1) -> str:
    if function_name[0:index] in switches_names:
        index += 1
        return generate_auto_switch(switches_names, function_name, index)

    switches_names.append(function_name[0:index])
    return f"-{function_name[0:index]}"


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

    def __call__(self) -> Any:
        from_index = 0

        if "--help" in sys.argv:
            show_help(self)
            sys.exit()

        for arg in sys.argv:
            if arg in self.handlers:
                handler = find_function(self.handlers, arg)

                function_args_count = len(handler.__annotations__)
                into = from_index + function_args_count

                # Escape the command or switch index
                from_index += 1
                into += 1

                try:
                    handler(*sys.argv[from_index:into])
                except TypeError as e:
                    logger.error(e)
                from_index += function_args_count

    def command(self):
        def execute(func: FunctionType):
            self.handlers[func.__name__] = {"handler": func, "is_switch": False}

            def wrapper(*args, **kwds):
                result = func(*args, **kwds)
                return result

            return wrapper

        return execute

    def switch(self):
        def execute(func: FunctionType):
            name = generate_auto_switch(self.switches_names, func.__name__)
            self.handlers[name] = {"handler": func, "is_switch": True}

            def wrapper(*args, **kwds):
                result = func(*args, **kwds)
                return result

            return wrapper

        return execute


def show_help(melt_obj: Melt):
    seperator = "".join("=" for _ in range(os.get_terminal_size()[0]))

    if not melt_obj.handlers:
        longest_length = 0
    else:
        longest_length = max(map(len, melt_obj.handlers))

    print(f"{melt_obj.description}")
    print(f"\nUsage: {melt_obj.name} [COMMANDS] [SWITCHES] ...")
    print(seperator)

    commands = {
        name: data for name, data in melt_obj.handlers.items() if not data["is_switch"]
    }

    switches = {
        name: data for name, data in melt_obj.handlers.items() if data["is_switch"]
    }

    print("\nCommands:")
    for name, data in commands.items():
        handler = data["handler"]
        print(
            f"  {name.ljust(longest_length)} -> "
            f"{handler.__doc__ or 'No help provided for this...'}"
        )

    print("\nSwitches:")
    for name, data in switches.items():
        handler = data["handler"]
        print(
            f"  {name.ljust(longest_length)} -> "
            f"{handler.__doc__ or 'No help provided for this...'}"
        )
