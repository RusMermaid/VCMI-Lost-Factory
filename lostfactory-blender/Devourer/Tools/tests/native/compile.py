"""Compile the standalone checker using the compile and link flags of the user's own
unmodified VCMI build. Linux, Ninja, GCC and SDL2. Never rewrites VCMI sources or targets.
Run: python compile.py PATH_TO_NINJA_BUILD DEST_EXE [compile|link]
"""

import os, sys, shlex, subprocess
from pathlib import Path

src = Path(__file__).resolve().parent
build, exe = [Path(x).resolve() for x in sys.argv[1:3]]
obj = exe.with_suffix(".o")
stage = sys.argv[3] if len(sys.argv) > 3 else "all"
os.chdir(build)
commands = subprocess.check_output(["ninja", "-t", "commands", "vcmiclient"], text=True).splitlines()
invocation = next(shlex.split(x) for x in commands if "clientapp/EntryPoint.cpp" in x and " -c " in x)
flags = invocation[: invocation.index("-include") if "-include" in invocation else invocation.index("-o")]
if "-MD" in flags:
    flags = flags[: flags.index("-MD")]
if "-Werror" in flags:
    flags.remove("-Werror")
if stage != "link":
    subprocess.run(flags + ["-O0","-fdiagnostics-color=never","-c", str(src / "main.cpp"), "-o", str(obj)], check=True)
if stage != "compile":
    link = shlex.split(commands[-1])
    libs = link[link.index("-o") + 2 : link.index("&&", link.index("-o"))]
    linker = (
        ["-B" + os.environ["MOLD_DIR"], "-fuse-ld=mold", "-Wl,--threads=2"]
        if "MOLD_DIR" in os.environ
        else []
    )
    subprocess.run(
        [flags[0]]
        + linker
        + [str(obj), "-o", str(exe), "-Wl,--gc-sections", "-Wl,--start-group"]
        + libs
        + ["-Wl,--end-group"],
        check=True,
    )
