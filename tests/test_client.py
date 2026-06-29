"""Tests for RustChain SDK client."""

import pytest
from unittest.mock import MagicMock, patch

from rustchain import RustChainClient, RustChainError, RustChainAuthError


@pytest.fixture
def client():
    """Create a test client."""
    return RustChainClient(base_url="https://rustchain.org")


class TestRustChainClient:
    """Test suite for RustChainClient."""

    def test_init_default(self):
        """Test default initialization."""
        c = RustChainClient()
        assert c.base_url == "https://rustchain.org"

    def test_init_custom_url(self):
        """Test custom base URL."""
        c = RustChainClient(base_url="https://custom.node.example/")
        assert c.base_url == "https://custom.node.example"

    def test_init_with_api_key(self):
        """Test initialization with API key."""
        c = RustChainClient(api_key="test-key-123")
        assert c._client.headers.get("X-API-Key") == "test-key-123"

    def test_repr(self):
        """Test string representation."""
        c = RustChainClient()
        assert "RustChainClient" in repr(c)

    def test_context_manager(self):
        """Test context manager protocol."""
        with RustChainClient() as c:
            assert c is not None

    @patch("httpx.Client.get")
    def test_health(self, mock_get):
        """Test health endpoint."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "ok": True,
            "version": "2.2.1-rip200",
            "uptime_s": 18728,
            "db_rw": True,
            "backup_age_hours": 6.75,
            "tip_age_slots": 0,
        }
        mock_get.return_value = mock_response

        result = client().health()
        assert result["ok"] is True
        assert result["version"] == "2.2.1-rip200"

    @patch("httpx.Client.get")
    def test_epoch(self, mock_get):
        """Test epoch endpoint."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "epoch": 62,
            "slot": 9010,
            "blocks_per_epoch": 144,
            "epoch_pot": 1.5,
            "enrolled_miners": 2,
            "total_supply_rtc": 8388608,
        }
        mock_get.return_value = mock_response

        result = client().epoch()
        assert result["epoch"] == 62
        assert result["total_supply_rtc"] == 8388608

    @patch("httpx.Client.get")
    def test_miners(self, mock_get):
        """Test miners endpoint."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = [
            {"miner_id": "abc123", "hashrate": 1000}
        ]
        mock_get.return_value = mock_response

        result = client().miners()
        assert len(result) == 1
        assert result[0]["miner_id"] == "abc123"

    @patch("httpx.Client.get")
    def test_wallet_balance(self, mock_get):
        """Test wallet balance endpoint."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"balance": 1000.0, "address": "test"}
        mock_get.return_value = mock_response

        result = client().wallet_balance("test_address")
        assert result["balance"] == 1000.0

    @patch("httpx.Client.post")
    def test_transfer(self, mock_post):
        """Test transfer endpoint."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"tx_hash": "abc123", "status": "pending"}
        mock_post.return_value = mock_response

        result = client().transfer(to="recipient", amount=10.0)
        assert result["tx_hash"] == "abc123"

    @patch("httpx.Client.get")
    def test_bridge_status(self, mock_get):
        """Test bridge status endpoint."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"status": "completed", "tx_hash": "xyz"}
        mock_get.return_value = mock_response

        result = client().bridge_status("xyz")
        assert result["status"] == "completed"

    @patch("httpx.Client.get")
    def test_explorer(self, mock_get):
        """Test explorer endpoint."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"blocks": [], "total": 0}
        mock_get.return_value = mock_response

        result = client().explorer()
        assert "blocks" in result

    @patch("httpx.Client.get")
    def test_auth_error(self, mock_get):
        """Test 403 raises RustChainAuthError."""
        mock_response = MagicMock()
        mock_response.status_code = 403
        mock_response.json.return_value = {"error": "Forbidden"}
        mock_response.text = "Forbidden"
        mock_get.return_value = mock_response

        with pytest.raises(RustChainAuthError):
            client().health()

    @patch("httpx.Client.get")
    def test_not_found_error(self, mock_get):
        """Test 404 raises RustChainNotFoundError."""
        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_response.json.return_value = {"error": "Not found"}
        mock_response.text = "Not found"
        mock_get.return_value = mock_response

        with pytest.raises(RustChainNotFoundError):
            client().health()

    @patch("httpx.Client.get")
    def test_server_error(self, mock_get):
        """Test 500 raises RustChainServerError."""
        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_response.json.return_value = {"error": "Internal error"}
        mock_response.text = "Internal error"
        mock_get.return_value = mock_response

        with pytest.raises(RustChainServerError):
            client().health()
