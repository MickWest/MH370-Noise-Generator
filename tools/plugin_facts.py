"""Read the facts of the noise recipe from your own copy of After Effects' Add Grain plug-in (macOS); compare builds.

  python3 tools/plugin_facts.py "/Applications/Adobe After Effects 2026/Plug-ins/Effects/AddGrain.plugin"
  python3 tools/plugin_facts.py OLD/AddGrain.plugin NEW/AddGrain.plugin --json out/plugin_facts.json

It runs Apple's disassembler (`otool -tV`, from the Xcode command-line tools) on the x86_64 part of each plug-in,
finds the routines by their symbol names, and lists what docs/ALGORITHM.md says is in them: the integer constants of
`ran2`, the floating-point constants of the uniform and the Gaussian values, which logarithm the Gaussian calls, the
seed setup, the operations that make the tile seed in the render routine, and the parameter numbers and the frame
arithmetic. Every fact is printed with its address, so that you can look at the place yourself
(`otool -arch x86_64 -tV -p SYMBOL FILE`).

What it is: a fingerprint that a reader can repeat on any build. What it is not: a proof that the instructions are
put together in the same way (two builds can hold the same constants and use them differently). The order of the
operations was read by hand; docs/ALGORITHM.md, "How the 2014 build was compared", says what was read and what was
not. The plug-in is read, never run. Nothing from it is written to disk unless you give --json, and then only the
facts listed here.

Limits: macOS plug-ins only (the Windows .aex files have no symbol names); the x86_64 part only (every Mac build up
to After Effects 2026 has one; Apple silicon builds are universal).
"""
import argparse
import json
import os
import re
import shutil
import struct
import subprocess
import sys

CPU_X86_64 = 0x01000007

# The routines, by a part of their symbol name (C++ names as the compiler writes them)
ROUTINES = {
    "setSeed": "RandomNumberGenerator7setSeedEi",
    "linear": "RandomNumberGenerator13getNextLinearEv",
    "gaussian": "RandomNumberGenerator15getNextGaussianEv",
    "render": "ImageLib_Drawing9NoiseNode6renderER20ImageLib_ImageAccessRK13ImageLib_Rect",
    "callback": "noise_render_callback",          # 2025 and 2026 only: the render split over threads
    "parameters": "FillAddGrainParameters",
}

# ran2 (Numerical Recipes in C, 2nd edition, section 7.1) as 32-bit integers in the machine code
RAN2 = [
    (0x00009C4E, "IA1 = 40014"),
    (0x00009EF4, "IA2 = 40692"),
    (0xFFFF2E5C, "-IQ1 = -53668"),
    (0xFFFFD04D, "-IR1 = -12211"),
    (0xFFFF31DA, "-IQ2 = -52774"),
    (0xFFFFF131, "-IR2 = -3791"),
    (0x7FFFFFAB, "IM1 = 2147483563"),
    (0x7FFFFF07, "IM2 = 2147483399"),
    (0x7FFFFFAA, "IM1 - 1"),
    (0x1389C755, "multiplier that divides by 53668"),
    (0x4F7A09CD, "multiplier that divides by 52774"),
    (0x80000041, "multiplier that divides by the table step 67108862"),
]

# Floating-point constants of the uniform and the Gaussian values: (bit pattern, size, meaning)
FLOATS = [
    (0x30000001, 4, "AM, about 1 / IM1 (uniform scale)"),
    (0x3F7FFFFE, 4, "RNMX, largest uniform value"),
    (0xBFF0000000000000, 8, "-1.0 (v = 2u - 1)"),
    (0x3F800000, 4, "1.0 (accept if r < 1)"),
    (0x00000000, 4, "0.0 (accept if r is not 0)"),
    (0xC000000000000000, 8, "-2.0 (fac = sqrt(-2 ln r / r))"),
    (0x3F000000, 4, "0.5 (times fac)"),
]

PARAM_GETTERS = ("GetIntParam", "GetFloatParam", "GetCheckboxParam")


