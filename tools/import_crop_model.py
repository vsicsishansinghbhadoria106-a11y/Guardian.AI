"""Check an owner-produced training ZIP and switch the experimental pointer only."""
import argparse
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from training.crop3_bundle import install, STORE


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    action=parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--archive",type=Path)
    action.add_argument("--rollback",action="store_true")
    args=parser.parse_args()
    try:
        ident=install(args.archive,Path(__file__).resolve().parents[1]/STORE)
    except Exception as error:
        parser.exit(2,"Import failed, check the trusted export, hashes and environment. "
                    +type(error).__name__+"\n")
    print("Experimental potato study selected",ident,"Production remains unchanged.")


if __name__=="__main__":
    main()
