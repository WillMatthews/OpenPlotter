import argparse
from pathlib import Path

from .job import prepare, preview, program
from .stream import stream


def main():
    parser = argparse.ArgumentParser(
        description="Prepare landscape A4 plots. Offline unless --send is given."
    )
    parser.add_argument("svg", type=Path)
    parser.add_argument(
        "--layer", default="all", help="stroke number starting at 1, or all"
    )
    parser.add_argument(
        "--actual-size", action="store_true", help="centre without scaling"
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--preview", action="store_true", help="write only a PNG")
    mode.add_argument(
        "--send", metavar="HOST", help="stream to FluidNC on a trusted local network"
    )
    parser.add_argument("--out", type=Path, default=Path("plots"))
    args = parser.parse_args()
    try:
        layers = prepare(args.svg, args.layer, not args.actual_size)
        jobs = []
        for layer in layers:
            commands, ink, seconds = program(layer)
            jobs.append((layer, commands))
            print(
                f"Layer {layer.number} {layer.color}: {ink:.1f} mm pen down, at least {seconds:.1f} s estimated"
            )
        args.out.mkdir(exist_ok=True, parents=True)
        name = args.svg.stem + (
            "" if args.layer == "all" else f"-layer{layers[0].number}"
        )
        preview(layers, args.out / f"{name}.png")
        if not args.preview:
            for layer, commands in jobs:
                (args.out / f"{args.svg.stem}-{layer.number}.nc").write_text(
                    "\n".join([*commands, "M2", ""])
                )
        if args.send:
            stream(args.send, jobs)
    except (ValueError, OSError, RuntimeError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