class Binary:
    """The x86_64 part of a Mach-O file: its offset in the file and its segments (to read constants by address)."""

    def __init__(self, path):
        with open(path, "rb") as f:
            self.data = f.read()
        self.base = self._slice()
        magic, cpu, _, _, ncmds = struct.unpack_from("<IiiII", self.data, self.base)
        if magic != 0xFEEDFACF or cpu != CPU_X86_64:
            raise SystemExit(f"{path}: no 64-bit x86_64 Mach-O code found")
        self.segments = []
        pos = self.base + 32
        for _ in range(ncmds):
            cmd, size = struct.unpack_from("<II", self.data, pos)
            if cmd == 0x19:
                vmaddr, vmsize, fileoff, filesize = struct.unpack_from("<QQQQ", self.data, pos + 24)
                self.segments.append((vmaddr, vmsize, fileoff, filesize))
            pos += size

    def _slice(self):
        magic = struct.unpack_from(">I", self.data, 0)[0]
        if magic in (0xCAFEBABE, 0xCAFEBABF):
            n = struct.unpack_from(">I", self.data, 4)[0]
            wide = magic == 0xCAFEBABF
            for k in range(n):
                if wide:
                    cpu, _, off = struct.unpack_from(">iiQ", self.data, 8 + 32 * k)
                else:
                    cpu, _, off = struct.unpack_from(">iiI", self.data, 8 + 20 * k)
                if cpu == CPU_X86_64:
                    return off
            raise SystemExit("this universal file has no x86_64 part")
        return 0

    def read(self, addr, size):
        for vmaddr, vmsize, fileoff, filesize in self.segments:
            if vmaddr <= addr < vmaddr + min(vmsize, filesize):
                off = self.base + fileoff + addr - vmaddr
                return self.data[off:off + size]
        return None


def plugin_binary(path):
    if os.path.isdir(path):
        macos = os.path.join(path, "Contents", "MacOS")
        names = [n for n in os.listdir(macos) if not n.startswith(".")] if os.path.isdir(macos) else []
        if len(names) != 1:
            raise SystemExit(f"{path}: expected one file in Contents/MacOS")
        return os.path.join(macos, names[0])
    return path


def disassemble(path):
    if not shutil.which("otool"):
        raise SystemExit("otool not found: this tool needs macOS with the Xcode command-line tools "
                         "(xcode-select --install)")
    out = subprocess.run(["otool", "-arch", "x86_64", "-tV", path],
                         capture_output=True, text=True, check=True).stdout
    regions, name = {}, None
    for line in out.splitlines():
        if "\t" not in line:
            if line.endswith(":") and "/" not in line:
                name = line[:-1]
                regions[name] = []
            continue
        if name is None:
            continue
        parts = line.split("\t")
        try:
            addr = int(parts[0], 16)
        except ValueError:
            continue
        mnem = parts[1].strip() if len(parts) > 1 else ""
        ops = parts[2].split("##")[0].strip() if len(parts) > 2 else ""
        note = parts[2].split("##", 1)[1].strip() if len(parts) > 2 and "##" in parts[2] else ""
        regions[name].append((addr, mnem, ops, note))
    return regions


def symbols(path):
    """Symbol name -> address, from nm. Two names can share an address (a constructor and setSeed, in some
    builds)."""
    out = subprocess.run(["nm", "-arch", "x86_64", path], capture_output=True, text=True, check=True).stdout
    table = {}
    for line in out.splitlines():
        parts = line.split()
        if len(parts) == 3:
            try:
                table[parts[2]] = int(parts[0], 16)
            except ValueError:
                pass
    return table


def find_region(regions, table, key):
    """The instructions of the routine whose symbol name contains key, found by address, and every name at it."""
    hits = sorted(n for n in table if key in n)
    if not hits:
        return None, [], []
    addr = table[hits[0]]
    aliases = sorted(n for n, a in table.items() if a == addr)
    for name, ins in regions.items():
        if ins and ins[0][0] == addr:
            return addr, ins, aliases
    return addr, [], aliases


def immediates(ins):
    """Integer constants: immediates ($...), and the displacements of lea, which compilers use as a constant add."""
    for addr, mnem, ops, _ in ins:
        for m in re.finditer(r"\$(-?0x[0-9a-f]+)", ops):
            yield addr, mnem, int(m.group(1), 16) & 0xFFFFFFFF
        m = re.match(r"(-?0x[0-9a-f]+)\(%", ops)
        if mnem.startswith("lea") and m:
            yield addr, mnem, int(m.group(1), 16) & 0xFFFFFFFF


def rip_constants(binary, ins):
    """Every floating-point constant that an instruction loads relative to %rip: (address, bits, size, value)."""
    out = []
    for k, (addr, mnem, ops, _) in enumerate(ins):
        m = re.search(r"(-?0x[0-9a-f]+)\(%rip\)", ops)
        if not m or k + 1 >= len(ins):
            continue
        base = mnem.lstrip("v")
        if base.startswith("cvtss2"):
            size = 4
        elif base.startswith("cvtsd2"):
            size = 8
        elif base.endswith("ss"):
            size = 4
        elif base.endswith("sd"):
            size = 8
        else:
            continue
        target = ins[k + 1][0] + int(m.group(1), 16)
        raw = binary.read(target, size)
        if raw is None or len(raw) != size:
            continue
        bits = int.from_bytes(raw, "little")
        value = struct.unpack("<f" if size == 4 else "<d", raw)[0]
        out.append((addr, bits, size, value))
    return out


