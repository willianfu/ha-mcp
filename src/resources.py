import json
try:
    from .mcp_server import mcp, logger
    from .ha_client import ha_client
    from .tools import ensure_connection
except ImportError:
    from mcp_server import mcp, logger
    from ha_client import ha_client
    from tools import ensure_connection

@mcp.resource("mcp://entities", mime_type="application/json")
async def list_entities_resource() -> str:
    """
    列出所有 Home Assistant 实体及其状态。
    返回 JSON 格式的实体列表。
    """
    await ensure_connection()
    try:
        states = await ha_client.get_states()
        return json.dumps(states, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"error": str(e)}, ensure_ascii=False)

@mcp.resource("mcp://entities/{entity_id}", mime_type="application/json")
async def get_entity_resource(entity_id: str) -> str:
    """
    获取特定实体的详细状态。
    
    Args:
        entity_id: 实体的 ID (例如 'light.living_room')
    """
    await ensure_connection()
    try:
        states = await ha_client.get_states()
        for state in states:
            if state['entity_id'] == entity_id:
                return json.dumps(state, ensure_ascii=False)
        return json.dumps({"error": f"未找到实体 {entity_id}"}, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"error": str(e)}, ensure_ascii=False)

@mcp.resource("mcp://domains", mime_type="application/json")
async def list_domains_resource() -> str:
    """
    获取所有支持的 Home Assistant Domain 域及其动作定义。
    返回包含所有域描述和动作的完整配置信息。
    """
    try:
        try:
            from .config import settings
        except ImportError:
            from config import settings
            
        domains_cfg = settings.domains_config
        return json.dumps(domains_cfg, ensure_ascii=False)
            
    except Exception as e:
        return json.dumps({"error": str(e)}, ensure_ascii=False)

@mcp.resource("mcp://timezone")
async def get_timezone_resource() -> str:
    """
    获取 Home Assistant 实例的时区设置。
    返回时区字符串（例如 'Asia/Shanghai'）。
    """
    return 'Asia/Shanghai'

@mcp.resource("mcp://domain/{domain}", mime_type="application/json")
async def get_domain_resource(domain: str) -> json:
    """
    获取指定 Home Assistant Domain 域支持的 Action 动作类型及其含义。
    
    Args:
        domain: 域名称 (例如 'light', 'switch', 'climate')
    """
    # 这里不需要连接 HA，因为数据来自静态配置文件
    # await ensure_connection()
    
    try:
        try:
            from .config import settings
        except ImportError:
            from config import settings
            
        domains_cfg = settings.domains_config
        
        if domain in domains_cfg:
            domain_info = domains_cfg[domain]
            return json.dumps({
                "domain": domain,
                "description": domain_info.get("description", ""),
                "supported_actions": domain_info.get("actions", {})
            }, ensure_ascii=False)
        else:
            # 如果配置中没有，尝试返回一个通用提示
            return json.dumps({
                "domain": domain,
                "description": "未在配置文件中定义详细信息的域",
                "supported_actions": {},
                "note": "此域可能存在，但未在 config.yaml 中配置动作描述。"
            }, ensure_ascii=False)
            
    except Exception as e:
        return json.dumps({"error": str(e)}, ensure_ascii=False)
