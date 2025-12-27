try:
    from .mcp_server import mcp
except ImportError:
    from mcp_server import mcp

@mcp.prompt()
def list_entities_prompt() -> str:
    """
    生成用于列出所有 Home Assistant 实体的提示。
    """
    return "请列出 Home Assistant 中的所有实体及其当前状态，并对重要设备进行简要总结，如果你知道具体的 entity_id，请优先使用 get_entity 工具。"

@mcp.prompt()
def get_entity_prompt(entity_id: str) -> str:
    """
    生成用于查询特定实体详情的提示。
    Args:
        entity_id: 实体 ID (例如 'light.living_room')
    """
    return f"请获取实体 {entity_id} 的详细状态和属性，并告诉我它最近是否更新过。"

@mcp.prompt()
def control_device_prompt(instruction: str) -> str:
    """
    生成用于控制设备的提示。
    Args:
        instruction: 控制指令 (例如 '把客厅灯打开', '设置空调为26度')
    """
    return f"请帮我执行以下设备控制操作：{instruction}。请优先使用 call_service 工具，并确保参数正确。"

@mcp.prompt()
def render_template_prompt(template_code: str) -> str:
    """
    生成用于渲染 Jinja2 模板的提示。
    Args:
        template_code: Jinja2 模板代码
    """
    return f"请在 Home Assistant 中渲染以下模板：\n\n{template_code}\n\n并解释结果的含义。"

@mcp.prompt()
def fire_event_prompt(event_type: str, event_data: str = "{}") -> str:
    """
    生成用于触发事件的提示。
    Args:
        event_type: 事件类型
        event_data: 事件数据 (JSON 字符串)
    """
    return f"请触发事件 '{event_type}'，数据为：{event_data}。"

@mcp.prompt()
def get_config_prompt() -> str:
    """
    生成用于获取 HA 配置的提示。
    """
    return "请获取 Home Assistant 的核心配置信息（如位置、单位、版本），并帮我检查是否有异常配置。"

@mcp.prompt()
def get_services_prompt(domain: str = "") -> str:
    """
    生成用于查询服务的提示。
    Args:
        domain: (可选) 服务域，如 'light'
    """
    if domain:
        return f"请列出 '{domain}' 域下的所有可用服务，并解释常用服务的用法。"
    else:
        return "请列出 Home Assistant 中所有可用的服务域，并简要介绍它们的功能。"
