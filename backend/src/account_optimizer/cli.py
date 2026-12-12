"""Command-line entry point (Stage 1)."""

from account_optimizer import __version__


def main() -> None:
    """Print the version. The chat loop is added in Stage 1."""
    print(f"account-optimizer {__version__}")


if __name__ == "__main__":
    main()
