# Changelog

## 0.1.0 (2026-12-17)


### Features

* add config option for oidc scopes ([25bc114](https://github.com/canonical/secure-token-service-operator/commit/25bc114f58d45d8fb228d18e351160441a6adb36))
* add oidc_scopes juju config ([6f87170](https://github.com/canonical/secure-token-service-operator/commit/6f871702c0297031de9457ed5fcc244bbda076f2))
* add sts-info lib ([ca0de15](https://github.com/canonical/secure-token-service-operator/commit/ca0de15dc57aa681cfb9222b8cfce0ed9eeb4823))
* add Ubuntu One OpenID provider config options ([708b220](https://github.com/canonical/secure-token-service-operator/commit/708b220e8943646c97823fbabed499d1e764a33c))
* implement charmed secure token service ([d16d63a](https://github.com/canonical/secure-token-service-operator/commit/d16d63a258babe2b8b6cde534a088a5d10a8ddce))
* implement core charm config and integrations ([27c304d](https://github.com/canonical/secure-token-service-operator/commit/27c304dbadcb195b5ac805a9e16422fc4497dcc4))
* implement valkey integration ([03fd1e7](https://github.com/canonical/secure-token-service-operator/commit/03fd1e7f0c0ba60bcdc69f8fd3abf741dc0ad228))
* map auth provider config to workload environment ([eb9f4c5](https://github.com/canonical/secure-token-service-operator/commit/eb9f4c51347a5fd5c1eb4159623334254aec29f1))
* replace valkey config with valkey_client integration ([805de1d](https://github.com/canonical/secure-token-service-operator/commit/805de1d4c0b6568a492214dde2cda73605629eba))
* validate auth provider and derive OpenID realm from ingress ([30673fb](https://github.com/canonical/secure-token-service-operator/commit/30673fb007c5072c30c4a054c23d54069ba03929))


### Bug Fixes

* address integration tests failures and flakiness ([a5da17d](https://github.com/canonical/secure-token-service-operator/commit/a5da17db726017c683813d38c6db2ea2c041c569))
* catch secret errors to address relation removal issues ([17d5d46](https://github.com/canonical/secure-token-service-operator/commit/17d5d46a6c4dc4c96478cfb01ffecda063d2d97e))
* **deps:** update dependency ops to v3.10.1 ([9cf4325](https://github.com/canonical/secure-token-service-operator/commit/9cf43257ab1b7786992d9078f9be1ecba3ccb1e6))
* **deps:** update dependency ops to v3.10.1 ([#20](https://github.com/canonical/secure-token-service-operator/issues/20)) ([cd8a417](https://github.com/canonical/secure-token-service-operator/commit/cd8a417db9a6983ae10467ffd3cc72917674bf85))
* **deps:** update dependency pydantic to ~=2.14.4 ([0616edb](https://github.com/canonical/secure-token-service-operator/commit/0616edba04edcf84c409e9ce6a2ed08b1d5a2219))
* **deps:** update dependency pydantic to ~=2.14.4 ([#21](https://github.com/canonical/secure-token-service-operator/issues/21)) ([63a3bea](https://github.com/canonical/secure-token-service-operator/commit/63a3bea12e77d6f81709037ebb9c32b80331061f))
* publish the in-cluster key set URL and TLS state in sts-info ([5db994b](https://github.com/canonical/secure-token-service-operator/commit/5db994be31dd21d3039aaf4e56666eeaf41e008c))
* publish the in-cluster key set URL and TLS state in sts-info ([#55](https://github.com/canonical/secure-token-service-operator/issues/55)) ([f110c32](https://github.com/canonical/secure-token-service-operator/commit/f110c328a96ce94205ca6f2069ded1b95c1d5c8c))
* reconcile on update-status ([62f7ac5](https://github.com/canonical/secure-token-service-operator/commit/62f7ac5d1f0e6d90de4af3c28e56c2b63de10ddb))
* run secure-token-service v1.2.0 ([#52](https://github.com/canonical/secure-token-service-operator/issues/52)) ([9f67787](https://github.com/canonical/secure-token-service-operator/commit/9f67787e29b5df16f50d442778d72cb647e44fe5))
* set listener port based on tls state ([92ffd67](https://github.com/canonical/secure-token-service-operator/commit/92ffd670208f7934f5bd0877263f4107cd153b9d))
* **test:** container exec ([9d97d9b](https://github.com/canonical/secure-token-service-operator/commit/9d97d9b27a246b8e2c5280eabec6fed220365744))
* **tests:** set verify=False ([e65f187](https://github.com/canonical/secure-token-service-operator/commit/e65f18728a6cce3ea26daffbd7e935be8469ac03))
* update oci-image to ghcr.io/canonical/secure-token-service:v1.2.0 ([9b95c1a](https://github.com/canonical/secure-token-service-operator/commit/9b95c1a7a6a1dd1a681831c831907a8d5c7f4512))

## Changelog