def stubs_called(ins):
    return [(addr, re.sub(r"^symbol stub for: ", "", note)) for addr, mnem, ops, note in ins
            if mnem.startswith("call") and note.startswith("symbol stub for:")]


def first(addrs):
    return f"0x{addrs[0]:x}" if addrs else None


def facts_of(path):
    path = plugin_binary(path)
    binary = Binary(path)
    regions = disassemble(path)
    table = symbols(path)
    found = {key: find_region(regions, table, sym) for key, sym in ROUTINES.items()}
    f = {"file": path, "routines": {k: (None if v[0] is None else f"0x{v[0]:x}") for k, v in found.items()}}
    seed_names = found["setSeed"][2]
    gen = found["gaussian"][1] + found["linear"][1]

    imm = {}
    for addr, _, val in immediates(gen):
        imm.setdefault(val, []).append(addr)
    f["ran2"] = {label: first(imm.get(val, [])) for val, label in RAN2}

    consts = rip_constants(binary, gen)
    f["floats"] = {}
    for bits, size, label in FLOATS:
        at = [a for a, b, s, _ in consts if b == bits and s == size]
        if bits == 0 and size == 4:                    # 0.0 can also be made with xorps; accept either
            at = at or [a for a, mnem, ops, _ in found["gaussian"][1] if mnem.lstrip("v") == "xorps"]
        f["floats"][label] = first(at)
    known = {(b, s) for b, s, _ in FLOATS}
    f["other_floats"] = sorted({f"{v:.9g} ({'float' if s == 4 else 'double'}) at 0x{a:x}"
                                for a, b, s, v in rip_constants(binary, found["linear"][1]) if (b, s) not in known})
    f["log_routine"] = sorted({name for _, name in stubs_called(found["gaussian"][1])
                               if name.lstrip("_") in ("log", "logf", "log2", "log2f", "log10", "log10f")})

    ss = found["setSeed"][1]
    f["setSeed"] = {
        "123456789 to the second state word": first([a for a, _, v in immediates(ss) if v == 0x75BCD15]),
        "a positive seed is negated": first([a for a, mnem, _, _ in ss if mnem == "negl"]),
        "a seed of 0 calls": sorted({n for _, n in stubs_called(ss)}),
    }

    tile = {}
    for key in ("render", "callback"):
        ins = found[key][1]
        if not ins:
            continue
        calls = [k for k, (a, mnem, ops, note) in enumerate(ins)
                 if mnem.startswith("call") and any(ops == n or ops.endswith(" " + n) for n in seed_names)]
        xors = []
        for k in calls:
            for j in range(max(0, k - 8), k):
                a, mnem, ops, _ = ins[j]
                regs = [r.strip() for r in ops.split(",")]
                if mnem.startswith("xor") and not (len(regs) == 2 and regs[0] == regs[1]):
                    xors.append(a)
        iv = {}
        for a, _, v in immediates(ins):
            iv.setdefault(v, []).append(a)
        tile[key] = {
            "setSeed calls": [f"0x{ins[k][0]:x}" for k in calls],
            "seed XOR node seed, just before setSeed": [f"0x{a:x}" for a in xors],
            "+ 256": first(iv.get(0x100, [])),
            "& 31": first(iv.get(0x1F, [])),
            "& 0xFFE0 (or a 16-bit zero extension of a multiple of 32)":
                first(iv.get(0xFFE0, []) or [a for a, mnem, _, _ in ins if mnem == "movzwl"]),
            "<< 16": first([a for a, mnem, ops, _ in ins if mnem == "shll" and ops.startswith("$0x10,")]),
            "| 1 (inc or or 1)": first([a for a, mnem, ops, _ in ins if mnem == "incl" or
                                        (mnem == "orl" and ops.startswith("$0x1,"))]),
        }
    f["tile_seed"] = tile

    pins = found["parameters"][1]
    params = []
    for k, (a, mnem, ops, note) in enumerate(pins):
        if not mnem.startswith("call"):
            continue
        # a getter can share its address with another name (2025: GetIntParam and GetPopupParam), and otool then
        # prints only one of them: look at every name at the target's address
        target = table.get(ops)
        names = [n for n, ad in table.items() if ad == target] if target is not None else [note]
        getter = next((g for g in PARAM_GETTERS if any(g in n for n in names)), None)
        if not getter:
            continue
        for j in range(k - 1, max(-1, k - 4), -1):
            m = re.match(r"\$(0x[0-9a-f]+), %(ecx|r8d)$", pins[j][2])
            if pins[j][1] == "movl" and m:
                params.append((getter, int(m.group(1), 16), a))
                break
    f["parameter_reads"] = [f"{g}({n:#04x}) at 0x{a:x}" for g, n, a in params]
    frame = {}
    for k, (a, mnem, ops, _) in enumerate(pins):
        if mnem == "idivl" and ops.startswith("0xec("):
            near = pins[max(0, k - 4):k]
            later = pins[k:k + 90]
            frame = {
                "layer time 0xe0 / time step 0xec":
                    f"0x{a:x}" if any(o.startswith("0xe0(") for _, _, o, _ in near) else None,
                "x Animation Speed, cut to an integer (F)": first([b for b, m2, _, _ in later if "cvttss2si" in m2]),
                "F + 1": first([b for b, m2, o, _ in later if m2 == "leal" and o.startswith("0x1(")]),
                "XOR into the seeds": [f"0x{b:x}" for b, m2, o, _ in later
                                       if (m2 == "xorl" and "(%" in o) or m2 in ("vpxor", "pxor")],
            }
            break
    f["frame"] = frame
    return f


