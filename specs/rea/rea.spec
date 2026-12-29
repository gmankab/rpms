%global node_min 26.12.1
%global runtime %{nodejs_sitelib}/rea
%global appdir %{runtime}/cli

Name:           rea
Version:        7.2.0
Release:        %autorelease
Summary:        Command-line interface and MCP server for reverse engineering
License:        MIT
URL:            https://github.com/morluto/rea
Source0:        https://registry.npmjs.org/rea-agents/-/rea-agents-%{version}.tgz
# Keep the TypeScript sources corresponding to the published JavaScript.
Source1:        %{url}/archive/refs/tags/rea-agents-%{version}.tar.gz

BuildArch:      noarch
ExclusiveArch:  %{nodejs_arches} noarch
BuildRequires:  help2man
BuildRequires:  jq
BuildRequires:  nodejs26-devel >= 1:%{node_min}
BuildRequires:  rea-nodejs-deps = %{version}
Requires:       nodejs26 >= 1:%{node_min}
Requires:       rea-nodejs-deps = %{version}
# Generated runtime helpers listed in licenses/npm-runtime-notices.txt.
Provides:       bundled(nodejs-rolldown) = 1.4.0

%description
REA provides a command-line interface and a Model Context Protocol server
for inspecting software artifacts. It can use separately installed analysis
engines such as Ghidra, Binwalk and Unblob.

%prep
%setup -q -T -c
tar -xf %{SOURCE0} package/{package.json,dist,scripts,bridge,skills,licenses} \
    package/{LICENSE,README.md,DISCLAIMER.md,THIRD_PARTY_NOTICES.md}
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
ln -sr %{buildroot}%{appdir}/scripts/rea.mjs %{buildroot}%{_bindir}/rea
ln -s rea %{buildroot}%{_bindir}/rea-agents
install -Dpm0644 rea.1 %{buildroot}%{_mandir}/man1/rea.1
ln -s rea.1 %{buildroot}%{_mandir}/man1/rea-agents.1

%check
export HOME=$PWD/test-home
mkdir "$HOME"
test "$(./rea --version)" = '%{version}'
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
%{appdir}/

%changelog
%autochangelog
