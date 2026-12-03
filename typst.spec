%global debug_package %{nil}

Name:		typst
Version:	0.14.2
Release:	2
Source0:	https://github.com/typst/typst/archive/v%{version}/%{name}-%{version}.tar.gz
Source1:    %{name}-%{version}-vendor.tar.gz
Summary:	A new markup-based typesetting system that is powerful and easy to learn
URL:		https://github.com/typst/typst
License:	Apache-2.0
Group:		Terminal/Utility

BuildRequires:	cargo
BuildRequires:	pkgconfig(openssl)

%description
%summary.

%prep
%autosetup -p1
tar -zxf %{SOURCE1}
# openssl-sys 0.9.107 rejects OpenSSL 4. The 3.x bindings match this ABI.
sed -i -e 's/openssl_version >= 0x4_00_00_00_0/openssl_version >= 0x5_00_00_00_0/' \
	vendor/openssl-sys/build/main.rs
# cargo --frozen rejects the edited file until its vendor checksum matches.
sum=$(sha256sum vendor/openssl-sys/build/main.rs | awk '{print $1}')
sed -i -e "s|\(\"build/main.rs\":\) *\"[0-9a-f]\{64\}|\1\"${sum}|" \
	vendor/openssl-sys/.cargo-checksum.json
mkdir -p .cargo
cat >> .cargo/config.toml << EOF
[source.crates-io]
replace-with = "vendored-sources"

[source."git+https://github.com/typst/typst-dev-assets?tag=v%{version}"]
git = "https://github.com/typst/typst-dev-assets"
tag = "v%{version}"
replace-with = "vendored-sources"

[source.vendored-sources]
directory = "vendor"

EOF

%build
cargo build --frozen --release

%install
cargo install --locked typst-cli --root %{buildroot}/usr --path ./crates/typst-cli
rm %{buildroot}/usr/.crate*

%files
%license LICENSE
%{_bindir}/%{name}
