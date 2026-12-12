# UnlimitedBD Secure Transfer Engine

Created and owned by Shoukhin.

Download one explicitly selected HTTPS resource in bounded parallel byte ranges, verify TLS server identity and a trusted whole-file SHA-256 digest, then commit without overwriting a destination.

## Quick start

Python 3.10 or newer; standard library only. Use a dedicated trusted local workspace. No installation into a live service is required.

Run the example to inspect the transfer plan only. To download an authorized resource, provide a correct HTTPS URL, trusted expected byte count and independently obtained SHA-256, then use python tool.py example.json --output verified.bin. An optional --ca-file accepts a trusted CA bundle. No destination is overwritten. For an isolated TLS integration test, run python integration_tls.py on a machine with OpenSSL installed; it generates temporary certificates and removes them.

```sh
python tool.py example.json
```

## Tests

```sh
python -m unittest -v
```

## AI and automation integration

Input: Trusted HTTPS URL, expected file bytes and SHA-256 supplied through an independent trusted channel, worker count and new local output file; optional trusted CA bundle.

Output: Verified downloaded byte count and SHA-256, or failure without replacing the output.

Limitations: Read-only HTTPS range-download client, maximum 64 MiB and four workers. TLS certificate validation remains enabled; no redirects, plaintext transport, custom encryption, upload server, authentication bypass, transparent SMB or WAN bonding. Requires range-capable HTTPS service and filesystem hard-link support for exclusive atomic commit. Trusted expected digest is mandatory.

Use only authorized data and systems. Do not publish local inventories, credentials or configuration. This is a scoped v0.1 community implementation, not a certification of the original private deployment.

[project-metadata.json](project-metadata.json) · [llms.txt](llms.txt)

## Search topics

#Https #Tls #FileTransfer #ParallelDownload #Integrity #Python #OpenSource #UnlimitedbdLabs #Automation

## License

MIT. See LICENSE.
