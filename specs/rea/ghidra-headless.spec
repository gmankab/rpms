%global root %{_libexecdir}/ghidra
%global release_dir ghidra_%{version}_PUBLIC
%global cpp Ghidra/Features/Decompiler/src/decompile/cpp
%ifarch aarch64
%global platform linux_arm_64
%else
%global platform linux_x86_64
%endif

Name:           ghidra-headless
Version:        12.2
Release:        %autorelease -b 3
Summary:        Ghidra analysis engine and headless launcher
License:        Apache-2.0 AND BSD-3-Clause AND CC-BY-2.5 AND (GPL-2.0-only WITH Classpath-exception-2.0) AND JDOM AND LGPL-2.1-or-later AND LGPL-3.0-or-later AND MIT
URL:            https://github.com/NationalSecurityAgency/ghidra
# The release contains module sources, generated resources and the matching
# third-party Java classpath. LaunchSupport sources are in the Git tag.
Source0:        %{url}/releases/download/Ghidra_%{version}_build/%{release_dir}_20261016.zip
Source1:        %{url}/archive/refs/tags/Ghidra_%{version}_build.tar.gz
Source2:        build-ghidra.py

ExclusiveArch:  x86_64 aarch64
BuildRequires:  bison flex gcc-c++ make zlib-devel
BuildRequires:  java-25-openjdk-devel junit hamcrest
BuildRequires:  javapackages-local-openjdk25
BuildRequires:  jna jna-contrib
BuildRequires:  python3-devel unzip zip
Requires:       java-25-openjdk-devel
Requires:       jna jna-contrib

# Only third-party jars include a version in their filename.
Provides:       bundled(AXMLPrinter2)
%global _local_file_attrs ghidra
%global __ghidra_path ^%{root}/Ghidra/.*/lib/[^/]+-[0-9][^/]*[.]jar$
%define __ghidra_provides() %(basename '%{1}' | sed -nE 's/^(.+)-([0-9][[:alnum:].-]*)[.]jar$/bundled(\\1) = \\2/p')

%description
Ghidra's headless analysis engine, processor definitions and native
decompiler for Linux. This build omits the debugger, server, BSim and
Python integration.

%prep
%setup -q -T -c
echo "2c2cd776db3c1f6a097ba418922378ac3649cadd5e844a6f5f088ae628a7be67  %{SOURCE0}" | sha256sum -c -
tar -xf %{SOURCE1} --strip-components=1 ghidra-Ghidra_%{version}_build/{NOTICE,DISCLAIMER.md,GhidraBuild/LaunchSupport}
unzip -q %{SOURCE0} '%{release_dir}/Ghidra/*' '%{release_dir}/licenses/*' \
    '%{release_dir}/support/*' '%{release_dir}/ghidraRun' '%{release_dir}/LICENSE' '%{release_dir}/bom.json'
cd %{release_dir}
rm -rf Ghidra/Features/{GhidraServer,PyGhidra,*BSim*,*/os}
# SARIF depends on the ISF model and its protocol library.
mv Ghidra/Debug/{ProposedUtils/lib/protobuf-java-*.jar,Debugger-isf/lib/}
find Ghidra/Debug -mindepth 1 -maxdepth 1 ! -name Debugger-isf -exec rm -r {} +
rm -r Ghidra/Debug/Debugger-isf/support
find Ghidra -type f -perm /111 -exec chmod a-x {} +
rm -f Ghidra/Framework/Pty/lib/jna-*.jar support/LaunchSupport.jar
ln -s %{_javadir}/jna.jar %{_javadir}/jna/jna-platform.jar Ghidra/Framework/Pty/lib/
zip -qd Ghidra/Framework/Gui/lib/flatlaf-*.jar 'com/formdev/flatlaf/natives/*'
find Ghidra/Processors -name '*.sla' -delete
sed -i '1s|^#!/usr/bin/env bash|#!/usr/bin/bash|' ghidraRun support/{analyzeHeadless,launch.sh}

%build
%limit_build -m 1200
cd %{release_dir}
pushd %{cpp}
mkdir -p ghi_opt sla_opt
# The Makefile assumes -m32 for every Linux target other than x86_64.
%make_build ARCH_TYPE= DEPNAMES= OPT_CXXFLAGS="%{build_cxxflags}" \
    MAKE_STATIC="%{build_ldflags}" ghidra_opt sleigh_opt
popd
%{cpp}/sleigh_opt -a Ghidra/Processors
install -Dpm0755 %{cpp}/ghidra_opt Ghidra/Features/Decompiler/os/%{platform}/decompile
install -Dpm0755 %{cpp}/sleigh_opt Ghidra/Features/Decompiler/os/%{platform}/sleigh
javac --release 17 -d launcher $(find ../GhidraBuild/LaunchSupport/src/main/java -name '*.java')
jar --create --file support/LaunchSupport.jar -C launcher .
%{python3} %{SOURCE2}

%install
cd %{release_dir}
install -d %{buildroot}%{root}/support %{buildroot}%{_bindir}
cp -pr Ghidra %{buildroot}%{root}/
rm -rf %{buildroot}%{root}/Ghidra/Features/Decompiler/src
ln -srf %{buildroot}%{_javadir}/{jna.jar,jna/jna-platform.jar} %{buildroot}%{root}/Ghidra/Framework/Pty/lib/
install -pm0644 support/{LaunchSupport.jar,launch.properties} %{buildroot}%{root}/support/
install -pm0755 support/{analyzeHeadless,launch.sh} %{buildroot}%{root}/support/
install -pm0755 ghidraRun %{buildroot}%{root}/
ln -sr %{buildroot}%{root}/ghidraRun %{buildroot}%{_bindir}/ghidraRun
ln -sr %{buildroot}%{root}/support/analyzeHeadless %{buildroot}%{_bindir}/analyzeHeadless

%check
export HOME=$(mktemp -d)
%{buildroot}%{_bindir}/analyzeHeadless > usage 2>&1 || test $? = 1
grep -F 'Headless Analyzer Usage' usage
test -x %{buildroot}%{root}/Ghidra/Features/Decompiler/os/%{platform}/decompile

%files
%license NOTICE DISCLAIMER.md %{release_dir}/LICENSE %{release_dir}/licenses
%doc %{release_dir}/support/analyzeHeadlessREADME.md %{release_dir}/bom.json
%{_bindir}/ghidraRun
%{_bindir}/analyzeHeadless
%{root}/

%changelog
%autochangelog
