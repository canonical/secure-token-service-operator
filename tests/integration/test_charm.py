#!/usr/bin/env python3
# Copyright 2026 Canonical Ltd.
# See LICENSE file for licensing details.

import logging
import os
from pathlib import Path
from typing import Callable, Optional

import jubilant
import pytest
import requests
from integration.conftest import (
    integrate_hydra_dependencies,
    integrate_sts_dependencies,
)
from integration.constants import (
    CA_APP,
    DB_APP,
    HYDRA_APP,
    ISTIO_APP,
    ISTIO_INGRESS_APP,
    LOGIN_UI_APP,
    STS_APP,
    STS_IMAGE,
    VALKEY_APP,
)
from integration.utils import (
    StatusPredicate,
    all_active,
    all_blocked,
    and_,
    any_error,
    get_ingress_external_host,
    is_active_and_idle,
    remove_integration,
    unit_number,
)

from src.constants import (
    CACHE_INTEGRATION_NAME,
    DATABASE_INTEGRATION_NAME,
    OAUTH_INTEGRATION_NAME,
    PEER_INTEGRATION_NAME,
    RECEIVE_CA_CERT_INTEGRATION_NAME,
    WORKLOAD_CONTAINER,
)

logger = logging.getLogger(__name__)


@pytest.mark.setup
def test_build_and_deploy_hydra_core_deps(juju: jubilant.Juju) -> None:
    """Deploy and integrate Hydra and core dependencies."""
    logger.info("Deploying Postgres DB and CA")
    # TODO: remove force=True once postgresql-k8s officially supports Juju 4.0
    juju.deploy(DB_APP, channel="14/stable", trust=True, force=True)
    juju.deploy(CA_APP, channel="1/stable", trust=True)

    logger.info("Deploying Istio, Hydra, and Login UI")
    juju.deploy(
        ISTIO_APP,
        channel="1.31/stable",
        base="ubuntu@26.04",
        trust=True,
    )
    # Wait for istio-k8s to install Gateway API CRDs before deploying istio-ingress-k8s
    juju.wait(
        ready=is_active_and_idle(ISTIO_APP),
        error=any_error(ISTIO_APP),
        timeout=10 * 60,
    )
    juju.deploy(
        ISTIO_INGRESS_APP,
        channel="1.31/stable",
        base="ubuntu@26.04",
        trust=True,
    )
    juju.integrate(ISTIO_INGRESS_APP, ISTIO_APP)
    juju.integrate(f"{ISTIO_INGRESS_APP}:certificates", f"{CA_APP}:certificates")

    juju.deploy(LOGIN_UI_APP, channel="istio/edge", trust=True)
    juju.deploy(HYDRA_APP, channel="istio/edge", config={"dev": True}, trust=True)

    logger.info("Integrating Hydra and Login UI")
    integrate_hydra_dependencies(juju)

    juju.wait(
        ready=all_active(
            DB_APP,
            CA_APP,
            HYDRA_APP,
            LOGIN_UI_APP,
            ISTIO_APP,
            ISTIO_INGRESS_APP,
        ),
        timeout=15 * 60,
    )


@pytest.mark.setup
def test_build_and_deploy(juju: jubilant.Juju, local_charm: Path, tmp_path: Path) -> None:
    """Deploy STS with Valkey and integrate their dependencies."""
    logger.info("Fetching Secure Token Service image")
    gh_username = os.getenv("GH_USERNAME")
    gh_pat = os.getenv("GH_PAT")

    # Handle the image resource based on environment (GitHub CI/local)
    if gh_username and gh_pat:
        # Create the file inside the pytest temporary directory
        image_resource_path = tmp_path / "image.yaml"

        content = f"registrypath: {STS_IMAGE}\nusername: {gh_username}\npassword: {gh_pat}\n"
        image_resource_path.write_text(content)
        resource = {"oci-image": str(image_resource_path)}
    else:
        resource = {"oci-image": STS_IMAGE}

    logger.info("Deploying Secure Token Service")
    juju.deploy(
        str(local_charm),
        resources=resource,
        app=STS_APP,
        trust=True,
    )

    logger.info("Deploying Valkey")
    juju.deploy(
        VALKEY_APP,
        channel="9/edge",
        trust=True,
    )

    integrate_sts_dependencies(juju)

    juju.wait(
        ready=all_active(
            STS_APP,
            CA_APP,
            ISTIO_APP,
            ISTIO_INGRESS_APP,
            VALKEY_APP,
        ),
        timeout=10 * 60,
    )


