Name:           jefferson
Version:        0.4.8
Release:        %autorelease
Summary:        JFFS2 filesystem extraction tool

License:        MIT
URL:            https://github.com/onekey-sec/jefferson
Source0:        %pypi_source jefferson

BuildArch:      noarch
BuildRequires:  python3-devel
BuildRequires:  help2man

%description
Jefferson extracts files and directories from JFFS2 flash filesystem images.

%prep
%autosetup -n jefferson-%{version}
chmod -x README.md
sed -i '1{/^#!/d;}' jefferson/cli.py
# The LZO decompression API is unchanged in 0.3.
sed -i 's/^lzallright = .*/lzallright = ">=0.2.1,<0.4"/' pyproject.toml

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files -l jefferson
install -d %{buildroot}%{_mandir}/man1
%{py3_test_envvars} help2man -N -n "Extract a JFFS2 filesystem" \
    --version-string="jefferson %{version}" -o %{buildroot}%{_mandir}/man1/jefferson.1 \
    %{buildroot}%{_bindir}/jefferson

%check
%{py3_test_envvars} %{python3} - <<'PY'
from jefferson.jffs2 import lzo
data = b"JFFS2" * 128
assert lzo.decompress(lzo().compress(data)) == data
PY

%files -f %{pyproject_files}
%doc README.md
%{_bindir}/jefferson
%{_mandir}/man1/jefferson.1*

%changelog
%autochangelog
