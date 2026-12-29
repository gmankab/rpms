# REA RPMs

Install REA from [gmanka/rea](https://copr.fedorainfracloud.org/coprs/gmanka/rea/)
in a Fedora toolbox.

```sh
toolbox run sudo dnf copr enable gmanka/rea
toolbox run sudo dnf install rea
toolbox run /usr/bin/rea --version
```

The RPM installs both `rea` and `rea-agents`. An existing npm installation
under `/usr/local/bin` can take precedence over the RPM on `PATH`.

## Rebuilding

COPR reads each spec from `specs/rea/` on the `rea` branch of
[gmankab/rpms](https://github.com/gmankab/rpms/tree/rea/specs/rea).
Push changes first. For a full rebuild, run the following in order.
Each command waits for its build to finish.

```sh
for package in nodejs-node-addon-api nodejs-lydell-node-pty \
    nodejs-openpgp nodejs-playwright-core nodejs-zip-js rea-nodejs-deps rea
do
    toolbox run copr-cli build-package gmanka/rea --name "$package" --enable-net off || break
done
```

For an application-only change, rebuild just `rea`. COPR enables its own
repository in the build environment and resolves the versioned
`BuildRequires` from previous builds. No npm install is needed.

| Package | Purpose |
| --- | --- |
| `nodejs-node-addon-api` | Builds the `-devel` headers used to compile the terminal binding. |
| `nodejs-lydell-node-pty` | Builds the native terminal binding from C++ for each architecture. |
| `nodejs-openpgp` | Supplies the lightweight OpenPGP implementation. |
| `nodejs-playwright-core` | Supplies the browser API without the browser installer, UI or WebP codec. |
| `nodejs-zip-js` | Uses Node's native compression streams. |
| `rea-nodejs-deps` | Keeps the other locked JavaScript modules private and checks dependency versions against the four installed libraries. |
| `rea` | Provides the CLI, MCP server, skills and manual pages. |

Keep `rea` and `rea-nodejs-deps` at the same upstream version. When updating,
check the four library versions against the new `rea-agents` manifest.
The runtime spec drops upstream platform binaries. EVMole and the native
XZ decoder for Debian packages are unavailable. Install external tools
such as Ghidra, Binwalk and Unblob separately when needed.
