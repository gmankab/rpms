# REA RPMs

Install REA from [gmanka/rea](https://copr.fedorainfracloud.org/coprs/gmanka/rea/)
in a Fedora toolbox.

```sh
toolbox run sudo dnf copr enable gmanka/rea
toolbox run sudo dnf install rea
toolbox run rea doctor
toolbox run unblob --version
toolbox run unblob --show-external-dependencies
```

The RPM installs both `rea` and `rea-agents`. An existing npm installation
under `/usr/local/bin` can take precedence over the RPM on `PATH`.

The install includes Ghidra 12.2, its JDK, Unblob and a shared copy of the REA
skill in `/usr/share/agents/skills/reverse-engineer-anything`. REA discovers
Ghidra through `ghidraRun` on `PATH`. No environment variables or per-user
setup are needed for `rea doctor`.

REA 7.2.0 verifies Unblob 26.6.4 and accepts only the 26.6 series. The RPM
defaults to `/usr/bin/unblob`. To override it, set `REA_UNBLOB_COMMAND` to
an absolute path. Leave DNF's weak dependencies enabled to install the
format-specific extractors listed by `unblob --show-external-dependencies`.

Toolbx shares your home directory. The RPM leaves client settings alone.
The default check reports detected clients without REA registrations under
`informational_checks`. Use `rea doctor --client codex` to require that
registration. Invalid registrations, stale skill copies and unavailable
configured providers still fail the check.

## Rebuilding

COPR reads each spec from `specs/rea/` on the `rea` branch of
[gmankab/rpms](https://github.com/gmankab/rpms/tree/rea/specs/rea).
Push changes first. For a full rebuild, run the following in order.
Each command waits for its build to finish.

```sh
for package in ghidra-headless nodejs-node-addon-api nodejs-lydell-node-pty \
    nodejs-openpgp nodejs-playwright-core nodejs-zip-js rea-nodejs-deps \
    python-fs python-pyfatfs python-plotext python-structlog python-treelib \
    rust-landlock rust-statrs0.18 python-dissect-cstruct python-lzallright \
    python-lief python-pyperscan jefferson ubi-reader sasquatch unblob rea
do
    toolbox run copr-cli build-package gmanka/rea --name "$package" --enable-net off || break
done
```

For an application-only change, rebuild just `rea`. COPR enables its own
repository in the build environment and resolves the versioned
`BuildRequires` from previous builds. No npm install is needed.

| Package | Purpose |
| --- | --- |
| `ghidra-headless` | Rebuilds Ghidra's Java modules, launcher, native decompiler and processor definitions for Linux. |
| `nodejs-node-addon-api` | Builds the `-devel` headers used to compile the terminal binding. |
| `nodejs-lydell-node-pty` | Builds the native terminal binding from C++ for each architecture. |
| `nodejs-openpgp` | Supplies the lightweight OpenPGP implementation. |
| `nodejs-playwright-core` | Supplies the browser API without the browser installer, UI or WebP codec. |
| `nodejs-zip-js` | Uses Node's native compression streams. |
| `rea-nodejs-deps` | Keeps the other locked JavaScript modules private and checks dependency versions against the four installed libraries. |
| `rust-landlock`, `rust-statrs0.18` | Provide Rust crates for the Unblob build. |
| `python-*` | Supply Python libraries missing from Fedora, including bindings for the system LIEF and Vectorscan libraries. |
| `jefferson`, `ubi-reader`, `sasquatch` | Extract JFFS2, UBI/UBIFS and SquashFS filesystems. |
| `unblob` | Builds the CLI and native extension from source and tests a local ZIP round trip. |
| `rea` | Provides the CLI, MCP server, skills and manual pages. |

Keep `rea` and `rea-nodejs-deps` at the same upstream version. When updating,
check the four library versions against the new `rea-agents` manifest.
The runtime spec drops upstream platform binaries. EVMole and the native
XZ decoder for Debian packages are unavailable. Install Binwalk separately
when needed. Check REA's firmware version requirements before updating Unblob.
The separate `python-lzfse` package is only needed by newer Unblob releases.

## Ghidra build

`build-ghidra.py` runs `javac`, puts the compiled classes back into their
modules and checks for missing or unassigned classes. The spec declares
`python3-devel` and invokes the helper with `%{python3} %{SOURCE2}`, following
[Fedora's Python guidelines](https://docs.fedoraproject.org/en-US/packaging-guidelines/Python/#_mandatory_macros).

The COPR package still uses third-party JARs from Ghidra's release archive.
These would need to be replaced with dependencies built from source to meet
[Fedora's Java guidelines](https://docs.fedoraproject.org/en-US/packaging-guidelines/Java/#_pre_built_dependencies).
Run `rpm -q --provides ghidra-headless | grep '^bundled('` to list them.
