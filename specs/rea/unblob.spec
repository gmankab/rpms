Name:           unblob
Version:        26.6.4
Release:        %autorelease
Summary:        Extract files from archives, filesystems and firmware images

# Includes the statically linked Rust crates listed in LICENSE.dependencies.
License:        MIT AND Zlib AND Apache-2.0 AND (MIT OR Apache-2.0)
URL:            https://github.com/onekey-sec/unblob
Source0:        %{url}/archive/refs/tags/%{version}.tar.gz#/%{name}-%{version}.tar.gz
# Use the maintained Zstandard binding already packaged in Fedora.
Patch0:         unblob-zstandard.patch

BuildRequires:  7zip
BuildRequires:  cargo-rpm-macros
BuildRequires:  help2man
BuildRequires:  python3-devel
BuildRequires:  python3-pexpect python3-psutil python3-pytest
# External extractors are only needed for the corresponding formats.
Recommends:     7zip android-tools e2fsprogs erofs-utils
Recommends:     lz4 lziprecover lzop partclone sasquatch unar upx zstd

%description
Unblob identifies and extracts nested archives and filesystem images.
It can also produce a JSON report describing the contents of each file.

%prep
%autosetup -p1
sed -i '1{/^#!/d;}' python/unblob/cli.py
chmod -x python/unblob/cli.py
# Declare the native submodules in the empty Python type stub.
echo 'from . import math_tools as math_tools, sandbox as sandbox' > python/unblob/_rust/__init__.pyi
# The buildroot only provides the versioned Python interpreter.
sed -i 's|"python"|"%{python3}"|' tests/extractors/test_command.py
# SELinux may label the file independently of the attribute under test.
sed -i 's|assert os.listxattr(sandbox.root / "file") == \[\]|assert "user.test" not in os.listxattr(sandbox.root / "file")|' tests/test_file_utils.py
# Resolve crates offline from Fedora. Only benchmarks depend on Criterion.
sed -i '/^locked = true/d' pyproject.toml
sed -i -e '/^criterion =/d' \
       -e 's/^pyo3 = .*/pyo3 = { version = "0.29", features = ["abi3-py39", "extension-module"] }/' rust/Cargo.toml
%cargo_prep

%generate_buildrequires
%cargo_generate_buildrequires -a -t
%pyproject_buildrequires

%build
export MATURIN_PEP517_ARGS="--profile rpm"
%pyproject_wheel
%{cargo_license_summary}
%{cargo_license} > LICENSE.dependencies

%install
%pyproject_install
%pyproject_save_files -l unblob
install -d %{buildroot}%{_mandir}/man1
%{py3_test_envvars} help2man -N -n "%{summary}" --version-string="unblob %{version}" \
    -o %{buildroot}%{_mandir}/man1/unblob.1 %{buildroot}%{_bindir}/unblob

%check
%cargo_test -- --lib
# The source archive has Git LFS pointers in tests/integration and tests/files.
%pytest -o addopts= -q --ignore=tests/test_processing_suffixes.py -k 'not test_all_handlers'
%{py3_test_envvars} %{buildroot}%{_bindir}/unblob --version | grep -Fx '%{version}'
%{python3} -m zipfile -c sample.zip README.md
%{py3_test_envvars} %{buildroot}%{_bindir}/unblob --process-num 1 --depth 1 --extract-dir out sample.zip
cmp README.md out/sample.zip_extract/README.md

%files -f %{pyproject_files}
%license LICENSE.dependencies
%doc README.md
%{_bindir}/unblob
%{_mandir}/man1/unblob.1*

%changelog
%autochangelog
