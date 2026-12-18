import sys


def entry():
    if sys.argv[1:] == ["--self-test"]:
        from abracatabra.selftest import run
        return run()
    from abracatabra.gui import main
    return main()


if __name__ == "__main__":
    raise SystemExit(entry())