def show(all_facts):
    cols = [os.path.basename(os.path.dirname(os.path.dirname(os.path.dirname(f["file"])))) or f["file"]
            for f in all_facts]
    rows = []

    def add(group, label, values):
        cells = ["-" if v in (None, [], {}) else (", ".join(v) if isinstance(v, list) else str(v)) for v in values]
        rows.append((group, label, cells))
    for key in ROUTINES:
        add("routine", key, [f["routines"][key] for f in all_facts])
    for _, label in RAN2:
        add("ran2", label, [f["ran2"][label] for f in all_facts])
    for _, _, label in FLOATS:
        add("float", label, [f["floats"][label] for f in all_facts])
    add("float", "other constants of getNextLinear", [f["other_floats"] for f in all_facts])
    add("gaussian", "logarithm called", [f["log_routine"] for f in all_facts])
    for label in all_facts[0]["setSeed"]:
        add("setSeed", label, [f["setSeed"][label] for f in all_facts])
    for key in ("render", "callback"):
        labels = next((list(f["tile_seed"][key]) for f in all_facts if key in f["tile_seed"]), [])
        for label in labels:
            add(f"tile seed ({key})", label, [f["tile_seed"].get(key, {}).get(label) for f in all_facts])
    add("parameters", "reads", [f["parameter_reads"] for f in all_facts])
    labels = next((list(f["frame"]) for f in all_facts if f["frame"]), [])
    for label in labels:
        add("frame", label, [f["frame"].get(label) for f in all_facts])
    for k, f in enumerate(all_facts):
        print(f"[{k + 1}] {f['file']}")
    print()
    for group, label, values in rows:
        print(f"{group:22s} {label}")
        for k, v in enumerate(values):
            print(f"    [{k + 1}] {v}")
    missing = [(g, lab) for g, lab, vals in rows
               if g in ("ran2", "float") and lab != "other constants of getNextLinear" and "-" in vals]
    print()
    if missing:
        print("NOT FOUND in at least one build:", "; ".join(f"{g}: {lab}" for g, lab in missing))
    else:
        print("All ran2 and Gaussian constants were found in every build given.")
    logs = {tuple(f["log_routine"]) for f in all_facts}
    if len(logs) > 1:
        print("The builds call different logarithms:", ", ".join("/".join(x) for x in sorted(logs)),
              "(see docs/ALGORITHM.md: log and logf give values that differ in the last bits)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("plugins", nargs="+", help="AddGrain.plugin folders (or the files in Contents/MacOS)")
    ap.add_argument("--json", help="also write the facts to this file")
    a = ap.parse_args()
    all_facts = [facts_of(p) for p in a.plugins]
    show(all_facts)
    if a.json:
        os.makedirs(os.path.dirname(os.path.abspath(a.json)), exist_ok=True)
        with open(a.json, "w") as fh:
            json.dump(all_facts, fh, indent=1)
        print("wrote", a.json)


if __name__ == "__main__":
    sys.exit(main())
