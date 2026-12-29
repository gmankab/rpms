Name:           ubi-reader
Version:        0.8.16
Release:        %autorelease
Summary:        Utilities to read UBI and UBIFS images

License:        GPL-3.0-or-later
URL:            https://github.com/onekey-sec/ubi_reader
Source0:        %pypi_source ubi_reader

BuildArch:      noarch
BuildRequires:  python3-devel
BuildRequires:  help2man

%description
UBI Reader lists and extracts files, displays metadata and reads volumes
in UBI and UBIFS flash filesystem images.

%prep
%autosetup -n ubi_reader-%{version}
chmod -x README.md ubireader/__init__.py
find ubireader -type f -name '*.py' -exec sed -i '1{/^#!/d;}' {} +
# Use the same license link as the other modules in place of the old FSF address.
sed -i '/if not, write to the Free Software/,+1c# along with this program. If not, see <https://www.gnu.org/licenses/>.' ubireader/ubi/defines.py
# Allow the compatible compression and cryptography APIs shipped by Fedora.
sed -i -e 's/^lzallright = .*/lzallright = ">=0.2.6,<0.4"/' \
       -e 's/^zstandard = .*/zstandard = ">=0.25,<0.27"/' \
       -e 's/^cryptography = .*/cryptography = ">=50,<52"/' pyproject.toml

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files -l ubireader
install -d %{buildroot}%{_mandir}/man1
for tool in %{buildroot}%{_bindir}/ubireader_*; do
    name=$(basename "$tool")
    %{py3_test_envvars} help2man -N --version-string="$name %{version}" \
        -o "%{buildroot}%{_mandir}/man1/$name.1" "$tool"
done

%check
%{py3_test_envvars} %{python3} - <<'PY'
from lzallright import LZOCompressor
import zstandard
from ubireader.ubifs.defines import UBIFS_COMPR_LZO, UBIFS_COMPR_ZSTD
from ubireader.ubifs.misc import decompress
data = b"UBIFS" * 128
assert decompress(UBIFS_COMPR_LZO, len(data), LZOCompressor().compress(data)) == data
assert decompress(UBIFS_COMPR_ZSTD, len(data), zstandard.compress(data)) == data
PY

%files -f %{pyproject_files}
%doc README.md
%{_bindir}/ubireader_*
%{_mandir}/man1/ubireader_*.1*

%changelog
%autochangelog
