import asyncio
import json
from fastmcp import Client


async def test_resources():
    import yaml
    from fastmcp.client import StdioTransport

    with open("config.yaml", "r", encoding="utf-8") as f:
        config_data = yaml.safe_load(f)

    original_mode = config_data.get("mcp", {}).get("mode")
    config_data.setdefault("mcp", {})["mode"] = "stdio"

    with open("config.yaml", "w", encoding="utf-8") as f:
        yaml.safe_dump(config_data, f, allow_unicode=True, sort_keys=False)

    try:
        transport = StdioTransport(
            command="/home/jiawei/miniconda3/envs/wha/bin/python",
            args=["src/main.py"],
            env={"PYTHONPATH": "."},
        )

        client = Client(transport=transport)
        async with client:
            entities_contents = await client.read_resource("mcp://entities")
            entities_text = entities_contents[0].text
            entities = json.loads(entities_text)
            assert isinstance(entities, list)
            if entities:
                sample = entities[0]
                assert "entity_id" in sample

            domains_contents = await client.read_resource("mcp://domains")
            domains = json.loads(domains_contents[0].text)
            assert isinstance(domains, dict)
            assert "light" in domains

            light_domain_contents = await client.read_resource("mcp://domain/light")
            light_domain = json.loads(light_domain_contents[0].text)
            assert light_domain.get("domain") == "light"
            assert isinstance(light_domain.get("supported_actions"), dict)
    finally:
        if original_mode is None:
            config_data.get("mcp", {}).pop("mode", None)
        else:
            config_data.setdefault("mcp", {})["mode"] = original_mode
        with open("config.yaml", "w", encoding="utf-8") as f:
            yaml.safe_dump(config_data, f, allow_unicode=True, sort_keys=False)


if __name__ == "__main__":
    asyncio.run(test_resources())
