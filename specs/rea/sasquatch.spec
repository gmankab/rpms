%global base 4.5.1
%global revision 6
%global tag sasquatch-v%{base}-%{revision}

Name:           sasquatch
Version:        %{base}.%{revision}
Release:        %autorelease
Summary:        Extract vendor-specific SquashFS images

# The small LzmaLib.c API wrapper is public domain.
License:        GPL-2.0-or-later AND LGPL-2.1-or-later AND LicenseRef-Fedora-Public-Domain
URL:            https://github.com/onekey-sec/sasquatch
Source0:        %{url}/archive/refs/tags/%{tag}.tar.gz#/%{name}-%{version}.tar.gz
# Use the canonical license texts with current FSF contact information.
Source1:        https://www.gnu.org/licenses/old-licenses/lgpl-2.1.txt
Source2:        https://www.gnu.org/licenses/old-licenses/gpl-2.0.txt

BuildRequires:  gcc-c++ make help2man squashfs-tools
BuildRequires:  lzma-sdk-devel pkgconfig(libattr) pkgconfig(liblz4)
BuildRequires:  pkgconfig(liblzma) pkgconfig(libzstd) pkgconfig(lzo2) pkgconfig(zlib)
# The vendor-specific adaptive decoder is a modified fork without a version.
Provides:       bundled(lzma-sdk)

%description
Sasquatch reads SquashFS variants with nonstandard compression or byte order.
It provides both extractors that Unblob uses for these filesystems.

%prep
%autosetup -n %{name}-%{tag}
cp -p %{SOURCE1} %{SOURCE2} .
cd squashfs-tools
# Fedora exports LzmaEncode and LzmaDecode, but not their convenience wrappers.
sed -e '/^static /d; s/^MY_STDAPI /Z7_STDAPI /' LZMA/lzma465/C/LzmaLib.c > LzmaLib.c
rm -r LZMA/lzma465
rm LZMA/lzmalt/vxTypesOld.h
sed -i -e 's|^LZMA_DIR = .*|LZMA_DIR = %{_includedir}/lzma-sdk|' \
       -e '/^LZMA_OBJS = /,+1cLZMA_OBJS = LzmaLib.o' \
       -e '/^LIBS += -L.*LZMA_ADAPT_DIR/s/$/ -llzmasdk/' Makefile
# Keep Fedora's compiler flags in the two nonstandard decoders.
sed -i 's/^CFLAGS :=/CFLAGS +=/' LZMA/lzmalt/Makefile
sed -i 's/^CFLAGS = -O3/CFLAGS = $(CXXFLAGS)/' LZMA/lzmadaptive/C/7zip/Compress/LZMA_Lib/makefile

%build
%make_build -C squashfs-tools
# The two variants only differ in how unsquashfs.c reads big-endian images.
rm squashfs-tools/unsquashfs.o
mv squashfs-tools/sasquatch .
%make_build -C squashfs-tools EXTRA_CFLAGS=-DFIX_BE
mv squashfs-tools/sasquatch sasquatch-v4be
help2man -N --no-discard-stderr --help-option=-help --version-string="sasquatch %{version}" \
    -n "%{summary}" -o sasquatch.1 ./sasquatch

%install
install -Dpm0755 sasquatch sasquatch-v4be -t %{buildroot}%{_bindir}
install -Dpm0644 sasquatch.1 -t %{buildroot}%{_mandir}/man1
ln -s sasquatch.1 %{buildroot}%{_mandir}/man1/sasquatch-v4be.1

%check
mkdir input
cp README-%{base} input/
for codec in gzip lzma lzo lz4 xz zstd; do
    mksquashfs input "$codec.sqfs" -comp "$codec" -no-xattrs -processors 1 -no-progress
    ./sasquatch -processors 1 -d "out-$codec" "$codec.sqfs"
    cmp input/README-%{base} "out-$codec/README-%{base}"
done
./sasquatch-v4be -le -processors 1 -d output gzip.sqfs
cmp input/README-%{base} output/README-%{base}

%files
%license gpl-2.0.txt lgpl-2.1.txt
%doc README-%{base}
%{_bindir}/sasquatch
%{_bindir}/sasquatch-v4be
%{_mandir}/man1/sasquatch*.1*

%changelog
%autochangelog
