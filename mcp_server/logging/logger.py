import sys
import builtins
import logging
from typing import Optional

_real_print = builtins.print
_logging_setup: bool = False

def setup_logging(level: int = logging.WARNING) -> None:
    """
    Isolate stdout to carry ONLY standard MCP JSON-RPC protocol bytes.
    Redirects builtins.print and Python logging streams strictly to stderr.
    """
    global _logging_setup
    if _logging_setup:
        return

    def _stderr_print(*args, **kwargs) -> None:
        kwargs["file"] = sys.stderr
        _real_print(*args, **kwargs)

    builtins.print = _stderr_print
    
    formatter = logging.Formatter("[%(asctime)s] [%(levelname)s] %(name)s: %(message)s")
    handler = logging.StreamHandler(sys.stderr)
    handler.setFormatter(formatter)
    
    root_logger = logging.getLogger()
    root_logger.setLevel(level)
    root_logger.handlers = [handler]
    
    _logging_setup = True

def get_logger(name: str) -> logging.Logger:
    """Returns a module logger configured for stderr stream output."""
    if not _logging_setup:
        setup_logging()
    return logging.getLogger(name)
