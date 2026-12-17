## Purpose

This spec defines how the STS charm determines its publicly accessible HTTP address and how it keeps the `sts-info` relation databags current. The charm prefers the external URL from an active Istio ingress relation and falls back to the Kubernetes service address. Whenever the ingress configuration changes the charm refreshes all active `sts-info` relations by calling `update_relations_app_data()`.

## Requirements

### Requirement: Charm wires StsInfoProvider and handles sts_info_ready
The STS charm SHALL instantiate `StsInfoProvider` and observe `sts_info_ready` to call `update_relations_app_data()`.

#### Scenario: update_relations_app_data called on sts_info_ready
- **WHEN** a new `sts-info` relation is created and `sts_info_ready` fires
- **THEN** the charm SHALL call `update_relations_app_data()` with the current HTTP address, gRPC address, key set URL, and TLS state

### Requirement: Charm uses k8s svc address when no ingress is present
The charm SHALL derive the default HTTP address as `http://<app-name>.<model-name>.svc.cluster.local:<STS_HTTP_PORT>` when no Istio ingress relation provides an external URL.

#### Scenario: Default address used without ingress
- **WHEN** no `ingress` relation is active
- **THEN** `http_address` SHALL be the k8s service URL and `tls_enabled` SHALL be `False`

### Requirement: Charm uses ingress external URL when ingress is present
The charm SHALL use `IstioIngressIntegration.external_url` as the `http_address` when an ingress relation is active and the external host is set.

#### Scenario: Ingress URL used when available
- **WHEN** an `ingress` relation is active and `external_url` is set
- **THEN** `http_address` SHALL be the ingress URL

### Requirement: Charm refreshes relation databag on ingress_ready
The charm's `_on_ingress_ready` handler SHALL call `update_relations_app_data()` so that any existing `sts-info` relations are updated when the external URL changes.

#### Scenario: Databag refreshed when ingress URL changes
- **WHEN** the `ingress_ready` event fires with a new external URL
- **THEN** all active `sts-info` relation databags SHALL be updated with the new `http_address`

### Requirement: jwks_url and tls_enabled describe the k8s svc
The charm SHALL set `jwks_url` to `http://<app-name>.<model-name>.svc.cluster.local:<STS_HTTP_PORT>/.well-known/jwks.json` and `tls_enabled` to `False`, with or without an ingress. The consumers use these values and `grpc_address` to reach the STS in the cluster, not through the gateway.

#### Scenario: Key set URL and TLS state with an HTTPS ingress
- **WHEN** an `ingress` relation is active with TLS and `external_url` is `https://sts.example.com`
- **THEN** `http_address` SHALL be `https://sts.example.com`
- **AND** `jwks_url` SHALL be the key set URL of the k8s svc
- **AND** `tls_enabled` SHALL be `"false"`

### Requirement: Every unit reconciles on ingress relation changes
The charm SHALL observe the `ingress` relation's `relation_changed` and `relation_broken` events directly rather than relying solely on the requirer's `ready` event, which `IstioIngressRouteRequirer` emits on the leader unit only. Every unit, leader or follower, SHALL re-run its holistic reconciliation when the ingress relation changes or is removed. Route submission and OAuth client config updates SHALL remain leader-only.

#### Scenario: Follower unit reconciles when the external host is published late
- **WHEN** `default_auth_provider=openid`, `ubuntu_one_realm` is unset, and a follower unit is waiting for the ingress to publish its external URL
- **THEN** the follower unit re-evaluates on `relation_changed` and transitions to `ActiveStatus` with `UBUNTU_ONE_REALM` derived from the external URL

#### Scenario: Follower unit reconciles when the ingress relation is removed
- **WHEN** `default_auth_provider=openid`, `ubuntu_one_realm` is unset, and the `ingress` relation is removed
- **THEN** the follower unit enters `BlockedStatus` explaining that `ubuntu_one_realm` or an ingress integration is required

### Requirement: grpc_address is always the k8s svc address at port 9090
The gRPC address SHALL always be `<app-name>.<model-name>.svc.cluster.local:9090` regardless of ingress configuration.

#### Scenario: grpc_address is k8s svc
- **WHEN** `update_relations_app_data()` is called with or without ingress
- **THEN** `grpc_address` SHALL be `<app-name>.<model-name>.svc.cluster.local:9090`
