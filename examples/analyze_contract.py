"""Example: Analyze a smart contract for regulatory compliance."""

import asyncio
from src.engines.compliance_engine import ComplianceEngine
from src.utils.mimo_client import MiMoClient


async def main():
    # Initialize MiMo client
    client = MiMoClient(
        api_key="your-mimo-api-key",
        model="mimo-7b-reasoning",
    )

    # Initialize compliance engine
    engine = ComplianceEngine(
        mimo_client=client,
        config={
            "frameworks": ["gdpr", "kyc_aml", "mica", "dora"],
        },
    )

    # Sample smart contract to analyze
    contract = """
    pragma solidity ^0.8.0;
    
    contract StableCoin {
        mapping(address => uint256) public balances;
        mapping(address => mapping(address => uint256)) public allowance;
        
        string public name = "GlobalUSD";
        string public symbol = "GUSD";
        uint8 public decimals = 18;
        uint256 public totalSupply;
        
        address public owner;
        address public reserveManager;
        
        event Transfer(address indexed from, address indexed to, uint256 value);
        event Approval(address indexed owner, address indexed spender, uint256 value);
        
        modifier onlyOwner() {
            require(msg.sender == owner, "Not owner");
            _;
        }
        
        function mint(address to, uint256 amount) public onlyOwner {
            totalSupply += amount;
            balances[to] += amount;
            emit Transfer(address(0), to, amount);
        }
        
        function burn(address from, uint256 amount) public {
            require(balances[from] >= amount, "Insufficient balance");
            balances[from] -= amount;
            totalSupply -= amount;
            emit Transfer(from, address(0), amount);
        }
    }
    """

    # Run compliance analysis
    report = await engine.analyze_document(
        contract,
        context={"chain": "ethereum", "contract_type": "stablecoin"},
    )

    print(f"Risk Score: {report['overall_risk_score']:.1%}")
    print(f"Tokens Used: {report['total_tokens_used']:,}")
    print(f"Critical Violations: {len(report['critical_violations'])}")

    await client.close()


if __name__ == "__main__":
    asyncio.run(main())