def test_ingress_routing_and_redirect(juju) -> None:
    """Verifies HTTP routing via Istio Ingress and Hydra redirects from STS."""
    try:
        ingress_ip = get_ingress_external_host(juju, app_name=STS_APP)
    except Exception as e:
        pytest.fail(str(e))

    login_url = f"https://{ingress_ip}/auth/login"
    logger.info(f"Testing login endpoint access at {login_url}")

    # allow_redirects=False ensures we capture the 302/303 response from STS (redirection to Hydra)
    try:
        response = requests.get(login_url, allow_redirects=False, verify=False)
    except requests.RequestException as e:
        pytest.fail(f"Failed to connect to Istio Ingress at {login_url}: {e}")

    # Verify the redirection to Hydra
    assert response.status_code in (302, 303), (
        f"Expected redirect, got {response.status_code}. Response body: {response.text}"
    )


def test_openid_provider_config_env_vars(
    juju: jubilant.Juju,
    app_integration_data: Callable,
) -> None:
    """Configuring the openid provider and oidc_scopes propagates to workload and oauth relation."""
    juju.config(
        STS_APP,
        {
            "default_auth_provider": "openid",
            "ubuntu_one_realm": "https://sts.example.com",
            "oidc_scopes": "openid email",
        },
    )
    try:
        juju.wait(
            ready=and_(is_active_and_idle(STS_APP), is_active_and_idle(HYDRA_APP)),
            error=any_error(STS_APP, HYDRA_APP),
            timeout=10 * 60,
        )

        plan = juju.ssh(
            f"{STS_APP}/0",
            f"PEBBLE_SOCKET=/charm/containers/{WORKLOAD_CONTAINER}/pebble.socket",
            "/charm/bin/pebble",
            "plan",
        )

        assert "DEFAULT_AUTH_PROVIDER: openid" in plan
        assert "UBUNTU_ONE_REALM: https://sts.example.com" in plan
        assert "OIDC_SCOPES: openid,email" in plan

        sts_oauth_client_data = app_integration_data(HYDRA_APP, OAUTH_INTEGRATION_NAME)
        assert sts_oauth_client_data is not None
        assert sts_oauth_client_data.get("scope") == "openid email"
    finally:
        juju.config(STS_APP, reset=["default_auth_provider", "ubuntu_one_realm", "oidc_scopes"])
        juju.wait(
            ready=and_(is_active_and_idle(STS_APP), is_active_and_idle(HYDRA_APP)),
            error=any_error(STS_APP, HYDRA_APP),
            timeout=10 * 60,
        )


def test_sts_scale_up(
    juju: jubilant.Juju,
    leader_peer_integration_data: Optional[dict],
    app_integration_data: Callable,
) -> None:
    target_unit_number = 2
    juju.cli("scale-application", STS_APP, str(target_unit_number))

    juju.wait(
        ready=and_(
            all_active(STS_APP),
            unit_number(STS_APP, target_unit_number),
        ),
        error=any_error(STS_APP),
        timeout=5 * 60,
    )

    follower_peer_data = app_integration_data(STS_APP, PEER_INTEGRATION_NAME, 1)
    assert follower_peer_data
    assert leader_peer_integration_data == follower_peer_data


@pytest.mark.parametrize(
    "remote_app_name,integration_name,endpoint,is_status",
    [
        (DB_APP, DATABASE_INTEGRATION_NAME, "", all_blocked),
        (HYDRA_APP, OAUTH_INTEGRATION_NAME, "", all_blocked),
        (CA_APP, RECEIVE_CA_CERT_INTEGRATION_NAME, "send-ca-cert", all_blocked),
        (VALKEY_APP, CACHE_INTEGRATION_NAME, "", all_blocked),
    ],
)
def test_remove_integration(
    juju: jubilant.Juju,
    remote_app_name: str,
    integration_name: str,
    endpoint: str,
    is_status: Callable[[str], StatusPredicate],
) -> None:
    """Test removing and re-adding mandatory integrations."""
    with remove_integration(juju, remote_app_name, integration_name, endpoint):
        juju.wait(
            ready=is_status(STS_APP),
            error=any_error(STS_APP),
            timeout=10 * 60,
        )

    juju.wait(
        ready=and_(is_active_and_idle(STS_APP), is_active_and_idle(remote_app_name)),
        error=any_error(STS_APP, remote_app_name),
        timeout=10 * 60,
    )


def test_sts_scale_down(juju: jubilant.Juju) -> None:
    target_unit_num = 1
    juju.cli("scale-application", STS_APP, str(target_unit_num))

    juju.wait(
        ready=and_(
            all_active(STS_APP),
            unit_number(STS_APP, target_unit_num),
        ),
        error=any_error(STS_APP),
        timeout=5 * 60,
    )


@pytest.mark.teardown
def test_remove_application(juju: jubilant.Juju) -> None:
    """Test removing the application."""
    juju.remove_application(STS_APP, destroy_storage=True)
    juju.wait(lambda s: STS_APP not in s.apps, timeout=10 * 60)
