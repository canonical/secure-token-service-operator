## Why

The charms that use `sts-info` get the key set of the STS from `jwks_url`. They get the gRPC endpoint of the STS from `grpc_address` and `tls_enabled`. These are internal endpoints: the consumers reach them through the Kubernetes service, not through the gateway.

When an ingress relation is active, the charm sets `jwks_url` to `<ingress URL>/.well-known/jwks.json`, but the charm routes only `/auth` on the gateway. The charm also sets `tls_enabled` from the gateway, but `grpc_address` is the Kubernetes service, which serves plain text. Thus, behind an HTTPS gateway, a consumer gets a key set URL that the gateway does not route, and it uses TLS on a plain-text port.

## What Changes

- **Update** the `sts_info` library (`LIBPATCH` 2): `update_relations_app_data()` takes a `jwks_url` argument. The library does not derive `jwks_url` from `http_address`.
- **Update** the charm: `jwks_url` is `http://<app>.<model>.svc.cluster.local:8080/.well-known/jwks.json` and `tls_enabled` is `False`, with or without an ingress. `http_address` does not change: it is the ingress URL when there is one.

## Capabilities

### New Capabilities

*(none)*

### Modified Capabilities

- `sts-info-lib`: the provider gives `jwks_url`.
- `charm-ingress-handling`: `jwks_url` and `tls_enabled` describe the Kubernetes service.

## Impact

- **`lib/charms/secure_token_service/v0/sts_info.py`**: a provider must give `jwks_url` to `update_relations_app_data()`. The STS charm is the only provider. The requirer side and the databag fields do not change.
- **`src/charm.py`** and the unit tests.
- The charm writes the new values in the first hook after a refresh. The consumers need no change.
