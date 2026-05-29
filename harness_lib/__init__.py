"""agentic-harness support library.

Programmatic helpers used by the orchestration layer (run.sh) and the dev-loop
agents. Single-writer ownership is enforced socially via CLAUDE.md + agent
prompts; this library only provides the mechanical primitives (state I/O,
terminator checks) that those rules rely on.
"""

__version__ = "0.1.0"
