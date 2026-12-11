"""Trusted local operator command; no remote interface or restart command."""
import argparse

from .persistent import PersistentStopSupervisor


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database")
    parser.add_argument("--task")
    args = parser.parse_args()
    supervisor = PersistentStopSupervisor(args.database)
    if args.task is None:
        supervisor.stop_all()
    else:
        supervisor.stop_task(args.task)


if __name__ == "__main__":
    main()
