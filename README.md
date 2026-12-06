# doh-list

A list of DNS-over-HTTPS (DoH) providers programmatically gathered from the
[curl/curl wiki](https://github.com/curl/curl/wiki/DNS-over-HTTPS).

This list can be used to block DoH requests at the DNS-level, since the host
names still need to be resolved.

Add the following as a remote block list:

```sh
https://raw.githubusercontent.com/wranders/doh-list/master/doh-list.txt
```

Only host names are included. Providers listed by IP address are excluded
since they cannot be blocked at the DNS-level.

Update script requires Python 3.12 or later.

## Potential problem domains

Some providers serve DoH from the root/apex of their domain (e.g.
`cloudflare-dns.com`) rather than from a dedicated subdomain (e.g.
`dns.example.com`). Blocking one of these may also block regular web access
to that provider's other services.

These domains are listed in the comment header at the top of `doh-list.txt`.
Review them before enabling the list, and allowlist any that you rely on.

Root domains are identified using the [Public Suffix List](https://publicsuffix.org),
so multipart TLDs, such as `co.uk`, are correctly identified.

## Updates

The curl wiki and the Public Suffix List are checked every day, and a new
list is published if either has changed.

## License

This repository itself is provided under the MIT license.

Since the source data is in the
[curl/curl wiki](https://github.com/curl/curl/wiki/DNS-over-HTTPS), I will also
link to the MIT/X-inspired [curl license](https://curl.se/docs/copyright.html).

The [Public Suffix List](https://publicsuffix.org/) is used to identify root
domains and is provided under the
[Mozilla Public License 2.0](https://mozilla.org/MPL/2.0/).
