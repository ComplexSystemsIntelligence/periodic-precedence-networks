"""Command line: ``periodnet reproduce`` and ``periodnet analyse curriculum.csv``."""
import argparse


def main(argv=None):
    ap = argparse.ArgumentParser(prog="periodnet", description="Schedule-aware reliability analysis of curricula.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("reproduce", help="recompute all tables and figures of the paper")
    r.add_argument("--out", default="results")
    r.add_argument("--quick", action="store_true", help="ten times smaller simulations")
    a = sub.add_parser("analyse", help="indicators and simulated outcomes of a curriculum CSV")
    a.add_argument("csv")
    a.add_argument("--students", type=int, default=20000)
    args = ap.parse_args(argv)
    if args.cmd == "reproduce":
        from .reproduce import run
        run(out=args.out, quick=args.quick)
    else:
        from . import analyse, read_curriculum
        rows, N = read_curriculum(args.csv)
        rep = analyse(rows, N, n=args.students)
        print(rep.to_string())


if __name__ == "__main__":
    main()
