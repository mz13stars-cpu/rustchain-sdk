"""RustChain Client — synchronous HTTP client for RustChain API."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

import httpx

from .exceptions import (
    RustChainAuthError,
    RustChainError,
    RustChainNotFoundError,
    RustChainRateLimitError,
    RustChainServerError,
)

DEFAULT_BASE_URL = "https://rustchain.org"
DEFAULT_TIMEOUT = 30.0


def _raise_for_status(response: httpx.Response) -> None:
    """Raise appropriate exception based on HTTP status code."""
    if response.status_code < 400:
        return
    message = f"HTTP {response.status_code}"
    try:
        body = response.json()
        if isinstance(body, dict) and "error" in body:
            message = body["error"]
    except Exception:
        message = response.text[:200] or message

    if response.status_code == 401 or response.status_code == 403:
        raise RustChainAuthError(message, status_code=response.status_code)
    elif response.status_code == 404:
        raise RustChainNotFoundError(message, status_code=response.status_code)
    elif response.status_code == 429:
        raise RustChainRateLimitError(message, status_code=response.status_code)
    elif response.status_code >= 500:
        raise RustChainServerError(message, status_code=response.status_code)
    else:
        raise RustChainError(message, status_code=response.status_code)


class RustChainClient:
    """Synchronous client for the RustChain blockchain API.

    Usage:
        >>> from rustchain import RustChainClient
        >>> client = RustChainClient()
        >>> health = client.health()
        >>> print(health["ok"])
        True
    """

    def __init__(
        self,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = DEFAULT_TIMEOUT,
        api_key: Optional[str] = None,
    ):
        self.base_url = base_url.rstrip("/")
        self._client = httpx.Client(timeout=timeout, follow_redirects=True)
        if api_key:
            self._client.headers["X-API-Key"] = api_key

    def _get(self, path: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Send a GET request and return JSON response."""
        url = f"{self.base_url}{path}"
        response = self._client.get(url, params=params)
        _raise_for_status(response)
        return response.json()

    def _post(self, path: str, data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Send a POST request with JSON body and return JSON response."""
        url = f"{self.base_url}{path}"
        response = self._client.post(url, json=data)
        _raise_for_status(response)
        return response.json()

    # ── Health & Status ──────────────────────────────────────────────────

    def health(self) -> Dict[str, Any]:
        """Check node health status.

        Returns:
            Dict with keys: ok, version, uptime_s, db_rw, backup_age_hours, tip_age_slots
        """
        return self._get("/health")

    def ready(self) -> Dict[str, Any]:
        """Kubernetes-style readiness probe."""
        return self._get("/ready")

    def epoch(self) -> Dict[str, Any]:
        """Get current epoch and slot information.

        Returns:
            Dict with keys: epoch, slot, blocks_per_epoch, epoch_pot,
                           enrolled_miners, total_supply_rtc
        """
        return self._get("/epoch")

    # ── Network ──────────────────────────────────────────────────────────

    def network(self) -> Dict[str, Any]:
        """Get network status and statistics."""
        return self._get("/api/network")

    def peers(self) -> List[Dict[str, Any]]:
        """Get list of connected peers."""
        return self._get("/api/peers")

    # ── Miners ───────────────────────────────────────────────────────────

    def miners(self) -> List[Dict[str, Any]]:
        """Get list of active miners."""
        return self._get("/api/miners")

    def nodes(self) -> List[Dict[str, Any]]:
        """Get list of active nodes."""
        return self._get("/api/nodes")

    # ── Wallet ───────────────────────────────────────────────────────────

    def wallet_balance(self, address: str) -> Dict[str, Any]:
        """Get wallet balance for an address.

        Args:
            address: RustChain wallet address (e.g., miner pubkey)

        Returns:
            Dict with balance information
        """
        return self._get(f"/wallet/balance", params={"address": address})

    def wallet_history(
        self,
        address: str,
        limit: int = 50,
        offset: int = 0,
    ) -> Dict[str, Any]:
        """Get transaction history for a wallet.

        Args:
            address: RustChain wallet address
            limit: Maximum number of transactions to return
            offset: Number of transactions to skip

        Returns:
            Dict with transaction history
        """
        return self._get(
            f"/wallet/history",
            params={"address": address, "limit": limit, "offset": offset},
        )

    def transfer(self, to: str, amount: float, **kwargs: Any) -> Dict[str, Any]:
        """Submit a signed transfer transaction.

        Args:
            to: Recipient address
            amount: Amount of RTC to transfer

        Returns:
            Transaction receipt
        """
        body = {"to": to, "amount": amount, **kwargs}
        return self._post("/wallet/transfer/signed", data=body)

    def swap_info(self, token: str = "RTC") -> Dict[str, Any]:
        """Get swap/bridge information for a token.

        Args:
            token: Token symbol (default: RTC)

        Returns:
            Swap rate and liquidity info
        """
        return self._get("/wallet/swap-info", params={"token": token})

    # ── Attestation ──────────────────────────────────────────────────────

    def attest_submit(self, attestation: Dict[str, Any]) -> Dict[str, Any]:
        """Submit an attestation to the network.

        Args:
            attestation: Attestation data dict

        Returns:
            Submission receipt
        """
        return self._post("/attest/submit", data=attestation)

    # ── Settlement & Rewards ─────────────────────────────────────────────

    def settlement(self, epoch: int) -> Dict[str, Any]:
        """Get settlement data for a specific epoch.

        Args:
            epoch: Epoch number

        Returns:
            Settlement data including rewards
        """
        return self._get(f"/api/settlement/{epoch}")

    def settle_rewards(self, **kwargs: Any) -> Dict[str, Any]:
        """Trigger reward settlement.

        Returns:
            Settlement receipt
        """
        return self._post("/rewards/settle", data=kwargs)

    # ── Bridge (Cross-Chain) ─────────────────────────────────────────────

    def bridge_initiate(
        self,
        amount: float,
        destination_chain: str,
        destination_address: str,
        **kwargs: Any,
    ) -> Dict[str, Any]:
        """Initiate a cross-chain bridge transfer.

        Args:
            amount: Amount to bridge
            destination_chain: Target chain (e.g., "solana", "ethereum")
            destination_address: Recipient address on target chain

        Returns:
            Bridge transaction receipt with tx_hash
        """
        body = {
            "amount": amount,
            "destination_chain": destination_chain,
            "destination_address": destination_address,
            **kwargs,
        }
        return self._post("/api/bridge/initiate", data=body)

    def bridge_status(self, tx_hash: str) -> Dict[str, Any]:
        """Check status of a bridge transaction.

        Args:
            tx_hash: Transaction hash from bridge_initiate

        Returns:
            Bridge transaction status
        """
        return self._get(f"/api/bridge/status/{tx_hash}")

    def bridge_list(self) -> List[Dict[str, Any]]:
        """List recent bridge transactions."""
        return self._get("/api/bridge/list")

    def bridge_void(self, tx_hash: str) -> Dict[str, Any]:
        """Void a pending bridge transaction.

        Args:
            tx_hash: Transaction hash to void

        Returns:
            Void receipt
        """
        return self._post("/api/bridge/void", data={"tx_hash": tx_hash})

    # ── Lock Ledger ──────────────────────────────────────────────────────

    def lock_info(self, miner_id: str) -> Dict[str, Any]:
        """Get lock information for a miner.

        Args:
            miner_id: Miner identifier

        Returns:
            Lock status and details
        """
        return self._get(f"/api/lock/miner/{miner_id}")

    def lock_pending_unlock(self) -> List[Dict[str, Any]]:
        """Get list of pending lock unlocks."""
        return self._get("/api/lock/pending-unlock")

    def lock_release(self, miner_id: str, **kwargs: Any) -> Dict[str, Any]:
        """Release lock for a miner.

        Returns:
            Release receipt
        """
        return self._post("/api/lock/release", data={"miner_id": miner_id, **kwargs})

    def lock_forfeit(self, miner_id: str, **kwargs: Any) -> Dict[str, Any]:
        """Forfeit lock (penalty).

        Returns:
            Forfeit receipt
        """
        return self._post("/api/lock/forfeit", data={"miner_id": miner_id, **kwargs})

    # ── Explorer ─────────────────────────────────────────────────────────

    def explorer(self) -> Dict[str, Any]:
        """Get block explorer data (latest blocks)."""
        return self._get("/explorer")

    # ── Lottery ──────────────────────────────────────────────────────────

    def lottery_eligibility(self, address: str) -> Dict[str, Any]:
        """Check lottery eligibility for an address.

        Args:
            address: Wallet address to check

        Returns:
            Eligibility status and odds
        """
        return self._get("/lottery/eligibility", params={"address": address})

    # ── Premium / Beacon ──────────────────────────────────────────────────

    def premium_videos(self) -> List[Dict[str, Any]]:
        """Get premium video list (x402 paywall)."""
        return self._get("/api/premium/videos")

    def premium_analytics(self, agent_id: str) -> Dict[str, Any]:
        """Get analytics for a premium agent.

        Args:
            agent_id: Agent identifier

        Returns:
            Analytics data
        """
        return self._get(f"/api/premium/analytics/{agent_id}")

    def beacon_x402_status(self) -> Dict[str, Any]:
        """Get x402 paywall status."""
        return self._get("/beacon/api/x402/status")

    def beacon_reputation(self) -> Dict[str, Any]:
        """Get beacon reputation score."""
        return self._get("/beacon/api/premium/reputation")

    def beacon_contracts_export(self) -> Dict[str, Any]:
        """Export premium contract data."""
        return self._get("/beacon/api/premium/contracts/export")

    # ── Context Manager ──────────────────────────────────────────────────

    def close(self) -> None:
        """Close the underlying HTTP client."""
        self._client.close()

    def __enter__(self) -> "RustChainClient":
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()

    def __repr__(self) -> str:
        return f"RustChainClient(base_url={self.base_url!r})"
