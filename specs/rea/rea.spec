%global node_min 26.12.1
# The firmware report parser accepts only the 26.6 release series.
%global unblob_req (unblob >= 26.6.4 with unblob < 26.7)
%global runtime %{nodejs_sitelib}/rea
%global appdir %{runtime}/cli

Name:           rea
Version:        7.2.0
Release:        %autorelease -b 3
Summary:        Command-line interface and MCP server for reverse engineering
License:        MIT
URL:            https://github.com/morluto/rea
Source0:        https://registry.npmjs.org/rea-agents/-/rea-agents-%{version}.tgz
# Keep the TypeScript sources corresponding to the published JavaScript.
Source1:        %{url}/archive/refs/tags/rea-agents-%{version}.tar.gz
Patch0:         rea-system-install.patch

BuildArch:      noarch
ExclusiveArch:  x86_64 aarch64 noarch
BuildRequires:  ghidra-headless >= 12.2
BuildRequires:  help2man
BuildRequires:  jq
BuildRequires:  nodejs26-devel >= 1:%{node_min}
BuildRequires:  procps-ng
BuildRequires:  rea-nodejs-deps = %{version}
BuildRequires:  %{unblob_req}
Requires:       nodejs26 >= 1:%{node_min}
Requires:       procps-ng
Requires:       rea-nodejs-deps = %{version}
Requires:       ghidra-headless >= 12.2
Requires:       %{unblob_req}
Requires:       util-linux
# Generated runtime helpers listed in licenses/npm-runtime-notices.txt.
Provides:       bundled(nodejs-rolldown) = 1.4.0

%description
REA provides a command-line interface and a Model Context Protocol server
for inspecting software artifacts. It uses Ghidra for analysis and Unblob
for extraction. It can also use a separately installed copy of Binwalk.

%prep
%setup -q -T -c
tar -xf %{SOURCE0} package/{package.json,dist,scripts,bridge,skills,licenses} \
    package/{LICENSE,README.md,DISCLAIMER.md,THIRD_PARTY_NOTICES.md}
%patch -P0 -p1
cd package
rm scripts/{prepare,prepack,verify-windows-native-artifact}.mjs licenses/frida-*-COPYING.txt
sed -i '1{/^#!/d;}' dist/main.js dist/mcp/main.js scripts/hopper-demo-x11.py \
    scripts/{plugin-mcp-launcher,rea-android-workspace-guardian}.mjs
sed -i '1c#!%{_bindir}/node-26' scripts/rea.mjs

%build
jq --slurpfile runtime %{runtime}/package.json '
    .engines.node = ">=%{node_min}" | .dependencies = $runtime[0].dependencies
    | del(.scripts, .devDependencies, .bundleDependencies)' package/package.json > manifest
mv manifest package/package.json
# Mirror Node's two installed lookup directories for help2man and the tests.
ln -s %{nodejs_sitelib} node_modules
ln -s %{runtime}/node_modules package/node_modules
ln -s package/scripts/rea.mjs rea
PERL_UNICODE=SDA help2man --no-info --name="%{summary}" --version-string="%{name} %{version}" \
    --output=rea.1 ./rea

%install
install -d %{buildroot}%{appdir} %{buildroot}%{_bindir}
cp -pr package/{package.json,dist,scripts,bridge,skills} %{buildroot}%{appdir}/
install -d %{buildroot}%{_datadir}/agents/skills
cp -pr package/skills/reverse-engineer-anything %{buildroot}%{_datadir}/agents/skills/
ln -sr %{buildroot}%{appdir}/scripts/rea.mjs %{buildroot}%{_bindir}/rea
ln -s rea %{buildroot}%{_bindir}/rea-agents
install -Dpm0644 rea.1 %{buildroot}%{_mandir}/man1/rea.1
ln -s rea.1 %{buildroot}%{_mandir}/man1/rea-agents.1

%check
export HOME=$PWD/test-home
export XDG_CONFIG_HOME=$HOME/.config
mkdir "$HOME"
test "$(./rea --version)" = '%{version}'
node-26 --input-type=module -e '
    import { admitFirmwareVersion } from "./package/dist/firmware/FirmwareVersion.js";
    const result = admitFirmwareVersion("unblob", process.argv[1]);
    if (!["verified", "compatible"].includes(result.status)) throw Error(result.message);
' "$(%{_bindir}/unblob --version)"
# Read the staged shared skill without installing files into the build host.
sed -i 's|"/usr/share/agents/skills"|"%{buildroot}%{_datadir}/agents/skills"|' \
    package/dist/cli-runtime/SetupSkill-*.js
./rea doctor --json > doctor.json || {
    jq '.message // [.checks[] | select(.ok == false)]' doctor.json
    exit 1
}
jq -e '.healthy and .environment_healthy and .identity.skill.state == "aligned"
    and any(.providerInspections[]; .id == "ghidra" and .available)' doctor.json
mkdir -p "$HOME/.codex"
touch "$HOME/.codex/config.toml"
./rea doctor --json > detected.json
jq -e '.healthy and any(.informational_checks[]; .name == "registration:codex")' detected.json
if ./rea doctor --client codex --json > client.json; then exit 1; fi
jq -e '.healthy == false and any(.scope_checks[]; .name == "registration:codex" and .ok == false)' client.json
printf '[mcp_servers.rea]\ncommand = 12345\n' > "$HOME/.codex/config.toml"
if ./rea doctor --json > invalid.json; then exit 1; fi
jq -e '.healthy == false and any(.identity.registrations[]; .state == "invalid")' invalid.json
rm "$HOME/.codex/config.toml"
skill="$HOME/.agents/skills/reverse-engineer-anything"
mkdir -p "$skill"
echo stale > "$skill/SKILL.md"
if ./rea doctor --json > stale.json; then exit 1; fi
jq -e '.healthy == false and .identity.skill.state == "stale"' stale.json
rm "$skill/SKILL.md"
node-26 --input-type=module -e '
    import { probeProcessCaptureCapability } from "./package/dist/process/capture/ProcessCaptureCapability.js";
    if (!(await probeProcessCaptureCapability()).available) process.exit(1)'
timeout 30 ./rea --mcp > reply.json <<'EOF'
{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"rpm","version":"1"}}}
EOF
jq -e '.result.serverInfo.version == "%{version}"' reply.json

%files
%license package/LICENSE package/THIRD_PARTY_NOTICES.md package/licenses
%doc package/README.md package/DISCLAIMER.md
%{_bindir}/rea
%{_bindir}/rea-agents
%{_mandir}/man1/rea.1*
%{_mandir}/man1/rea-agents.1*
%dir %{_datadir}/agents
%dir %{_datadir}/agents/skills
%{_datadir}/agents/skills/reverse-engineer-anything/
%{appdir}/

%changelog
%autochangelog
