# RustChain SDK (Python)

A pip-installable Python SDK for the [RustChain](https://rustchain.org) blockchain API.

## Installation

```bash
pip install rustchain-sdk
```

Or from source:

```bash
git clone https://github.com/mz13stars-cpu/rustchain-sdk.git
cd rustchain-sdk
pip install -e ".[dev]"
```

## Quick Start

```python
from rustchain import RustChainClient

# Connect to the RustChain network
client = RustChainClient()

# Check network health
health = client.health()
print(f"Node OK: {health['ok']}")
print(f"Version: {health['version']}")

# Get current epoch
epoch = client.epoch()
print(f"Epoch: {epoch['epoch']}, Slot: {epoch['slot']}")

# Check wallet balance
balance = client.wallet_balance("your_wallet_address")
print(f"Balance: {balance['balance']} RTC")

# List active miners
miners = client.miners()
for m in miners:
    print(f"Miner: {m['miner_id']} — {m.get('hashrate', 'unknown')} H/s")
```

## Async Support

```python
import asyncio
from rustchain import RustChainClient

async def main():
    client = RustChainClient()
    health = client.health()
    print(health)

asyncio.run(main())
```

## Available Methods

### Health & Status
- `health()` — Node health check
- `ready()` — Readiness probe
- `epoch()` — Current epoch/slot info

### Network
- `network()` — Network statistics
- `peers()` — Connected peers
- `miners()` — Active miners
- `nodes()` — Active nodes

### Wallet
- `wallet_balance(address)` — Get balance
- `wallet_history(address, limit, offset)` — Transaction history
- `transfer(to, amount)` — Send signed transfer
- `swap_info(token)` — Bridge/swap info

### Attestation & Settlement
- `attest_submit(attestation)` — Submit attestation
- `settlement(epoch)` — Epoch settlement data
- `settle_rewards()` — Trigger reward settlement

### Bridge (Cross-Chain)
- `bridge_initiate(amount, chain, address)` — Start bridge transfer
- `bridge_status(tx_hash)` — Check bridge status
- `bridge_list()` — Recent bridge transactions
- `bridge_void(tx_hash)` — Void pending bridge

### Lock Ledger
- `lock_info(miner_id)` — Miner lock status
- `lock_pending_unlock()` — Pending unlocks
- `lock_release(miner_id)` — Release lock
- `lock_forfeit(miner_id)` — Forfeit lock

### Explorer & More
- `explorer()` — Latest blocks
- `lottery_eligibility(address)` — Lottery check
- `premium_videos()` — Premium content
- `premium_analytics(agent_id)` — Agent analytics
- `beacon_x402_status()` — x402 paywall status
- `beacon_reputation()` — Reputation score

## Configuration

```python
# Custom node
client = RustChainClient(base_url="https://my-rustchain-node.example.com")

# With API key (for premium endpoints)
client = RustChainClient(api_key="your-api-key")

# Custom timeout
client = RustChainClient(timeout=60.0)
```

## Error Handling

```python
from rustchain import RustChainClient, RustChainAuthError, RustChainNotFoundError

client = RustChainClient()

try:
    balance = client.wallet_balance("invalid_address")
except RustChainNotFoundError:
    print("Address not found")
except RustChainAuthError:
    print("Authentication required")
except RustChainError as e:
    print(f"API error: {e} (status: {e.status_code})")
```

## License

MIT License — see [LICENSE](LICENSE) for details.
