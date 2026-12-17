## 1. Library

- [x] 1.1 Add the `jwks_url` argument to `StsInfoProvider.update_relations_app_data()` and remove the derivation from `http_address`
- [x] 1.2 Increase `LIBPATCH` to 2 and update the example in the module docstring

## 2. Charm

- [x] 2.1 Send the key set URL of the Kubernetes service and `tls_enabled=False` in `_send_sts_info_rel_data()`

## 3. Tests

- [x] 3.1 Give `jwks_url` in the library tests and remove the test of the derivation
- [x] 3.2 With an HTTPS ingress, check that `http_address` is the ingress URL and that `jwks_url` and `tls_enabled` describe the Kubernetes service
